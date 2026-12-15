# Shopkeeper demo

## Setup

Use a local Shopkeeper server at port 8000 with the OpenAI key loaded from ignored `.env`. Use synthetic data and a clean, dedicated pair of Cognee storage directories for the first take. Reuse that same pair for each restart. Keep the recorded browser viewport on Shopkeeper and any reviewed checkpoint page.

## Live sequence

1. Introduce Maya and click **Load sample memory**. In a time-limited presentation, load it before starting and show the three source names in the diagnosis evidence.
2. Choose **Order privacy** under **Use sample**, then **Diagnose complaint**. Select **View retrieved memory** and point to prior incident `INC-1090` and the business rule that customers may see only their own orders. Use **Expand** if the audience needs a larger view.
3. Stop and restart Uvicorn with the same storage directories. Open a fresh tab, choose the same sample, and diagnose again without reloading memory. Point to the same incident and business rule.
4. Select **Record resolution** and save a labeled simulation, such as “BloomBox demo only. INC-1090: staff recorded that order ownership checks passed a privacy review. Review record BLOOM-VERIFY.” Diagnose again and show the saved reference in the retrieved evidence.
5. Run `entire checkpoint explain 01M9XNZGYGTS67HYBZ0RYE665W`. Show how the app started returning retrieved evidence and stopped generating diagnoses from an empty store. Show Snyk scan evidence only if a scan completed.

## 90-second pitch

Maya runs BloomBox, a fictional small business. She used AI to build her store, but when a customer reports seeing someone else’s details, Maya has no way to tell how serious it is or whether it has happened before.

Shopkeeper looks up how her store works, the rules it follows, and what happened last time. Here it finds an earlier report and the store’s rule about order privacy. It explains the risk in everyday language and gives Maya a way to verify the fix.

We restart the server and open a fresh tab. The same incident and rule are still there. When Maya records the outcome, that becomes part of the evidence for a future investigation.

Entire records our development decision. Open the checkpoint and show how we changed the app to return actual retrieved context and stop when the memory store has no evidence.
