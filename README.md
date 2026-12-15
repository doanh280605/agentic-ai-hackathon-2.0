# Shopkeeper

Shopkeeper helps small-business owners investigate problems in the software they rely on. It remembers how the business works, what rules it follows, and what happened last time.

Built for Agentic AI Hackathon 2.0, Track 7 — Open Innovation. BloomBox is the fictional business used in the demo.

## Run locally

From the repository root, use Python 3.13, the version used for the demo.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
cp -n .env.example .env
.venv/bin/python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

Before starting Uvicorn, set `OPENAI_API_KEY` and `LLM_API_KEY` in the ignored `.env` using the team’s OpenAI key. Open [localhost:8000](http://127.0.0.1:8000), click **Load sample memory** once, choose **Order privacy** under **Use sample**, then click **Diagnose complaint**. Use synthetic information only.

For Cognee Cloud, set both `COGNEE_SERVICE_URL` and `COGNEE_API_KEY` in `.env`. The dashboard can show a memory-only result if OpenAI formatting is unavailable.

## Memory flow

- **Load sample memory** loads the fictional store reference and codebase map, business rules, and incident history into the `codebase_map`, `business_rules`, and `incident_history` datasets.
- **Diagnose complaint** retrieves graph context from Cognee and uses it to ground an OpenAI diagnosis. The dashboard displays the retrieved context alongside the answer.
- **Mark resolved** indexes the owner’s reported outcome in the incident history. Start a fresh session with the same `.cognee_data` and `.cognee_system` folders to verify it was retained.

`app.py` provides the FastAPI routes and serves `dashboard.html`. The `sample_store/` directory contains fictional reference files for ingestion. Run only the Shopkeeper server. The [demo runbook](docs/demo.md) covers restart, write-back, and the Entire checkpoint.

## Entire

Enable Entire for your coding agent before application development in each checkout. Confirm with `entire status`. Use `entire checkpoint list` and `entire checkpoint explain <id> --full` to review a decision and its transcript before sharing.
