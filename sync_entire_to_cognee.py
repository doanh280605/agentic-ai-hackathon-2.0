"""Sync Entire checkpoint decisions into Cognee memory.

Entire remembers how the code was built. Cognee remembers how the store
works. This script is the bridge: it reads a checkpoint explanation and
remembers the decision in the codebase_map dataset, so a later diagnosis
can cite both the incident and the build decision behind the code.

Usage:
  python sync_entire_to_cognee.py 01M9XNZGYGTS67HYBZ0RYE665W
  python sync_entire_to_cognee.py <id> --dry-run

Env: COGNEE_SERVICE_URL, COGNEE_API_KEY, optional COGNEE_TENANT_ID.
Never commit a populated .env.
"""
import json
import os
import subprocess
import sys
import urllib.request
import uuid

from dotenv import load_dotenv

load_dotenv()


def checkpoint_text(checkpoint_id: str) -> str:
    out = subprocess.run(
        ["entire", "checkpoint", "explain", checkpoint_id],
        capture_output=True, text=True, timeout=120,
    )
    if out.returncode != 0:
        raise SystemExit(f"entire checkpoint explain failed: {out.stderr.strip()}")
    # Keep intent, summary, and files. Drop the raw transcript.
    keep, skip = [], False
    for line in out.stdout.splitlines():
        if line.startswith("── Transcript"):
            skip = True
        if not skip:
            keep.append(line)
    return "\n".join(keep).strip()


def remember(text: str, dataset: str) -> None:
    url = os.getenv("COGNEE_SERVICE_URL", "").rstrip("/")
    key = os.getenv("COGNEE_API_KEY", "")
    tenant = os.getenv("COGNEE_TENANT_ID", "")
    if not tenant and "tenant-" in url:
        tenant = url.split("tenant-", 1)[1].split(".")[0]
    if not url or not key:
        raise SystemExit("Set COGNEE_SERVICE_URL and COGNEE_API_KEY in .env")
    boundary = "----shopkeeper" + uuid.uuid4().hex
    parts = []
    for name, value in [("datasetName", dataset), ("raw_data", text),
                        ("run_in_background", "false")]:
        parts.append(
            f"--{boundary}\r\nContent-Disposition: form-data; "
            f"name=\"{name}\"\r\n\r\n{value}\r\n")
    body = ("".join(parts) + f"--{boundary}--\r\n").encode()
    req = urllib.request.Request(url + "/api/v1/remember", data=body, method="POST")
    req.add_header("X-Api-Key", key)
    if tenant:
        req.add_header("X-Tenant-Id", tenant)
    req.add_header("Content-Type", f"multipart/form-data; boundary={boundary}")
    with urllib.request.urlopen(req, timeout=300) as r:
        print("remember", dataset, r.status)


def main() -> None:
    args = [a for a in sys.argv[1:] if a != "--dry-run"]
    dry = "--dry-run" in sys.argv
    if not args:
        raise SystemExit(__doc__)
    checkpoint_id = args[0]
    text = checkpoint_text(checkpoint_id)
    note = (
        f"Build decision from Entire checkpoint {checkpoint_id}. "
        "Entire captured why this code was written this way.\n\n" + text
    )
    if dry:
        print(note[:2000])
        print("\n[dry-run] would remember into codebase_map")
        return
    remember(note, "codebase_map")
    print("Synced checkpoint", checkpoint_id, "into Cognee codebase_map")


if __name__ == "__main__":
    main()
