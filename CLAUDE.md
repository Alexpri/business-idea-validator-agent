# Business Idea Validator Agent

A full-stack AI agent that validates business ideas through a structured 7-step pipeline using Claude with tool use + SSE streaming.

## Architecture

```
frontend (Vue 3 + Vite, port 5173)
    └── POST /api/validate → SSE stream
backend (FastAPI, port 8000)
    └── agent.py — Anthropic streaming tool use loop
        └── tools: web_search (Tavily) + 7 pipeline steps
```

## Running the project

### Backend

```bash
cd backend
python3 -m venv .venv          # first time only
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env            # fill in ANTHROPIC_API_KEY and TAVILY_API_KEY
uvicorn main:app --reload
```

### Frontend

```bash
cd frontend
npm install                     # first time only
npm run dev
```

Open http://localhost:5173

### Running tests

```bash
cd backend
source .venv/bin/activate
pytest -v
```

## Key files

| File | Purpose |
|---|---|
| `backend/agent.py` | Streaming tool use loop — core agent logic |
| `backend/tools.py` | All 8 tool definitions + identity handlers |
| `backend/prompts.py` | System prompt + step display metadata |
| `backend/search.py` | Tavily web search wrapper |
| `backend/main.py` | FastAPI app + SSE endpoint |
| `frontend/src/composables/useValidator.ts` | SSE stream reader, reactive state |
| `frontend/src/components/StepCard.vue` | Per-step UI with spinner/checkmark + streaming text |

## SSE event protocol

| Event | Payload | When |
|---|---|---|
| `step_start` | `{step, display, description}` | Tool call begins |
| `token` | `{text}` | Claude streams reasoning text |
| `step_done` | `{step, result}` | Tool call completes |
| `pipeline_done` | `{brief}` | All steps finished, Markdown brief ready |
| `error` | `{step, message}` | A step failed |

## Environment variables

| Variable | Where to get it |
|---|---|
| `ANTHROPIC_API_KEY` | https://console.anthropic.com |
| `TAVILY_API_KEY` | https://app.tavily.com (free tier available) |

## Pipeline steps (in order)

1. `clarify_idea` — reframes raw input as a precise hypothesis
2. `define_target_market` — segment, pain, current alternative
3. `web_search` + `find_competitors` — real competitor data
4. `stress_test_assumption` — core assumption + validation method
5. `web_search` + `estimate_market_size` — TAM / SAM / SOM
6. `identify_risks` — top 3 risks with mitigations
7. `generate_brief` — final one-page Markdown brief

## Pending

- Final one-page Markdown brief template (user will provide) → update `generate_brief` tool description and system prompt in `backend/prompts.py`
