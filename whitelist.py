#!/usr/bin/env python3
"""Parse Whitelist.md into structured domain lists by topic category.

Returns:
  whitelist: dict[str, set[str]] — category → set of allowed domains
  blocklist: set[str] — domains to always reject
  all_allowed: set[str] — union of all whitelisted domains
"""

import os

WHITELIST_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Whitelist.md")


def parse_whitelist() -> tuple[dict[str, set[str]], set[str], set[str]]:
    """Parse Whitelist.md into structured data.

    Returns:
        enrichment: dict[str, set[str]] — topic category → set of high-signal domains
        blocklist: set[str] — ONLY explicitly excluded domains (§15 "Excluded")
    
    Design: This is an ENRICHMENT LIST + BLOCKLIST, NOT a strict whitelist.
    Domains in enrichment get priority (bypass LLM screen).
    Domains in blocklist get rejected immediately.
    Everything else passes through to LLM screening.
    """
    enrichment: dict[str, set[str]] = {}
    blocklist: set[str] = set()
    current_category = "_general"
    in_excluded_section = False

    collecting = False
    with open(WHITELIST_PATH) as f:
        for line in f:
            stripped = line.strip()

            # Skip empty lines
            if not stripped:
                continue

            # Detect section headers BEFORE checking for comments
            # (## headers start with #, so must be checked first)
            if stripped.startswith("## "):
                section_name = stripped[3:].strip()
                # Only start collecting after first numbered section
                if section_name[0].isdigit():
                    collecting = True
                if "Excluded" in section_name:
                    in_excluded_section = True
                    current_category = "_blocklist"
                elif collecting:
                    in_excluded_section = False
                    current_category = section_name.lower().split(".", 1)[-1].strip().replace(" ", "-")
                continue

            # In excluded section: strip # comments but keep the domain
            if in_excluded_section:
                if stripped.startswith("#"):
                    stripped = stripped[1:].strip()
                # Remove parenthetical notes: "geeksforgeeks.org (reason)"
                idx = stripped.find("(")
                if idx > 0:
                    stripped = stripped[:idx].strip()
                if not stripped or "." not in stripped:
                    continue
                blocklist.add(stripped.rstrip("/").rstrip("."))
                continue

            # Normal sections: skip comments
            if stripped.startswith("#"):
                continue
                section_name = stripped[3:].strip()
                # Only start collecting after first numbered section (## 1. ...)
                # Skip preamble sections like "## Usage"
                if section_name[0].isdigit():
                    collecting = True
                # Section 15 is the only blocklist
                if "Excluded" in section_name:
                    in_excluded_section = True
                    current_category = "_blocklist"
                elif collecting:
                    in_excluded_section = False
                    current_category = section_name.lower().split(".", 1)[-1].strip().replace(" ", "-")
                continue

            # Skip non-collecting sections
            if not collecting:
                continue

            # Parse domain entry — must look like a domain (contains dot, no spaces)
            domain = stripped.rstrip("/").rstrip(".")
            if not domain or " " in domain or "." not in domain:
                continue

            if in_excluded_section:
                blocklist.add(domain)
            else:
                enrichment.setdefault(current_category, set()).add(domain)

    return enrichment, blocklist


# Pre-compute on import
_WHITELIST, _BLOCKLIST = parse_whitelist()


def get_enrichment() -> dict[str, set[str]]:
    """Get enrichment list by topic category."""
    return dict(_WHITELIST)


def get_blocklist() -> set[str]:
    """Get blocklist of explicitly excluded domains."""
    return set(_BLOCKLIST)


def get_categories() -> list[str]:
    """Get list of topic categories."""
    return list(_WHITELIST.keys())


