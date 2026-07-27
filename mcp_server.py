#!/usr/bin/env python3
"""Async Research MCP Server — stdio transport, background research with prompt_async injection.

Architecture:
  1. Main session calls start_research(query)
  2. Returns immediately: {job_id, status: "running"}
  3. Background thread runs full research pipeline:
     - Broad scan (google-search calls)
     - Decompose into N parallel worker sub-agents
     - Workers search + filter quality + write /tmp/research-*/slug.md
     - Evaluate results, self-correct (one iteration max)
     - Synthesize report → /tmp/research-*/report.md
  4. When done: GET /session/status → find active session
  5. POST /session/:id/prompt_async → inject result into main session

Config: OPENCODE_URL env var (e.g. http://localhost:7778)
Results: <project-dir>/results/<date-uuid>/
Logs:    stderr only (stdout reserved for MCP JSON-RPC)

Start: .venv/bin/python mcp_server.py
"""

import datetime
import json
import logging
import os
import sys
import threading
import time
import uuid

# Silence all logging to stdout — it corrupts the MCP JSON-RPC stdio stream.
for name in ("mcp", "httpx", "anyio", "uvicorn"):
    logger = logging.getLogger(name)
    logger.setLevel(logging.WARNING)
    for h in logger.handlers[:]:
        logger.removeHandler(h)
    if not logger.handlers:
        logger.addHandler(logging.StreamHandler(sys.stderr))

import httpx
from mcp.server.fastmcp import FastMCP

# ── Configuration ──────────────────────────────────────────────
OPENCODE_URL = os.environ.get("OPENCODE_URL", "http://localhost:7778")
SEARXNG_URL = os.environ.get("SEARXNG_URL", "http://localhost:8080/search")
VLLM_URL = os.environ.get("VLLM_URL", "http://localhost:8000/v1")
VLLM_MODEL = os.environ.get("VLLM_MODEL", "qwen3.6")
RESULTS_DIR = os.environ.get("RESEARCH_RESULTS_DIR") or os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "results"
)
SEARXNG_TIMEOUT = 5  # seconds per search call

# ── Job Registry ───────────────────────────────────────────────
_JOBS: dict[str, dict] = {}
_JOBS_LOCK = threading.Lock()


def _log(msg: str, job_id: str = "") -> None:
    ts = datetime.datetime.now().isoformat(timespec="seconds")
    ref = f"[{job_id}] " if job_id else ""
    print(f"[research] {ts} {ref}{msg}", file=sys.stderr, flush=True)


# ── SearXNG Search Helper ──────────────────────────────────────
def _search(query: str, engines: str = "startpage", limit: int = 10) -> list[dict]:
    """Query SearXNG. Returns list of result dicts or empty list on failure."""
    try:
        resp = httpx.get(
            SEARXNG_URL,
            params={"q": query, "format": "json", "engines": engines},
            timeout=SEARXNG_TIMEOUT,
        )
        resp.raise_for_status()
        data = resp.json()
        return data.get("results", [])[:limit]
    except Exception as e:
        _log(f"Search failed ({engines}): {e}")
        return []


def _fetch_url(url: str) -> str:
    """Fetch a URL and return text content. Returns empty string on failure."""
    try:
        resp = httpx.get(url, timeout=10, follow_redirects=True)
        resp.raise_for_status()
        return resp.text[:5000]
    except Exception as e:
        _log(f"Fetch failed ({url}): {e}")
        return ""


# ── Quality Filter Pipeline ────────────────────────────────────
# Three stages:
#   1. Blocklist (script, fast): reject known SEO spam domains
#   2. LLM Screen (vLLM, careful): score authority/relevance/originality 1-5
#   3. Enrichment (Whitelist.md): load topic-specific domains for detail search

from whitelist import get_blocklist, get_enrichment, detect_topic


def _extract_domain(url: str) -> str:
    """Extract and normalize domain from URL."""
    domain = url.split("//")[-1].split("/")[0].split(":")[0].lower()
    return domain.replace("www.", "")


def _is_blocked(url: str) -> bool:
    """Stage 1: Blocklist check. Returns True if domain should be rejected."""
    domain = _extract_domain(url)
    blocked = get_blocklist()
    # Exact match
    if domain in blocked:
        return True
    # Subdomain match (e.g., geeksforgeeks.org matches *.geeksforgeeks.org)
    for b in blocked:
        if domain.endswith("." + b):
            return True
    return False


