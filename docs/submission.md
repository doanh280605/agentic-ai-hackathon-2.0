# Shopkeeper submission draft

**Track 7 — Open Innovation**

Independent business owners can build software with AI and still struggle to maintain it. Shopkeeper investigates customer reports against the business’s own history and rules. Its first workflow was built around a fictional retailer, BloomBox.

**Memory sources** — Store reference material in `codebase_map`, operating rules in `business_rules`, and prior incidents and owner-reported outcomes in `incident_history`. Each investigation retrieves context from Cognee’s persistent graph at runtime. The owner can inspect the evidence behind the answer and record what happened for the next investigation.

**Demo proof** — The live browser run recalled `INC-1090` and BloomBox’s order privacy rule after Uvicorn restarted. After recording a simulated outcome, a second restart retrieved that exact outcome alongside the diagnosis.

**Entire** — Decision checkpoint `01M9XNZGYGTS67HYBZ0RYE665W` is tied to commit `1e6447e`. It records why the dashboard shows actual Cognee context and why the diagnosis stops when memory has no evidence. It also records why the incident-history lookup includes source excerpts so newer outcomes are visible.

**Repository** — [Shopkeeper on GitHub](https://github.com/doanh280605/agentic-ai-hackathon-2.0)

Before submitting, verify that judges can open the pushed checkpoint, then add the live demo or recording location and any confirmed Snyk results. Confirm the form and live demo time limit with the organizer.
