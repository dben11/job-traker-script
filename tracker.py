#!/usr/bin/env python3
# ^ Shebang: tells the OS to run this file with python3 when executed directly.
#   Fixed typo: /user/bin -> /usr/bin

"""
Job Tracker — fetches recent job postings from Remotive and filters them.

WHAT THIS SCRIPT DOES:
  1. Downloads job listings from the Remotive API
  2. Keeps only jobs posted in the last 24 hours
  3. Keeps only jobs whose title contains one of our keywords
  4. Prints the matching jobs

CONCEPTS USED:
  - HTTP requests with a custom User-Agent (APIs reject bots)
  - JSON parsing (text -> Python dicts/lists)
  - Timezone-aware datetime comparison
  - List comprehensions (filtering)
  - Functions, loops, conditionals, error handling
"""

import json
import urllib.request
from datetime import datetime, timedelta, timezone


# --- CONSTANTS ---
# ALL_CAPS = convention meaning "don't change this value"

API_URL = "https://remotive.com/api/remote-jobs"

KEYWORDS = [
    "apprenticeship",
    "internship",       # fixed: was "internships" (plural); substring match covers both
    "entry-level",
    "entry level",      # added: some titles use a space instead of a hyphen
    "junior",
    "it support",
    "cloud",
    "devops",
]


# --- FUNCTIONS ---

def fetch_jobs(url: str) -> list:
    """
    Download jobs from the API and return them as a list of dicts.

    WHY a custom User-Agent:
      Python's urllib sends "Python-urllib/3.x" by default, which many APIs
      (including Remotive) reject with HTTP 403 Forbidden. A browser-like
      User-Agent gets through.
    """
    req = urllib.request.Request(url)
    req.add_header("User-Agent", "Mozilla/5.0 (Windows NT 10.0; Win64; x64)")

    # "with" = context manager: guarantees the connection is closed when done
    with urllib.request.urlopen(req) as response:
        raw_bytes = response.read()

    # HTTP gives bytes; decode to a string using UTF-8
    text = raw_bytes.decode("utf-8")

    # json.loads: JSON text -> Python objects (object->dict, array->list)
    data = json.loads(text)

    # .get(key, default): safe dict access — returns [] if "jobs" is missing
    return data.get("jobs", [])


def is_recent(job: dict, hours: int = 24) -> bool:
    """
    Return True if the job was posted within the last `hours` hours.

    TIMEZONE CONCEPT:
      A datetime is either "naive" (no timezone) or "aware" (has timezone).
      Python refuses to compare naive with aware — it raises TypeError.
      Remotive returns naive strings like "2026-12-17T08:53:56", so we
      attach UTC (the API's timezone) to make them aware before comparing.
    """
    date_str = job.get("publication_date")
    if not date_str:
        return False

    try:
        # fromisoformat parses "2026-12-17T08:53:56" into a datetime object.
        # .replace("Z", "+00:00") handles APIs that use "Z" for UTC.
        posted = datetime.fromisoformat(date_str.replace("Z", "+00:00"))

        # If still naive (no timezone), attach UTC.
        if posted.tzinfo is None:
            posted = posted.replace(tzinfo=timezone.utc)
    except ValueError:
        # Malformed date -> skip this job instead of crashing the whole run
        return False

    # "now in UTC minus N hours" = the cutoff timestamp
    cutoff = datetime.now(timezone.utc) - timedelta(hours=hours)

    # Both are aware now, so comparison is valid
    return posted >= cutoff


def matches_keywords(job: dict) -> bool:
    """
    Return True if the job title contains any of our KEYWORDS.

    INDENTATION CONCEPT:
      Python uses indentation to define blocks. `return False` must be
      OUTSIDE the for-loop (4 spaces), so it runs only after ALL keywords
      have been checked. If it were inside the loop, the function would
      exit on the first non-matching keyword and never check the rest.
    """
    # .get("title") may return None; `or ""` turns it into "" so .lower() is safe.
    # .lower() makes the match case-insensitive ("DevOps" matches "devops").
    title = (job.get("title") or "").lower()

    for keyword in KEYWORDS:
        if keyword in title:       # substring membership test
            return True            # first match -> stop checking

    return False                   # ← OUTSIDE the loop (correct indentation)


def main() -> None:
    """
    Entry point: fetch -> filter by date -> filter by keywords -> print.
    """
    print("Fetching jobs from Remotive...")
    jobs = fetch_jobs(API_URL)
    print(f"Total jobs fetched: {len(jobs)}")

    # List comprehension: build a new list keeping only jobs that pass the test.
    # Equivalent to:
    #   recent = []
    #   for job in jobs:
    #       if is_recent(job):
    #           recent.append(job)
    recent = [job for job in jobs if is_recent(job)]

    # FIX: this line was missing — `matching` must be created before use.
    matching = [job for job in recent if matches_keywords(job)]

    print(f"Jobs posted in the last 24 hours: {len(recent)}")
    print(f"Jobs matching keywords: {len(matching)}")
    print("_" * 60)   # string repetition: "_" repeated 60 times

    for job in matching:
        title = job.get("title", "Untitled")
        company = job.get("company_name", "Unknown company")
        url = job.get("url", "")
        print(f"{title} | {company}")
        print(f"  {url}")


# --- ENTRY-POINT GUARD ---
# Runs main() only when this file is executed directly (`python3 tracker.py`),
# NOT when it is imported by another file (e.g. for testing).
if __name__ == "__main__":
    main()