def detect_topic(query: str, broad_results: list[dict]) -> list[str]:
    """Detect which Whitelist categories are relevant to a query + results.
    
    Uses simple keyword matching against known category indicators.
    Returns list of matching category names from the whitelist.
    """
    # Keyword → category mapping
    topic_keywords = {
        "programming-languages": ["python", "rust", "go", "golang", "javascript", "typescript",
                                    "node", "java", "kotlin", "ruby", "elixir", "haskell", "c++",
                                    "cpp", "scala", "julia", "php", "swift", "dart"],
        "databases-and-storage": ["postgres", "postgresql", "mysql", "sqlite", "mongodb", "redis",
                                   "cassandra", "clickhouse", "duckdb", "trino", "presto",
                                   "cockroachdb", "planetscale", "vitess", "influxdb",
                                   "prometheus", "vector database", "weaviate", "qdrant", "milvus",
                                   "chroma", "pgvector", "elasticsearch", "opensearch", "solr"],
        "big-data-and-data-engineering": ["spark", "hadoop", "kafka", "flink", "airflow",
                                           "prefect", "dagster", "dbt", "snowflake", "databricks",
                                           "stream processing", "batch processing", "etl",
                                           "data pipeline", "orchestration"],
        "ai-ml-frameworks-and-libraries": ["pytorch", "tensorflow", "jax", "keras", "sklearn",
                                            "scikit-learn", "xgboost", "lightgbm", "transformer",
                                            "llm", "rag", "langchain", "llamaindex", "crewai",
                                            "huggingface", "vllm", "ollama", "bert", "gpt",
                                            "machine learning", "deep learning", "nlp",
                                            "autonomous agent", "smolagents"],
        "gpu-cuda-and-inference-optimization": ["cuda", "tensorrt", "triton", "nccl", "cutlass",
                                                 "rocm", "amd gpu", "gpu memory", "vram",
                                                 "inference optimization", "quantization", "awq",
                                                 "fp8", "bfloat16", "nvlink", "pcie"],
        "devops-infrastructure-and-systems": ["docker", "kubernetes", "helm", "terraform",
                                               "ansible", "packer", "ci/cd", "jenkins", "gitlab ci",
                                               "github actions", "istio", "linkerd", "envoy",
                                               "linux kernel", "posix", "systemd", "nginx",
                                               "service mesh", "observability", "open telemetry"],
        "cloud-platforms": ["aws", "amazon web services", "gcp", "google cloud", "azure",
                             "digitalocean", "hetzner", "cloudflare", "vps", "ec2",
                             "compute engine", "lambda", "cloud run"],
        "web-development": ["react", "nextjs", "vue", "svelte", "astro", "tailwind",
                             "css", "html", "http", "grpc", "graphql", "rest api",
                             "websocket", "websocket", "fastapi", "flask", "django",
                             "w3c", "whatwg", "ecmascript"],
        "security": ["owasp", "cve", "cwe", "nvd", "rfc", "cryptography", "libsodium",
                      "portswigger", "penetration test", "vulnerability", "exploit",
                      "authentication", "authorization", "zero trust"],
        "mcp-and-agentic-development": ["mcp", "model context protocol", "agent framework",
                                         "langgraph", "autogen", "claude code", "opencode",
                                         "anthropic", "tool calling", "function calling"],
        "academic-and-research": ["arxiv", "neurips", "icml", "iclr", "acl", "papers",
                                   "peer review", "conference", "journal", "dblp",
                                   "semantic scholar", "preprint"],
        "high-signal-engineering-blogs": ["blog", "engineering blog", "tech blog"],
        "community-and-qa": ["stackoverflow", "reddit", "hacker news", "lobsters",
                              "discuss.", "forum"],
        "hardware": ["gpu", "nvidia", "rtx", "tensor core", "pcie", "motherboard",
                       "supermicro", "intel xeon", "power supply", "psu", "thermal",
                       "ram", "nvme", "ssd", "cpu", "cooling"],
        "general-knowledge": ["capital", "population", "geography", "history",
                               "country", "government", "parliament", "president",
                               "prime minister", "continent", "ocean", "river", "mountain",
                               "olympic", "war", "treaty", "democrat", "republic",
                               "bbc", "nytimes", "guardian", "reuters", "ap news",
                               "britannica", "wikipedia", "encyclopedia", "un.org",
                               "unesco", "who", "world bank"],
    }

    # Combine query + result titles/snippets for detection
    text = query.lower()
    for r in broad_results[:10]:
        text += " " + r.get("title", "").lower()
        text += " " + r.get("content", "").lower()[:200]

    matched = []
    for category, keywords in topic_keywords.items():
        for kw in keywords:
            if kw in text:
                matched.append(category)
                break  # One keyword match per category

    # Now map detected categories to actual enrichment category keys
    # (detection uses short names like "programming-languages",
    #  enrichment uses full section names like "programming-languages-—-official-documentation")
    enrichment = get_enrichment()
    resolved = []
    for det_cat in matched:
        for ecat in enrichment:
            if det_cat in ecat:
                resolved.append(ecat)
                break

    return resolved


if __name__ == "__main__":
    # Quick test
    wl, bl = parse_whitelist()
    print(f"Categories: {len(wl)}")
    for cat, domains in sorted(wl.items()):
        print(f"  {cat}: {len(domains)} domains")
    print(f"Blocklist: {len(bl)} domains")
    print(f"Total enrichment: {sum(len(d) for d in wl.values())} domains")
