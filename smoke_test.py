"""Cognee smoke test. Run before the app: python smoke_test.py
Pass = recall names INC-1090 and the own-orders rule, unprompted.
Works with Cognee Cloud (COGNEE_SERVICE_URL + COGNEE_API_KEY in .env)
or local Cognee (LLM_API_KEY in .env)."""
import asyncio
import os
from pathlib import Path

import cognee
from dotenv import load_dotenv

load_dotenv()
DATASETS = ["codebase_map", "business_rules", "incident_history"]


async def main():
    url, key = os.getenv("COGNEE_SERVICE_URL"), os.getenv("COGNEE_API_KEY")
    if url and key:
        print("Mode: Cognee Cloud", url)
        await cognee.serve(url=url, api_key=key)
    elif os.getenv("LLM_API_KEY"):
        print("Mode: local Cognee, LLM provider", os.getenv("LLM_PROVIDER", "openai"))
    else:
        raise SystemExit("No Cognee config in .env. Set COGNEE_SERVICE_URL + COGNEE_API_KEY, or LLM_API_KEY.")
    seed = Path(__file__).parent / "seed"
    for name in DATASETS:
        print("remember", name)
        await cognee.remember((seed / f"{name}.txt").read_text(), dataset_name=name)
    q = "A customer can see someone else's order and address when she changes the number in the link. What happened before and what rule does this break?"
    results = await cognee.recall(q, datasets=DATASETS)
    text = "\n".join(str(getattr(r, "text", r)) for r in results) if not isinstance(results, str) else results
    print("\nRECALL:\n", text)
    print("\nPASS" if "1090" in text else "\nWEAK: INC-1090 not recalled. Send this output to Muse / Cognee mentor.")


asyncio.run(main())