def _is_enriched(url: str, enrichment_domains: set[str]) -> bool:
    """Stage 3: Enrichment check. Returns True if domain is in loaded enrichment list."""
    domain = _extract_domain(url)
    if domain in enrichment_domains:
        return True
    for d in enrichment_domains:
        if domain.endswith("." + d):
            return True
    return False


def _get_enrichment_for_query(query: str, broad_results: list[dict]) -> set[str]:
    """Detect topic categories and load relevant enrichment domains.
    
    Uses Whitelist.md category detection against query + result titles.
    Returns set of high-signal domains for the detected topics.
    """
    categories = detect_topic(query, broad_results)
    if not categories:
        return set()
    
    enrichment = get_enrichment()
    domains = set()
    seen_cats = []
    for cat in categories:
        if cat in enrichment:
            domains.update(enrichment[cat])
            seen_cats.append(cat)
    
    if seen_cats:
        _log(f"Topic enrichment: categories={seen_cats}, domains={len(domains)}")
    return domains


# ── LLM Quality Screening ──────────────────────────────────────
def _llm_screen_results(query: str, results: list[dict]) -> tuple[list[dict], list[str]]:
    """LLM-based quality scoring + angle extraction for search results.
    
    Sends title+snippet+URL for each result to vLLM, scores 1-5 on
    authority, relevance, and originality. Also extracts new search angles
    from result titles/snippets that are distinct from the original query.
    
    Pipeline position: after blocklist filter, before enrichment.
    
    Returns:
        (filtered_results, new_angles) — where filtered_results has score >= 3,
        and new_angles is a list of distinct search angles extracted from results.
    """
    if not results:
        return [], []

    # Build structured input for LLM scoring
    items = []
    for i, r in enumerate(results):
        items.append({
            "id": i + 1,
            "title": r.get("title", "")[:150],
            "url": r.get("url", ""),
            "snippet": r.get("content", "")[:200],
        })

    # Batch all results in one LLM call for efficiency
    prompt = f"""You are a search result quality scorer and angle extractor. Return ONLY valid JSON.

Query: {query}

Results to evaluate:

"""
    for item in items:
        prompt += f"[{item['id']}] {item['title']}\n    URL: {item['url']}\n    Snippet: {item['snippet'][:120]}\n\n"

    prompt += """
Return ONLY a JSON object with two keys:

{
  "scores": [
    {"id": 1, "score": 4, "reason": "..."},
    ...
  ],
  "new_angles": [
    "distinct sub-topic A from the results",
    "distinct sub-topic B from the results"
  ]
}

SCORING CRITERIA (1-5):
- Score 1: DISQUALIFY — content farm, SEO spam, affiliate page, clickbait, thin content, repackaged material
- Score 2: Marginal relevance, low-authority source
- Score 3: Acceptable — decent relevance, reasonable authority
- Score 4: Good — relevant, authoritative source, original content
- Score 5: Excellent — primary source, high authority, directly answers query

NEW ANGLES: Extract 3-5 distinct sub-topics from the result titles/snippets that are NOT covered by the original query. These should be specific enough to use as follow-up search queries. DO NOT repeat the original query's topics.
"""

    try:
        resp = httpx.post(
            f"{VLLM_URL}/chat/completions",
            json={
                "model": VLLM_MODEL,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.1,
                "max_tokens": 2000,
                "chat_template_kwargs": {
                    "enable_thinking": False
                },
            },
            timeout=90,
        )
        resp.raise_for_status()
        data = resp.json()
        msg = data["choices"][0]["message"]
        # Qwen3.6 with thinking may put output in 'reasoning' instead of 'content'
        text = (msg.get("content") or msg.get("reasoning") or "").strip()
        if not text:
            raise ValueError("vLLM returned empty response")

        # Parse JSON from LLM response — try multiple strategies
        import re
        parsed = None
        # Strategy 1: Find JSON object in text (handles markdown code blocks)
        json_match = re.search(r'\{[\s\S]*\}', text)
        if json_match:
            try:
                parsed = json.loads(json_match.group())
            except json.JSONDecodeError:
                pass
        # Strategy 2: Try full text as JSON
        if parsed is None:
            try:
                parsed = json.loads(text)
            except json.JSONDecodeError:
                pass
        # Strategy 3: Try to extract JSON-like structure from reasoning text
        if parsed is None:
            # Look for array pattern even if wrapped in prose
            scores_match = re.search(r'"scores"\s*:\s*(\[.*?\])', text, re.DOTALL)
            angles_match = re.search(r'"new_angles"\s*:\s*(\[.*?\])', text, re.DOTALL)
            if scores_match and angles_match:
                try:
                    parsed = {"scores": json.loads(scores_match.group(1)), "new_angles": json.loads(angles_match.group(1))}
                except json.JSONDecodeError:
                    pass
        # Strategy 4: Look for JSON anywhere in the reasoning text (greedy)
        if parsed is None:
            all_json = re.findall(r'\{[^{}]+\}', text)
            for candidate in all_json:
                try:
                    obj = json.loads(candidate)
                    if "scores" in obj or "new_angles" in obj:
                        parsed = obj
                        break
                except json.JSONDecodeError:
                    continue

        # Fallback if nothing parsed
        if parsed is None:
            _log(f"LLM returned non-JSON, using all results as-is", job_id="screen")
            return results, []

        raw_scores = parsed.get("scores", [])
        new_angles = parsed.get("new_angles", [])

        # Normalize scores — model may return dict {"1": 0.8} or array [{"id": 1, "score": 4, ...}]
        if isinstance(raw_scores, dict):
            scores = [{"id": int(k), "score": v} for k, v in raw_scores.items()]
        else:
            scores = raw_scores

        # Keep only results with score >= 3 (normalize 0-1 scale to 1-5)
        kept_ids = set()
        for s in scores:
            sc = s.get("score", 0) if isinstance(s, dict) else s
            # If score is 0-1, scale to 1-5; if already 1-5, use as-is
            if sc <= 1:
                sc = sc * 5
            if sc >= 3:
                kept_ids.add(s["id"] if isinstance(s, dict) else int(s))
        filtered = [r for i, r in enumerate(results) if (i + 1) in kept_ids]

        # Deduplicate angles against the original query
        query_lower = query.lower()
        unique_angles = []
        seen_angle_words = set(query_lower.split())
        for angle in new_angles:
            angle_words = set(angle.lower().split())
            # Only keep if it has enough new words not in the query
            if len(angle_words - seen_angle_words) >= 2:
                unique_angles.append(angle)

        _log(f"LLM screen: {len(results)} → {len(filtered)} results, {len(unique_angles)} new angles", job_id="screen")
        return filtered, unique_angles

    except Exception as e:
        _log(f"LLM screening failed ({e}) — returning all script-filtered results as fallback")
        return results, []


