"""
generate_data.py
================
Generates realistic synthetic job listing data for JobScope.

This script produces:
  - data/raw/sample_jobs.csv      (raw data)
  - data/processed/jobs_cleaned.json
  - data/processed/dashboard_stats.json

Run:
    python scripts/generate_data.py

This is the recommended starting point. It creates a full demo dataset
without requiring any network access or API keys.
"""

import csv
import json
import random
import re
import os
from datetime import datetime, timedelta
from pathlib import Path

# ── Paths ──────────────────────────────────────────────────────────────────
ROOT  = Path(__file__).parent.parent
RAW   = ROOT / "data" / "raw"
PROC  = ROOT / "data" / "processed"
SITE  = ROOT / "site" / "js"
RAW.mkdir(parents=True, exist_ok=True)
PROC.mkdir(parents=True, exist_ok=True)

# ── Skill keyword dictionary ────────────────────────────────────────────────
SKILL_KEYWORDS = {
    "Python":             ["python"],
    "Java":               ["java", "spring boot", "jvm"],
    "JavaScript":         ["javascript", "js", "node.js", "nodejs"],
    "TypeScript":         ["typescript"],
    "React":              ["react", "reactjs", "react.js"],
    "SQL":                ["sql", "mysql", "postgresql", "sqlite", "t-sql"],
    "AWS":                ["aws", "amazon web services", "ec2", "s3", "lambda"],
    "Docker":             ["docker", "containerization", "container"],
    "Kubernetes":         ["kubernetes", "k8s", "helm"],
    "Git":                ["git", "github", "gitlab", "version control"],
    "Machine Learning":   ["machine learning", "ml", "scikit-learn", "sklearn"],
    "TensorFlow":         ["tensorflow", "keras"],
    "PyTorch":            ["pytorch", "torch"],
    "Data Analysis":      ["data analysis", "data analytics", "analytical"],
    "Excel":              ["excel", "spreadsheet", "vlookup", "pivot"],
    "Tableau":            ["tableau", "data visualization", "dataviz"],
    "Power BI":           ["power bi", "powerbi", "microsoft bi"],
    "Communication":      ["communication", "verbal", "written communication"],
    "Leadership":         ["leadership", "team lead", "mentoring", "mentorship"],
    "C++":                ["c++", "cpp"],
    "Go":                 ["golang", " go ", "go language"],
    "Ruby":               ["ruby", "rails", "ruby on rails"],
    "Spark":              ["apache spark", "pyspark", "spark"],
    "Kafka":              ["kafka", "apache kafka", "event streaming"],
    "Redis":              ["redis", "caching"],
    "Terraform":          ["terraform", "infrastructure as code", "iac"],
    "CI/CD":              ["ci/cd", "continuous integration", "github actions", "jenkins"],
    "Linux":              ["linux", "unix", "bash", "shell scripting"],
    "Azure":              ["azure", "microsoft azure"],
    "Statistics":         ["statistics", "statistical analysis", "hypothesis testing"],
    "Figma":              ["figma", "sketch", "design tool"],
    "Cybersecurity":      ["cybersecurity", "security analyst", "infosec", "pentest"],
    "SIEM":               ["siem", "splunk", "qradar"],
    "NLP":                ["nlp", "natural language processing"],
    "R":                  [" r ", "rstudio", "tidyverse", "ggplot"],
}

# ── Source data ─────────────────────────────────────────────────────────────
COMPANIES = [
    "Google", "Amazon", "Microsoft", "Meta", "Apple", "Netflix", "Stripe",
    "Shopify", "Uber", "Airbnb", "IBM", "Oracle", "Salesforce", "Adobe",
    "LinkedIn", "Spotify", "DoorDash", "Snowflake", "Databricks", "Palantir",
    "JPMorgan Chase", "Goldman Sachs", "Capital One", "Deloitte", "Accenture",
    "Cisco", "Intel", "NVIDIA", "Tesla", "OpenAI", "Figma", "Twitter/X",
    "American Express", "Morgan Stanley", "Lyft", "Pinterest", "Slack",
]

