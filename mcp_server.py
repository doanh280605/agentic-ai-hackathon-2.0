"""Shopkeeper MCP server: coding agents pull context, propose memory updates.

Owner approval stays in the dashboard. Agent proposals land as drafts via the
handoff endpoints; nothing writes to Cognee memory without owner approval.

Run: python mcp_server.py   (stdio MCP, requires SHOPKEEPER_URL, default http://127.0.0.1:8000)
Tools:
  get_incident_context(incident_id, agent_token)
  propose_memory_update(incident_id, agent_token, summary, commit, verification,
                        business_rules, development_learnings, incident_response)
  get_proposal_status(incident_id, owner_token)
"""
import json
import os
import sys
import urllib.request

BASE = os.getenv("SHOPKEEPER_URL", "http://127.0.0.1:8000")


def call(method, path, token=None, body=None):
    req = urllib.request.Request(BASE + path, method=method,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"Content-Type": "application/json",
                 **({"Authorization": f"Bearer {token}"} if token else {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read() or b"{}")


TOOLS = [
    {"name": "get_incident_context", "description": "Pull ticket, Cognee evidence, business rules and development lessons for a handoff.",
     "inputSchema": {"type": "object", "required": ["incident_id", "agent_token"],
                     "properties": {"incident_id": {"type": "string"}, "agent_token": {"type": "string"}}}},
    {"name": "propose_memory_update", "description": "Propose prefilled business_rules, development_learnings and incident_response updates. Owner approves in dashboard before anything is saved to memory.",
     "inputSchema": {"type": "object", "required": ["incident_id", "agent_token", "summary"],
                     "properties": {k: {"type": "string"} for k in
                        ["incident_id", "agent_token", "summary", "commit", "verification",
                         "business_rules", "development_learnings", "incident_response"]}}},
    {"name": "get_proposal_status", "description": "Check whether owner approved the proposed update.",
     "inputSchema": {"type": "object", "required": ["incident_id", "owner_token"],
                     "properties": {"incident_id": {"type": "string"}, "owner_token": {"type": "string"}}}},
]


def run_tool(name, args):
    if name == "get_incident_context":
        return call("GET", f"/agent/incidents/{args["incident_id"]}", args["agent_token"])
    if name == "propose_memory_update":
        draft = {k: (args.get(k) or None) for k in
                 ["summary", "commit", "verification", "business_rules",
                  "development_learnings", "incident_response"]}
        return call("PUT", f"/agent/incidents/{args["incident_id"]}/draft", args["agent_token"], draft)
    if name == "get_proposal_status":
        return call("GET", f"/handoffs/{args['incident_id']}", args["owner_token"])
    raise ValueError(f"unknown tool {name}")


def main():
    for line in sys.stdin:
        msg = json.loads(line)
        method, mid = msg.get("method"), msg.get("id")
        if method == "initialize":
            result = {"protocolVersion": "2024-11-05", "capabilities": {"tools": {}},
                      "serverInfo": {"name": "shopkeeper", "version": "2.0"}}
        elif method == "tools/list":
            result = {"tools": TOOLS}
        elif method == "tools/call":
            try:
                out = run_tool(msg["params"]["name"], msg["params"].get("arguments", {}))
                result = {"content": [{"type": "text", "text": json.dumps(out)}]}
            except Exception as e:
                result = {"content": [{"type": "text", "text": f"error: {e}"}], "isError": True}
        else:
            continue
        print(json.dumps({"jsonrpc": "2.0", "id": mid, "result": result}), flush=True)


if __name__ == "__main__":
    main()