# ── OpenCode Session Discovery ─────────────────────────────────
def _find_active_session() -> str | None:
    """Find the most recently active OpenCode session via /session/status."""
    try:
        resp = httpx.get(f"{OPENCODE_URL}/session/status", timeout=5)
        resp.raise_for_status()
        data = resp.json()
        if not data:
            return None
        # Pick session with most recent activity (latest timestamp in key or by sorting)
        # SessionStatus may have "lastActiveAt" or just {"type": "busy"} — handle both
        best_id = None
        best_time = 0
        for sid, status in data.items():
            last_active = status.get("lastActiveAt")
            if isinstance(last_active, str):
                try:
                    last_active = datetime.datetime.fromisoformat(last_active.replace("Z", "+00:00")).timestamp()
                except (ValueError, AttributeError):
                    last_active = None
            if last_active and last_active > best_time:
                best_time = last_active
                best_id = sid
            elif best_id is None:
                # No timestamps available — take first session
                best_id = sid
        _log(f"Found active session: {best_id} (status: {data.get(best_id, {})})")
        return best_id
    except Exception as e:
        _log(f"Session discovery failed: {e}")
        return None


def _inject_result(session_id: str, message_text: str) -> bool:
    """Inject a message into an OpenCode session via prompt_async."""
    try:
        resp = httpx.post(
            f"{OPENCODE_URL}/session/{session_id}/prompt_async",
            json={
                "parts": [{"type": "text", "text": message_text}]
            },
            timeout=10,
        )
        _log(f"Injected result into session {session_id}: HTTP {resp.status_code}")
        return resp.status_code == 204
    except Exception as e:
        _log(f"Result injection FAILED: {e}")
        return False


