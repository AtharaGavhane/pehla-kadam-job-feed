"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json
from pathlib import Path
import re

CITY_ALIASES = {
    "bangalore": "Bengaluru",
    "gurgaon": "Gurugram",
    "delhi": "New Delhi",
    "navi mumbai": "Mumbai",
}

DEFAULT_DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "jobs.json"


def load(path=None):
    target = Path(path) if path is not None else DEFAULT_DATA_PATH
    with open(target, encoding="utf-8") as f:
        return json.load(f)


def normalize_city(city):
    if not city:
        return ""
    c = city.strip()
    key = c.lower()
    if key in CITY_ALIASES:
        return CITY_ALIASES[key]
    return c.title()


def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    if not experience:
        return None
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    if not nums:
        return None
    return min(int(n) for n in nums)


def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience", ""))
    return y is not None and y <= 1


def _clean_url(url):
    if not url:
        return ""
    return url.split("?", 1)[0].strip().lower()


def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city/url)."""
    seen, out = set(), []
    for j in jobs:
        company = (j.get("company") or "").strip().lower()
        title = (j.get("title") or "").strip().lower()
        city = normalize_city(j.get("city") or "").lower()
        url = _clean_url(j.get("url"))
        k = (company, title, city, url)
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out


def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs) if is_fresher(j)]


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter jobs by optional city, role substring, and fresher flag, newest first."""
    if fresher_only:
        items = fresher_feed(jobs)
    else:
        items = [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs)]

    if city is not None and str(city).strip():
        target_city = normalize_city(str(city)).lower()
        items = [
            j for j in items if normalize_city(j.get("city") or "").lower() == target_city
        ]

    if role_contains is not None and str(role_contains).strip():
        q = str(role_contains).strip().lower()
        items = [j for j in items if q in (j.get("title") or "").lower()]

    return sorted(items, key=lambda j: j.get("posted_on") or "", reverse=True)
