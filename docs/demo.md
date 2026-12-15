# Shopkeeper demo

## Setup

Use a local Shopkeeper server at port 8000 with the OpenAI key loaded from ignored `.env`. Start on the landing page at `/`, then open the incident desk at `/desk`. Use synthetic data and a clean, dedicated pair of Cognee storage directories for the first take. Reuse that same pair for each restart. Keep the recorded browser viewport on Shopkeeper and any reviewed checkpoint page.

## Live sequence

1. Introduce Maya and click **Load sample memory**. In a time-limited presentation, load it before starting and show the three source names in the diagnosis evidence.
2. Choose **Order privacy** under **Use sample**, then **Diagnose complaint**. Select **View retrieved memory** and point to prior incident `INC-1090` and the business rule that customers may see only their own orders. Use **Expand** if the audience needs a larger view.
3. Stop and restart Uvicorn with the same storage directories. Open a fresh tab, choose the same sample, and diagnose again without reloading memory. Point to the same incident and business rule.
4. Select **Record resolution** and save a labeled simulation, such as “BloomBox demo only. INC-1090: staff recorded that order ownership checks passed a privacy review. Review record BLOOM-VERIFY.” Restart Uvicorn with the same storage or cloud tenant, open a fresh tab, and diagnose without loading memory. Show `BLOOM-VERIFY` in **View retrieved memory**.
5. In **Development evidence**, open the linked commit in Entire. Show the session behind Shopkeeper’s decision to surface actual Cognee context and stop when no evidence matches. If the panel says **Recorded evidence**, the runtime lookup could not verify the checkpoint. Confirm that judges can open the link with their Entire access.

## Development memory

For a major code change, open **Save development lesson** under **Store memory**. Enter the full commit SHA, its published Entire checkpoint, what changed, why it changed, and what you verified. Shopkeeper checks the commit and checkpoint together and saves one reviewed lesson per commit in `development_lessons`.

Sync the reviewed lesson once, then recall it from a fresh process using the same Cognee configuration.

```sh
.venv/bin/python sync_entire_to_cognee.py 01M9XNZGYGTS67HYBZ0RYE665W
.venv/bin/python sync_entire_to_cognee.py --recall 'What should Shopkeeper do when retrieval has no matching evidence?'
```

`--dry-run` previews the reviewed lesson and its checkpoint and commit references. Cognee stores these in `development_lessons`. The full session remains in Entire, and customer triage continues to retrieve from its existing datasets.

## Send a diagnosis to a coding agent

1. In Shopkeeper, choose **Wrong display price** under **Use sample**, then click **Diagnose complaint**. The owner sees the impact and next step. **View technical details** contains the evidence and Entire link.
2. Click **Copy for my agent** and paste the handoff into a local coding session. The copied text contains the incident ID and helper commands. The helper reads its scoped credential from ignored local storage.
3. The coding agent investigates, makes the fix in its repo, and runs checks. It uses the helper to send a draft containing the short summary, full fix commit SHA, and verification results. A summary by itself appears as **Fix pending**.
4. Back in Shopkeeper, review the draft and click **Save resolution**. Shopkeeper writes the approved outcome and source references to `incident_history`. Share reviewed summaries and keep the full session in Entire.

## 90-second pitch

Maya runs BloomBox, a fictional small business. She used AI to build her store, but when a customer reports seeing someone else’s details, Maya has no way to tell how serious it is or whether it has happened before.

Shopkeeper looks up how her store works, the rules it follows, and what happened last time. Here it finds an earlier report and the store’s rule about order privacy. It explains the risk in everyday language and gives Maya a way to verify the fix.

We restart the server and open a fresh tab. The same incident and rule are still there. When Maya records the outcome, that becomes part of the evidence for a future investigation.

Entire records our development decision. Open the checkpoint and show how we changed the app to return actual retrieved context and stop when the memory store has no evidence.