LOCATIONS = [
    "New York, NY", "San Francisco, CA", "Seattle, WA", "Austin, TX",
    "Boston, MA", "Chicago, IL", "Los Angeles, CA", "Denver, CO",
    "Atlanta, GA", "Remote", "Dallas, TX", "Portland, OR",
    "San Diego, CA", "Raleigh, NC", "Washington, DC",
    "San Jose, CA", "Mountain View, CA", "Redmond, WA",
    "Menlo Park, CA", "Santa Clara, CA", "McLean, VA",
]

WORK_TYPES = ["Full-time", "Hybrid", "Remote", "Contract"]
SOURCES    = ["LinkedIn", "Indeed", "Glassdoor", "Builtin", "Wellfound"]

JOB_TEMPLATES = [
    {
        "title": "Software Engineer",
        "category": "Engineering",
        "salary_range": (115000, 200000),
        "skills": ["Python", "Java", "JavaScript", "SQL", "Git", "Docker", "AWS"],
        "description_template": "Build scalable, high-performance {systems} for {company}'s {platform}. "
            "Strong experience in {lang1} and {lang2} required. Work on {scope}.",
    },
    {
        "title": "Data Analyst",
        "category": "Analytics",
        "salary_range": (70000, 130000),
        "skills": ["SQL", "Python", "Excel", "Tableau", "Power BI", "Communication", "Data Analysis"],
        "description_template": "Analyze {data_type} data to identify trends and inform {stakeholder} decisions. "
            "Present findings using Tableau or Power BI. SQL expertise is a must.",
    },
    {
        "title": "Data Scientist",
        "category": "Data Science",
        "salary_range": (110000, 230000),
        "skills": ["Python", "Machine Learning", "SQL", "Statistics", "TensorFlow", "PyTorch", "R"],
        "description_template": "Apply machine learning to {problem_area} at {company}. "
            "Build and evaluate predictive models. Strong stats and Python background required.",
    },
    {
        "title": "Product Manager",
        "category": "Product",
        "salary_range": (105000, 210000),
        "skills": ["Communication", "Leadership", "SQL", "Data Analysis", "Excel"],
        "description_template": "Lead the {product_area} roadmap. Collaborate with engineering, design, "
            "and data teams to deliver high-impact features. Strong analytical and communication skills required.",
    },
    {
        "title": "Frontend Developer",
        "category": "Engineering",
        "salary_range": (100000, 185000),
        "skills": ["JavaScript", "React", "TypeScript", "CSS", "Git"],
        "description_template": "Build performant, accessible UI components for {company}'s {platform}. "
            "Deep React and TypeScript expertise required. Design-system experience is a plus.",
    },
    {
        "title": "DevOps Engineer",
        "category": "DevOps",
        "salary_range": (110000, 195000),
        "skills": ["AWS", "Docker", "Kubernetes", "Terraform", "CI/CD", "Linux", "Python"],
        "description_template": "Own CI/CD pipelines and infrastructure for {company}'s cloud platform. "
            "Kubernetes, Terraform, and AWS experience required.",
    },
    {
        "title": "Backend Developer",
        "category": "Engineering",
        "salary_range": (110000, 200000),
        "skills": ["Python", "Java", "Go", "SQL", "Redis", "Kafka", "Docker"],
        "description_template": "Build microservices for {company}'s {platform}. "
            "Strong experience with {lang1} and distributed systems required.",
    },
    {
        "title": "Machine Learning Engineer",
        "category": "ML/AI",
        "salary_range": (130000, 265000),
        "skills": ["Python", "Machine Learning", "PyTorch", "TensorFlow", "SQL", "Spark"],
        "description_template": "Train and deploy ML models for {company}'s {product_area} at scale. "
            "Deep learning and MLOps experience required.",
    },
    {
        "title": "UX Designer",
        "category": "Design",
        "salary_range": (85000, 175000),
        "skills": ["Figma", "Communication", "Statistics"],
        "description_template": "Design intuitive, accessible user experiences for {company}'s {platform}. "
            "Run user research, prototype interactions, and collaborate with engineering.",
    },
    {
        "title": "Cybersecurity Analyst",
        "category": "Security",
        "salary_range": (85000, 155000),
        "skills": ["Cybersecurity", "SIEM", "Python", "Linux", "Communication"],
        "description_template": "Monitor {company}'s security posture. Triage incidents, "
            "develop detection rules, and perform forensic analysis on threat events.",
    },
    {
        "title": "Cloud Architect",
        "category": "Cloud",
        "salary_range": (135000, 220000),
        "skills": ["AWS", "Azure", "Terraform", "Docker", "Kubernetes", "Leadership"],
        "description_template": "Design and implement cloud architecture for {company}'s platform. "
            "Lead migration projects and define infrastructure standards.",
    },
    {
        "title": "Full Stack Developer",
        "category": "Engineering",
        "salary_range": (105000, 185000),
        "skills": ["React", "JavaScript", "TypeScript", "Python", "SQL", "Docker", "AWS"],
        "description_template": "Own front-to-back features on {company}'s {platform}. "
            "Comfortable with React on the frontend and Python/Node on the backend.",
    },
]

