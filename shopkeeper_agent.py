"""Read a local Shopkeeper handoff and return a draft from a coding session."""

import argparse
import json
import urllib.error
import urllib.request

from handoffs import access_path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("read", help="Get the diagnosis and Entire reference.").add_argument("incident")
    draft = commands.add_parser("draft", help="Send a draft for Maya to review.")
    draft.add_argument("incident")
    draft.add_argument("--summary", required=True)
    draft.add_argument("--commit", help="Full SHA of the fix commit.")
    draft.add_argument("--verification", help="Checks run and results.")
    args = parser.parse_args()

    try:
        credential_file = access_path(args.incident)
        credential = json.loads(credential_file.read_text())
    except (OSError, ValueError):
        raise SystemExit("The local handoff is unavailable. Ask Maya to copy a new handoff.") from None

    incident = credential_file.stem.removeprefix("agent-")
    url = f'http://127.0.0.1:{int(credential["port"])}/agent/incidents/{incident}'
    headers = {"Authorization": f'Bearer {credential["token"]}'}
    body = None
    if args.action == "draft":
        url += "/draft"
        headers["Content-Type"] = "application/json"
        body = json.dumps({
            "summary": args.summary,
            "commit": args.commit,
            "verification": args.verification,
        }).encode()
    request = urllib.request.Request(url, data=body, headers=headers, method="PUT" if body else "GET")
    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            result = json.load(response)
    except urllib.error.HTTPError as error:
        if error.code == 422:
            raise SystemExit("Draft rejected. Provide a short summary and either both a full fix SHA and verification or neither.") from None
        raise SystemExit(f"Shopkeeper returned HTTP {error.code}. Check that the handoff is current.") from None
    except (OSError, ValueError):
        raise SystemExit("Shopkeeper is unavailable. Check that the local server is running.") from None
    if args.action == "read":
        print(json.dumps(result, indent=2))
    else:
        print("Draft sent for Maya to review." if result["ready"] else "Progress sent. The fix is still pending.")


if __name__ == "__main__":
    main()
