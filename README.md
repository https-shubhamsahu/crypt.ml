<p align="center">
  <img src="./assets/readme/hero.svg" width="100%" alt="crypt.ml: four agents score a UPI transfer and a fifth drafts the SAR. Example receipt for acct_C to acct_A, 48,000 rupees: RAW 40.0, NLP 0.0, ML 61.86, Graph 32.32, final score 43.87, REVIEW.">
</p>

crypt.ml checks a UPI transfer for money-laundering and terror-financing signals. Four agents score it: compliance rules, the transfer note, an XGBoost model and the graph of who paid whom. An orchestrator folds those scores into one verdict, and a fifth agent drafts the Suspicious Activity Report. The backend is FastAPI on SQLite and the dashboard is React. You can run all of it on one laptop; the note check doesn't call a cloud API, only a local Ollama model.

## How one transfer is scored

<p align="center">
  <img src="./assets/readme/pipeline.svg" width="100%" alt="Pipeline for acct_C to acct_A, 48,000 rupees. Tier 1: RAWAgent 40.0 and NLPAgent 0.0. Tier 2: MLAgent 61.86 and GraphAgent 32.32. Combined score 43.87 lands in REVIEW (30 to 60). SARAgent drafts the report and the run is written to SQLite.">
</p>

`OrchestratorAgent` gathers the agents in two tiers with `asyncio.gather`: rules and note first, then the model and the graph. Each agent publishes its `AgentResult` to the orchestrator over an in-process `EventBus`, tagged with the run's `correlation_id`, so one run leaves six messages: the opening broadcast and five results.

The combined score is `0.35 × RAW + 0.30 × ML + 0.35 × Graph`. The note score doesn't get a weight of its own. It reaches the verdict as a model feature, and through the override in the last row below.

| Verdict | When |
| :--- | :--- |
| BLOCK | RAWAgent, MLAgent or GraphAgent returns BLOCK |
| ESCALATE | combined score of 60 or more, or RAWAgent returns ESCALATE |
| REVIEW | combined score of 30 or more |
| ALLOW | anything lower |
| ESCALATE (override) | NLPAgent scores 70 or more. This check runs last, so it'll replace a BLOCK too |

### The five agents

| Agent | What it looks at | Code |
| :--- | :--- | :--- |
| `RAWAgent` | Six rules from `rules/raw_rules.json`: watchlist hit (R001), more than 5 transfers in an hour (R002), ₹50,000 and ₹1,25,000 and up (R003), round thousands (R004), no UPI ID (R005), flagged words in the note (R006). The top three rule scores are summed and capped at 100. | `app/agents/raw_agent.py`, `app/services/raw_service.py` |
| `NLPAgent` | Scores the note as 0.6 × a 10-word lexicon (`mule`, `cashout`, `untraceable`, ...) plus 0.4 × a local Ollama model, `phi3.5` by default. If Ollama isn't running, the model half is 0. | `app/agents/nlp_agent.py`, `app/services/nlp_service.py` |
| `MLAgent` | The committed XGBoost model on four features: amount, transfers in the last hour, UPI ID present, note score. | `app/agents/ml_agent.py`, `app/services/ml_service.py` |
| `GraphAgent` | A NetworkX graph of every transfer since startup: distance to flagged accounts (×50), eigenvector centrality (×30), TrustRank from flagged accounts (×20), and 15 more if the account's on a cycle. Accounts with `fraud` or `scam` in the ID count as flagged. | `app/agents/graph_agent.py`, `app/services/graph_service.py` |
| `SARAgent` | Builds the SAR from the transfer and the combined decision. | `app/agents/sar_agent.py`, `app/services/agentic_aml.py` |

## A loop of three transfers

<p align="center">
  <img src="./assets/readme/money-loop.svg" width="100%" alt="Three transfers: acct_A to acct_B 49,000 rupees, acct_B to acct_C 48,500, acct_C to acct_A 48,000. The last one closes a cycle. GraphAgent for acct_C: path to flagged 0.00, centrality 17.32, TrustRank 0.00, plus 15 for the loop, graph score 32.32.">
</p>

Each transfer stays under the ₹50,000 high-value rule. The third one closes a cycle, `nx.simple_cycles` finds it, and GraphAgent adds 15 points for acct_C. You'll get these scores if you run the orchestrator on the three transfers in a fresh process, with the LLM off and no notes:

| Transfer | RAW | ML | Graph | Score | Verdict |
| :--- | ---: | ---: | ---: | ---: | :--- |
| acct_A → acct_B, ₹49,000 | 40.0 | 61.86 | 30.00 | 43.06 | REVIEW |
| acct_B → acct_C, ₹48,500 | 0.0 | 61.86 | 30.00 | 29.06 | ALLOW |
| acct_C → acct_A, ₹48,000 | 40.0 | 61.86 | 32.32 | 43.87 | REVIEW |

The 40 RAW points come from R004. ₹49,000 and ₹48,000 are round thousands; ₹48,500 isn't, and that transfer lands at 29.06, just under REVIEW.

