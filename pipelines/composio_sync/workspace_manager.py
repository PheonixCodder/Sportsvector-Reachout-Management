"""Repo-Scoped Composio MCP Workspace Manager for Vector Academy (`sportsvector`).

Implements SPEC-05 (`specs/05-composio-workspace-sync.md`) and ADR-003:
  1. Reads the repo-isolated Composio API key (`${VECTOR_ACADEMY_COMPOSIO_KEY}`) strictly from
     `<repo-root>/.mcp.json`.
  2. Lists connection statuses across all 5 Vector Academy toolkits:
     `gmail`, `googlesheets`, `googledocs`, `googlecalendar`, `calendly`.
  3. Initiates OAuth connection links (`--connect`) with optional human-readable aliases
     so multiple mailboxes, multiple Google Sheets/Docs accounts, and multiple Calendly
     accounts can be connected and registered in `registries/*.md`.
"""
import argparse
import json
import os
import sys
import time
import urllib.request

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from config.settings import MCP_CONFIG_PATH, get_apollo_mcp_url, get_composio_config

DEFAULT_TOOLKITS = ("gmail", "googlesheets", "googledocs", "googlecalendar", "calendly")


def call_composio_mcp(tool_name: str, arguments: dict) -> dict:
    """Invoke a tool on the repo-scoped Composio MCP endpoint (`${VECTOR_ACADEMY_COMPOSIO_KEY}`)."""
    mcp_url, api_key = get_composio_config()
    payload = {
        "jsonrpc": "2.0",
        "id": int(time.time()),
        "method": "tools/call",
        "params": {
            "name": tool_name,
            "arguments": arguments,
        },
    }
    req = urllib.request.Request(
        mcp_url,
        headers={
            "x-consumer-api-key": api_key,
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
        },
        data=json.dumps(payload).encode("utf-8"),
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        body = resp.read().decode("utf-8")
    data_lines = [line.strip()[6:] for line in body.splitlines() if line.strip().startswith("data: ")]
    if not data_lines:
        return {"raw": body}
    outer = json.loads(data_lines[-1])
    text_str = outer.get("result", {}).get("content", [{}])[0].get("text", "{}")
    try:
        return json.loads(text_str)
    except Exception:
        return {"raw_text": text_str}


def check_status(toolkits: list[str] | tuple[str, ...] = DEFAULT_TOOLKITS) -> dict:
    mcp_url, api_key = get_composio_config()
    apollo_url = get_apollo_mcp_url()
    masked_key = f"{api_key[:6]}...{api_key[-4:]}" if len(api_key) > 10 else api_key

    print("=== Vector Academy Repo-Scoped MCP Configuration ===")
    print(f"  Repo .mcp.json Path : {MCP_CONFIG_PATH}")
    print(f"  Composio MCP URL    : {mcp_url}")
    print(f"  Composio API Key    : {masked_key} (Repo-Isolated)")
    print(f"  Apollo MCP URL      : {apollo_url}")
    print("----------------------------------------------------")

    tk_queries = [{"name": tk, "action": "list"} for tk in toolkits]
    res = call_composio_mcp("COMPOSIO_MANAGE_CONNECTIONS", {"toolkits": tk_queries})
    results = res.get("data", {}).get("results", {})
    for tk in toolkits:
        tk_info = results.get(tk, {})
        status = tk_info.get("status", "unknown")
        accounts = tk_info.get("accounts") or []
        print(f"  [{tk.upper():<15}] Status: {status:<12} | Connected Accounts: {len(accounts)}")
        for acc in accounts:
            print(f"     -> account_id: {acc.get('id') or acc.get('account_id')} | alias: {acc.get('alias', '-')} | status: {acc.get('status')}")
    return res


def connect_toolkits(toolkits: list[str], alias: str | None = None) -> dict:
    tk_ops = []
    for tk in toolkits:
        item = {"name": tk, "action": "add"}
        if alias:
            item["alias"] = alias
        tk_ops.append(item)
    res = call_composio_mcp("COMPOSIO_MANAGE_CONNECTIONS", {"toolkits": tk_ops})
    print(json.dumps(res, indent=2))
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Vector Academy Repo-Scoped Composio MCP Workspace Manager")
    ap.add_argument("--status", action="store_true", help="List connection status for Gmail, Sheets, Docs, Calendar, and Calendly")
    ap.add_argument("--connect", nargs="+", help="Initiate OAuth connection for one or more toolkits (e.g. gmail googlesheets calendly)")
    ap.add_argument("--alias", help="Optional account alias when adding a connection (e.g. primary_vector)")
    args = ap.parse_args()

    if args.connect:
        connect_toolkits(args.connect, alias=args.alias)
    else:
        check_status()
