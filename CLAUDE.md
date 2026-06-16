# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What This Is

A RAG support chatbot demo built entirely with Docker Agent's declarative YAML config — no Python server, no custom embeddings code. The original `rag-demo` used FastAPI + FAISS + sentence-transformers. This version replaces all of that with `agent.yaml` and Docker Model Runner (DMR).

## Running the Demo

**Prerequisites**: Docker Desktop 4.63+ (ships `docker agent` CLI plugin).

```bash
# 1. Pull the models (one-time)
docker model pull ai/gemma4
docker model pull ai/mxbai-embed-large

# 2. Generate ticket text files from JSON (one-time)
python3 prepare_data.py

# 3. Run the agent (indexes docs on first run, then starts TUI)
docker agent run agent.yaml
```

On first run, Docker Agent indexes all 1000 ticket files into SQLite databases (`data/embeddings.db`, `data/bm25.db`). Subsequent runs reuse the index.

## Architecture

Everything is in `agent.yaml`. The data pipeline is:

1. `prepare_data.py` converts `data/support_metadata.json` → `data/tickets/TKT*.txt` (one file per ticket)
2. Docker Agent's RAG toolset indexes those files using two strategies in parallel:
   - **chunked-embeddings** via `ai/mxbai-embed-large` (1024-dim vectors, cosine similarity)
   - **BM25** keyword index
3. Results are fused with Reciprocal Rank Fusion (RRF), deduplicated, top 5 returned
4. The root agent (`ai/gemma4` via DMR) receives the retrieved tickets as tool output and answers

## Key Config Details

- `vector_dimensions: 1024` — must match `ai/mxbai-embed-large` output dimensions
- `threshold: 0.4` on embeddings — tune down if too few results, up if results are noisy
- `keep_alive: "30m"` on both models — prevents DMR from unloading between questions
- SQLite index files are gitignored and regenerated automatically on first run
