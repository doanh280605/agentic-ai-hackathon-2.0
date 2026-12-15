# Shopkeeper
Agentic AI Hackathon 2.0, Dec 15, 2026. Track 1: Codebase Brain.
Submission deadline: December 15, 2026, 4:30 PM PST.

Your AI built the store. Shopkeeper remembers how it works.

## Problem
When something breaks in a vibe-coded SMB store, the owner cannot tell
what broke, how bad it is, or what to do next, because neither she nor
her AI remembers how the store was built, what rules it must follow, or
what went wrong before.

## What it does
Maya, a fictional flower shop owner, vibe-coded her store BloomBox.
Shopkeeper remembers her codebase, business rules, and past incidents
in Cognee. She pastes a customer complaint, Shopkeeper answers in plain
English: what happened, how bad it is, evidence from memory, the exact
fix, and how to verify it. Marking an incident resolved writes the
outcome back into memory. Restarting the agent loses nothing.

## How memory is used
Cognee datasets: codebase_map (including the sample_store code),
business_rules, incident_history. Seeding uses cognee.remember,
diagnosis uses cognee.recall at runtime, resolution writes back with
remember. Entire checkpoints capture why each key decision was made.

## Run it
```
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp -n .env.example .env   # fill LLM_API_KEY and OPENAI_API_KEY locally
uvicorn app:app --reload --port 8000
```
Open http://localhost:8000, click Seed memory, then Diagnose.

## Repo layout
- app.py: Shopkeeper agent and page (FastAPI, one file)
- seed/: sample memory text, fictional data only
- sample_store/: BloomBox, the fictional vibe-coded store Shopkeeper
  watches. Flaws are intentional for the demo. Do not deploy it.

## Rules
Sample data only. Never commit .env or real API keys. Entire must be
enabled in each checkout before coding-agent changes:
`entire repo clone gh/doanh280605/agentic-ai-hackathon-2.0`, then
`entire enable`, then `entire status`.
