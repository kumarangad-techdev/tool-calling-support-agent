# SupportOps Agent

SupportOps is a resume project for a customer-support agent that combines Gemini
tool calling, customer-scoped order/refund operations, SQLite persistence, Zilliz
RAG, FastAPI, and Streamlit. It uses dummy data only.

It can also expose the same five tools through an MCP server. Set `USE_MCP=true`
for the MCP tool gateway or `USE_MCP=false` for the existing in-process path.
See [docs/mcp.md](docs/mcp.md).

## Architecture

```mermaid
flowchart LR
  User --> Streamlit
  Streamlit -->|POST /chat| FastAPI
  FastAPI --> Agent
  Agent --> Gemini
  Agent --> Guardrails
  Guardrails --> Tools
  Tools --> SQLite
  Tools --> Zilliz
  Zilliz --> FAQ
  FAQ --> Agent
```

## Setup

Python 3.11+ is required.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
Copy-Item .env.example .env
python scripts\seed_db.py
uvicorn app.main:app --reload
```

In another terminal:

```powershell
streamlit run ui\streamlit_app.py
```

Set real values in the ignored `.env`. Required services: Gemini API, Zilliz
Cloud, and a CPU-compatible local embedding runtime.

## Safety

- The server supplies `customer_id`; the model cannot select it.
- Refund ownership, delivered status, remaining amount, and approval limit are
  enforced in code.
- Tool and FAQ text is treated as untrusted data.
- PII masking is configured for logs.
- Agent steps and tool calls are capped.

## Evaluation

The fixture suite contains normal, ambiguous, security, multilingual,
out-of-scope, and escalation cases:

```powershell
python evals\run_eval.py
```

The repository does not claim measured model metrics unless a live run produces
them. Live evaluation should be rate-limited. Results are written to
`evals/results/`.

## API

- `GET /health`
- `POST /chat` with `X-Customer-ID`

Example:

```powershell
curl -X POST http://127.0.0.1:8000/chat ^
  -H "Content-Type: application/json" ^
  -H "X-Customer-ID: cust-001" ^
  -d "{\"message\":\"Where is ORD-1001?\"}"
```

## Deployment

Docker Compose runs the API and UI:

```powershell
docker compose up --build
```

The BGE-M3 model needs substantial RAM. A free small-host deployment may be too
limited; possible fallbacks are `bge-small-en-v1.5` or
`paraphrase-multilingual-e5-small`, each requiring dimension/configuration and
re-indexing changes.

## Credential handling

Never commit `.env`, databases, or API keys. Credentials shared in chat should
be rotated. The local `.env` is ignored by Git.

## Resume bullets

- Built a tool-calling support agent with Gemini, FastAPI, SQLite, Zilliz RAG,
  Streamlit, and code-enforced customer/refund guardrails.
- Designed a measured evaluation framework covering tool selection, arguments,
  escalation, prompt injection, multilingual inputs, and safety outcomes.
- Containerized and CI-tested the service with lint, formatting, and pytest.
- Exposed five customer-support tools through an MCP FastMCP server and added a
  fallback gateway for in-process or MCP execution.

## Limitations

- Live provider/model and SDK behavior must be verified against the installed
  SDK and official dashboard.
- BGE-M3 CPU/RAM requirements may prevent use on low-memory free tiers.
- Gemini free-tier quotas can limit evaluation.
- The included evaluation runner is a fixture coverage runner until connected to
  a live, rate-limited model evaluator.