# ── Research Pipeline ──────────────────────────────────────────
def _run_research(job_id: str, query: str, depth: str = "standard", focus: str = "") -> None:
    """Background research pipeline. Writes results, then injects via prompt_async."""
    run_id = datetime.datetime.now().strftime("%Y%m%d-%H%M")
    result_dir = os.path.join(RESULTS_DIR, f"{run_id}-{job_id[:8]}")
    os.makedirs(result_dir, exist_ok=True)
    _log(f"Research started: query='{query}', depth={depth}, dir={result_dir}", job_id)

    try:
        # ── Phase 1: Broad Scan ──────────────────────────────
        _log("Phase 1: Broad scan", job_id)
        broad_results = _search(query, engines="startpage", limit=10)
        if not broad_results:
            broad_results = _search(query, engines="bing", limit=10)

        # Stage 1: Blocklist (reject known SEO spam domains)
        broad_unblocked = [r for r in broad_results if not _is_blocked(r.get("url", ""))]
        _log(f"Blocklist: {len(broad_results)} → {len(broad_unblocked)} after filtering", job_id)

        # Stage 3: Enrichment — load topic-specific domains from ORIGINAL query
        # This ensures e.g. "Python async patterns" gets python.org/docs.python.org/etc
        # regardless of what noise the broad scan returns
        enrichment_domains = _get_enrichment_for_query(query, [])
        _log(f"Stage 3 enrichment (from original query): {len(enrichment_domains)} domains", job_id)

        # Stage 2: LLM screen (authority/relevance/originality + extract new angles)
        broad_screened, extracted_angles = _llm_screen_results(query, broad_unblocked)
        _log(f"Stage 2 LLM screen: {len(broad_unblocked)} → {len(broad_screened)}, {len(extracted_angles)} new angles", job_id)

        # Now do a SECOND enrichment pass with LLM-detected topics
        secondary_enrichment = _get_enrichment_for_query(query, broad_screened)
        all_enrichment = enrichment_domains | secondary_enrichment
        if secondary_enrichment - enrichment_domains:
            _log(f"Secondary enrichment (from LLM results) added: {len(secondary_enrichment - enrichment_domains)} domains", job_id)

        # Merge: screened results + any unblocked results that match enrichment domains
        enriched_candidates = []
        for r in broad_unblocked:
            if r not in broad_screened and _is_enriched(r.get("url", ""), all_enrichment):
                enriched_candidates.append(r)
        broad_filtered = broad_screened + enriched_candidates
        _log(f"Enrichment added: {len(enriched_candidates)} more sources", job_id)

        # Write broad scan findings
        broad_path = os.path.join(result_dir, "00-broad-scan.md")
        with open(broad_path, "w") as f:
            f.write(f"# Broad Scan: {query}\n\n")
            f.write(f"**Date:** {datetime.datetime.now().isoformat()}\n")
            f.write(f"**Engine:** {'startpage' if broad_results else 'bing'}\n")
            f.write(f"**Total results:** {len(broad_results)} (filtered: {len(broad_filtered)})\n\n")
            for i, r in enumerate(broad_filtered[:8], 1):
                f.write(f"## {i}. {r.get('title', '')}\n")
                f.write(f"- **URL:** {r.get('url', '')}\n")
                snippet = r.get('content', '')[:200]
                if snippet:
                    f.write(f"- **Snippet:** {snippet}\n")
                f.write("\n")

        # Fetch top 3 URLs for depth
        depth_paths = []
        for r in broad_filtered[:3]:
            url = r.get("url", "")
            slug = url.replace("https://", "").replace("http://", "").replace("/", "_")[:60]
            dp = os.path.join(result_dir, f"01-depth-{slug}.md")
            content = _fetch_url(url)
            if content:
                with open(dp, "w") as f:
                    f.write(f"# Source: {r.get('title', '')}\n\n")
                    f.write(f"**URL:** {url}\n\n---\n\n")
                    f.write(content[:4000])
                depth_paths.append(dp)
                _log(f"Fetched depth source: {url[:80]}", job_id)

        # ── Phase 2: Decompose & Spawn Workers ───────────────
        # Determine effort level from depth parameter
        effort_map = {
            "simple": (1, 5),
            "comparison": (2, 8),
            "research": (3, 10),
            "deep-research": (5, 15),
        }
        num_workers, tools_per_worker = effort_map.get(depth, (3, 10))
        _log(f"Phase 2: Decomposing into {num_workers} worker tasks", job_id)

        # Generate search angles — merge LLM-extracted angles with template angles
        angles = extracted_angles[:num_workers] if extracted_angles else []
        remaining = max(num_workers - len(angles), 0)
        angles = angles + _generate_angles(query, broad_filtered, remaining, focus)
        _log(f"Generated {len(angles)} search angles", job_id)

        # Execute workers (parallel threads, but serialized LLM calls via lock)
        worker_threads = []
        worker_results = []
        worker_lock = threading.Lock()
        llm_lock = threading.Lock()  # Serialize vLLM calls to avoid concurrent timeouts

        def _worker(angle: str, worker_num: int) -> dict:
            """Worker: search on a specific angle, filter quality, fetch depth."""
            w_results = _search(angle, engines="startpage", limit=tools_per_worker)
            if not w_results:
                w_results = _search(angle, engines="bing", limit=tools_per_worker)

            # Pass 1: Blocklist (reject known SEO spam domains)
            w_unblocked = [r for r in w_results if not _is_blocked(r.get("url", ""))]

            # Pass 2: Enrichment (accept results from topic-specific high-signal domains)
            w_enriched = []
            for r in w_unblocked:
                if _is_enriched(r.get("url", ""), all_enrichment):
                    w_enriched.append(r)

            # Pass 3: LLM screen on remaining unblocked + unscored results
            # (serialized via llm_lock to avoid concurrent vLLM timeouts)
            w_remaining = [r for r in w_unblocked if r not in w_enriched]
            with llm_lock:
                w_scored, _ = _llm_screen_results(angle, w_remaining)

            # Combine: enriched (auto-accepted) + LLM-scored (≥3)
            w_filtered = w_enriched + w_scored

            # Write findings
            slug = angle.lower().replace(" ", "-").replace("'", "").replace("?", "")[:50]
            wp = os.path.join(result_dir, f"02-worker-{worker_num:02d}-{slug}.md")
            with open(wp, "w") as f:
                f.write(f"# Worker {worker_num}: {angle}\n\n")
                f.write(f"**Query:** {angle}\n")
                f.write(f"**Results:** {len(w_filtered)} (of {len(w_results)} total)\n\n")
                for i, r in enumerate(w_filtered[:8], 1):
                    f.write(f"## {i}. {r.get('title', '')}\n")
                    f.write(f"- **URL:** {r.get('url', '')}\n")
                    snippet = r.get('content', '')[:200]
                    if snippet:
                        f.write(f"- **Snippet:** {snippet}\n")
                    f.write("\n")

            # Fetch top 2 URLs for depth
            for r in w_filtered[:2]:
                url = r.get("url", "")
                uslug = url.replace("https://", "").replace("http://", "").replace("/", "_")[:50]
                ddp = os.path.join(result_dir, f"02-worker-{worker_num:02d}-depth-{uslug}.md")
                content = _fetch_url(url)
                if content:
                    with open(ddp, "w") as f:
                        f.write(f"# Source: {r.get('title', '')}\n\n{url}\n\n---\n\n{content[:4000]}")

            with worker_lock:
                worker_results.append({
                    "angle": angle,
                    "path": wp,
                    "count": len(w_filtered),
                    "urls": [r.get("url", "") for r in w_filtered[:3]],
                })
            _log(f"Worker {worker_num} done: {len(w_filtered)} results for '{angle}'", job_id)

        for i, angle in enumerate(angles):
            t = threading.Thread(target=_worker, args=(angle, i + 1))
            worker_threads.append(t)
            t.start()

        for t in worker_threads:
            t.join(timeout=60)

        # ── Phase 3: Evaluate & Self-Correct ─────────────────
        _log("Phase 3: Evaluating results", job_id)
        total_worker_results = sum(w["count"] for w in worker_results)
        gaps = []

        # Check if any worker returned very few results
        for w in worker_results:
            if w["count"] < 2:
                gaps.append(w["angle"])

        # Self-correction: one iteration of targeted searches for gaps
        if gaps:
            _log(f"Self-correcting: {len(gaps)} gaps found, retrying with broader queries", job_id)
            for gap_angle in gaps[:3]:  # Max 3 gap fills
                retry_results = _search(gap_angle + " OR related", engines="bing", limit=5)
                if not retry_results:
                    retry_results = _search(gap_angle, engines="startpage", limit=5)
                retry_filtered = [r for r in retry_results if not _is_blocked(r.get("url", "")) and _is_enriched(r.get("url", ""), all_enrichment)]
                if retry_filtered:
                    slug = gap_angle.lower().replace(" ", "-").replace("'", "").replace("?", "")[:40]
                    rp = os.path.join(result_dir, f"03-gapfill-{slug}.md")
                    with open(rp, "w") as f:
                        f.write(f"# Gap Fill: {gap_angle}\n\n**Retry results:** {len(retry_filtered)}\n\n")
                        for i, r in enumerate(retry_filtered[:5], 1):
                            f.write(f"## {i}. {r.get('title', '')}\n")
                            f.write(f"- **URL:** {r.get('url', '')}\n")
                            snippet = r.get('content', '')[:200]
                            if snippet:
                                f.write(f"- **Snippet:** {snippet}\n")
                            f.write("\n")
                    with worker_lock:
                        worker_results.append({"angle": gap_angle, "path": rp, "count": len(retry_filtered), "urls": []})

        # ── Phase 4: Synthesize Report ───────────────────────
        _log("Phase 4: Synthesizing report", job_id)
        report_path = os.path.join(result_dir, "report.md")

        # Build source index
        all_sources = []
        seen_urls = set()
        for i, w in enumerate(worker_results):
            for url in w.get("urls", []):
                if url and url not in seen_urls:
                    seen_urls.add(url)
                    all_sources.append({"num": len(all_sources) + 1, "url": url, "worker": w["angle"]})

        # Determine confidence
        if total_worker_results >= 15:
            confidence = "high"
        elif total_worker_results >= 5:
            confidence = "medium"
        else:
            confidence = "low"

        # Read all depth files to feed LLM synthesis
        context_materials = []
        for dp in depth_paths:
            try:
                with open(dp) as f:
                    content = f.read()[:3000]
                context_materials.append(content)
            except Exception:
                pass
        for w in worker_results:
            wp = w.get("path", "")
            if wp and os.path.exists(wp):
                try:
                    with open(wp) as f:
                        content = f.read()[:3000]
                    context_materials.append(content)
                except Exception:
                    pass

        # LLM synthesis — produce a real report with answers
        context_text = "\n\n---\n\n".join(context_materials[:8])
        source_list = "\n".join(f"{s['num']}. [{s['url']}]({s['url']})" for s in all_sources[:20])

        synthesis_prompt = f"""You are a research report synthesizer. Write a concise, useful report answering this query based on the gathered materials.

Query: {query}

GATHERED MATERIALS:
{context_text[:8000]}

SOURCE INDEX:
{source_list}

Write a markdown report with:
1. A direct answer to the query (1-3 sentences at the top)
2. Key findings (2-3 bullet points, citing sources)
3. Knowledge gaps if any
4. Source list (numbered, with URLs)

Be concrete — give specific facts, names, numbers. Do NOT say "X sources were found" — say WHAT you found."""

        llm_synthesis = None
        try:
            resp = httpx.post(
                f"{VLLM_URL}/chat/completions",
                json={
                    "model": VLLM_MODEL,
                    "messages": [{"role": "user", "content": synthesis_prompt}],
                    "temperature": 0.3,
                    "max_tokens": 3000,
                    "chat_template_kwargs": {"enable_thinking": False},
                },
                timeout=90,
            )
            resp.raise_for_status()
            data = resp.json()
            msg = data["choices"][0]["message"]
            llm_synthesis = (msg.get("content") or "").strip()
            _log(f"LLM synthesis: {len(llm_synthesis or '')} chars", job_id)
        except Exception as e:
            _log(f"LLM synthesis failed ({e}) — using fallback report", job_id)

        # Write report — LLM content if available, else fallback
        with open(report_path, "w") as f:
            f.write("---\n")
            f.write(f"title: \"{query}\"\n")
            f.write(f"date: {datetime.datetime.now().strftime('%Y-%m-%d')}\n")
            f.write(f"query: \"{query}\"\n")
            f.write(f"confidence: {confidence}\n")
            f.write(f"sources_count: {len(seen_urls)}\n")
            f.write(f"workers: {len(worker_results)}\n")
            f.write("---\n\n")
            if llm_synthesis:
                f.write(llm_synthesis)
            else:
                # Fallback: metadata-only report
                f.write(f"# Research Report: {query}\n\n")
                f.write(f"**Confidence:** {confidence.upper()} | **Sources:** {len(seen_urls)} | **Workers:** {len(worker_results)}\n\n")
                f.write("## Executive Summary\n\n")
                for w in sorted(worker_results, key=lambda x: x["count"], reverse=True)[:5]:
                    f.write(f"- **{w['angle']}:** {w['count']} relevant sources found\n")
                f.write("\n## Source Index\n\n")
                f.write("| # | URL | Context |\n|---|-----|--------|\n")
                for s in all_sources[:20]:
                    f.write(f"| {s['num']} | [{s['url']}]({s['url']}) | {s['worker']} |\n")
            f.write(f"\n\n## Full Report Directory\n\nAll detail files: `{result_dir}/`\n")

        # Build injection message from the report
        if llm_synthesis:
            # Extract first few lines as summary
            summary_lines = [l for l in llm_synthesis.split("\n")[:15] if l.strip() and not l.startswith("#")]
            summaries = summary_lines[:5]
        else:
            summaries = [f"- **{w['angle']}:** {w['count']} relevant sources found"
                         for w in sorted(worker_results, key=lambda x: x["count"], reverse=True)[:5]]

        # ── Inject Result ────────────────────────────────────
        _log("Finding active session for injection", job_id)
        session_id = _find_active_session()

        if session_id:
            # Build injection message
            injection = f"""🔍 **Research Complete**

**Query:** {query}
**Confidence:** {confidence.upper()}
**Sources:** {len(seen_urls)} unique URLs across {len(worker_results)} search angles

## Summary
"""
            for s in summaries:
                injection += s + "\n"
            injection += f"""
## Files
- **Full report:** `{report_path}`
- **Detail directory:** `{result_dir}/`
- **Broad scan:** `{broad_path}`

## Navigation
Read the full report with: `read {report_path}`
Explore individual findings: `ls {result_dir}/`
"""
            if confidence == "low":
                injection += "\n⚠️ **Low confidence** — consider follow-up search with refined angles.\n"

            success = _inject_result(session_id, injection)
            if success:
                _log("Result injected successfully", job_id)
            else:
                _log("Result injection FAILED — report written to disk", job_id)
                # Still update job status
        else:
            _log("No active session found — report written to disk only", job_id)
            # Write a fallback notification file
            with open(os.path.join(result_dir, "INJECT_ME.txt"), "w") as f:
                f.write(f"Report ready at: {report_path}\n")
                f.write(f"OpenCode URL: {OPENCODE_URL}\n")
                f.write(f"Inject via: POST /session/:id/prompt_async\n")

    except Exception as e:
        import traceback
        error_msg = traceback.format_exc()
        _log(f"RESEARCH FAILED: {error_msg}", job_id)
        # Write error log
        error_path = os.path.join(result_dir, "ERROR.md")
        with open(error_path, "w") as f:
            f.write(f"# Research Error\n\n**Query:** {query}\n\n{error_msg}")
        # Try to inject error
        session_id = _find_active_session()
        if session_id:
            _inject_result(session_id, f"""❌ **Research Failed**

**Query:** {query}
**Error:** {str(e)}
**Error log:** `{error_path}`

The research pipeline encountered an error. Check the error log for details. Possible causes: SearXNG down, network issue, or malformed query.
""")

    finally:
        # Update job status
        with _JOBS_LOCK:
            if job_id in _JOBS:
                _JOBS[job_id]["status"] = "done"
                _JOBS[job_id]["finished_at"] = datetime.datetime.now().isoformat()
                _JOBS[job_id]["result_dir"] = result_dir
        _log("Research pipeline complete", job_id)