PLATFORMS       = ["web platform", "mobile app", "developer tools", "data pipeline", "API platform", "marketplace", "cloud product"]
LANGS           = ["Python", "Java", "Go", "Scala", "C++", "Ruby"]
SYSTEMS         = ["distributed systems", "APIs", "microservices", "real-time pipelines", "ML infrastructure"]
SCOPES          = ["cross-functional teams", "high-traffic services", "greenfield projects", "platform reliability"]
DATA_TYPES      = ["user behaviour", "financial transaction", "product analytics", "operational", "marketing campaign"]
STAKEHOLDERS    = ["senior leadership", "product", "cross-functional"]
PRODUCT_AREAS   = ["checkout experience", "growth", "recommendations", "developer tooling", "data platform", "pricing"]
PROBLEM_AREAS   = ["ranking", "fraud detection", "recommendation systems", "predictive analytics", "NLP models"]


def random_salary(low, high):
    step = 5000
    mn = random.randrange(low, high - 30000, step)
    mx = mn + random.choice([30000, 40000, 50000, 60000, 70000])
    mx = min(mx, high)
    return mn, mx


def salary_display(mn, mx):
    def fmt(v):
        return f"${v // 1000}K"
    return f"{fmt(mn)}–{fmt(mx)}"


def generate_description(template, company):
    desc = template.replace("{company}", company)
    desc = desc.replace("{systems}", random.choice(SYSTEMS))
    desc = desc.replace("{platform}", random.choice(PLATFORMS))
    desc = desc.replace("{lang1}", random.choice(LANGS))
    desc = desc.replace("{lang2}", random.choice(LANGS))
    desc = desc.replace("{scope}", random.choice(SCOPES))
    desc = desc.replace("{data_type}", random.choice(DATA_TYPES))
    desc = desc.replace("{stakeholder}", random.choice(STAKEHOLDERS))
    desc = desc.replace("{product_area}", random.choice(PRODUCT_AREAS))
    desc = desc.replace("{problem_area}", random.choice(PROBLEM_AREAS))
    return desc


def random_date(days_back=90):
    d = datetime.today() - timedelta(days=random.randint(1, days_back))
    return d.strftime("%Y-%m-%d")


def generate_jobs(n=500):
    jobs = []
    for i in range(n):
        template = random.choice(JOB_TEMPLATES)
        company  = random.choice(COMPANIES)
        location = random.choice(LOCATIONS)
        wtype    = random.choices(WORK_TYPES, weights=[0.45, 0.35, 0.15, 0.05])[0]
        mn, mx   = random_salary(*template["salary_range"])

        # Pick a random subset of the role's typical skills (3–7 skills)
        n_skills = random.randint(3, min(7, len(template["skills"])))
        skills = random.sample(template["skills"], n_skills)

        description = generate_description(template["description_template"], company)

        jobs.append({
            "id":            i + 1,
            "title":         template["title"],
            "company":       company,
            "location":      location,
            "salary_min":    mn,
            "salary_max":    mx,
            "salary_display": salary_display(mn, mx),
            "work_type":     wtype,
            "skills":        skills,
            "category":      template["category"],
            "posted_date":   random_date(),
            "description":   description,
            "source":        random.choice(SOURCES),
        })
    return jobs


