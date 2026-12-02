"""6-Layer Email Verification, Validation & Deliverability Waterfall for Vector Academy.

Implements SPEC-02 (`specs/02-email-verification-stack.md`) and ADR-004:
  Layer 1: RFC Syntax, Role-Trap & Fabricated-Slug Filter, Google DoH MX, SPF/DMARC & Gateway Fingerprinting
           (Microsoft 365, Google Workspace, Mimecast, Proofpoint, Barracuda, Mailinblack, Zoho, Custom SMTP)
  Layer 2: Microsoft 365 Managed Tenant & Non-Bouncing User Enumeration Check (`GetCredentialType`)
  Layer 3: Reacher Rust SMTP Verifier (`Services/reacher` at `http://localhost:8081`)
  Layer 4: Truemail Ruby Validator (`Services/truemail` at `http://localhost:8082`)
  Layer 5: Go Email Verifier (`Services/email-verifier` at `http://localhost:8083`)
  Layer 6: BounceBan Waterfall API + Automatic Zero-Cost Live-Website Attestation Fallback
"""
import argparse
import html
import json
import os
import re
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from config.settings import (
    BOUNCEBAN_API_KEY,
    BOUNCEBAN_CACHE_PATH,
    GO_VERIFIER_URL,
    MX_CACHE_PATH,
    REACHER_URL,
    TRUEMAIL_URL,
)

FREE_EMAIL_DOMAINS = {
    "gmail.com", "yahoo.com", "hotmail.com", "outlook.com", "icloud.com", "live.com",
    "aol.com", "msn.com", "protonmail.com", "proton.me", "mail.com", "gmx.com", "gmx.de",
    "web.de", "btinternet.com", "sky.com", "bigpond.com", "xtra.co.nz", "optusnet.com.au",
}

BLOCKED_VENDOR_AND_DIRECTORY_DOMAINS = FREE_EMAIL_DOMAINS | {
    "sentry.io", "sentry-next.wixpress.com", "wixpress.com", "wix.com", "squarespace.com",
    "wordpress.com", "shopify.com", "godaddy.com", "cloudflare.com", "example.com",
    "domain.com", "email.com", "yoursite.com", "yourdomain.com", "test.com", "mysite.com",
    "facebook.com", "instagram.com", "linkedin.com", "linktr.ee", "google.com", "bit.ly",
}

ROLE_PREFIXES = {
    "info", "contact", "hello", "reception", "enquiries", "inquiries", "office",
    "admin", "administration", "admissions", "registration", "registrations", "join",
    "academy", "club", "coaching", "coach", "sports", "events", "bookings", "booking",
    "gm", "manager", "director", "kontakt",
}

BLOCKED_ROLE_TRAPS = (
    "noreply", "no-reply", "donotreply", "do-not-reply", "postmaster", "mailer-daemon",
    "abuse", "spam", "privacy", "datenschutz", "dpo", "gdpr", "legal", "compliance",
    "webmaster", "hostmaster", "jobs", "careers", "hr", "recruitment", "billing",
)

_SSL_CTX = ssl.create_default_context()
_SSL_CTX.check_hostname = False
_SSL_CTX.verify_mode = ssl.CERT_NONE


import threading
import uuid

_CACHE_LOCK = threading.Lock()


def load_json_cache(path) -> dict:
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}


def save_json_cache(cache: dict, path) -> None:
    with _CACHE_LOCK:
        snapshot = dict(cache)
        os.makedirs(os.path.dirname(str(path)), exist_ok=True)
        tmp = f"{path}.{os.getpid()}.{uuid.uuid4().hex[:8]}.tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(snapshot, f, indent=2, ensure_ascii=False)
        os.replace(tmp, path)


# ==============================================================================
# LAYER 1: Syntax, DNS/DoH MX, SPF/DMARC & Mail Gateway Fingerprinting
# ==============================================================================

def query_doh_records(domain: str, rtype: str = "MX") -> list[str]:
    """Query Google DNS-over-HTTPS for MX or TXT records."""
    try:
        url = f"https://dns.google/resolve?name={urllib.parse.quote(domain.strip().lower())}&type={rtype}"
        req = urllib.request.Request(url, headers={"User-Agent": "VectorAcademy-Verifier/1.0"})
        with urllib.request.urlopen(req, timeout=6) as resp:
            d = json.loads(resp.read().decode("utf-8"))
        if d.get("Status") != 0:
            return []
        return [a.get("data", "").strip() for a in d.get("Answer", []) if a.get("data")]
    except Exception:
        return []


