# MCP Research — Open Items

## Active

### Refine broad search and quality filters

**Problem:** Current script-based domain filter is too simplistic. Angle generation pulls garbage from noise results (dual.de turntables for a helmet query). Workers duplicate work or search irrelevant topics.

**Multi-stage filter pipeline (design):**

| Stage | What | How |
|---|---|---|
| **1. Blocklist** | Remove known SEO/clickbait/affiliate sites | Domain match against Whitelist.md §15 "Excluded" + negative patterns |
| **2. LLM Screen** | Score remaining results on authority/relevance/originality | vLLM call, score 1-5, keep ≥3. Also extract NEW search angles from titles/snippets |
| **3. Topic Enrichment** | After LLM identifies the topic domain, load topic-specific positive list | e.g. if LLM detects "equestrian gear" → load sports/equipment domains; if "CUDA kernels" → load Whitelist §5 |
| **4. Complexity Decision** | Assess query complexity → decide worker count & depth | LLM classifies: simple/comparison/research/deep based on initial scan results |

**Implementation plan:**
1. Parse Whitelist.md into structured domain lists by category
2. Rewrite `_is_quality_source` to use Whitelist.md (blocklist pass)
3. Rewrite `_llm_screen_results` to also return extracted search angles
4. Implement topic detection → Whitelist category lookup → enrichment
5. Implement complexity classifier → auto-set worker count
6. Test full pipeline end-to-end

**Status:** ⬜ Open
**Priority:** High
**Started:** 2026-05-04
