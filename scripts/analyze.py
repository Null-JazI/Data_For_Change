"""
analyze.py
==========
Reads cleaned job data and produces all JSON/JS outputs consumed by the website.

Usage:
    python scripts/analyze.py

Reads:
    data/processed/jobs_cleaned.json  (or raw CSVs in data/raw/)

Writes:
    data/processed/dashboard_stats.json
    site/js/data.js   ← the file the frontend loads directly

Requirements:
    pip install pandas
"""

import json
import csv
import re
import os
from pathlib import Path
from datetime import datetime
from collections import Counter, defaultdict

ROOT  = Path(__file__).parent.parent
PROC  = ROOT / "data" / "processed"
RAW   = ROOT / "data" / "raw"
SITE_JS = ROOT / "site" / "js"
PROC.mkdir(parents=True, exist_ok=True)

# ── Skill extraction dictionary ───────────────────────────────────────────
SKILL_KEYWORDS = {
    "Python":             ["python"],
    "Java":               ["java", "spring boot", "jvm"],
    "JavaScript":         ["javascript", " js ", "node.js", "nodejs"],
    "TypeScript":         ["typescript"],
    "React":              ["react", "reactjs"],
    "SQL":                ["sql", "mysql", "postgresql", "sqlite"],
    "AWS":                ["aws", "amazon web services", "ec2", "s3", "lambda"],
    "Docker":             ["docker", "container"],
    "Kubernetes":         ["kubernetes", "k8s", "helm"],
    "Git":                ["git", "github", "gitlab"],
    "Machine Learning":   ["machine learning", "ml model", "scikit", "sklearn"],
    "TensorFlow":         ["tensorflow", "keras"],
    "PyTorch":            ["pytorch"],
    "Data Analysis":      ["data analysis", "data analytics", "analytical skills"],
    "Excel":              ["excel", "spreadsheet", "vlookup"],
    "Tableau":            ["tableau"],
    "Power BI":           ["power bi", "powerbi"],
    "Communication":      ["communication", "verbal", "written communication"],
    "Leadership":         ["leadership", "team lead", "mentoring"],
    "C++":                ["c++", "cpp"],
    "Go":                 ["golang", " go "],
    "Ruby":               ["ruby", "rails"],
    "Spark":              ["apache spark", "pyspark"],
    "Kafka":              ["kafka"],
    "Redis":              ["redis"],
    "Terraform":          ["terraform"],
    "CI/CD":              ["ci/cd", "continuous integration", "github actions", "jenkins"],
    "Linux":              ["linux", "unix", "bash"],
    "Azure":              ["azure"],
    "Statistics":         ["statistics", "statistical"],
    "Figma":              ["figma", "sketch"],
    "Cybersecurity":      ["cybersecurity", "security analyst", "infosec"],
    "SIEM":               ["siem", "splunk"],
    "NLP":                ["nlp", "natural language"],
    "R":                  [" r ", "rstudio", "tidyverse"],
}

# Title normalization map
TITLE_NORM = {
    "sr. software engineer":   "Senior Software Engineer",
    "software dev":            "Software Engineer",
    "swe":                     "Software Engineer",
    "fullstack developer":     "Full Stack Developer",
    "full-stack developer":    "Full Stack Developer",
    "data eng":                "Data Engineer",
    "ml engineer":             "Machine Learning Engineer",
    "devops":                  "DevOps Engineer",
    "site reliability engineer":"DevOps Engineer",
    "sre":                     "DevOps Engineer",
    "ux/ui designer":          "UX Designer",
    "ui designer":             "UX Designer",
    "product owner":           "Product Manager",
}

# Location normalization map
LOCATION_NORM = {
    "nyc":                     "New York, NY",
    "new york city":           "New York, NY",
    "new york":                "New York, NY",
    "sf":                      "San Francisco, CA",
    "san francisco":           "San Francisco, CA",
    "seattle":                 "Seattle, WA",
    "los angeles":             "Los Angeles, CA",
    "la":                      "Los Angeles, CA",
    "chicago":                 "Chicago, IL",
    "boston":                  "Boston, MA",
    "austin":                  "Austin, TX",
    "denver":                  "Denver, CO",
    "atlanta":                 "Atlanta, GA",
    "work from home":          "Remote",
    "wfh":                     "Remote",
    "fully remote":            "Remote",
    "100% remote":             "Remote",
}