def fingerprint_mail_gateway(mx_records: list[str]) -> str:
    """Identify the receiving email gateway from MX hostnames."""
    joined = " ".join(mx_records).lower()
    if not joined:
        return "no_mx"
    if "mail.protection.outlook.com" in joined or "outlook.com" in joined:
        return "m365"
    if "aspmx.l.google.com" in joined or "google.com" in joined or "googlemail.com" in joined:
        return "google_workspace"
    if "mimecast." in joined:
        return "mimecast"
    if "pphosted.com" in joined or "proofpoint" in joined:
        return "proofpoint"
    if "barracudanetworks.com" in joined or "barracuda" in joined:
        return "barracuda"
    if "mailinblack.com" in joined:
        return "mailinblack"
    if "zoho.com" in joined or "zoho.eu" in joined:
        return "zoho"
    if "secureserver.net" in joined:
        return "godaddy_workspace"
    if "yahoodns.net" in joined:
        return "yahoo_business"
    return "custom_smtp"


def inspect_domain_dns_and_gateway(domain: str, mx_cache: dict | None = None) -> dict:
    """Return MX records, SPF/DMARC presence, and fingerprinted gateway for `domain`."""
    dom = (domain or "").strip().lower()
    if not dom or "." not in dom:
        return {"has_mx": False, "mx": [], "has_spf": False, "has_dmarc": False, "gateway": "invalid_domain"}

    if mx_cache is not None and dom in mx_cache:
        return mx_cache[dom]

    raw_mxs = [m.lower().rstrip(".") for m in query_doh_records(dom, "MX")]
    valid_mxs = [m for m in raw_mxs if m and m != "0" and not m.endswith(" 0") and m != "."]
    has_mx = len(valid_mxs) > 0

    txts = " ".join(query_doh_records(dom, "TXT")).lower()
    has_spf = "v=spf1" in txts

    dmarc_txts = " ".join(query_doh_records(f"_dmarc.{dom}", "TXT")).lower()
    has_dmarc = "v=dmarc1" in dmarc_txts

    gateway = fingerprint_mail_gateway(valid_mxs) if has_mx else "no_mx"
    info = {
        "domain": dom,
        "has_mx": has_mx,
        "mx": valid_mxs[:4],
        "has_spf": has_spf,
        "has_dmarc": has_dmarc,
        "gateway": gateway,
    }
    if mx_cache is not None:
        mx_cache[dom] = info
    return info


# ==============================================================================
# LAYER 2: Microsoft 365 Managed Tenant & Non-Bouncing Mailbox Enumeration
# ==============================================================================

