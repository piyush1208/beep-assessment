"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

DATA_PATH = Path(__file__).parent.parent / "data" / "jobs.json"

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

TRACKING_PARAMS = {"fbclid", "gclid"}  # plus every "utm_..." param


def load(path=DATA_PATH):
    with open(path) as f:
        return json.load(f)


def normalize_text(text):
    """Lowercase, trim, and squash extra spaces."""
    return " ".join(text.split()).lower()


def has_text(value):
    return bool(value and value.strip())


def normalize_city(city):
    name = " ".join(city.split())
    return CITY_ALIASES.get(name.lower(), name.title())


def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    text = experience.lower()
    if "fresher" in text or "intern" in text:
        return 0
    numbers = re.findall(r"\d+", text)
    return min(int(n) for n in numbers) if numbers else None


def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    years = min_years(job["experience"])
    return years is not None and years <= 1


def is_tracking_param(name):
    name = name.lower()
    return name.startswith("utm_") or name in TRACKING_PARAMS


def clean_url(url):
    """Same link without tracking params. Host case, param order and trailing slash ignored."""
    parts = urlsplit(url.strip())
    params = parse_qsl(parts.query, keep_blank_values=True)
    params = sorted((k, v) for k, v in params if not is_tracking_param(k))
    path = parts.path.rstrip("/")
    return urlunsplit((parts.scheme.lower(), parts.netloc.lower(), path, urlencode(params), ""))


def dedupe(jobs):
    """Remove the same post listed twice: same company + title + city + link.

    The link is part of the rule because different posts can share company,
    title and city. A job with no link falls back to company + title + city.
    """
    seen, out = set(), []
    for job in jobs:
        key = (normalize_text(job["company"]), normalize_text(job["title"]),
               normalize_city(job["city"]), clean_url(job.get("url", "")))
        if key not in seen:
            seen.add(key)
            out.append(job)
    return out


def prepare(jobs):
    """Drop duplicates and fix city names."""
    return [dict(job, city=normalize_city(job["city"])) for job in dedupe(jobs)]


def fresher_feed(jobs):
    return [job for job in prepare(jobs) if is_fresher(job)]


def filter_jobs(jobs, city=None, role=None):
    """Filter already-prepared jobs by city and by a phrase in the title. Newest first."""
    found = jobs
    if has_text(city):
        wanted = normalize_city(city)
        found = [job for job in found if job["city"] == wanted]
    if has_text(role):
        phrase = normalize_text(role)
        found = [job for job in found if phrase in normalize_text(job["title"])]
    return sorted(found, key=lambda job: job["posted_on"], reverse=True)


def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Prepare raw jobs, then filter. Newest first."""
    ready = fresher_feed(jobs) if fresher_only else prepare(jobs)
    return filter_jobs(ready, city=city, role=role_contains)
