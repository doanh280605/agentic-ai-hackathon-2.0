# Shopkeeper

**Track 1, Codebase Brain, with an open innovation angle: maintenance memory for vibe-coded small businesses.**

Your AI built the store. Shopkeeper remembers how it works.

Independent business owners can build software with AI and still struggle to maintain it. When something breaks, the owner cannot tell what broke, how bad it is, or what to do next, because neither she nor her AI remembers how the store was built, what rules it must follow, or what went wrong before. Shopkeeper investigates customer reports against the business's own history and rules. Its first workflow was built around a fictional retailer, BloomBox, run by Maya, a first-time coder.

**Cognee memory** — Three datasets: `codebase_map` for store reference material and sample store code, `business_rules` for operating rules, `incident_history` for prior incidents and owner-reported outcomes. Each investigation retrieves context from Cognee's persistent graph at runtime. The owner can inspect the evidence behind the answer and record what happened for the next investigation.

**Demo proof** — A customer reports she can see someone else's order and address by changing the number in the link. Shopkeeper recalls INC-1090, the unfixed orders API owner-check issue, and the rule that customers may only see their own orders, unprompted. Restart the agent, same memory-grounded answer. Record the resolution, diagnose again, saved outcome appears in evidence. Storefront incidents are clickable in the UI: order privacy, checkout decline without billing ZIP, CRM sync failure, fake Stripe webhook, price display regression.

**Entire** — Highlighted decision checkpoint `01M9XNZGYGTS67HYBZ0RYE665W`, tied to commit `1e6447e`, inspect with `entire checkpoint explain`. It records why the dashboard shows actual Cognee context and why diagnosis stops when memory has no evidence. Dashboard Development evidence links diagnosis to the Entire commit. Later checkpoints capture the demo run-of-show, Entire-Cognee connection, price regression, and its verification.

**Security** — Snyk Code scan workflow runs on every push to main and pull request. Sample store flaws are intentional, fictional, and labeled do not deploy.

**Repository** — https://github.com/doanh280605/agentic-ai-hackathon-2.0
**Recordings** — `recordings/` folder, one per working version, 01 to 09. Real Cognee diagnose in 04, 06, 08. Restart and write-back in 05.

Sample data only. BloomBox and Maya are fictional.
