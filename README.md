# opencode-asynchronous-research-orchestrator

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)

An MCP server that runs **asynchronous, multi-angle web research** in the background and injects a synthesized report back into your OpenCode session when it's done.

You call `start_research("...")`, get a `job_id` back immediately, and keep working. ~30–90 seconds later (depending on `depth`), a research summary appears in your TUI as if pasted by a teammate.

> **🔗 Companion project:** [**opencode-cron**](https://github.com/J-Oe-2/opencode-cron) — a scheduling MCP that pairs naturally with this one. It's the missing primitive that lets OpenCode chain async research into an autonomous loop: schedule a research call, schedule the next one to fire after it finishes, walk away. Together they turn OpenCode into a true autonomous-loop environment.

> ### 🔧 This is open scaffolding, not a finished product
>
> The pipeline works well for the author's setup and use cases (consumer research, technical lookups, German-language fallback queries against a local Qwen3 model). It is published as **a structure to fork and tune** — not as a turnkey tool.
>
> Expect to:
> - Swap the LLM model (and likely the prompts) to match what you run.
> - Rewrite parts of the screening / synthesis prompts for your domain.
> - Edit `Whitelist.md` to reflect domains you actually trust.
> - Replace the German fallback search angles with whatever makes sense for you.
> - Adjust `temperature`, `max_tokens`, truncation limits, and SearXNG engine names.
>
> See the **"Hard-coded assumptions you may want to change"** section below for an annotated list of every place the code makes opinionated choices. Treat it as a tuning checklist.

```
┌────────────────────────────────────────────────────────────┐
│  start_research("...") → job_id (returns in < 1 s)         │
└────────────────────────────────────────────────────────────┘
              │
              ▼  (background thread)
┌────────────────────────────────────────────────────────────┐
│  Phase 1: Broad scan        SearXNG → top results          │
│  Phase 2: Filter pipeline   blocklist → LLM screen →       │
│                              topic enrichment              │
│  Phase 3: Decompose         N parallel worker angles       │
│  Phase 4: Self-correct      gap-fill thin workers          │
│  Phase 5: Synthesize        LLM writes report.md           │
└────────────────────────────────────────────────────────────┘
              │
              ▼
┌────────────────────────────────────────────────────────────┐
│  POST $OPENCODE_URL/session/:id/prompt_async               │
│  → report appears in your TUI                              │
└────────────────────────────────────────────────────────────┘
```

All artifacts are written to disk under `results/<date>-<job_id>/`:

- `00-broad-scan.md` — initial scan
- `01-depth-*.md` — fetched depth sources
- `02-worker-NN-*.md` — per-worker findings
- `03-gapfill-*.md` — self-correction passes
- `report.md` — final synthesized report (the same content that gets injected)

---

## MCP tools

| Tool | Purpose |
|---|---|
| `start_research(query, depth, focus)` | Kick off a background research job. Returns `job_id`. |
| `job_status(job_id)` | Check status, get path to `report.md`. |
| `list_jobs()` | List all jobs in this MCP process. |

### `depth` levels

| Level | Workers | Tools/worker |
|---|---|---|
| `simple` | 1 | 5 |
| `comparison` | 2 | 8 |
| `research` *(default)* | 3 | 10 |
| `deep-research` | 5 | 15 |

`focus` is an optional extra angle string that gets prioritised over template-generated angles.

---

## Requirements

- Python 3.10+
- OpenCode TUI (for result injection)
- A **SearXNG** instance (for actual searching — see below)
- An **OpenAI-compatible LLM endpoint** (for screening + synthesis — see below)
- `pip install -r requirements.txt`:
  - `mcp >= 1.27.0`
  - `httpx >= 0.28.0`

### SearXNG

This server uses [SearXNG](https://github.com/searxng/searxng) as its actual search backend (no Google/Bing API key needed; SearXNG aggregates many engines). You can self-host with Docker in a few minutes; see SearXNG's docs. The default endpoint is `http://localhost:8080/search`.

The MCP requests `engines: "startpage"` first, then falls back to `engines: "bing"`. Adjust in `mcp_server.py` if your SearXNG instance has different engine names enabled.

### LLM endpoint

The MCP makes two kinds of LLM calls (both via the OpenAI `/v1/chat/completions` shape):

1. **Screening** — score each search result 1–5 for authority/relevance/originality and extract new search angles. Default: `temperature=0.1`, `max_tokens=2000`.
2. **Synthesis** — write the final report. Default: `temperature=0.3`, `max_tokens=3000`.

Any OpenAI-compatible endpoint works (vLLM, Ollama via `--openai-api`, llama.cpp's `--api`, hosted OpenAI, etc.). See "Hard-coded assumptions" below for one Qwen3-specific quirk.

---

## Install

```bash
git clone <this-repo>
cd opencode-asynchronous-research-orchestrator
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

---

## Configure OpenCode to use it

Add to `~/.config/opencode/opencode.json`:

```json
{
  "mcp": {
    "research": {
      "type": "local",
      "command": [
        "/abs/path/to/opencode-asynchronous-research-orchestrator/.venv/bin/python",
        "/abs/path/to/opencode-asynchronous-research-orchestrator/mcp_server.py"
      ],
      "enabled": true,
      "environment": {
        "OPENCODE_URL": "http://localhost:7687",
        "SEARXNG_URL":  "http://localhost:8080/search",
        "VLLM_URL":     "http://localhost:8000/v1",
        "VLLM_MODEL":   "your-model-name-here"
      }
    }
  }
}
```

---

## ⚠️ Important: pin OpenCode to a known port

For results to be injected back into your session, this MCP needs to POST to the OpenCode server. By default OpenCode picks a **random port** on each launch — which won't match the URL in `OPENCODE_URL`.

**Pick a port and pin OpenCode to it.** The simplest way is a shell alias:

```bash
# In ~/.bashrc or ~/.zshrc
alias opencode='~/.opencode/bin/opencode --port 7687'
```

Then make sure the same port is in `OPENCODE_URL` in the MCP config above. The two must match — there is no auto-discovery.

If the URL doesn't match, the research still completes and `report.md` is still written to disk — but you won't get the auto-injection into your TUI. An `INJECT_ME.txt` notification file is dropped in the result directory so you know it happened.

---

## Configuration reference

| Env var | Default | What |
|---|---|---|
| `OPENCODE_URL` | `http://localhost:7778` | URL of the OpenCode server (must match `--port`) |
| `SEARXNG_URL` | `http://localhost:8080/search` | SearXNG search endpoint |
| `VLLM_URL` | `http://localhost:8000/v1` | OpenAI-compatible LLM endpoint (base, no trailing slash) |
| `VLLM_MODEL` | `qwen3.6` | Model name your LLM endpoint expects |
| `RESEARCH_RESULTS_DIR` | `<repo>/results` | Where run artefacts are written. Set it to keep generated output **outside the checkout**; the in-repo default is kept for backwards compatibility. |

> ⚠️ Every one of these defaults is set for the author's local dev box. **You almost certainly want to override all four endpoints** in your MCP config (or by exporting them in the shell that launches OpenCode).
>
> 💡 **Watch the two URL defaults together.** They assume a box where vLLM served `:8000` and SearXNG had `:8080`. If your OpenAI-compatible server *itself* defaults to `:8080` — mlx-lm, Ollama's `/v1`, Open WebUI — then `SEARXNG_URL` points straight at your LLM. Nothing obvious breaks: `_search()` catches the error and returns `[]`, so you get a confidently-written report with no real sources behind it. Set both explicitly.

---

## ⚠️ Hard-coded assumptions you may want to change

These are baked into `mcp_server.py` and not yet exposed as env vars. **None of them will crash on a different setup, but most will quietly degrade quality if you don't tune them to your stack.** Treat the list below as a tuning checklist — work through it once before doing real research with the server. PRs to make any of these configurable are welcome.

### 1. Qwen3-style "thinking mode" toggle

The LLM calls include this in the request body:

```python
"chat_template_kwargs": {"enable_thinking": False},
```

This is a [Qwen3 / vLLM-specific flag](https://huggingface.co/Qwen/Qwen3-32B) to disable chain-of-thought reasoning for faster, more predictable JSON output. Most OpenAI-compatible servers will silently ignore this key, so it's harmless on other backends. But if you're targeting a non-Qwen3 model and want to enable structured-output features instead (e.g. response_format), edit `_llm_screen_results()` and the synthesis call.

Related: the response parser also looks for `msg.get("reasoning")` as a fallback to `msg.get("content")`, again because Qwen3 with thinking enabled returns text in a `reasoning` field. Harmless on other backends.

### 2. SearXNG engine names

```python
broad_results = _search(query, engines="startpage", limit=10)
if not broad_results:
    broad_results = _search(query, engines="bing", limit=10)
```

If your SearXNG instance doesn't have `startpage` or `bing` enabled (check `/preferences`), every search returns empty and the pipeline produces nothing useful. Edit `_run_research()` and the worker function to use engine names your instance supports (`google`, `duckduckgo`, etc.).

### 3. German fallback templates

The angle generator appends German-language templates as filler:

```python
templates = [
    f"{query} comparison",
    f"{query} review",
    ...
    f"{query} erfahrung",       # German: experience/review
    f"{query} empfehlung",      # German: recommendation
]
```

These are useful for product/consumer research in DACH-region but waste a worker slot if you're researching, say, an English-language API. Edit `_generate_angles()` to localise.

### 4. Whitelist / blocklist content

`Whitelist.md` ships with the author's curated domain lists:

- **Section 15: Excluded** — known SEO/clickbait/affiliate domains to always reject
- **Other sections** — high-signal domains organised by topic, used for "enrichment" (results from these domains skip the LLM screen and are auto-accepted)

The structure is good but the *contents* are opinionated. **Review `Whitelist.md` before using it for real work.** Add domains you trust, remove ones you don't, and add new topic categories matching the kind of research you do. The categories are detected automatically from query + result titles by `whitelist.py:detect_topic()`.

### 5. Snippet truncations

Various `[:200]`, `[:3000]`, `[:8000]` truncations are sprinkled through the synthesis pipeline. They're fine for a 30-second report but cap how much detail can land in the final report. Worth a pass if you want longer/deeper outputs.

---

## Usage from inside OpenCode

Once registered:

> "Research the current state of RTX 5090 availability in Europe, deep-research depth."

The agent calls `start_research(...)`. You can keep working. When the report is ready, you'll see something like:

```
🔍 Research Complete

Query: RTX 5090 availability Europe
Confidence: HIGH
Sources: 18 unique URLs across 5 search angles

## Summary
...

## Files
- Full report: /path/to/results/20260512-1342-abcd1234/report.md
- Detail directory: /path/to/results/20260512-1342-abcd1234/
```

### See a real example

A sanitised version of one real run is committed to [`examples/python-async-patterns/`](examples/python-async-patterns/) — all the on-disk artefacts the orchestrator produces (broad scan, per-worker findings, depth fetches, final report), so you can see what the output actually looks like before you wire it up.

---

## Known limitations

- **No streaming progress.** The job runs in a background thread; you don't get incremental updates. Use `job_status(job_id)` to poll.
- **In-memory job registry.** Restarting the MCP loses job history (but artifacts on disk survive).
- **No retries on SearXNG failures** — if the search backend is flaky, results will be thin and the pipeline will degrade.
- **Synchronous LLM calls** — screening and synthesis block the worker thread. With slow models (especially thinking-mode), a single job can take several minutes.
- **One result injection per job.** The injected summary points at `report.md` for full details, but does not paginate.
- **OpenCode-specific.** The injection path uses OpenCode's `/session/:id/prompt_async`. To use this with another agent, replace `_inject_result()` and `_find_active_session()`.

---

## Open work

See [`TODO.md`](TODO.md) for the roadmap — most notably a multi-stage filter pipeline refactor and a cleaner separation of screening vs. enrichment. PRs welcome.

---

## License & credits

Released under the **MIT License** — see [`LICENSE`](LICENSE).

Copyright © 2026 Josef Oehmen.

You are free to use, modify, and redistribute this code, including in your own projects (commercial or otherwise). The only requirement is that the copyright notice and license text travel with the code. If you build something interesting on top of this scaffolding, a link back is appreciated but not required.
