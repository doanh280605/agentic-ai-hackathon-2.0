# Agentic AI Hackathon 2.0

**Working title: Converge — a coordination layer for coding agents.**

We help teams using Claude Code, Codex, and other coding agents share engineering context, discover incompatible plans before coding, and understand why changes were made. Cognee supplies durable graph memory; Entire supplies source-linked development checkpoints.

Submission deadline: December 15, 2026, 4:30 PM PST.

## 0. Before anyone writes application code

- This is our public team repository. The organizers mention an official starter template, but we have not received its URL yet. Confirm with a mentor that our bootstrap repository is acceptable (or incorporate the official starter before developing).
- The owner must add teammates as GitHub collaborators (Settings → Collaborators); teammates must accept the invitation.
- The owner must connect this repository to Entire. Every developer must enable Entire in their own checkout before starting a coding-agent session that changes project code.
- The initial README, environment template and ignore rules are bootstrap documentation, not an Entire-tracked application implementation.
- Use synthetic demo data only. Never put proprietary employer code, private documents, credentials or real user data in this public repo or in agent prompts.

## 1. Install prerequisites (every teammate)

Recommended: Git, Python 3.11+, Node.js 22 LTS or newer, npm, a supported coding agent (Codex or Claude Code), and Entire CLI. Docker is optional.

On macOS with Homebrew:

```bash
brew install git python@3.11 node@22
brew install --cask entireio/tap/entire
```

