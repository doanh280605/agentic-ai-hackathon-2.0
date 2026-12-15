"""Shopkeeper V1: one file, super simple.
Run: uvicorn app:app --reload --port 8000
Env, in .env, never committed. Two Cognee modes:
- Cognee Cloud (GitHub sign-in): COGNEE_SERVICE_URL + COGNEE_API_KEY from platform.cognee.ai
- Local Cognee: LLM_PROVIDER=openai + LLM_API_KEY (your OpenAI key)
Either way OPENAI_API_KEY is used for the diagnosis card.
"""
import json
import os
from pathlib import Path

import cognee
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from openai import AsyncOpenAI
from pydantic import BaseModel

load_dotenv()
app = FastAPI(title="Shopkeeper")
_openai_key = os.getenv("OPENAI_API_KEY")
# OpenAI only formats the card. Cognee memory is the product, so a missing
# or failing OpenAI key must never stop the demo from starting.
client = AsyncOpenAI(api_key=_openai_key) if _openai_key else None
SEED_DIR = Path(__file__).parent / "seed"
DATASETS = ["codebase_map", "business_rules", "incident_history"]


class Ticket(BaseModel):
    ticket: str


class Outcome(BaseModel):
    outcome: str


_connected = False


async def ensure_connected():
    """Connect to Cognee Cloud when configured. Local mode needs no connect."""
    global _connected
    if _connected:
        return
    url = os.getenv("COGNEE_SERVICE_URL")
    key = os.getenv("COGNEE_API_KEY")
    if url and key and hasattr(cognee, "serve"):
        await cognee.serve(url=url, api_key=key)
    _connected = True


async def remember(text: str, dataset: str):
    """Official event API is remember/recall. Fall back to add/cognify."""
    await ensure_connected()
    if hasattr(cognee, "remember"):
        await cognee.remember(text, dataset_name=dataset)
    else:
        await cognee.add(text, dataset_name=dataset)
        await cognee.cognify(datasets=[dataset])


_seeded_this_run = False


@app.get("/health")
def health():
    return {
        "ok": True,
        "cognee_cloud_configured": bool(os.getenv("COGNEE_SERVICE_URL") and os.getenv("COGNEE_API_KEY")),
        "openai_configured": client is not None,
        "seeded_this_run": _seeded_this_run,
    }


@app.post("/seed")
async def seed():
    global _seeded_this_run
    if _seeded_this_run or os.getenv("SHOPKEEPER_ALREADY_SEEDED") == "1":
        return {"ok": True, "datasets": DATASETS, "already_seeded": True}
    for name in DATASETS:
        text = (SEED_DIR / f"{name}.txt").read_text()
        await remember(text, name)
    # Also ingest the actual vibe-coded sample store code into memory.
    store = Path(__file__).parent / "sample_store"
    for f in sorted(store.iterdir()):
        if f.is_file():
            await remember(f"File {f.name}:\n{f.read_text()}", "codebase_map")
    _seeded_this_run = True
    return {"ok": True, "datasets": DATASETS, "already_seeded": False}


async def recall(question: str) -> str:
    await ensure_connected()
    if hasattr(cognee, "recall"):
        try:
            results = await cognee.recall(question, datasets=DATASETS)
        except TypeError:
            results = await cognee.recall(question)
    else:
        results = await cognee.search(question)
    if isinstance(results, str):
        return results
    return "\n".join(str(getattr(r, "text", r)) for r in results)


