"""
knowledge.py - knows about the 10 portal directories and reads the
50 Markdown articles from the knowledge_base/ folder.

Each article file starts with a small YAML "front matter" header:

    ---
    id: KB-PAY-002
    title: Understanding Your Payslip
    directory: Payroll
    ...
    ---
    # Understanding Your Payslip
    (article body in Markdown)

WHERE: used by scripts/ingest.py (to load articles into the database)
       and by app/main.py (to show the directory list in the portal).
"""
from pathlib import Path

import yaml

from app.config import settings

# slug (folder name), display name, ID prefix, icon, short description
DIRECTORIES = [
    {"slug": "hr-policies", "name": "HR Policies", "prefix": "HRP", "icon": "📘",
     "description": "Code of conduct, work arrangements and workplace policies"},
    {"slug": "payroll", "name": "Payroll", "prefix": "PAY", "icon": "💰",
     "description": "Pay dates, payslips, tax forms and corrections"},
    {"slug": "benefits", "name": "Benefits", "prefix": "BEN", "icon": "🩺",
     "description": "Health insurance, retirement plan and wellness"},
    {"slug": "onboarding", "name": "Onboarding", "prefix": "ONB", "icon": "🚀",
     "description": "Your first days, weeks and months at the company"},
    {"slug": "performance", "name": "Performance", "prefix": "PRF", "icon": "🎯",
     "description": "Goals, reviews, feedback and promotions"},
    {"slug": "it-security", "name": "IT and Security", "prefix": "ITS", "icon": "🔐",
     "description": "Passwords, devices, VPN and data protection"},
    {"slug": "travel-expenses", "name": "Travel and Expenses", "prefix": "TRV", "icon": "✈️",
     "description": "Booking travel, expense claims and corporate cards"},
    {"slug": "compliance", "name": "Compliance", "prefix": "CMP", "icon": "⚖️",
     "description": "Ethics, anti-bribery, privacy and speaking up"},
    {"slug": "learning", "name": "Learning", "prefix": "LRN", "icon": "🎓",
     "description": "Courses, certifications, mentoring and tuition support"},
    {"slug": "time-off", "name": "Time Off", "prefix": "TOF", "icon": "🌴",
     "description": "Vacation, sick leave, parental leave and holidays"},
]
DIRECTORY_NAMES = [d["name"] for d in DIRECTORIES]


def parse_article(path: Path) -> dict:
    """Split one Markdown file into its YAML header (metadata) and body."""
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---"):
        raise ValueError(f"{path} has no front matter header")
    _, header, body = text.split("---", 2)
    meta = yaml.safe_load(header)
    body = body.strip()
    return {
        "id": meta["id"],
        "title": meta["title"],
        "directory": meta["directory"],
        "directory_slug": path.parent.name,
        "summary": meta.get("summary", ""),
        "tags": ", ".join(meta.get("tags", [])),
        "owner": meta.get("owner", ""),
        "last_updated": str(meta.get("last_updated", "")) or None,
        "word_count": len(body.split()),
        "body": body,
    }


def load_articles(kb_dir: Path | None = None) -> list[dict]:
    kb_dir = Path(kb_dir or settings.kb_dir)
    articles = [parse_article(p) for p in sorted(kb_dir.glob("*/*.md"))]
    for a in articles:
        if a["directory"] not in DIRECTORY_NAMES:
            raise ValueError(f"{a['id']}: unknown directory '{a['directory']}'")
    return articles
