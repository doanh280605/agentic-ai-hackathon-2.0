"""Shopkeeper V1: one file, super simple.
Run: uvicorn app:app --reload --port 8000
Env, in .env, never committed. Two Cognee modes:
- Cognee Cloud (GitHub sign-in): COGNEE_SERVICE_URL + COGNEE_API_KEY from platform.cognee.ai
- Local Cognee: LLM_PROVIDER=openai + LLM_API_KEY (your OpenAI key)
Either way OPENAI_API_KEY is used for the diagnosis card.
"""
import asyncio
import json
import os
import urllib.request
import uuid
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


def _cloud():
    url = os.getenv("COGNEE_SERVICE_URL", "").rstrip("/")
    key = os.getenv("COGNEE_API_KEY", "")
    tenant = os.getenv("COGNEE_TENANT_ID", "")
    if not tenant and "tenant-" in url:
        tenant = url.split("tenant-", 1)[1].split(".")[0]
    return url, key, tenant


def _cloud_call(method, path, body=None, content_type=None):
    """Cognee Cloud HTTP API. SDK serve() auth returned 500 against this
    tenant on Dec 15, 2026, while the documented HTTP API with X-Api-Key
    and X-Tenant-Id works, so cloud mode uses HTTP directly."""
    url, key, tenant = _cloud()
    req = urllib.request.Request(url + path, data=body, method=method)
    req.add_header("X-Api-Key", key)
    if tenant:
        req.add_header("X-Tenant-Id", tenant)
    if content_type:
        req.add_header("Content-Type", content_type)
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.loads(r.read().decode() or "{}")


async def _cloud_remember(text, dataset):
    boundary = "----shopkeeper" + uuid.uuid4().hex
    parts = []
    for name, value in [("datasetName", dataset), ("raw_data", text), ("run_in_background", "false")]:
        parts.append(f"--{boundary}\r\nContent-Disposition: form-data; name=\"{name}\"\r\n\r\n{value}\r\n")
    body = ("".join(parts) + f"--{boundary}--\r\n").encode()
    return await asyncio.to_thread(
        _cloud_call, "POST", "/api/v1/remember", body,
        f"multipart/form-data; boundary={boundary}")


async def _cloud_recall(question):
    body = json.dumps({"query": question, "datasets": DATASETS}).encode()
    results = await asyncio.to_thread(
        _cloud_call, "POST", "/api/v1/recall", body, "application/json")
    if isinstance(results, str):
        return results
    lines = []
    for r in results:
        if isinstance(r, dict):
            lines.append(f"[{r.get('dataset_name', 'memory')}] {r.get('text', '')}")
        else:
            lines.append(str(getattr(r, "text", r)))
    return "\n".join(lines)


async def remember(text: str, dataset: str):
    """Official event API is remember/recall. Cloud uses HTTP API."""
    url, key, _ = _cloud()
    if url and key:
        await _cloud_remember(text, dataset)
    elif hasattr(cognee, "remember"):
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
    url, key, _ = _cloud()
    if url and key:
        return await _cloud_recall(question)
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
    checkpoint = os.getenv("ENTIRE_CHECKPOINT_ID", "pending, set ENTIRE_CHECKPOINT_ID")
    proof = (
        "<div class=card><b>Proof:</b> Cognee memory datasets "
        "codebase_map, business_rules, incident_history. "
        f"Entire checkpoint: <code>{checkpoint}</code> "
        "(inspect with <code>entire checkpoint explain</code>). "
        "Entire remembers how the code was built, Cognee remembers "
        "how the store works.</div>"
    )
    return """<!doctype html><html><head><title>Shopkeeper</title>
<style>body{font-family:system-ui;max-width:760px;margin:40px auto;padding:0 16px}
textarea{width:100%;height:90px}button{padding:10px 18px;margin:8px 8px 8px 0}
.card{border:1px solid #ddd;border-radius:12px;padding:16px;margin-top:16px}
pre{white-space:pre-wrap;background:#f6f6f6;padding:12px;border-radius:8px}</style></head>
<body><h1>Shopkeeper</h1>
<p>Your AI built the store. Shopkeeper remembers how it works.</p>""" + proof + """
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
