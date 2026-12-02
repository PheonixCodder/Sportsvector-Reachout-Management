"""Centralized Repo-Scoped Configuration for Vector Academy Outreach Pipelines.

Reads `.env` and `.mcp.json` directly from the `sportsvector` repository root so
that Composio and Apollo (`https://mcp.apollo.io/mcp`) remain 100% isolated to
this repository and never leak into or read from other workspaces.
"""
import json
import os
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
ENV_PATH = REPO_ROOT / ".env"
MCP_CONFIG_PATH = REPO_ROOT / ".mcp.json"


def _load_dotenv(env_path: Path) -> None:
    """Populate `os.environ` from repo-local `.env` without overwriting set vars."""
    if not env_path.exists():
        return
    with open(env_path, "r", encoding="utf-8") as f:
        for raw_line in f:
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, val = line.partition("=")
            key = key.strip()
            val = val.strip().strip('"').strip("'")
            if key and key not in os.environ:
                os.environ[key] = val


_load_dotenv(ENV_PATH)

DATA_DIR = REPO_ROOT / "data"
CACHE_DIR = DATA_DIR / "cache"
RAW_MAPS_DIR = DATA_DIR / "raw_maps"
ENRICHED_DIR = DATA_DIR / "enriched"
VERIFIED_BATCHES_DIR = DATA_DIR / "verified_batches"

SERVICES_DIR = REPO_ROOT / "Services"
REGISTRIES_DIR = REPO_ROOT / "registries"
MEMORY_DIR = REPO_ROOT / "memory"

for _d in (CACHE_DIR, RAW_MAPS_DIR, ENRICHED_DIR, VERIFIED_BATCHES_DIR):
    _d.mkdir(parents=True, exist_ok=True)


def load_repo_mcp_config() -> dict:
    """Load the repo-local `.mcp.json` configuration."""
    if MCP_CONFIG_PATH.exists():
        with open(MCP_CONFIG_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def get_composio_config() -> tuple[str, str]:
    """Return `(composio_mcp_url, composio_api_key)` scoped strictly to this repo."""
    cfg = load_repo_mcp_config().get("mcpServers", {}).get("composio", {})
    url = cfg.get("url") or cfg.get("serverUrl") or "https://connect.composio.dev/mcp"
    headers = cfg.get("headers") or {}
    api_key = os.environ.get("VECTOR_ACADEMY_COMPOSIO_KEY") or headers.get("x-consumer-api-key") or ""
    return url, api_key


def get_apollo_mcp_url() -> str:
    """Return the repo-scoped Apollo MCP endpoint."""
    cfg = load_repo_mcp_config().get("mcpServers", {}).get("apollo", {})
    return cfg.get("url") or cfg.get("serverUrl") or "https://mcp.apollo.io/mcp"


# Local Service Endpoints (defined in Services/docker-compose.yml)
GMAPS_SCRAPER_URL = os.environ.get("GMAPS_SCRAPER_URL", "http://localhost:8080")
OPENSERP_URL = os.environ.get("OPENSERP_URL", "http://localhost:7000")
REACHER_URL = os.environ.get("REACHER_URL", "http://localhost:8081")
TRUEMAIL_URL = os.environ.get("TRUEMAIL_URL", "http://localhost:8082")
GO_VERIFIER_URL = os.environ.get("GO_VERIFIER_URL", "http://localhost:8083")

BOUNCEBAN_API_KEY = os.environ.get("BOUNCEBAN_API_KEY", "")
BOUNCEBAN_CACHE_PATH = CACHE_DIR / "bounceban_cache.json"
MX_CACHE_PATH = CACHE_DIR / "mx_gateway_cache.json"

# Standard 16-Column Master Google Sheet Schema (registries/sheets-and-docs.md)
MASTER_SHEET_COLUMNS = [
    "Name",
    "Title",
    "Company Name",
    "Email",
    "Verification Status",
    "Safe To Send",
    "Mail Gateway",
    "Sport Vertical",
    "Program Highlights",
    "Custom Pain Opener",
    "Website",
    "Phone",
    "Person Linkedin Url",
    "City & Country",
    "Rating & Reviews",
    "Apollo Status",
]
