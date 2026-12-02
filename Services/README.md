# Services Directory — Vector Academy External Engines & Docker Stack (`Services/`)

> **Tier 4A Infrastructure Directory:** This folder houses all cloned external repositories and the unified `docker-compose.yml` used by Vector Academy's scraping, SERP discovery, and multi-layer email verification pipelines.

---

## 1. Installed Repositories & Port Map

| Service Directory | Upstream Repository | Local Port | Role in Vector Academy Pipeline |
| :--- | :--- | :---: | :--- |
| `Services/google-maps-scraper-kit/` | `gosom/google-maps-scraper` + local Python CLI kit | `http://localhost:8080` | Scrapes sports academies & clubs across target cities/coordinates (extracts Name, Address, Phone, Website, Direct Emails, Rating, Review Count, Categories, Socials). |
| `Services/openserp/` | `https://github.com/karust/openserp.git` | `http://localhost:7000` | Multi-engine SERP scraper (Google, Bing, DuckDuckGo) used for LinkedIn X-Ray searches (`site:linkedin.com/in/`) and finding academy decision-makers without paid search APIs. |
| `Services/reacher/` | `https://github.com/reacherhq/check-if-email-exists.git` | `http://localhost:8081` | Layer 3 Rust-based deep SMTP, catch-all, disposable, role-account, and mailbox reachability verifier. |
| `Services/truemail/` | `https://github.com/truemail-rb/truemail.git` | `http://localhost:8082` | Layer 4 Ruby configurable email validator (Regex, MX, MX-blacklist, and SMTP `RCPT TO` verification). |
| `Services/email-verifier/` | `https://github.com/umuterturk/email-verifier.git` | `http://localhost:8083` | Layer 5 Go library for syntax, DNS/MX, disposable domain, catch-all detection, and SMTP probing. |
| `Services/humanizer/` | `https://github.com/blader/humanizer.git` | Local Skill (`.agents/skills/humanizer/SKILL.md`) | Strips 26 AI-writing tells from outbound sequence copy and follow-up replies so outreach reads naturally like a human founder wrote it. |
| `Services/email-marketing-bible/` | `https://github.com/CosmoBlk/email-marketing-bible.git` | Local Skill (`.agents/skills/email-marketing-bible/`) | End-to-end email marketing & cold outbound operating manual (`cold-email.md`, `copy.md`, `deliverability.md`, `thresholds.md`, `compliance.md`, `agent-ops.md`) enforcing send-safety gates, 50–125 word cold copy, anti-slop linting, and deliverability thresholds. |

---

## 2. Managing the Services

### Start Core Scraping & Discovery Services (`:8080` and `:7000`)
```powershell
docker compose -f Services/docker-compose.yml up -d google-maps-scraper openserp
```

### Start All Services Including Self-Hosted SMTP Verifiers
```powershell
docker compose -f Services/docker-compose.yml --profile verifiers up -d
```

### Health Check
```powershell
curl.exe -s http://localhost:8080/api/v1/jobs
curl.exe -s "http://localhost:7000/mega/search?text=Doha+football+academy&lang=EN"
```
