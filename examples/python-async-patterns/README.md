# Example run: "Python async patterns 2025 best practices"

This directory is a verbatim copy of one real research run, used as a public reference for what `start_research()` actually produces on disk. Only absolute filesystem paths have been replaced with `<project-dir>` placeholders — the URLs, snippets, worker decomposition, and final report are exactly what the orchestrator wrote.

## What was the input?

```
start_research(
    query = "Python async patterns 2025 best practices",
    depth = "research",     # default — 3 workers, 10 tools/worker
)
```

## File map

| File | What |
|---|---|
| `00-broad-scan.md` | Phase 1: initial broad SearXNG scan (top results after blocklist + LLM screen) |
| `01-depth-*.md` | Phase 1.5: full-text fetches of the top 3 broad-scan hits |
| `02-worker-NN-<slug>.md` | Phase 2: one file per worker — the targeted sub-query and its filtered results |
| `02-worker-NN-depth-<slug>.md` | Phase 2: full-text fetches of each worker's top 2 hits |
| `report.md` | Phase 4: the synthesised final report (also the content that gets injected into the TUI) |
| `INJECT_ME.txt` | Fallback breadcrumb — only written if no active OpenCode session was found at injection time |

## What this example demonstrates

- **Multi-angle decomposition.** Workers 1, 2 and 3 attacked the query from different angles — direct query, performance benchmarking, and patterns for beginners — instead of running three identical searches.
- **Quality filtering in action.** Worker 2 ("performance benchmarking") pulled domains like `mst.dk` and `danva.dk` (Danish environmental and water authorities). They scored through the blocklist + LLM screen *because the angle generator produced a query that wasn't tightly scoped enough* — this is a real failure mode the README discusses under "Hard-coded assumptions / angle generation". It's a useful negative example showing what tuning the Whitelist + angle templates would prevent.
- **Fallback report format.** This particular run shows the **fallback** report style (executive summary built from worker counts + source index). The LLM synthesis call did not complete in this run, so the orchestrator produced its metadata-only template instead. See `report.md` — when synthesis succeeds, the report contains an LLM-written answer at the top followed by the same source index.

## Caveats

- The orchestrator's quality is **a function of the LLM you point it at, the SearXNG engines you have enabled, and your `Whitelist.md`.** This example was produced on a local Qwen3.6-27B-AWQ + a SearXNG instance with Startpage and Bing enabled. Your results will differ.
- This run is from **May 2026**. URLs may have rotted; snippets are point-in-time.
