# BlogWriter

BlogWriter is an AI-powered blog generation project built with LangGraph.
It includes:
- A Streamlit app for interactive blog generation.
- A FastAPI service for programmatic API access.
- Multi-provider LLM support (Groq + Gemini) with provider auto-selection.

## Features

- Topic-to-blog pipeline with routing, optional research, planning, section writing, and reduction.
- Streamlit UI for generation, preview, and downloads.
- FastAPI endpoints for health checks and blog generation.
- Provider switching via `.env` (`auto`, `groq`, or `gemini`).
- Basic resilience for quota/rate-limit scenarios.

## Project Structure

- `main.py`: Streamlit application.
- `api.py`: FastAPI service.
- `app/graph.py`: LangGraph workflow definition.
- `app/state.py`: Typed graph state.
- `services/`: Router, research, orchestrator, fanout, worker nodes.
- `reducer/reducer_graph.py`: Final merge stage.
- `core/config.py`: Environment-backed settings.
- `core/llm.py`: LLM provider selection and shared retry helpers.

## Prerequisites

- Python 3.11+
- `pip`

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Environment Variables

Create a `.env` file in project root.

Minimum recommended:

```env
LLM_PROVIDER=auto

# Groq
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=llama-3.3-70b-versatile

# Gemini (fallback or explicit)
GOOGLE_API_KEY=your_google_api_key
GEMINI_API_KEY=
GEMINI_MODEL=gemini-3-flash-preview
```

Notes:
- `LLM_PROVIDER=auto` prefers Groq if `GROQ_API_KEY` is present, otherwise Gemini.
- You can force provider with `LLM_PROVIDER=groq` or `LLM_PROVIDER=gemini`.

## Run Streamlit App

```bash
source .venv/bin/activate
streamlit run main.py
```

Open: `http://localhost:8501`

## Run FastAPI Service

```bash
source .venv/bin/activate
uvicorn api:app --host 0.0.0.0 --port 8000 --reload
```

Open:
- API root: `http://localhost:8000/`
- Health: `http://localhost:8000/health`
- Swagger docs: `http://localhost:8000/docs`

## API Example

```bash
curl -X POST "http://localhost:8000/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "multihead attention in transformers",
    "recency_days": 7
  }'
```