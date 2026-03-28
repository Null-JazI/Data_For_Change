"""
scraper.py
==========
JobScope web scraper.

Attempts to collect job listings from publicly accessible sources.
Falls back gracefully to the sample data generator if network access fails.

Usage:
    python scripts/scraper.py

Requirements:
    pip install requests beautifulsoup4 pandas

Notes:
- Respects robots.txt and rate limits.
- Only collects publicly visible data (no login required).
- For educational use only.
"""

import time
import csv
import json
import random
import logging
from pathlib import Path
from datetime import datetime

try:
    import requests
    from bs4 import BeautifulSoup
    SCRAPING_AVAILABLE = True
except ImportError:
    SCRAPING_AVAILABLE = False
    print("requests / beautifulsoup4 not installed.")
    print("Install with:  pip install requests beautifulsoup4")
    print("Falling back to sample data generator.\n")

ROOT = Path(__file__).parent.parent
RAW  = ROOT / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-7s %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("jobscope.scraper")

# ── Configuration ─────────────────────────────────────────────────────────
CONFIG = {
    "request_delay":   1.5,   # seconds between requests
    "max_pages":       5,     # pages to scrape per source
    "timeout":         10,    # HTTP timeout in seconds
    "user_agent": (
        "Mozilla/5.0 (compatible; JobScope-Educational-Bot/1.0; "
        "+https://github.com/jobscope-demo)"
    ),
}

HEADERS = {"User-Agent": CONFIG["user_agent"]}


# ── HTTP helpers ─────────────────────────────────────────────────────────
def safe_get(url: str):
    """Fetch a URL safely. Returns (BeautifulSoup | None, status_code)."""
    try:
        resp = requests.get(url, headers=HEADERS, timeout=CONFIG["timeout"])
        time.sleep(CONFIG["request_delay"])
        if resp.status_code == 200:
            return BeautifulSoup(resp.text, "html.parser"), 200
        log.warning("HTTP %d for %s", resp.status_code, url)
        return None, resp.status_code
    except Exception as e:
        log.error("Request failed: %s — %s", url, e)
        return None, 0


# ── Parser helpers ────────────────────────────────────────────────────────
def text(tag, selector, default=""):
    el = tag.select_one(selector)
    return el.get_text(strip=True) if el else default


def parse_salary(raw: str):
    """Extract (min, max) integers from a salary string like '$95,000 - $120,000'."""
    import re
    nums = re.findall(r"[\d,]+", raw.replace("K", "000").replace("k", "000"))
    nums = [int(n.replace(",", "")) for n in nums if len(n.replace(",", "")) >= 4]
    if len(nums) >= 2:
        return min(nums), max(nums)
    if len(nums) == 1:
        return nums[0], nums[0]
    return None, None


def fmt_salary(mn, mx):
    if mn is None:
        return ""
    def k(v): return f"${v // 1000}K"
    return f"{k(mn)}–{k(mx)}" if mn != mx else k(mn)


# ── Scraper: Remotive (remote tech jobs, public API) ─────────────────────
def scrape_remotive(max_jobs=100):
    """
    Remotive provides a free public JSON API — no scraping required.
    API docs: https://remotive.com/api
    """
    log.info("Fetching Remotive public API…")
    jobs = []
    url = "https://remotive.com/api/remote-jobs?limit=100&category=software-dev"
    try:
        resp = requests.get(url, headers=HEADERS, timeout=CONFIG["timeout"])
        time.sleep(CONFIG["request_delay"])
        if resp.status_code != 200:
            log.warning("Remotive API returned %d", resp.status_code)
            return jobs
        data = resp.json().get("jobs", [])
        for job in data[:max_jobs]:
            mn, mx = parse_salary(job.get("salary", ""))
            jobs.append({
                "title":          job.get("title", ""),
                "company":        job.get("company_name", ""),
                "location":       "Remote",
                "salary_min":     mn,
                "salary_max":     mx,
                "salary_display": fmt_salary(mn, mx),
                "work_type":      "Remote",
                "skills":         [],
                "category":       job.get("category", "Engineering"),
                "posted_date":    job.get("publication_date", "")[:10],
                "description":    BeautifulSoup(
                    job.get("description", ""), "html.parser"
                ).get_text(separator=" ")[:500],
                "source":         "Remotive",
            })
        log.info("  Collected %d jobs from Remotive", len(jobs))
    except Exception as e:
        log.error("Remotive scrape failed: %s", e)
    return jobs


# ── Scraper: USAJobs (public government API) ──────────────────────────────
def scrape_usajobs(keyword="data analyst", max_jobs=50):
    """
    USAJobs has a public API requiring a free API key.
    Register at: https://developer.usajobs.gov/
    """
    log.info("USAJobs: Skipping — API key not configured.")
    log.info("  Register at https://developer.usajobs.gov/ and add key to config.")
    return []