## The model

`artifacts/ml_model.joblib` is an XGBoost classifier (250 trees, depth 5) trained by `scripts/train_ml.py`. Its metadata in `artifacts/ml_model_metadata.json` records:

- 9,504,852 transactions, 9,873 of them labelled laundering
- ROC-AUC 0.929 on a 20% stratified hold-out
- a decision threshold picked for 70% recall

SHAP's TreeExplainer, run on 1,000 training rows, ranks the features by mean |SHAP|: `tx_count_last_hour` 2.32, `nlp_signal` 1.85, `transaction_amount` 1.18, `has_upi` 0.00. SHAP doesn't run per transfer, though. The `contributions` MLAgent returns are fixed weightings of the inputs, not per-row SHAP values.

To retrain on your own data, put a CSV in `data/` (the three accepted schemas are in [data/README.md](data/README.md)) and run:

```bash
python scripts/train_ml.py --data-path data/training_transactions.csv --target-recall 0.70
```

## Run it locally

You'll need Python 3.11+ (the code imports `datetime.UTC`) and Node.js 20.19+ (the frontend's on Vite 8).

**Backend**

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Swagger docs are at `http://127.0.0.1:8000/docs`. The server creates `data/crypt_ml.db` on first start.

With a fresh server running, you can score one transfer:

```bash
curl -s -X POST http://127.0.0.1:8000/api/v1/agents/analyze \
  -H 'content-type: application/json' \
  -d '{"account_id": "acct_B", "upi_id": "acct_C", "transaction_amount": 48500}'
```

```json
{
  "status": "success",
  "run_id": "3caad7f9-550c-4e67-ab44-4e4315541c6a",
  "final_score": 29.06,
  "final_decision": "ALLOW",
  "reasoning": "Composite transaction risk falls well within standard acceptable bounds.",
  "timeline": ["..."],
  "messages": ["..."],
  "agent_results": ["..."]
}
```

<details>
<summary>One of the six EventBus messages from that run</summary>

```json
{
  "id": "12e3ac27-dec6-40b7-97a0-e9f61d08daaa",
  "sender": "MLAgent",
  "receiver": "OrchestratorAgent",
  "msg_type": "response",
  "payload": {
    "result": {
      "agent_name": "MLAgent",
      "score": 61.86,
      "confidence": 0.92,
      "decision": "ESCALATE",
      "evidence": [
        { "type": "ml_shap_contribution", "feature": "transaction_amount", "impact": 11.32 },
        { "type": "ml_shap_contribution", "feature": "velocity_signal", "impact": 2.92 },
        { "type": "ml_shap_contribution", "feature": "nlp_signal", "impact": 0.0 },
        { "type": "ml_shap_contribution", "feature": "account_presence", "impact": 10.0 }
      ],
      "tools_used": ["predict_ml_risk"]
    }
  },
  "timestamp": "2026-11-06T20:06:14.114324+00:00",
  "correlation_id": "3caad7f9-550c-4e67-ab44-4e4315541c6a"
}
```

The code labels these `evidence` entries `ml_shap_contribution`, but they're the fixed weightings described under [The model](#the-model).

</details>

**Local LLM (optional)**

The note check calls Ollama at `http://localhost:11434` unless you've turned it off. `python scripts/setup_local_llm.py` checks that Ollama's up and pulls `phi3.5`. You can change three variables:

| Variable | Default |
| :--- | :--- |
| `CRYPT_ML_LLM_ENABLED` | on; set `false` to use the lexicon only |
| `CRYPT_ML_LLM_ENDPOINT` | `http://localhost:11434/api/generate` |
| `CRYPT_ML_LLM_MODEL` | `phi3.5` |

**Dashboard**

```bash
cd frontend
npm install
npm run dev                        # http://localhost:5173
```

It talks to `http://127.0.0.1:8000` unless you set `VITE_API_BASE_URL`, and sends `VITE_API_KEY` as `x-api-key` if you've set one. Its pages are Overview, Agent Dashboard, Configuration, Compliance Rules, AI AML Assistant and Model Studio.

## API

Every route except `/api/v1/health` checks the `x-api-key` header when `CRYPT_ML_REQUIRE_API_KEY=true`. The key comes from `crypt.ml_API_KEY`. Bash's `export` won't accept the dot in that name, so pass it with `env`:

```bash
env CRYPT_ML_REQUIRE_API_KEY=true 'crypt.ml_API_KEY=change-me' \
  python -m uvicorn app.main:app --port 8000
```

