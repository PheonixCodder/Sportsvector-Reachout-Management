"""Multi-Region, Multi-Sport Google Maps Academy Scraper Orchestrator.

Implements SPEC-01 (`specs/01-scraping-and-discovery.md`):
  Wraps `Services/google-maps-scraper-kit/scripts/scrape.py` and the local Docker service
  at `http://localhost:8080` to scrape Football, Cricket, Padel, Basketball, Tennis, and
  Multi-Sport Academies across Qatar, UAE, KSA, MENA, UK/Europe, Oceania, North America,
  and South Asia, saving structured outputs cleanly under `data/raw_maps/`.
"""
import argparse
import os
import subprocess
import sys
import time

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from config.settings import RAW_MAPS_DIR, SERVICES_DIR

SPORT_QUERIES = {
    "football": ["football academy", "soccer academy", "youth football club"],
    "cricket": ["cricket academy", "cricket coaching center"],
    "padel": ["padel academy", "padel club coaching", "tennis and padel academy"],
    "basketball": ["basketball academy", "youth basketball training"],
    "multisport": ["sports academy", "youth sports academy", "athletic training academy"],
}

REGION_CITIES = {
    "qatar": ["Doha, Qatar", "Lusail, Qatar", "Al Rayyan, Qatar", "Al Wakrah, Qatar"],
    "uae": ["Dubai, UAE", "Abu Dhabi, UAE", "Sharjah, UAE"],
    "ksa": ["Riyadh, Saudi Arabia", "Jeddah, Saudi Arabia", "Dammam, Saudi Arabia"],
    "uk_europe": ["London, UK", "Manchester, UK", "Madrid, Spain", "Barcelona, Spain", "Berlin, Germany"],
    "oceania": ["Sydney, Australia", "Melbourne, Australia", "Brisbane, Australia"],
    "south_asia": ["Karachi, Pakistan", "Lahore, Pakistan", "Islamabad, Pakistan"],
    "north_america": ["Dallas, TX", "Houston, TX", "Miami, FL", "Los Angeles, CA"],
}


def run_academy_scrape(region: str, sport: str, depth: int = 5, socials: bool = True, dry_run: bool = False) -> list[str]:
    scraper_script = SERVICES_DIR / "google-maps-scraper-kit" / "scripts" / "scrape.py"
    if not scraper_script.exists():
        raise FileNotFoundError(f"Scraper runner not found at {scraper_script}")

    cities = REGION_CITIES.get(region, [region])
    sports = list(SPORT_QUERIES.keys()) if sport == "all" else [sport]

    generated_files = []
    date_tag = time.strftime("%Y-%m-%d")

    for sp in sports:
        queries = SPORT_QUERIES.get(sp, [f"{sp} academy"])
        for city in cities:
            city_slug = city.lower().replace(",", "").replace(" ", "_")
            out_csv = RAW_MAPS_DIR / f"{region}_{sp}_{city_slug}_{date_tag}.csv"
            primary_query = f"{queries[0]} in {city}"
            cmd = [
                sys.executable,
                str(scraper_script),
                primary_query,
                "--city",
                city,
                "--depth",
                str(depth),
                "--output",
                str(out_csv),
            ]
            if socials:
                cmd.append("--socials")

            print(f"[Scraper] Query: '{primary_query}' -> {out_csv.name}")
            if dry_run:
                generated_files.append(str(out_csv))
                continue

            subprocess.run(cmd, check=False)
            if out_csv.exists():
                generated_files.append(str(out_csv))

    return generated_files


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Vector Academy Multi-Region Google Maps Scraper Orchestrator")
    ap.add_argument("--region", default="qatar", help="Target region key (qatar, uae, ksa, uk_europe, oceania, south_asia, north_america) or custom 'City, Country'")
    ap.add_argument("--sport", default="all", choices=["all", "football", "cricket", "padel", "basketball", "multisport"])
    ap.add_argument("--depth", type=int, default=5)
    ap.add_argument("--socials", action="store_true", default=True)
    ap.add_argument("--dry-run", action="store_true", help="Print planned scrape commands and target paths without calling :8080")
    args = ap.parse_args()

    files = run_academy_scrape(args.region, args.sport, depth=args.depth, socials=args.socials, dry_run=args.dry_run)
    print(f"[DONE] Planned/Generated {len(files)} raw academy dataset file(s) in {RAW_MAPS_DIR}")