def _generate_angles(query: str, broad_results: list[dict], count: int, focus: str) -> list[str]:
    """Generate non-overlapping search angles for worker decomposition.
    
    Strategy: Only use quality-filtered broad results to extract topics.
    Then generate targeted queries covering different aspects. Avoids
    duplicate work (Anthropic's #1 failure mode).
    
    For short queries (< 4 words): use the query as-is, add complementary angles.
    For longer queries: extract key entities, create focused sub-queries.
    """
    angles = []
    seen_topics = set()

    def _add_angle(angle: str) -> bool:
        key = angle.lower().strip()
        if key and key not in seen_topics and len(key) > 5:
            seen_topics.add(key)
            angles.append(angle)
            return True
        return False

    query_words = set(query.lower().split())
    # Remove common stop words
    stop_words = {"the", "a", "an", "and", "or", "in", "on", "at", "to", "for", "of", "with", "by", "is", "are", "was", "were", "available"}
    key_words = query_words - stop_words

    # Angle 1: The core query
    _add_angle(query)

    # If focus specified, make it angle 2
    if focus:
        _add_angle(focus)

    # Extract topics from non-blocked broad results only
    for r in broad_results:
        if _is_blocked(r.get("url", "")):
            continue
        title = r.get("title", "")
        # Extract meaningful words from title that aren't in the original query
        title_words = set(w.strip(".,:;()[]\"'").lower() for w in title.split()
                        if len(w) > 4 and w.strip(".,:;()[]\"'").lower() not in stop_words)
        new_words = title_words - query_words - stop_words
        if len(new_words) >= 3:
            # This result covers a distinct sub-topic
            # Create a focused query combining key query words with new topic words
            top_new = sorted(new_words, key=lambda w: len(w), reverse=True)[:2]
            angle = f"{' '.join(sorted(key_words, key=len, reverse=True)[:3])} {' '.join(top_new)}"
            _add_angle(angle)
        if len(angles) >= count:
            break

    # Fill remaining with structured complementary angles
    templates = [
        f"{query} comparison",
        f"{query} review",
        f"{query} where to buy",
        f"{query} price",
        f"{query} best",
        f"{query} test",
        f"{query} erfahrung",       # German: experience/review
        f"{query} empfehlung",      # German: recommendation
    ]
    for t in templates:
        if len(angles) >= count:
            break
        _add_angle(t)

    return angles[:max(count, 1)]


