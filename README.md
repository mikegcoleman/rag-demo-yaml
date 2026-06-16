# rag-demo-yaml

A support chatbot that answers questions using a knowledge base of past support tickets — built entirely with [Docker Agent](https://docs.docker.com/ai/docker-agent/)'s declarative YAML config and [Docker Model Runner](https://docs.docker.com/ai/model-runner/) for fully local inference.

This is a reimplementation of [rag-demo](https://github.com/mikegcoleman/rag-demo), which built the same chatbot using Python, FastAPI, FAISS, and Streamlit. This version replaces all of that with a single `agent.yaml` file.

## How it works

When you ask a question, Docker Agent:

1. Searches 1,000 past support tickets using hybrid retrieval — semantic embeddings (`ai/mxbai-embed-large`) and BM25 keyword search run in parallel
2. Fuses the results using Reciprocal Rank Fusion (RRF) and returns the top 5 tickets
3. Passes those tickets as context to `ai/gemma4`, which generates a grounded answer

All models run locally via Docker Model Runner — no API keys, no data sent externally.

## Prerequisites

- Docker Desktop 4.63 or later (ships the `docker agent` CLI plugin)

## Setup

**1. Pull the models**

```bash
docker model pull ai/gemma4
docker model pull ai/mxbai-embed-large
```

**2. Generate the ticket files**

```bash
python3 prepare_data.py
```

This converts `data/support_metadata.json` into individual text files in `data/tickets/`. Only needed once (or when the source data changes).

**3. Run the agent**

```bash
docker agent run agent.yaml
```

On first run, Docker Agent indexes all 1,000 ticket files into local SQLite databases. Subsequent runs reuse the index and start immediately.

## Compared to the original

| | [rag-demo](https://github.com/mikegcoleman/rag-demo) | rag-demo-yaml |
|---|---|---|
| Lines of code | 327 (across 7 files) | 68 (`agent.yaml`) |
| LLM serving | Docker Model Runner via FastAPI | Docker Model Runner via Docker Agent |
| Embeddings | `sentence-transformers` (Python) | `ai/mxbai-embed-large` via Docker Agent RAG |
| Vector index | FAISS (binary, committed to git) | SQLite (auto-built on first run) |
| Retrieval | Semantic only | Hybrid: embeddings + BM25 with RRF fusion |
| Frontend | Streamlit | Docker Agent TUI |
| Memory | In-memory Python class | Docker Agent built-in |
