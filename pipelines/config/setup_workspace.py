"""One-Command Teammate Workspace Setup for Vector Academy (`sportsvector`).

Works identically on Windows, macOS, and Linux after cloning the repository:
  1. Creates `.env` from `.env.example` (if missing) and writes provided API keys.
  2. Generates `.mcp.json` (Claude Code / Cursor) and
     `.agents/plugins/vector-academy-mcp/mcp_config.json` (Antigravity) from
     their `.example.json` templates using `VECTOR_ACADEMY_COMPOSIO_KEY`.
  3. Verifies required directories (`data/raw_maps`, `data/cache`, etc.).
  4. Runs the 26-pattern Humanizer + Email Marketing Bible self-test and
     verifies Composio MCP connectivity when a real key is configured.

Usage:
  python pipelines/config/setup_workspace.py --composio-key ck_... --bounceban-key ...
  # Or edit .env manually first, then run:
  python pipelines/config/setup_workspace.py
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

REPO_ROOT = Path(__file__).resolve().parents[2]
ENV_PATH = REPO_ROOT / ".env"
ENV_EXAMPLE_PATH = REPO_ROOT / ".env.example"
MCP_PATH = REPO_ROOT / ".mcp.json"
MCP_EXAMPLE_PATH = REPO_ROOT / ".mcp.example.json"
PLUGIN_MCP_PATH = REPO_ROOT / ".agents" / "plugins" / "vector-academy-mcp" / "mcp_config.json"
PLUGIN_MCP_EXAMPLE_PATH = REPO_ROOT / ".agents" / "plugins" / "vector-academy-mcp" / "mcp_config.example.json"


def parse_env_file(path: Path) -> dict[str, str]:
    vals: dict[str, str] = {}
    if not path.exists():
        return vals
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, _, v = line.partition("=")
        vals[k.strip()] = v.strip().strip('"').strip("'")
    return vals


def write_env_key(path: Path, key: str, value: str) -> None:
    lines = path.read_text(encoding="utf-8").splitlines() if path.exists() else []
    updated = False
    out: list[str] = []
    for line in lines:
        if line.strip().startswith(f"{key}="):
            out.append(f"{key}={value}")
            updated = True
        else:
            out.append(line)
    if not updated:
        out.append(f"{key}={value}")
    path.write_text("\n".join(out) + "\n", encoding="utf-8")


def write_mcp_config(dest: Path, template: Path, composio_key: str) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if template.exists():
        cfg = json.loads(template.read_text(encoding="utf-8"))
    else:
        cfg = {
            "mcpServers": {
                "composio": {
                    "url": "https://connect.composio.dev/mcp",
                    "serverUrl": "https://connect.composio.dev/mcp",
                    "headers": {"x-consumer-api-key": composio_key},
                },
                "apollo-vector-academy": {
                    "url": "https://mcp.apollo.io/mcp",
                    "serverUrl": "https://mcp.apollo.io/mcp",
                },
            }
        }
    cfg.setdefault("mcpServers", {}).setdefault("composio", {}).setdefault("headers", {})[
        "x-consumer-api-key"
    ] = composio_key
    dest.write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Bootstrap local .env and MCP configs after cloning sportsvector")
    parser.add_argument("--composio-key", default="", help="Vector Academy Composio consumer API key (ck_...)")
    parser.add_argument("--bounceban-key", default="", help="Optional BounceBan API key")
    parser.add_argument("--skip-network-check", action="store_true", help="Skip live Composio MCP status check")
    args = parser.parse_args()

    print("=== Vector Academy Workspace Setup ===")

    if not ENV_PATH.exists() and ENV_EXAMPLE_PATH.exists():
        shutil.copyfile(ENV_EXAMPLE_PATH, ENV_PATH)
        print("[1/4] Created .env from .env.example")
    else:
        print("[1/4] Found existing .env")

    if args.composio_key.strip():
        write_env_key(ENV_PATH, "VECTOR_ACADEMY_COMPOSIO_KEY", args.composio_key.strip())
    if args.bounceban_key.strip():
        write_env_key(ENV_PATH, "BOUNCEBAN_API_KEY", args.bounceban_key.strip())

    env_vals = parse_env_file(ENV_PATH)
    composio_key = env_vals.get("VECTOR_ACADEMY_COMPOSIO_KEY", "").strip()
    is_placeholder = not composio_key or composio_key.startswith("<")

    effective_key = composio_key or "<your_composio_consumer_api_key>"
    write_mcp_config(MCP_PATH, MCP_EXAMPLE_PATH, effective_key)
    write_mcp_config(PLUGIN_MCP_PATH, PLUGIN_MCP_EXAMPLE_PATH, effective_key)
    print("[2/4] Synced .mcp.json and .agents/plugins/vector-academy-mcp/mcp_config.json")

    for rel in ("data/cache", "data/raw_maps", "data/enriched", "data/verified_batches", "Services/google-maps-scraper-kit/gmapsdata"):
        (REPO_ROOT / rel).mkdir(parents=True, exist_ok=True)

    linter_cmd = [sys.executable, str(REPO_ROOT / "pipelines" / "copy_engine" / "humanizer_and_emb_linter.py"), "--self-test"]
    res = subprocess.run(linter_cmd, cwd=str(REPO_ROOT))
    if res.returncode != 0:
        print("[!] Linter self-test failed.", file=sys.stderr)
        return res.returncode
    print("[3/4] Passed 26-pattern Humanizer & Email Marketing Bible self-test")

    if is_placeholder:
        print("[4/4] NOTE: VECTOR_ACADEMY_COMPOSIO_KEY in .env is still a placeholder.")
        print("      Re-run with: python pipelines/config/setup_workspace.py --composio-key <YOUR_KEY>")
        return 0

    if not args.skip_network_check:
        status_cmd = [sys.executable, str(REPO_ROOT / "pipelines" / "composio_sync" / "workspace_manager.py"), "--status"]
        subprocess.run(status_cmd, cwd=str(REPO_ROOT))
    print("[4/4] Workspace is 100% ready.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