# ── Utilities ─────────────────────────────────────────────────────────────

def normalize_title(title: str) -> str:
    key = title.lower().strip()
    return TITLE_NORM.get(key, title.strip().title())


def normalize_location(loc: str) -> str:
    key = loc.lower().strip()
    for pattern, norm in LOCATION_NORM.items():
        if pattern in key:
            return norm
    return loc.strip()


def parse_salary(raw):
    if not raw:
        return None, None
    nums = re.findall(r"[\d,]+", str(raw).replace("K", "000").replace("k", "000"))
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


def extract_skills(description: str):
    if not description:
        return []
    text = description.lower()
    return [s for s, aliases in SKILL_KEYWORDS.items() if any(a in text for a in aliases)]


def load_jobs():
    """Load from processed JSON if available, else from raw CSV."""
    json_path = PROC / "jobs_cleaned.json"
    if json_path.exists():
        with open(json_path, encoding="utf-8") as f:
            data = json.load(f)
        print(f"  Loaded {len(data)} jobs from {json_path.name}")
        return data

    # Try raw CSVs
    csvs = list(RAW.glob("*.csv"))
    if not csvs:
        print("  No data found. Run generate_data.py first.")
        return []

    jobs = []
    for csv_path in csvs:
        with open(csv_path, encoding="utf-8") as f:
            for row in csv.DictReader(f):
                skills = row.get("skills", "")
                if isinstance(skills, str) and "|" in skills:
                    skills = skills.split("|")
                elif not skills:
                    skills = extract_skills(row.get("description", ""))
                else:
                    skills = [skills]

                mn, mx = parse_salary(row.get("salary_min") or row.get("salary"))
                jobs.append({
                    "id":           int(row.get("id", 0)) or len(jobs) + 1,
                    "title":        normalize_title(row.get("title", "")),
                    "company":      row.get("company", "").strip(),
                    "location":     normalize_location(row.get("location", "")),
                    "salary_min":   mn,
                    "salary_max":   mx,
                    "salary_display": fmt_salary(mn, mx),
                    "work_type":    row.get("work_type", "Full-time"),
                    "skills":       skills,
                    "category":     row.get("category", "Engineering"),
                    "posted_date":  row.get("posted_date", ""),
                    "description":  row.get("description", "")[:500],
                    "source":       row.get("source", ""),
                })
    print(f"  Loaded {len(jobs)} jobs from {len(csvs)} CSV file(s).")
    return jobs