# ── MCP Server ─────────────────────────────────────────────────
mcp = FastMCP(
    "research",
    instructions=(
        "Async research engine. Call start_research(query) to begin. "
        "Returns immediately with job_id. Results are injected back into "
        "your session when complete (typically 30-90 seconds). "
        "Use job_status(job_id) to check progress."
    ),
)


@mcp.tool()
def start_research(query: str, depth: str = "standard", focus: str = "") -> str:
    """Start asynchronous research on a topic.

    Args:
        query: Research topic/question. Be specific for better results.
        depth: Complexity level — simple (1 worker), comparison (2-3),
               research (3-5), deep-research (5+). Default: standard.
        focus: Optional specific angle to emphasize in the research.

    Returns:
        job_id for tracking. Results injected back to your session when done.
    """
    job_id = str(uuid.uuid4())[:8]
    _JOBS[job_id] = {
        "status": "running",
        "query": query,
        "depth": depth,
        "focus": focus,
        "started_at": datetime.datetime.now().isoformat(),
        "result_dir": None,
    }
    _log(f"Job created: {job_id}, query='{query}', depth={depth}")

    # Spawn background thread
    t = threading.Thread(
        target=_run_research,
        args=(job_id, query, depth, focus),
        daemon=True,
    )
    t.start()

    return f"Research started: job_id={job_id}, query='{query}', depth={depth}. Results will be injected into your session when complete (typically 30-90 seconds)."