For other operating systems, use the [Entire installation guide](https://hack.entire.io/), [Python downloads](https://www.python.org/downloads/), and [Node.js downloads](https://nodejs.org/en/download). Install and sign in to your existing [Codex CLI](https://developers.openai.com/codex/cli) or [Claude Code](https://code.claude.com/docs/en/overview). There is no requirement to subscribe to both.

```bash
git --version
python3 --version
node --version
npm --version
entire --version
```

If Homebrew's versioned Python/Node executables are not on PATH, use `python3.11` and add the Node 22 bin directory as Homebrew instructs.

## 2. Connect Entire (owner once, then every teammate)

**Repository owner:**

1. Sign in at [entire.com](https://entire.com/) using GitHub.
2. Install/authorize the Entire GitHub App for this repository only; follow its repository import onboarding. Do not grant unnecessary repository scopes.
3. Run the mirror step specified by the event guide:

```bash
entire login
entire repo mirror add
```

Select `doanh280605/agentic-ai-hackathon-2.0` when prompted and verify it appears in Entire. If the installed CLI differs, follow the event mentor's instructions and `entire repo mirror add --help`.

**Every teammate (including owner):**

```bash
entire login
entire repo clone gh/doanh280605/agentic-ai-hackathon-2.0
cd agentic-ai-hackathon-2.0
entire enable
entire status
git remote -v
```

Select your coding agent when prompted. If preferred, use the documented `entire enable --agent codex` for Codex. Confirm tracking is enabled before starting the agent. Prefer the Entire clone workflow because it is part of the official judging setup. If the mirror/clone command is unavailable, ask a mentor before falling back to ordinary `git clone`.

## 3. Local environment and API access

From the repository root (macOS/Linux):

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install cognee
cognee-cli demo
cp -n .env.example .env
git check-ignore .env
```

On Windows, activate with `.venv\Scripts\Activate.ps1` in PowerShell, then copy `.env.example` to `.env` with `Copy-Item` if it does not already exist.

Edit `.env` locally. Start with the OpenAI configuration shown in the event instructions. Get an API key from [OpenAI Platform](https://platform.openai.com/api-keys) only if we do not receive usable sponsor access. API billing is separate from ChatGPT subscriptions. Configure a spend limit. Use a team-approved inference and embedding provider; verify both before building.

| Account/key | Required now? | Where to get it |
| --- | --- | --- |
| GitHub + Entire accounts | Yes | Repository access + Entire sign-in |
| Codex or Claude Code account | Yes, one per developer | Existing subscription or supported login |
| `LLM_API_KEY` | Yes, for local Cognee provider | Mentor-provided key or approved paid API |
| `OPENAI_API_KEY` | Only if separate application code calls OpenAI directly | OpenAI Platform, not a ChatGPT password |
| Novita API key | Optional alternative after compatibility test | [Novita](https://novita.ai/); ask for event credits |
| Cognee Cloud API key | No for local SDK | Only if team chooses hosted Cognee |
| Snyk account/token | Recommended for security bonus | [Event signup](https://tinyurl.com/snykhackathon) |

Novita/AWS credit amounts or redemption codes have not been confirmed. Ask a mentor now; don't create paid subscriptions just to get started. Do not paste secrets into GitHub, prompts, shared messages, screenshots or checkpoint transcripts. `.env.example` contains placeholders only.

## 4. Smoke test persistent memory

After filling `.env`, run these from the same repository root. These use the `remember` and `recall` calls described in the official event problem statement; the two synthetic sources simulate an architectural decision and a dependent ticket.

```bash
python - <<'PY'
import asyncio
import cognee

async def main():
    await cognee.remember(
        'Source: sample decision ADR-001. The login API returns session_token, not token.',
        dataset_name='hackathon_smoke',
    )
    await cognee.remember(
        'Source: sample ticket UI-001. The login frontend must consume the login API response.',
        dataset_name='hackathon_smoke',
    )

asyncio.run(main())
PY
```

Exit that process. Open a fresh terminal, activate the same environment, and run:

```bash
python - <<'PY'
import asyncio
import cognee

async def main():
    print(await cognee.recall('Which field should the UI-001 login frontend read, and why?'))

asyncio.run(main())
PY
```

Expected: recall identifies `session_token` and connects the ticket to the decision. The answer must come from disk-backed memory, not the previous conversation. If the installed API differs from the event example, consult [Cognee docs](https://docs.cognee.ai/) and resolve it with a mentor. This is a setup smoke test, not the finished product or a guarantee of multi-machine sharing.

For the actual multi-agent demo, run one shared FastAPI/Cognee service and have both agents retrieve from the same persistent graph. Independent local Cognee stores on two laptops are not shared memory.

## 5. Working as a team

- Use a dedicated branch/checkout for your task. Each person runs `entire enable` in their checkout before agent coding.
- Suggested split: one teammate owns memory ingestion + preflight API; the other owns dashboard + demo orchestration. Agree on request/response schemas before parallel code generation.

```bash
git switch -c feat/<your-task>
```

Make a small tracked change using your coding agent, then review and commit it:

```bash
git status
git add <reviewed-files>
git commit -m "Describe the focused change"
entire checkpoint list
entire checkpoint explain <checkpoint-id>
entire checkpoint explain <checkpoint-id> --full
git push -u origin HEAD
```

Inspect the full checkpoint for secrets or confidential information before pushing. Confirm the checkpoint is visible on Entire; if not, ask a mentor how to push checkpoint refs with your installed CLI. Save one real decision checkpoint ID from an iteration for judging.

## 6. MVP and demo priorities

- **P0:** Two synthetic sources in Cognee, runtime memory lookup, session restart, shared preflight endpoint, task/agent dashboard, evidence-linked warning when a planned change violates a remembered decision.
- **P0:** Entire session and commit tracking plus one actual checkpoint explaining a development decision.
- **P1:** MCP wrapper for coding agents, visible graph, feedback/correction of memory, Snyk scan and remediation, and ingest a real Entire checkpoint into Cognee.
- **P2:** Marketing landing page, advanced orchestration, authentication, billing, automated merging.

Demo: backend agent changes an API decision; Entire records its work; the shared memory service ingests the decision plus a dependent task; a fresh frontend agent retrieves it and changes its plan before implementation; run a contract test to show the difference. Do not claim the system blocks all bad code or automatically captures uncommitted agent changes unless implemented and verified.

## 7. Submission checklist

- [ ] Working prototype (local demo is acceptable).
- [ ] Public GitHub repository mirrored on Entire with checkpoints pushed.
- [ ] At least two distinct sample data sources in Cognee with actual runtime recall.
- [ ] Fresh-start memory demonstrated.
- [ ] One real decision checkpoint ID and concise project summary.
- [ ] Optional security scan findings fixed, graph view, and stretch goals.

References: [Official problem statement](https://docs.google.com/document/d/1vNt4G_e2PdKRzPKD5IC6DiT9cbv2yJNEpupqw2hPKA0/edit) · [Entire hackathon guide](https://hack.entire.io/) · [Cognee documentation](https://docs.cognee.ai/) · [Snyk documentation](https://docs.snyk.io/).