def deduplicate(jobs):
    seen = set()
    out  = []
    for j in jobs:
        key = (j["title"], j["company"], j["location"])
        if key not in seen:
            seen.add(key)
            out.append(j)
    return out


def compute_stats(jobs):
    from collections import Counter

    title_counts = Counter(j["title"] for j in jobs)
    skill_counts = Counter(s for j in jobs for s in j["skills"])
    loc_counts   = Counter(j["location"] for j in jobs)

    salaries = [
        (j["salary_min"] + j["salary_max"]) / 2
        for j in jobs if j.get("salary_min")
    ]
    avg_sal  = int(sum(salaries) / len(salaries)) if salaries else 0
    med_sal  = int(sorted(salaries)[len(salaries) // 2]) if salaries else 0

    # Salary buckets
    buckets = [
        ("<$60K",       0, 60000),
        ("$60K–$80K",   60000, 80000),
        ("$80K–$100K",  80000, 100000),
        ("$100K–$120K", 100000, 120000),
        ("$120K–$150K", 120000, 150000),
        ("$150K–$180K", 150000, 180000),
        ("$180K–$220K", 180000, 220000),
        (">$220K",      220000, 999999),
    ]
    salary_dist = []
    for label, lo, hi in buckets:
        cnt = sum(1 for j in jobs if j.get("salary_min") and lo <= j["salary_min"] < hi)
        salary_dist.append({"range": label, "count": cnt})

    # Weekly trend (last 12 weeks)
    from collections import defaultdict
    week_counts = defaultdict(int)
    for j in jobs:
        d = datetime.strptime(j["posted_date"], "%Y-%m-%d")
        # week label
        yr, wk, _ = d.isocalendar()
        label = d.strftime("%b W") + str(((d.day - 1) // 7) + 1)
        week_counts[label] += 1

    # Build ordered trend list (last 12 distinct week labels)
    all_weeks = sorted(
        set(week_counts.keys()),
        key=lambda wl: datetime.strptime(wl, "%b W%d") if False else wl
    )[-12:]
    trends = [{"week": w, "count": week_counts[w]} for w in all_weeks[-12:]]

    return {
        "total_jobs":          len(jobs),
        "unique_companies":    len(set(j["company"] for j in jobs)),
        "unique_locations":    len(set(j["location"] for j in jobs)),
        "avg_salary":          avg_sal,
        "median_salary":       med_sal,
        "most_common_role":    title_counts.most_common(1)[0][0],
        "most_requested_skill":skill_counts.most_common(1)[0][0],
        "top_hiring_location": loc_counts.most_common(1)[0][0],
        "last_updated":        datetime.today().strftime("%Y-%m-%d"),
        "top_job_titles":      [{"title": t, "count": c}  for t, c in title_counts.most_common(12)],
        "top_skills":          [{"skill": s, "count": c}  for s, c in skill_counts.most_common(18)],
        "top_locations":       [{"location": l, "count": c} for l, c in loc_counts.most_common(10)],
        "salary_distribution": salary_dist,
        "posting_trends":      trends,
    }


def save_csv(jobs, path):
    if not jobs:
        return
    keys = list(jobs[0].keys())
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        for j in jobs:
            row = dict(j)
            row["skills"] = "|".join(row["skills"])
            writer.writerow(row)
    print(f"  CSV  → {path}  ({len(jobs)} rows)")


def save_json(data, path, indent=2):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=indent, ensure_ascii=False)
    print(f"  JSON → {path}")


def main():
    print("JobScope — Generating sample data…\n")

    raw_jobs = generate_jobs(600)
    jobs     = deduplicate(raw_jobs)
    print(f"  Generated {len(raw_jobs)} → deduplicated to {len(jobs)} listings")

    stats = compute_stats(jobs)

    save_csv(raw_jobs, RAW / "sample_jobs.csv")
    save_json(jobs,  PROC / "jobs_cleaned.json")
    save_json(stats, PROC / "dashboard_stats.json")

    print("\nDone. Files written to data/raw/ and data/processed/")
    print("\nNext: run  python scripts/analyze.py  to rebuild site/js/data.js")


if __name__ == "__main__":
    main()