@mcp.tool()
def job_status(job_id: str) -> str:
    """Check the status of a research job.

    Args:
        job_id: The job_id returned by start_research.

    Returns:
        Current status, start time, and result directory if complete.
    """
    with _JOBS_LOCK:
        job = _JOBS.get(job_id)

    if not job:
        return f"Unknown job_id: {job_id}"

    lines = [f"Job: {job_id}", f"Status: {job['status']}", f"Query: {job['query']}"]
    if job.get("started_at"):
        lines.append(f"Started: {job['started_at']}")
    if job.get("finished_at"):
        lines.append(f"Finished: {job['finished_at']}")
    if job.get("result_dir"):
        lines.append(f"Results: {job['result_dir']}")
    if job["status"] == "done" and job.get("result_dir"):
        report_path = os.path.join(job["result_dir"], "report.md")
        lines.append(f"Report: {report_path}")
        lines.append("Use `read` tool to view the full report.")
    return "\n".join(lines)


@mcp.tool()
def list_jobs() -> str:
    """List all research jobs and their status."""
    with _JOBS_LOCK:
        jobs = dict(_JOBS)

    if not jobs:
        return "No research jobs."

    lines = ["Research Jobs:"]
    for jid, j in sorted(jobs.items(), key=lambda x: x[1].get("started_at", ""), reverse=True):
        lines.append(f"  {jid}: {j['status']} — {j['query'][:60]}")
    return "\n".join(lines)


if __name__ == "__main__":
    mcp.run(transport="stdio")
