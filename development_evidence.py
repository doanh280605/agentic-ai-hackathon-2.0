"""Reviewed Shopkeeper decision shared by the dashboard and Cognee bridge."""

import json
import re
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parent
REPO = "gh/doanh280605/agentic-ai-hackathon-2.0"
CHECKPOINT = "01M9XNZGYGTS67HYBZ0RYE665W"
COMMIT = "1e6447e5b25abd7c95ec490b8ed23a5e6ab4bd14"
PRICE_CHECKPOINT = "01M9XX2RTGWZZT942KVJ93V8PG"
PRICE_COMMIT = "6ec038c1dc892d7a24312a2057b307151f461d93"
DATASET = "development_lessons"
EXPLANATION = (
    "The diagnosis desk now shows the context it retrieved from Cognee and stops "
    "when no stored evidence matches. For future changes, test the empty-memory "
    "case and verify that a successful diagnosis shows its source context."
)


def is_price_regression(ticket):
    text = ticket.casefold()
    return all(word in text for word in ("bloombox", "price", "checkout")) and bool(
        re.search(r"\b100\s*(?:[x×]|times\b)", text)
    )


def checkpoint_verified(commit, checkpoint):
    try:
        checkpoint_ref = f"refs/entire/checkpoints/{checkpoint[-2:]}/{checkpoint}"
        subprocess.run(
            ["git", "ls-remote", "--exit-code", "origin", checkpoint_ref],
            cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            check=True, timeout=3,
        )
        lookup = subprocess.run(
            ["entire", "checkpoint", "explain", "--commit", commit,
             "--repo", REPO, "--json", "--no-pager"],
            cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
            check=True, timeout=3,
        )
        metadata = json.loads(lookup.stdout)
        return isinstance(metadata, dict) and metadata.get("checkpoint_id") == checkpoint
    except (OSError, subprocess.SubprocessError, ValueError):
        return False


def entire_commit_url(commit):
    return f"https://entire.io/{REPO}/commit/{commit}"


def development_evidence(price_regression=False):
    checkpoint, commit = (PRICE_CHECKPOINT, PRICE_COMMIT) if price_regression else (CHECKPOINT, COMMIT)
    return {
        "status": "live" if checkpoint_verified(commit, checkpoint) else "recorded",
        "scope": "BloomBox Sunshine Box demo regression" if price_regression else "Shopkeeper development decision",
        "checkpoint_id": checkpoint,
        "commit": commit,
        "entire_url": entire_commit_url(commit),
        "explanation": (
            "The demo commit added a multiplier to reproduce an inflated Sunshine Box display price. "
            "The change updates the storefront text and leaves checkout logic untouched."
            if price_regression else EXPLANATION
        ),
    }