def compute_stats(jobs):
    title_ctr = Counter(j["title"] for j in jobs)
    skill_ctr = Counter(s for j in jobs for s in (j["skills"] or []))
    loc_ctr   = Counter(j["location"] for j in jobs)

    salaries  = [(j["salary_min"] + j["salary_max"]) / 2
                 for j in jobs if j.get("salary_min") and j.get("salary_max")]
    avg_sal   = int(sum(salaries) / len(salaries)) if salaries else 0
    med_sal   = int(sorted(salaries)[len(salaries) // 2]) if salaries else 0

    buckets = [
        ("<$60K",       0,      60000),
        ("$60K–$80K",   60000,  80000),
        ("$80K–$100K",  80000,  100000),
        ("$100K–$120K", 100000, 120000),
        ("$120K–$150K", 120000, 150000),
        ("$150K–$180K", 150000, 180000),
        ("$180K–$220K", 180000, 220000),
        (">$220K",      220000, 9999999),
    ]
    salary_dist = [
        {"range": lbl, "count": sum(
            1 for j in jobs if j.get("salary_min") and lo <= j["salary_min"] < hi
        )}
        for lbl, lo, hi in buckets
    ]

    # Weekly posting trend
    week_counts = defaultdict(int)
    for j in jobs:
        if j.get("posted_date"):
            try:
                d = datetime.strptime(j["posted_date"][:10], "%Y-%m-%d")
                wk = ((d.day - 1) // 7) + 1
                label = d.strftime(f"%b W{wk}")
                week_counts[label] += 1
            except ValueError:
                pass

    # Sort week labels chronologically (approximate)
    month_order = {"Jan":1,"Feb":2,"Mar":3,"Apr":4,"May":5,"Jun":6,
                   "Jul":7,"Aug":8,"Sep":9,"Oct":10,"Nov":11,"Dec":12}
    def week_sort_key(wl):
        parts = wl.split()
        return (month_order.get(parts[0], 0), int(parts[1][1:])) if len(parts)==2 else (0,0)
    sorted_weeks = sorted(week_counts.keys(), key=week_sort_key)[-12:]
    trends = [{"week": w, "count": week_counts[w]} for w in sorted_weeks]

    return {
        "total_jobs":           len(jobs),
        "unique_companies":     len(set(j["company"] for j in jobs)),
        "unique_locations":     len(set(j["location"] for j in jobs)),
        "avg_salary":           avg_sal,
        "median_salary":        med_sal,
        "most_common_role":     title_ctr.most_common(1)[0][0] if title_ctr else "",
        "most_requested_skill": skill_ctr.most_common(1)[0][0] if skill_ctr else "",
        "top_hiring_location":  loc_ctr.most_common(1)[0][0] if loc_ctr else "",
        "last_updated":         datetime.today().strftime("%Y-%m-%d"),
        "top_job_titles":       [{"title": t, "count": c} for t, c in title_ctr.most_common(12)],
        "top_skills":           [{"skill": s, "count": c} for s, c in skill_ctr.most_common(18)],
        "top_locations":        [{"location": l, "count": c} for l, c in loc_ctr.most_common(10)],
        "salary_distribution":  salary_dist,
        "posting_trends":       trends,
    }


def write_json(data, path):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"  Wrote {path}")


def write_data_js(jobs, stats, path):
    """
    Writes site/js/data.js — the JS file the frontend loads.
    Uses const declarations so the site works with file:// protocol.
    """
    # Sample at most 80 jobs for the JS file (keep file size reasonable)
    import random as rnd
    sample = jobs[:80] if len(jobs) > 80 else jobs

    logo_colors = (
        "const LOGO_COLORS = {\n"
        "  G:'#4285F4',A:'#FF9900',M:'#00A8E0',F:'#1877F2',\n"
        "  N:'#E50914',S:'#635BFF',U:'#000000',I:'#1DB954',\n"
        "  T:'#E31937',D:'#FF3008',P:'#00A1C9',O:'#F80000',\n"
        "  C:'#0047CC',L:'#0077B5',B:'#5865F2',J:'#003087',\n"
        "  R:'#CC0000',E:'#00758F',K:'#76B900',W:'#003087'\n"
        "};\n"
        "function logoColor(company) {\n"
        "  const c = (company||'?')[0].toUpperCase();\n"
        "  return LOGO_COLORS[c] || '#2563eb';\n"
        "}\n"
    )

    content = (
        "/* Auto-generated by scripts/analyze.py — do not edit manually. */\n\n"
        f"const DASHBOARD_STATS = {json.dumps(stats, indent=2)};\n\n"
        f"{logo_colors}\n"
        f"const JOBS_DATA = {json.dumps(sample, indent=2)};\n"
    )

    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"  Wrote {path}  ({len(sample)} jobs embedded)")


def main():
    print("JobScope — Running analysis pipeline…\n")

    jobs = load_jobs()
    if not jobs:
        print("\nNo data available. Run:  python scripts/generate_data.py")
        return

    # Re-extract skills for any job missing them
    for j in jobs:
        if not j.get("skills"):
            j["skills"] = extract_skills(j.get("description", ""))

    stats = compute_stats(jobs)

    write_json(jobs,  PROC / "jobs_cleaned.json")
    write_json(stats, PROC / "dashboard_stats.json")
    write_data_js(jobs, stats, SITE_JS / "data.js")

    print(f"\n── Summary ──────────────────────────────")
    print(f"  Total jobs:       {stats['total_jobs']}")
    print(f"  Unique companies: {stats['unique_companies']}")
    print(f"  Unique locations: {stats['unique_locations']}")
    print(f"  Avg salary:       ${stats['avg_salary']:,}")
    print(f"  Top skill:        {stats['most_requested_skill']}")
    print(f"  Top role:         {stats['most_common_role']}")
    print(f"\nDone.  Open site/index.html in a browser (or run a local server).")


if __name__ == "__main__":
    main()