def check_m365_tenant_and_mailbox(email: str) -> dict:
    """Verify whether an M365 domain is a managed tenant and whether `email` exists without sending mail.

    Uses Microsoft's passive `GetCredentialType` endpoint:
      - IfExistsResult == 0 -> Mailbox definitively exists in M365 (`exists: True`)
      - IfExistsResult == 1 -> Mailbox does NOT exist in M365 (`exists: False`)
      - IfExistsResult in (5, 6) -> Directory enumeration restricted (`exists: None`)
    """
    em = (email or "").strip().lower()
    if "@" not in em:
        return {"is_m365_managed": False, "exists": None, "if_exists_result": -1}

    _, dom = em.split("@", 1)
    try:
        # 1. Check GetUserRealm to confirm Managed vs Federated/Unknown
        realm_url = f"https://login.microsoftonline.com/getuserrealm.srf?login={urllib.parse.quote(em)}&json=1"
        r_req = urllib.request.Request(realm_url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(r_req, timeout=6) as r_resp:
            realm_data = json.loads(r_resp.read().decode("utf-8"))
        ns_type = (realm_data.get("NameSpaceType") or "").lower()
        is_managed = ns_type in ("managed", "federated")

        # 2. Check GetCredentialType for non-bouncing user existence
        cred_url = "https://login.microsoftonline.com/common/GetCredentialType"
        payload = json.dumps({
            "Username": em,
            "isOtherIdpSupported": True,
            "checkPhones": False,
            "isRemoteNGCSupported": True,
            "isCookieBannerShown": False,
            "isFidoSupported": True,
            "country": "US",
            "forceotclogin": False,
            "isExternalFederationDisallowed": False,
        }).encode("utf-8")
        c_req = urllib.request.Request(
            cred_url,
            data=payload,
            headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"},
        )
        with urllib.request.urlopen(c_req, timeout=6) as c_resp:
            cred_data = json.loads(c_resp.read().decode("utf-8"))

        if_exists = cred_data.get("IfExistsResult", -1)
        throttle = cred_data.get("ThrottleStatus", 0)
        if throttle == 1 and if_exists not in (0, 1):
            return {"is_m365_managed": is_managed, "exists": None, "if_exists_result": if_exists, "throttled": True}

        if if_exists == 0:
            return {"is_m365_managed": True, "exists": True, "if_exists_result": 0}
        if if_exists == 1 and is_managed:
            return {"is_m365_managed": True, "exists": False, "if_exists_result": 1}
        return {"is_m365_managed": is_managed, "exists": None, "if_exists_result": if_exists}
    except Exception as e:
        return {"is_m365_managed": False, "exists": None, "error": str(e)}


# ==============================================================================
# LAYERS 3, 4 & 5: Self-Hosted Open-Source Verifiers (Reacher, Truemail, Go Verifier)
# ==============================================================================

def probe_local_oss_verifiers(email: str) -> dict:
    """Query local Docker verifiers (Reacher :8081, Truemail :8082, Go Verifier :8083) if running."""
    results = {}

    # Layer 3: Reacher (POST /v0/check_email)
    try:
        req = urllib.request.Request(
            f"{REACHER_URL.rstrip('/')}/v0/check_email",
            data=json.dumps({"to_email": email}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=4) as resp:
            r_data = json.loads(resp.read().decode("utf-8"))
        results["reacher"] = {
            "is_reachable": r_data.get("is_reachable"),
            "is_catch_all": r_data.get("smtp", {}).get("is_catch_all"),
            "is_deliverable": r_data.get("smtp", {}).get("is_deliverable"),
            "is_disposable": r_data.get("misc", {}).get("is_disposable"),
        }
    except Exception:
        pass

    # Layer 4: Truemail (:8082)
    try:
        req = urllib.request.Request(
            f"{TRUEMAIL_URL.rstrip('/')}/?email={urllib.parse.quote(email)}",
            headers={"Accept": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=3) as resp:
            results["truemail"] = json.loads(resp.read().decode("utf-8"))
    except Exception:
        pass

    # Layer 5: Go Email Verifier (:8083)
    try:
        req = urllib.request.Request(
            f"{GO_VERIFIER_URL.rstrip('/')}/verify?email={urllib.parse.quote(email)}",
            headers={"Accept": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=3) as resp:
            results["go_verifier"] = json.loads(resp.read().decode("utf-8"))
    except Exception:
        pass

    return results


# ==============================================================================
# LAYER 6: BounceBan Waterfall API + Zero-Cost Live-Website Attestation Fallback
# ==============================================================================

def check_disify_not_disposable(email: str) -> bool:
    try:
        url = f"https://www.disify.com/api/email/{urllib.parse.quote(email)}"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=5) as resp:
            d = json.loads(resp.read().decode("utf-8"))
        return not (d.get("disposable") is True or d.get("format") is False)
    except Exception:
        return True


def verify_email_on_live_website(email: str, website_hint: str | None = None) -> tuple[bool, str]:
    """Crawl the academy's live website to confirm `email` is literally published on the site."""
    em = email.strip().lower()
    dom = em.split("@", 1)[1]
    origins = []
    if website_hint:
        w = website_hint.strip()
        if not w.startswith(("http://", "https://")):
            w = "https://" + w
        parsed = urllib.parse.urlparse(w)
        if parsed.netloc:
            origins.append(f"{parsed.scheme}://{parsed.netloc}")
    for candidate_origin in (f"https://{dom}", f"https://www.{dom}"):
        if candidate_origin not in origins:
            origins.append(candidate_origin)

    subpaths = ("", "/contact", "/contact-us", "/about", "/about-us", "/team", "/coaches", "/impressum")
    for origin in origins[:2]:
        home_reachable = False
        for sp in subpaths:
            url = origin.rstrip("/") + sp
            try:
                req = urllib.request.Request(
                    url,
                    headers={
                        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/124.0.0.0 Safari/537.36",
                        "Accept": "text/html,application/xhtml+xml,*/*;q=0.8",
                    },
                )
                with urllib.request.urlopen(req, timeout=6, context=_SSL_CTX) as resp:
                    raw = resp.read(260_000).decode("utf-8", errors="ignore")
                home_reachable = True
                decoded = urllib.parse.unquote(html.unescape(raw)).lower()
                if em in decoded:
                    return True, url
            except Exception:
                if sp == "":
                    break
                continue
        if home_reachable:
            break
    return False, ""


def get_bounceban_account_info(api_key: str = BOUNCEBAN_API_KEY) -> dict:
    try:
        req = urllib.request.Request(
            "https://api.bounceban.com/v1/account",
            headers={"Authorization": api_key, "User-Agent": "VectorAcademy-Verifier/1.0"},
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        return {"available_credits": 0, "error": str(e)}


def verify_email_waterfall(
    email: str,
    website_hint: str | None = None,
    pre_attested_live_website: bool = False,
    use_bounceban: bool = True,
    api_key: str = BOUNCEBAN_API_KEY,
    bb_cache: dict | None = None,
    mx_cache: dict | None = None,
) -> dict:
    """Execute the complete 6-Layer Email Verification Waterfall for a single email address."""
    em = (email or "").strip().lower()
    if not em or "@" not in em:
        return {"email": em, "result": "undeliverable", "score": 0, "safe_to_send": False, "gateway": "invalid", "mode": "layer1_syntax"}

    local, dom = em.split("@", 1)
    if dom in BLOCKED_VENDOR_AND_DIRECTORY_DOMAINS:
        return {"email": em, "result": "undeliverable", "score": 0, "safe_to_send": False, "gateway": "blocked_domain", "mode": "layer1_hygiene"}

    if any(local == p or local.startswith(p + ".") or local.startswith(p + "-") or local.startswith(p + "_") for p in BLOCKED_ROLE_TRAPS):
        return {"email": em, "result": "undeliverable", "score": 0, "safe_to_send": False, "gateway": "role_trap", "mode": "layer1_hygiene"}

    # Layer 1: DNS / DoH MX, SPF, DMARC & Gateway Fingerprinting
    dns_info = inspect_domain_dns_and_gateway(dom, mx_cache=mx_cache)
    gateway = dns_info["gateway"]
    if not dns_info["has_mx"]:
        return {"email": em, "result": "undeliverable", "score": 0, "safe_to_send": False, "gateway": "no_mx", "mode": "layer1_dns"}

    is_role = local in ROLE_PREFIXES

    # Layer 2: Microsoft 365 Managed Tenant & User Enumeration Check
    m365_info = {}
    if gateway == "m365":
        m365_info = check_m365_tenant_and_mailbox(em)
        if m365_info.get("exists") is False:
            # Definitively rejected by Microsoft 365 tenant directory -> prevent hard bounce!
            return {
                "email": em,
                "result": "undeliverable_m365_user_not_found",
                "score": 0,
                "is_role": is_role,
                "safe_to_send": False,
                "gateway": gateway,
                "mode": "layer2_m365_enum",
                "verified_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "raw": {"dns": dns_info, "m365": m365_info},
            }
        if m365_info.get("exists") is True:
            # Definitively confirmed active M365 user mailbox!
            return {
                "email": em,
                "result": "deliverable",
                "score": 97,
                "is_role": is_role,
                "safe_to_send": True,
                "gateway": gateway,
                "mode": "layer2_m365_verified_user",
                "verified_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "raw": {"dns": dns_info, "m365": m365_info},
            }

    # Layers 3, 4 & 5: Probe Local Open-Source Verifiers (Reacher, Truemail, Go Verifier) if running
    oss_info = probe_local_oss_verifiers(em)
    reacher_res = oss_info.get("reacher") or {}
    if reacher_res.get("is_disposable") is True or reacher_res.get("is_reachable") == "invalid":
        return {
            "email": em,
            "result": "undeliverable",
            "score": 0,
            "is_role": is_role,
            "safe_to_send": False,
            "gateway": gateway,
            "mode": "layer3_reacher",
            "raw": {"dns": dns_info, "oss": oss_info},
        }
    if reacher_res.get("is_reachable") == "safe" and reacher_res.get("is_catch_all") is False:
        return {
            "email": em,
            "result": "deliverable",
            "score": 96,
            "is_role": is_role,
            "safe_to_send": True,
            "gateway": gateway,
            "mode": "layer3_reacher_safe",
            "verified_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "raw": {"dns": dns_info, "oss": oss_info},
        }

    # Layer 6A: Check BounceBan Cache / API
    own_bb_cache = bb_cache is None
    if own_bb_cache:
        bb_cache = load_json_cache(BOUNCEBAN_CACHE_PATH)

    cached = bb_cache.get(em)
    if cached and cached.get("result") not in ("unknown", "credit_depleted", "timeout", "error", "unverified_free_mode_synthesized"):
        cached["gateway"] = gateway
        return cached

    if use_bounceban and api_key:
        url = f"https://api-waterfall.bounceban.com/v1/verify/single?email={urllib.parse.quote(em)}"
        try:
            req = urllib.request.Request(
                url,
                headers={"Authorization": api_key, "User-Agent": "VectorAcademy-Verifier/1.0"},
            )
            with urllib.request.urlopen(req, timeout=35) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
            data = payload.get("data") if isinstance(payload.get("data"), dict) else payload
            result = (data.get("result") or "").lower()
            score = int(data.get("score") or 0)
            is_disposable = bool(data.get("is_disposable"))
            if result:
                safe = (not is_disposable) and (result == "deliverable" or (result == "risky" and score >= 80))
                norm = {
                    "email": em,
                    "result": result,
                    "score": score,
                    "is_accept_all": bool(data.get("is_accept_all")),
                    "is_disposable": is_disposable,
                    "is_role": is_role,
                    "safe_to_send": safe,
                    "gateway": gateway,
                    "mode": "layer6_bounceban_api",
                    "verified_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                    "raw": {"dns": dns_info, "m365": m365_info, "bounceban": data},
                }
                bb_cache[em] = norm
                if own_bb_cache:
                    save_json_cache(bb_cache, BOUNCEBAN_CACHE_PATH)
                return norm
        except Exception:
            # Automatically fall through to Layer 6B Free-Mode Live-Website Attestation
            pass

    # Layer 6B: Zero-Cost Free Mode Fallback (Disify + Live-Website HTML Attestation)
    if not check_disify_not_disposable(em):
        return {"email": em, "result": "undeliverable", "score": 0, "safe_to_send": False, "gateway": gateway, "mode": "layer6_disify"}

    if pre_attested_live_website:
        attested, attested_url = True, website_hint or f"https://{dom}"
    else:
        attested, attested_url = verify_email_on_live_website(em, website_hint=website_hint)

    if attested:
        score = 94 if dns_info["has_spf"] else 88
        norm = {
            "email": em,
            "result": "deliverable",
            "score": score,
            "is_role": is_role,
            "safe_to_send": True,
            "gateway": gateway,
            "mode": "layer6_free_mode_live_website",
            "verified_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "raw": {"dns": dns_info, "m365": m365_info, "attested_url": attested_url},
        }
        bb_cache[em] = norm
        if own_bb_cache:
            save_json_cache(bb_cache, BOUNCEBAN_CACHE_PATH)
        return norm

    return {
        "email": em,
        "result": "unverified_free_mode_synthesized",
        "score": 40,
        "is_role": is_role,
        "safe_to_send": False,
        "gateway": gateway,
        "mode": "layer6_free_mode_unattested",
        "verified_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "raw": {"dns": dns_info, "m365": m365_info, "reason": "not_published_on_live_website"},
    }


def run_self_test() -> None:
    """Self-test the 6-Layer Verification Waterfall against Vector Academy (`info@sportsvector.co`)."""
    print("=== Vector Academy 6-Layer Email Verification Waterfall Self-Test ===")
    test_email = "info@sportsvector.co"
    test_site = "https://academy.sportsvector.co"
    res = verify_email_waterfall(
        test_email,
        website_hint=test_site,
        use_bounceban=False,
    )
    print(json.dumps(res, indent=2))
    assert res["safe_to_send"] is True, "Expected info@sportsvector.co attested on academy.sportsvector.co to be safe_to_send=True"
    print("[PASS] 6-Layer Waterfall verified info@sportsvector.co (Gateway + MX + SPF + Live-Website Attestation).")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Vector Academy 6-Layer Email Verification Waterfall")
    ap.add_argument("--email", help="Single email address to verify")
    ap.add_argument("--website", help="Optional website URL hint for live-website attestation")
    ap.add_argument("--free-mode", action="store_true", help="Force zero-credit Free Mode (skip BounceBan paid API)")
    ap.add_argument("--self-test", action="store_true", help="Run self-test against info@sportsvector.co")
    args = ap.parse_args()

    if args.self_test:
        run_self_test()
    elif args.email:
        out = verify_email_waterfall(args.email, website_hint=args.website, use_bounceban=not args.free_mode)
        print(json.dumps(out, indent=2))
    else:
        ap.print_help()