@app.post("/diagnose")
async def diagnose(body: Ticket):
    memory = await recall(body.ticket)
    prompt = f"""You are Shopkeeper, a helper for a non-technical small business owner.
Use ONLY the memory below. Answer in simple words, business impact first.
Return JSON with keys: what_happened, severity, evidence, fix, verify.
Evidence must name the past incident and business rule from memory if present.

Ticket: {body.ticket}

Memory:
{memory}"""
    if client is not None:
        try:
            resp = await client.chat.completions.create(
                model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
                messages=[{"role": "user", "content": prompt}],
                response_format={"type": "json_object"},
                timeout=30,
            )
            card = json.loads(resp.choices[0].message.content)
            card["card_source"] = "openai_from_cognee_memory"
            card["memory_evidence_raw"] = memory
            return card
        except Exception:
            pass  # fall through to the memory-only card below
    # Fallback: no OpenAI key, or OpenAI failed. Show the Cognee memory
    # itself, plainly labeled. Nothing here is invented, the evidence
    # section is the raw recall, trimmed for the card.
    evidence = memory.strip()
    if len(evidence) > 1200:
        evidence = evidence[:1200].rsplit(" ", 1)[0] + "..."
    return {
        "what_happened": "Shopkeeper found matching memory for this ticket. Read the evidence below, it names the past incident and the rule this breaks.",
        "severity": "Check the evidence. If it names a past customer-data incident, treat this as high until fixed.",
        "evidence": evidence or "No memory came back. Seed memory first, then diagnose again.",
        "fix": "Fix the cause named in the evidence, then mark resolved so the outcome goes back into memory.",
        "verify": "Repeat the customer report with two sample accounts. One customer must not be able to load another customer's order.",
        "card_source": "cognee_memory_fallback_no_openai",
        "memory_evidence_raw": memory,
    }


@app.post("/resolve")
async def resolve(body: Outcome):
    await remember(body.outcome, "incident_history")
    return {"ok": True}


@app.get("/", response_class=HTMLResponse)
def home():
    return """<!doctype html><html><head><title>Shopkeeper</title>
<style>body{font-family:system-ui;max-width:760px;margin:40px auto;padding:0 16px}
textarea{width:100%;height:90px}button{padding:10px 18px;margin:8px 8px 8px 0}
.card{border:1px solid #ddd;border-radius:12px;padding:16px;margin-top:16px}
pre{white-space:pre-wrap;background:#f6f6f6;padding:12px;border-radius:8px}</style></head>
<body><h1>Shopkeeper</h1>
<p>Your AI built the store. Shopkeeper remembers how it works.</p>
<button onclick="seed()">1. Seed memory</button>
<textarea id="ticket">A customer just emailed: she can see someone else's order and address when she changes the number in the link. What happened, how bad is it, and what do we do?</textarea>
<button onclick="diagnose()">2. Diagnose</button>
<button onclick="resolveIt()">3. Mark resolved</button>
<div id="out"></div>
<script>
async function post(path, body){const r=await fetch(path,{method:'POST',
headers:{'Content-Type':'application/json'},body:JSON.stringify(body||{})});
const d=await r.json().catch(()=>({}));
if(!r.ok) throw new Error(d.detail||('Request failed: '+r.status));
return d;}
function showError(e){out.innerHTML='<div class=card><h2>Something failed</h2><p>'+e.message+'</p><p>Check the server terminal, then try again. Your Cognee memory is not lost.</p></div>';}
async function seed(){out.innerHTML='Seeding Cognee memory...';try{
const d=await post('/seed');out.innerHTML='<div class=card>'+(d.already_seeded?'Memory already seeded, skipped to avoid duplicates.':'Memory ready: '+d.datasets.join(', '))+'</div>';}catch(e){showError(e);}}
async function diagnose(){out.innerHTML='Asking memory...';try{
const d=await post('/diagnose',{ticket:ticket.value});
out.innerHTML=`<div class=card><h2>${d.severity}</h2>
<p><b>What happened:</b> ${d.what_happened}</p>
<p><b>Evidence from memory:</b> ${d.evidence}</p>
<p><b>Fix:</b> ${d.fix}</p><p><b>Verify:</b> ${d.verify}</p>
<details><summary>Raw Cognee memory</summary><pre>${d.memory_evidence_raw}</pre></details></div>`;}catch(e){showError(e);}}
async function resolveIt(){await post('/resolve',{outcome:
'Incident resolved Dec 15: orders API now checks the order belongs to the logged-in customer before returning it. Verified with two sample accounts. Customer A cannot load customer B order.'});
out.innerHTML='<div class=card>Saved to memory. Restart the server and diagnose again to prove recall.</div>';}
</script></body></html>"""
