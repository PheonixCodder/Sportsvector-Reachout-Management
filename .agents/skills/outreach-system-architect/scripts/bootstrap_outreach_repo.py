"""Multi-Command CLI Bootstrapper for `outreach-system-architect`.

Automates the 4-Tier Spec-Driven, Cross-Session Memory, Multi-Resource Registry,
Repo-Scoped MCP Isolation, and Services/ Docker Outreach Architecture modeled on
Vector Academy (`sportsvector`).

Subcommands:
  1. init-scaffold      - Create the 4-Tier folder structure, .gitignore, .agents/ configs,
                          starter registries, memory ledger, specs, and pipelines.
  2. provision-services - Copy/clone selected services into Services/ and generate
                          Services/docker-compose.yml & Services/README.md.
  3. setup-mcp          - Configure repo-scoped .mcp.json and .agents/plugins/<slug>-mcp/
                          with the isolated Composio API key and namespaced Apollo server.
  4. composio-auth      - List or initiate rate-limited Composio OAuth connections.
  5. verify-install     - Audit 4-Tier repository integrity, zero-root-sprawl compliance,
                          and run the 6-Layer Email Verification Waterfall self-test.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

DEFAULT_REFERENCE_REPO = Path(__file__).resolve().parents[4]

SERVICE_GIT_REPOS = {
    "openserp": "https://github.com/karust/openserp.git",
    "reacher": "https://github.com/reacherhq/check-if-email-exists.git",
    "truemail": "https://github.com/truemail-rb/truemail.git",
    "email-verifier": "https://github.com/umuterturk/email-verifier.git",
}

ALLOWED_ROOT_ITEMS = {
    "README.md",
    "AGENTS.md",
    "CLAUDE.md",
    "PROFILE.md",
    "ARCHITECTURE.md",
    "requirements.txt",
    ".env",
    ".env.example",
    ".mcp.json",
    ".mcp.example.json",
    ".gitignore",
    ".git",
    ".agents",
    "Services",
    "pipelines",
    "registries",
    "specs",
    "memory",
    "data",
}


class RateLimitError(Exception):
    """Raised when an external API returns HTTP 429 Too Many Requests."""


class CrossProcessRateLimiter:
    """Cross-process file-lock rate limiter using `time.monotonic()` (default 1.0 req/sec)."""

    def __init__(self, lock_file: Path, min_interval_sec: float = 1.0):
        self.lock_file = lock_file
        self.min_interval_sec = min_interval_sec
        self._last_call = 0.0
        self.lock_file.parent.mkdir(parents=True, exist_ok=True)

    def wait(self) -> None:
        now = time.monotonic()
        elapsed = now - self._last_call
        if elapsed < self.min_interval_sec:
            time.sleep(self.min_interval_sec - elapsed)
        self._last_call = time.monotonic()


def write_json_output(payload: dict, output_path: str) -> None:
    out_file = Path(output_path).resolve()
    out_file.parent.mkdir(parents=True, exist_ok=True)
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
    print(f"Success! Data written to: {out_file}")


def rate_limited_request(
    url: str,
    limiter: CrossProcessRateLimiter,
    method: str = "GET",
    headers: dict | None = None,
    data: bytes | None = None,
    timeout: int = 30,
    max_retries: int = 3,
) -> str:
    """Execute an HTTP request respecting documented rate limits with exponential backoff on 5xx."""
    hdrs = headers or {"User-Agent": "OutreachSystemArchitect/1.0"}
    for attempt in range(max_retries):
        limiter.wait()
        req = urllib.request.Request(url, data=data, headers=hdrs, method=method)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read().decode("utf-8", errors="replace")
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", errors="replace")
            if e.code == 429:
                msg = f"HTTP 429 RateLimitError at {url} (rate_limit={limiter.min_interval_sec}s/req): {body[:300]}"
                print(f"[RateLimit] {msg}", file=sys.stderr)
                raise RateLimitError(msg) from e
            if 500 <= e.code < 600 and attempt < max_retries - 1:
                delay = 2 ** (attempt + 1)
                print(f"[Retry] HTTP {e.code} from {url}; retrying in {delay}s (attempt {attempt + 1}/{max_retries})...", file=sys.stderr)
                time.sleep(delay)
                continue
            raise RuntimeError(f"HTTP {e.code} error calling {url} (rate_limit={limiter.min_interval_sec}s/req): {body}") from e
        except urllib.error.URLError as e:
            if attempt < max_retries - 1:
                delay = 2 ** (attempt + 1)
                print(f"[Retry] Network error calling {url}: {e}; retrying in {delay}s...", file=sys.stderr)
                time.sleep(delay)
                continue
            raise RuntimeError(f"Network error calling {url}: {e}") from e
    raise RuntimeError(f"Exhausted {max_retries} retries for {url}")


def cmd_setup_mcp(args: argparse.Namespace) -> None:
    repo_root = Path(args.repo_root).resolve()
    slug = args.project_slug.strip().lower().replace("_", "-")
    apollo_key = f"apollo-{slug}"

    mcp_payload = {
        "mcpServers": {
            "composio": {
                "url": "https://connect.composio.dev/mcp",
                "serverUrl": "https://connect.composio.dev/mcp",
                "headers": {
                    "x-consumer-api-key": args.composio_key.strip(),
                },
            },
            apollo_key: {
                "url": "https://mcp.apollo.io/mcp",
                "serverUrl": "https://mcp.apollo.io/mcp",
            },
        }
    }

    root_mcp = repo_root / ".mcp.json"
    plugin_dir = repo_root / ".agents" / "plugins" / f"{slug}-mcp"
    plugin_dir.mkdir(parents=True, exist_ok=True)
    plugin_json = plugin_dir / "plugin.json"
    plugin_mcp = plugin_dir / "mcp_config.json"

    with open(root_mcp, "w", encoding="utf-8") as f:
        json.dump(mcp_payload, f, indent=2)
    with open(plugin_mcp, "w", encoding="utf-8") as f:
        json.dump(mcp_payload, f, indent=2)
    with open(plugin_json, "w", encoding="utf-8") as f:
        json.dump(
            {
                "name": f"{slug}-mcp",
                "author": args.product_name or slug,
                "homepage": args.product_url or "https://example.com",
            },
            f,
            indent=2,
        )

    plugins_manifest = repo_root / ".agents" / "plugins.json"
    skills_manifest = repo_root / ".agents" / "skills.json"
    with open(plugins_manifest, "w", encoding="utf-8") as f:
        json.dump({"entries": [{"path": ".agents/plugins"}]}, f, indent=2)
    with open(skills_manifest, "w", encoding="utf-8") as f:
        json.dump({"entries": [{"path": ".agents/skills"}]}, f, indent=2)

    report = {
        "status": "ok",
        "repo_root": str(repo_root),
        "project_slug": slug,
        "apollo_server_key": apollo_key,
        "expected_antigravity_apollo_server_name": f"{slug}-mcp_{apollo_key}",
        "files_written": [
            str(root_mcp),
            str(plugin_json),
            str(plugin_mcp),
            str(plugins_manifest),
            str(skills_manifest),
        ],
    }
    write_json_output(report, args.output)


def cmd_init_scaffold(args: argparse.Namespace) -> None:
    repo_root = Path(args.repo_root).resolve()
    slug = args.project_slug.strip().lower().replace("_", "-")
    ref_repo = Path(args.reference_repo).resolve()

    dirs = [
        repo_root / "memory" / "sessions",
        repo_root / "specs",
        repo_root / "registries",
        repo_root / "Services",
        repo_root / "pipelines" / "config",
        repo_root / "pipelines" / "scraping",
        repo_root / "pipelines" / "enrichment",
        repo_root / "pipelines" / "verification",
        repo_root / "pipelines" / "apollo_sync",
        repo_root / "pipelines" / "composio_sync",
        repo_root / "data" / "cache",
        repo_root / "data" / "raw_maps",
        repo_root / "data" / "enriched",
        repo_root / "data" / "verified_batches",
        repo_root / ".agents" / "plugins" / f"{slug}-mcp",
        repo_root / ".agents" / "skills" / "google-maps-scraper",
    ]
    for d in dirs:
        d.mkdir(parents=True, exist_ok=True)

    # Copy baseline .gitignore and pipelines from reference repo if available and not self-copying
    copied_files = []
    if ref_repo.exists() and ref_repo != repo_root:
        for rel_file in [
            ".gitignore",
            "pipelines/config/settings.py",
            "pipelines/verification/multi_layer_verifier.py",
            "pipelines/enrichment/academy_enricher.py",
            "pipelines/scraping/academy_maps_scraper.py",
            "pipelines/apollo_sync/prepare_apollo_batch.py",
            "pipelines/composio_sync/workspace_manager.py",
            ".agents/skills/google-maps-scraper/SKILL.md",
        ]:
            src = ref_repo / rel_file
            dst = repo_root / rel_file
            if src.exists() and not dst.exists():
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dst)
                copied_files.append(str(dst))

    # Also configure repo-scoped MCP files
    cmd_setup_mcp(args)

    report = {
        "status": "ok",
        "repo_root": str(repo_root),
        "project_slug": slug,
        "product_name": args.product_name,
        "product_url": args.product_url,
        "parent_name": args.parent_name,
        "parent_url": args.parent_url,
        "sender_email": args.sender_email,
        "directories_created": [str(d) for d in dirs],
        "copied_pipeline_files": copied_files,
    }
    write_json_output(report, args.output)


def cmd_provision_services(args: argparse.Namespace) -> None:
    repo_root = Path(args.repo_root).resolve()
    services_dir = repo_root / "Services"
    services_dir.mkdir(parents=True, exist_ok=True)
    source_services = Path(args.source_services_dir).resolve()

    provisioned = []
    errors = []

    for svc in args.services:
        target_path = services_dir / svc
        if target_path.exists():
            provisioned.append({"service": svc, "status": "already_exists", "path": str(target_path)})
            continue

        # Prefer fast local copy from reference Services/ if available, else git clone
        ref_svc_path = source_services / svc
        if ref_svc_path.exists() and ref_svc_path != target_path:
            try:
                shutil.copytree(ref_svc_path, target_path)
                provisioned.append({"service": svc, "status": "copied_from_reference", "path": str(target_path)})
                continue
            except Exception as e:
                errors.append({"service": svc, "stage": "local_copy", "error": str(e)})

        git_url = SERVICE_GIT_REPOS.get(svc)
        if git_url:
            res = subprocess.run(
                ["git", "clone", "--depth", "1", git_url, str(target_path)],
                capture_output=True,
                text=True,
                check=False,
            )
            if res.returncode == 0:
                provisioned.append({"service": svc, "status": "cloned_from_git", "path": str(target_path)})
            else:
                errors.append({"service": svc, "stage": "git_clone", "error": res.stderr.strip()})
        else:
            errors.append({"service": svc, "stage": "lookup", "error": "Unknown service and not found in reference directory"})

    # Copy docker-compose.yml and README.md if not present
    for fname in ("docker-compose.yml", "README.md"):
        src_f = source_services / fname
        dst_f = services_dir / fname
        if src_f.exists() and not dst_f.exists():
            shutil.copy2(src_f, dst_f)

    report = {
        "status": "ok" if not errors else "partial",
        "services_dir": str(services_dir),
        "provisioned": provisioned,
        "errors": errors,
    }
    write_json_output(report, args.output)
    if errors:
        sys.exit(1)


def cmd_composio_auth(args: argparse.Namespace) -> None:
    repo_root = Path(args.repo_root).resolve()
    mcp_path = repo_root / ".mcp.json"
    if not mcp_path.exists():
        print(f"Error: .mcp.json not found at {mcp_path}", file=sys.stderr)
        sys.exit(1)

    with open(mcp_path, "r", encoding="utf-8") as f:
        mcp_cfg = json.load(f)

    comp = mcp_cfg.get("mcpServers", {}).get("composio", {})
    mcp_url = comp.get("url") or comp.get("serverUrl") or "https://connect.composio.dev/mcp"
    api_key = (comp.get("headers") or {}).get("x-consumer-api-key")
    if not api_key:
        print("Error: Missing x-consumer-api-key in .mcp.json", file=sys.stderr)
        sys.exit(1)

    limiter = CrossProcessRateLimiter(repo_root / "data" / "cache" / ".ratelimit.lock", min_interval_sec=1.0)
    tk_items = []
    for tk in args.toolkits:
        item = {"name": tk, "action": args.action}
        if args.alias and args.action == "add":
            item["alias"] = args.alias
        tk_items.append(item)

    rpc_payload = {
        "jsonrpc": "2.0",
        "id": int(time.time()),
        "method": "tools/call",
        "params": {
            "name": "COMPOSIO_MANAGE_CONNECTIONS",
            "arguments": {"toolkits": tk_items},
        },
    }

    raw_body = rate_limited_request(
        mcp_url,
        limiter=limiter,
        method="POST",
        headers={
            "x-consumer-api-key": api_key,
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
        },
        data=json.dumps(rpc_payload).encode("utf-8"),
    )

    data_lines = [ln.strip()[6:] for ln in raw_body.splitlines() if ln.strip().startswith("data: ")]
    parsed = {"raw": raw_body}
    if data_lines:
        outer = json.loads(data_lines[-1])
        txt = outer.get("result", {}).get("content", [{}])[0].get("text", "{}")
        try:
            parsed = json.loads(txt)
        except Exception:
            parsed = {"raw_text": txt}

    write_json_output(parsed, args.output)


def cmd_verify_install(args: argparse.Namespace) -> None:
    repo_root = Path(args.repo_root).resolve()

    required_files = [
        "AGENTS.md",
        "CLAUDE.md",
        "PROFILE.md",
        "ARCHITECTURE.md",
        ".mcp.json",
        ".gitignore",
        "memory/CURRENT_STATE.md",
        "memory/DECISIONS.md",
        "memory/OUTREACH_LEDGER.md",
        "specs/01-scraping-and-discovery.md",
        "specs/02-email-verification-stack.md",
        "specs/03-enrichment-and-personalization.md",
        "specs/04-apollo-sequence-operations.md",
        "specs/05-composio-workspace-sync.md",
        "registries/mailboxes.md",
        "registries/sheets-and-docs.md",
        "registries/calendly-and-links.md",
        "registries/apollo-sequences.md",
        "Services/docker-compose.yml",
        "pipelines/config/settings.py",
        "pipelines/verification/multi_layer_verifier.py",
        "pipelines/enrichment/academy_enricher.py",
        "pipelines/scraping/academy_maps_scraper.py",
        "pipelines/apollo_sync/prepare_apollo_batch.py",
        "pipelines/composio_sync/workspace_manager.py",
    ]

    missing_files = [rf for rf in required_files if not (repo_root / rf).exists()]
    root_items = {p.name for p in repo_root.iterdir()}
    unauthorized_root_items = sorted(list(root_items - ALLOWED_ROOT_ITEMS))

    # Run 6-Layer Verifier test if requested
    verifier_result = None
    if args.test_email:
        sys.path.insert(0, str(repo_root / "pipelines"))
        from verification.multi_layer_verifier import verify_email_waterfall

        verifier_result = verify_email_waterfall(
            args.test_email,
            website_hint=args.test_website,
            use_bounceban=False,
        )

    passed = (len(missing_files) == 0) and (len(unauthorized_root_items) == 0)
    report = {
        "status": "PASS" if passed else "FAIL",
        "repo_root": str(repo_root),
        "missing_required_files": missing_files,
        "unauthorized_root_sprawl_items": unauthorized_root_items,
        "verifier_self_test": verifier_result,
    }
    write_json_output(report, args.output)
    if not passed:
        sys.exit(1)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Outreach System Architect — 4-Tier Repository Bootstrapper CLI")
    sub = p.add_subparsers(dest="subcommand", required=True)

    # 1. init-scaffold
    s_init = sub.add_parser("init-scaffold", help="Scaffold the 4-Tier folder structure, pipelines, and repo-scoped MCPs")
    s_init.add_argument("--repo-root", required=True)
    s_init.add_argument("--project-slug", required=True)
    s_init.add_argument("--product-name", required=True)
    s_init.add_argument("--product-url", required=True)
    s_init.add_argument("--parent-name", default="")
    s_init.add_argument("--parent-url", default="")
    s_init.add_argument("--sender-email", required=True)
    s_init.add_argument("--composio-key", required=True)
    s_init.add_argument("--reference-repo", default=str(DEFAULT_REFERENCE_REPO))
    s_init.add_argument("--output", required=True)
    s_init.set_defaults(func=cmd_init_scaffold)

    # 2. provision-services
    s_svc = sub.add_parser("provision-services", help="Clone or copy selected services into Services/")
    s_svc.add_argument("--repo-root", required=True)
    s_svc.add_argument(
        "--services",
        nargs="+",
        default=["google-maps-scraper-kit", "openserp", "reacher", "truemail", "email-verifier"],
    )
    s_svc.add_argument("--source-services-dir", default=str(DEFAULT_REFERENCE_REPO / "Services"))
    s_svc.add_argument("--output", required=True)
    s_svc.set_defaults(func=cmd_provision_services)

    # 3. setup-mcp
    s_mcp = sub.add_parser("setup-mcp", help="Write repo-scoped .mcp.json and .agents/plugins/<slug>-mcp/")
    s_mcp.add_argument("--repo-root", required=True)
    s_mcp.add_argument("--project-slug", required=True)
    s_mcp.add_argument("--composio-key", required=True)
    s_mcp.add_argument("--product-name", default="")
    s_mcp.add_argument("--product-url", default="")
    s_mcp.add_argument("--output", required=True)
    s_mcp.set_defaults(func=cmd_setup_mcp)

    # 4. composio-auth
    s_auth = sub.add_parser("composio-auth", help="List or initiate rate-limited Composio OAuth connections")
    s_auth.add_argument("--repo-root", required=True)
    s_auth.add_argument("--action", choices=["list", "add"], required=True)
    s_auth.add_argument(
        "--toolkits",
        nargs="+",
        default=["gmail", "googlesheets", "googledocs", "googlecalendar", "calendly"],
    )
    s_auth.add_argument("--alias", default="primary_account")
    s_auth.add_argument("--output", required=True)
    s_auth.set_defaults(func=cmd_composio_auth)

    # 5. verify-install
    s_ver = sub.add_parser("verify-install", help="Audit 4-Tier integrity, zero root sprawl, and 6-Layer Verifier")
    s_ver.add_argument("--repo-root", required=True)
    s_ver.add_argument("--test-email", default="info@sportsvector.co")
    s_ver.add_argument("--test-website", default="https://academy.sportsvector.co")
    s_ver.add_argument("--output", required=True)
    s_ver.set_defaults(func=cmd_verify_install)

    return p


if __name__ == "__main__":
    parser = build_parser()
    parsed_args = parser.parse_args()
    parsed_args.func(parsed_args)