| Method | Route | What it does |
| :--- | :--- | :--- |
| `GET` | `/api/v1/health` | Liveness check |
| `POST` | `/api/v1/agents/analyze` | Run the five agents on one transfer |
| `GET` | `/api/v1/agents/decisions` | Past runs with every agent's result |
| `GET` | `/api/v1/agents/run/{run_id}` | One run |
| `GET` | `/api/v1/agents/timeline/{run_id}` | Stage timings for one run |
| `GET` | `/api/v1/agents/cases` | Filed cases |
| `POST` | `/api/v1/agents/cases/{case_id}/status` | Change a case's status |
| `POST` | `/api/v1/scam-exposure` | One-call RAW, ML and graph score without the agents; accepts the note and 1 h velocity |
| `POST` | `/api/v1/feedback` | Analyst outcome that re-weights RAW, ML and graph for `/scam-exposure` |
| `GET` | `/api/v1/weights` | Current weights for `/scam-exposure` |
| `POST` | `/api/v1/ml/predict` | Model score for one transfer |
| `GET` | `/api/v1/ml/info` | Model metadata and SHAP summary |
| `POST` | `/api/v1/ml/train`, `/api/v1/ml/train-inline` | Retrain from a CSV path on the server, or from CSV text in the request |
| `POST` | `/api/v1/nlp/analyze` | Note score on its own |
| `POST` | `/api/v1/llm/chat` | Assistant chat through the local LLM |
| `GET` | `/api/v1/llm/status` | Whether Ollama answers |
| `GET`, `DELETE` | `/api/v1/llm/chat-history` | Read or clear the assistant history |
| `GET`, `POST`, `DELETE` | `/api/v1/session-rules` | Plain-language rules added to the LLM prompts for this session |
| `GET` | `/api/v1/generate-data/schemas` | Schemas the synthetic data generator supports |
| `POST` | `/api/v1/generate-data`, `/api/v1/generate-data/save` | Generate a synthetic CSV, or generate and register it |
| `GET` | `/api/v1/datasets` | Registered datasets |
| `GET` | `/api/v1/datasets/{dataset_id}/summary`, `/transactions`, `/analytics` | Look inside one dataset |

## Tests

```bash
python -c "from app.core.database import init_db; init_db()"
python -m pytest
```

There are 199 tests, and they all pass once there's a `data/crypt_ml.db`. On a fresh clone without it, the two tests in `tests/test_scam_exposure_api.py` fail with `no such table: cases`. That's why the first line creates the database; starting the server once does the same.

```bash
pip install flake8 && python -m flake8 app/ tests/     # flake8 is not in requirements.txt
cd frontend && npm run lint && npm run build
```

## Deploy

**Docker**

```bash
docker build -t crypt.ml-backend .
docker run -d -p 8000:8000 -v "$(pwd)/data:/app/data" crypt.ml-backend
```

**Render.** `render.yaml` describes one Docker web service, `crypt.ml-backend`, on the free plan in Oregon. In the Render dashboard, pick New, then Blueprint, and connect the repository. The blueprint doesn't define a disk, so the SQLite file starts empty after every restart.

**Vercel.** Import the repository, set the root directory to `frontend`, and add `VITE_API_BASE_URL` with your backend URL. `frontend/vercel.json` rewrites every path to `index.html` so React Router can take over.

## Known gaps

The old README called this production-ready. It isn't yet. These are the things you'll hit first:

- `POST /api/v1/agents/analyze` returns HTTP 500 for every REVIEW, ESCALATE or BLOCK verdict. The orchestrator files the case with `combined_risk_score` and `final_decision`, but `database.insert_case` reads `risk_score` and `decision`. The run and its agent decisions are saved before the error, so you'll still find them in `/api/v1/agents/decisions`. We read the REVIEW scores above from the orchestrator with the case insert stubbed out.
- The endpoint's `narrative` field never reaches NLPAgent, which reads `transaction_note`, and there's no `tx_count_last_hour` field, so the agents always see no note and a velocity of 1. `/api/v1/scam-exposure` does take both.
- The transfer graph lives in memory, so it's empty again after every restart.
- `render.yaml` sets `CORS_ORIGINS` and `REQUIRE_API_KEY`, which the app doesn't read (it reads `crypt.ml_CORS_ORIGINS` and `CRYPT_ML_REQUIRE_API_KEY`), so changing them in your Render service does nothing. CORS defaults to `*` and the API key to off.
- There's no CI. The tests only run when someone runs them.

## Project structure

```
app/
├── main.py              FastAPI entrypoint
├── agents/              BaseAgent, EventBus, ToolRegistry + the orchestrator and five agents
├── api/v1/routes/       agents, scam exposure, ML/NLP/LLM, session rules, data generator, datasets
├── core/                config, SQLite access, CORS and API key settings
├── schemas/             Pydantic models
└── services/            rule engine, NLP, ML, graph, SAR builder, weights
frontend/src/            React + Vite dashboard (pages/, api/, components/layout/)
rules/raw_rules.json     the six RAWAgent rules
artifacts/               trained model, metadata, SHAP summary
scripts/                 training, local LLM setup, demo runner
data/                    SQLite DB, datasets, chat history, session rules
tests/                   pytest suite
```

## Contributing

Fork the repository, create a feature branch, and open a pull request. Run `pytest` and `flake8 app/ tests/` before submitting.

## License

No license file is currently present in this repository.
