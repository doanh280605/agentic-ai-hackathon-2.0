"""Reviewed Shopkeeper decision shared by the dashboard and Cognee bridge."""

import json
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parent
REPO = "gh/doanh280605/agentic-ai-hackathon-2.0"
CHECKPOINT = "01M9XNZGYGTS67HYBZ0RYE665W"
COMMIT = "1e6447e5b25abd7c95ec490b8ed23a5e6ab4bd14"
DATASET = "development_lessons"
EXPLANATION = (
    "The diagnosis desk now shows the context it retrieved from Cognee and stops "
    "when no stored evidence matches. For future changes, test the empty-memory "
    "case and verify that a successful diagnosis shows its source context."
)


def development_evidence():
    try:
        checkpoint_ref = f"refs/entire/checkpoints/{CHECKPOINT[-2:]}/{CHECKPOINT}"
        subprocess.run(
            ["git", "ls-remote", "--exit-code", "origin", checkpoint_ref],
            cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            check=True, timeout=3,
        )
        lookup = subprocess.run(
            ["entire", "checkpoint", "explain", "--commit", COMMIT,
             "--repo", REPO, "--json", "--no-pager"],
            cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            check=True, timeout=3,
        )
        metadata = json.loads(lookup.stdout)
        verified = isinstance(metadata, dict) and metadata.get("checkpoint_id") == CHECKPOINT
    except (OSError, subprocess.SubprocessError, ValueError):
        verified = False

    return {
        "status": "live" if verified else "recorded",
        "scope": "Shopkeeper development decision",
        "checkpoint_id": CHECKPOINT,
        "commit": COMMIT,
        "entire_url": f"https://entire.io/{REPO}/commit/{COMMIT}",
        "explanation": EXPLANATION,
    }
