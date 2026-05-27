# Business Idea Validator Agent

A full‑stack, streaming AI app that **validates a business idea end‑to‑end** using a structured 7‑step pipeline. You paste an idea, and the UI streams back the agent’s progress (step-by-step) while it does competitor research, market sizing, risk analysis, and produces a final one‑page Markdown brief.

This project is designed to be interesting in an interview setting: it combines **tool‑using LLM orchestration**, **real-time SSE streaming**, and a clean separation between a FastAPI backend “agent runtime” and a Vue 3 frontend.

## What it does (high level)

- **Turns a raw idea into a testable hypothesis** (clarifies the idea and assumptions)
- **Defines target market & pain** (who it’s for, what hurts, current alternatives)
- **Finds competitors** using web search
- **Stress-tests the core assumption** with a proposed validation method
- **Estimates market size** (TAM / SAM / SOM) using web search
- **Identifies top risks** and mitigations
- **Generates a final one-page Markdown brief** ready to share

## Key engineering highlights

- **Streaming UX**: the frontend shows live step status (spinner/check/error) and streams model text as it arrives.
- **SSE protocol**: the backend emits structured Server‑Sent Events (`step_start`, `token`, `step_done`, `pipeline_done`, `error`) consumed by a lightweight stream parser in the browser.
- **Tool-use orchestration loop**: the backend runs an iterative “LLM → tool calls → tool results → LLM …” loop until the pipeline completes.
- **External research tool**: integrates Tavily web search to ground steps like competitors and market sizing.

## Architecture

```mermaid
flowchart LR
  User[User] --> Frontend[Vue3_Vite_UI]
  Frontend -->|"POST /api/validate (JSON)"| Backend[FastAPI]
  Backend -->|"SSE stream (data: {type,...})"| Frontend

  Backend --> Agent[Agent_loop_Anthropic]
  Agent -->|"tool calls"| PipelineTools[Pipeline_tools]
  Agent -->|"web_search query"| Tavily[Tavily_Search_API]
  PipelineTools --> Agent
  Tavily --> Agent
```

### Tech stack

- **Backend**: Python, FastAPI, `sse-starlette`, Anthropic SDK, Tavily, `python-dotenv`
- **Frontend**: Vue 3, Vite, TypeScript, `marked` (render final Markdown brief)
- **Transport**: Server‑Sent Events (SSE) over `POST /api/validate`

## How streaming works (SSE events)

The backend responds to `POST /api/validate` with an SSE stream. Each line is a `data:` JSON event that the frontend parses incrementally.

Event types:

- **`step_start`**: `{ step, display, description }`
- **`token`**: `{ text }` (streamed model text for the currently-running step)
- **`step_done`**: `{ step, result }`
- **`pipeline_done`**: `{ brief }` (final Markdown)
- **`error`**: `{ step, message }`

## Pipeline steps

The agent runs these steps in order:

1. **`clarify_idea`** — rewrite the raw input into a precise, testable hypothesis
2. **`define_target_market`** — define segment, pain, and current alternatives
3. **`web_search` + `find_competitors`** — gather real competitor signals
4. **`stress_test_assumption`** — identify the core assumption and propose a validation method
5. **`web_search` + `estimate_market_size`** — estimate TAM / SAM / SOM with sourced inputs
6. **`identify_risks`** — top 3 risks + mitigations
7. **`generate_brief`** — produce a one‑page Markdown brief summarizing results

## Run locally

### Prerequisites

- **Python 3.10+** (recommended)
- **Node.js 18+**
- API keys:
  - `ANTHROPIC_API_KEY` from the Anthropic console
  - `TAVILY_API_KEY` from Tavily
 
Notes:

- The frontend dev server proxies requests from `/api/*` to `http://127.0.0.1:8000` (see `frontend/vite.config.ts`), so the browser can call `fetch('/api/validate')` without additional CORS setup during local development.

### Backend (FastAPI)

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# edit .env and set ANTHROPIC_API_KEY and TAVILY_API_KEY
uvicorn main:app --reload
```

Backend starts on `http://localhost:8000`.

### Frontend (Vue 3 + Vite)

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`.

### End-to-end usage

1. Start backend and frontend.
2. Paste a business idea (a sentence or a short paragraph).
3. Watch each step stream in real time (status + text).
4. At the end, the app renders the final **Markdown brief**.

## Tests

```bash
cd backend
source .venv/bin/activate
pytest -v
```

## Key files (good entry points for interviewers)

- `backend/agent.py`: streaming tool-use loop; emits SSE events
- `backend/main.py`: FastAPI app + `/api/validate` SSE endpoint
- `backend/tools.py`: pipeline tool definitions and step handlers
- `backend/prompts.py`: system prompt + step display metadata
- `backend/search.py`: Tavily search wrapper
- `frontend/src/composables/useValidator.ts`: SSE stream reader + state machine
- `frontend/src/components/StepCard.vue`: step UI (spinner/check/error + streamed text)

## Notes / roadmap

- The final one-page brief template is intentionally easy to iterate on; the pipeline’s output can be refined by updating the `generate_brief` tool prompt/format.

