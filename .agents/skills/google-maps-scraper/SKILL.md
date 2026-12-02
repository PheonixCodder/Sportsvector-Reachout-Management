---
name: google-maps-scraper
description: Scrape Google Maps sports academy and business listings (academy name, address, phone number, email, website, ratings, review counts, categories, and optional socials) using the local Services/google-maps-scraper-kit service at http://localhost:8080.
---

# Google Maps Scraper Skill — Vector Academy (`sportsvector`)

This repo-scoped skill runs and controls the local Google Maps Scraper engine inside `Services/google-maps-scraper-kit` to extract structured sports academy and club leads from Google Maps.

## Service Endpoints & Paths (Relative to Repository Root)
- **Local Service URL:** `http://localhost:8080`
- **OpenAPI / Swagger Docs:** `http://localhost:8080/api/docs`
- **Kit Location:** `Services/google-maps-scraper-kit`
- **CLI Runner Script:** `Services/google-maps-scraper-kit/scripts/scrape.py`
- **Batch Academy Orchestrator:** `pipelines/scraping/academy_maps_scraper.py`

## 1. Verifying & Starting the Service

```bash
curl -s http://localhost:8080/api/v1/jobs
```

If connection is refused, bring up the container from the repository root:
```bash
docker compose -f Services/docker-compose.yml up -d google-maps-scraper
```

## 2. Scraping Sports Academies

### A. Via the Vector Academy Multi-Region Orchestrator (Recommended)
```bash
python pipelines/scraping/academy_maps_scraper.py --region qatar --sport football --depth 5 --socials
```

### B. Via the Direct Kit Runner Script
```bash
python Services/google-maps-scraper-kit/scripts/scrape.py "football academy in Doha Qatar" --city "Doha, Qatar" --socials --depth 5
```

## 3. Output Standards
All raw Google Maps outputs in this repository MUST be saved under `data/raw_maps/` (never dumped in the workspace root) and logged in `memory/OUTREACH_LEDGER.md`.
