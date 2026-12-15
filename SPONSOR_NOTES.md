# Sponsor notes

- **Entire CLI 0.14.1 — credential access.** Local status worked in the sandbox, but remote lookup could not reach the macOS Keychain. Listing remote refs worked after escalation. Explain the local/remote distinction and how to retry in status output.
- **Cognee 1.6.13 — configuration precedence.** Import reloads the working directory’s `.env` and overrides process environment. A relative path there rejected startup even when we supplied absolute paths to the test process. Let shell overrides take priority or expose an explicit precedence switch.
- **Cognee 1.6.13 — source context.** Graph context contained a saved outcome, but its reference was buried among triplets. Direct chunk retrieval made the original note explicit. Offer a graph-context option that returns the underlying excerpts alongside their edges.
- **Cognee Cloud API v1 — no-match responses.** A synthetic price-display complaint returned a nonempty “I could not find an answer” string for each dataset. Shopkeeper mistook the strings for evidence. Add a structured no-match status or return an empty result list.