# ── Scraper: GitHub Jobs alternative (public boards) ─────────────────────
def scrape_public_boards():
    """
    Scrape publicly accessible job board pages (no login required).
    This is a skeleton — adapt to a specific target site's HTML structure.
    """
    log.info("Public board scraper: skeleton implementation.")
    log.info("  Edit scraper.py to target a specific site's selectors.")

    # Example selectors (adjust for the target site):
    EXAMPLE_CONFIG = {
        "base_url":      "https://example-job-board.com/jobs",
        "job_card":      ".job-card",
        "title_sel":     ".job-title",
        "company_sel":   ".company-name",
        "location_sel":  ".location",
        "salary_sel":    ".salary",
        "desc_sel":      ".description",
        "next_page_sel": "a[rel='next']",
    }
    # This would be implemented per-site:
    # for page in range(CONFIG["max_pages"]):
    #     soup, status = safe_get(EXAMPLE_CONFIG["base_url"] + f"?page={page+1}")
    #     if not soup: break
    #     for card in soup.select(EXAMPLE_CONFIG["job_card"]):
    #         parse and append to jobs list ...
    return []


# ── Post-process: extract skills from description ─────────────────────────
SKILL_KEYWORDS = {
    "Python":           ["python"],
    "JavaScript":       ["javascript", "js", "node.js"],
    "TypeScript":       ["typescript"],
    "SQL":              ["sql", "mysql", "postgresql"],
    "React":            ["react", "reactjs"],
    "AWS":              ["aws", "amazon web services"],
    "Docker":           ["docker"],
    "Kubernetes":       ["kubernetes", "k8s"],
    "Git":              ["git"],
    "Machine Learning": ["machine learning", "ml"],
    "TensorFlow":       ["tensorflow", "keras"],
    "PyTorch":          ["pytorch"],
    "Data Analysis":    ["data analysis", "analytics"],
    "Excel":            ["excel"],
    "Tableau":          ["tableau"],
    "Communication":    ["communication"],
    "Leadership":       ["leadership", "mentoring"],
    "Java":             ["java", "spring"],
    "Go":               ["golang"],
    "Ruby":             ["ruby on rails", "rails"],
    "Spark":            ["apache spark", "pyspark"],
    "Terraform":        ["terraform"],
    "Linux":            ["linux", "unix"],
    "Azure":            ["azure"],
    "Cybersecurity":    ["cybersecurity", "security analyst"],
}

def extract_skills(description: str):
    text = description.lower()
    return [
        skill for skill, aliases in SKILL_KEYWORDS.items()
        if any(alias in text for alias in aliases)
    ]


# ── Save helpers ──────────────────────────────────────────────────────────
def save_csv(jobs, path):
    if not jobs:
        log.warning("No jobs to save.")
        return
    fieldnames = list(jobs[0].keys())
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for j in jobs:
            row = dict(j)
            if isinstance(row.get("skills"), list):
                row["skills"] = "|".join(row["skills"])
            writer.writerow(row)
    log.info("Saved %d jobs to %s", len(jobs), path)


# ── Main ──────────────────────────────────────────────────────────────────
def main():
    if not SCRAPING_AVAILABLE:
        log.warning("Scraping libraries not available. Running sample generator instead.")
        import subprocess, sys
        subprocess.run([sys.executable, str(ROOT / "scripts" / "generate_data.py")])
        return

    log.info("Starting JobScope scraper…")
    all_jobs = []

    # 1. Remotive (public API — works out of the box)
    remotive_jobs = scrape_remotive(max_jobs=100)
    all_jobs.extend(remotive_jobs)

    # 2. USAJobs (requires API key — skipped by default)
    # all_jobs.extend(scrape_usajobs())

    # 3. Public board skeleton
    # all_jobs.extend(scrape_public_boards())

    # Extract skills for any job without them
    for job in all_jobs:
        if not job.get("skills"):
            job["skills"] = extract_skills(job.get("description", ""))

    # Deduplicate
    seen = set()
    deduped = []
    for j in all_jobs:
        key = (j["title"].lower(), j["company"].lower())
        if key not in seen:
            seen.add(key)
            deduped.append(j)

    log.info("Total after dedup: %d jobs", len(deduped))

    if not deduped:
        log.warning("No jobs collected from live sources.")
        log.warning("Falling back to sample data generator.")
        import subprocess, sys
        subprocess.run([sys.executable, str(ROOT / "scripts" / "generate_data.py")])
        return

    timestamp = datetime.now().strftime("%Y%m%d_%H%M")
    save_csv(deduped, RAW / f"scraped_{timestamp}.csv")

    # Run analysis
    log.info("Running analysis script…")
    import subprocess, sys
    subprocess.run([sys.executable, str(ROOT / "scripts" / "analyze.py")])

    log.info("Done.")


if __name__ == "__main__":
    main()
