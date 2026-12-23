"""
Unit tests for tracker.py

CONCEPT:
  A unit test feeds a function known inputs and asserts the output matches
  what you expect. No network. No API. Just logic.
"""

import unittest
from datetime import datetime, timedelta, timezone
import tracker


class TestTracker(unittest.TestCase):
    # WHAT: unittest.TestCase is a base class that gives you assert methods
    #       (assertTrue, assertFalse, assertEqual) and automatic test discovery.

    def test_is_recent_true_for_recent_job(self):
        # Create a date string 1 hour ago in UTC (naive, like Remotive returns)
        recent_time = (datetime.now(timezone.utc) - timedelta(hours=1)).replace(tzinfo=None)
        job = {"publication_date": recent_time.isoformat()}
        self.assertTrue(tracker.is_recent(job))

    def test_is_recent_false_for_old_job(self):
        old_time = (datetime.now(timezone.utc) - timedelta(hours=48)).replace(tzinfo=None)
        job = {"publication_date": old_time.isoformat()}
        self.assertFalse(tracker.is_recent(job))

    def test_matches_keywords_true(self):
        job = {"title": "Junior DevOps Engineer"}
        self.assertTrue(tracker.matches_keywords(job))

    def test_matches_keywords_false(self):
        job = {"title": "Senior Marketing Manager"}
        self.assertFalse(tracker.matches_keywords(job))

    def test_matches_keywords_case_insensitive(self):
        job = {"title": "CLOUD SUPPORT INTERN"}
        self.assertTrue(tracker.matches_keywords(job))

    def test_matches_keywords_missing_title(self):
        job = {}
        self.assertFalse(tracker.matches_keywords(job))


if __name__ == "__main__":
    unittest.main()