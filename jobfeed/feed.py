"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json
import re
from urllib.parse import urlsplit, urlunsplit

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}


def load(path="data/jobs.json"):
    with open(path) as f:
        return json.load(f)


def normalize_city(city):
    c = str(city or "").strip()
    if not c:
        return ""
    return CITY_ALIASES.get(c.casefold(), c.title())


def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = str(experience or "").lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(map(int, nums)) if nums else None


def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience"))
    return y is not None and y <= 1


def _clean_url(url):
    if not isinstance(url, str):
        return ""
    parts = urlsplit(url.strip())
    return urlunsplit((parts.scheme.casefold(), parts.netloc.casefold(), parts.path.rstrip("/"), "", ""))


def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city)."""
    seen, out = set(), []
    for j in jobs:
        k = (
            " ".join(str(j.get("company") or "").split()).casefold(),
            " ".join(str(j.get("title") or "").split()).casefold(),
            normalize_city(j.get("city")).casefold(),
        )
        url = _clean_url(j.get("url"))
        if not any(k) and url:
            k = (url,)
        elif not any(k):
            out.append(j)
            continue
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out


def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j.get("city"))) for j in dedupe(jobs) if is_fresher(j)]


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter jobs by city and role, optionally limiting results to freshers."""
    filtered = fresher_feed(jobs) if fresher_only else [
        dict(job, city=normalize_city(job.get("city"))) for job in dedupe(jobs)
    ]

    city_filter = normalize_city(city).casefold()
    role_filter = str(role_contains or "").strip().casefold()
    if city_filter:
        filtered = [job for job in filtered if normalize_city(job.get("city")).casefold() == city_filter]
    if role_filter:
        filtered = [
            job for job in filtered
            if role_filter in str(job.get("title") or job.get("role") or "").casefold()
        ]

    return sorted(filtered, key=lambda job: str(job.get("posted_on") or ""), reverse=True)
