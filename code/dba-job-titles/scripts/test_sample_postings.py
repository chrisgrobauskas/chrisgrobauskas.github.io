"""Regression tests for the title rules and filters in sample_postings.py.

Checks that tricky titles land in the right group (or none), and that the
LinkedIn and Himalayas readers feed identical ads through the same selection.
Uses made-up ads, so it needs no download or network access. Standard library
only. From the scripts folder:

    python test_sample_postings.py

Written with GitHub Copilot and Claude Code from the author's requirements.
The author reviewed the code and its output.
"""
import csv
import hashlib
import io
import json
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import sample_postings as sp


class SamplingTest(unittest.TestCase):
    def test_title_boundaries(self):
        # Titles that match no group, or more than one, are skipped.
        for title in ("Data Engineering", "Database Reliability Engineering Manager", "Director, Database Engineer",
                      "DBA / Data Engineer", "Database Administrator and Database Engineer",
                      "Data Engineer / Database Engineer", "Senior DBA (Database Reliability Engineer)",
                      "Site Reliability Engineer, Database", "DBREngineer"):
            self.assertIsNone(sp.title_group(title), title)
        self.assertEqual(sp.title_group("Senior Database Administrator (DBA)"), "Database Administrator")
        self.assertEqual(sp.title_group("Sr. DATABASE ENGINEER II"), "Database Engineer")
        for title in ("Senior Database Reliability Engineer", "Database Site Reliability Engineer",
                      "Database SRE", "Int Database Reliability Engineer (DBRE)", "dbre - Postgres"):
            self.assertEqual(sp.title_group(title), "Database Reliability Engineer", title)

    def test_both_sources_feed_the_same_cohort_to_both_measures(self):
        # The same nine fake ads, as a Kaggle-style ZIP and as one Himalayas API page.
        def description(word):
            return (f"we will monitor the {word} pipeline pipelines. " * 20)

        rows = [("DBA / Data Engineer", "a", description("hybrid")),
                ("DBA", "a", description("restore")), ("DBA", "a", description("second")),
                ("Database Engineer", "b", description("restore")),  # cross-group duplicate
                ("Database Engineer", "b", description("schema")), ("Data Engineer", "c", description("spark")),
                ("Database SRE", "f", description("failover")),
                ("Data Engineer", "d", "too short"), ("DBA", "e", "random " * 81)]
        class Archive(io.BytesIO):
            def open(self, mode):
                return io.BytesIO(self.getvalue())

        archive = Archive()
        with ZipFile(archive, "w") as z:
            buf = io.StringIO()
            writer = csv.writer(buf)
            writer.writerow(["title", "company_name", "description", "listed_time"])
            writer.writerows((*row, "1713208673000.0") for row in rows)
            z.writestr("postings.csv", buf.getvalue())

        with patch.object(sp, "KAGGLE_V13_SHA256", hashlib.sha256(archive.getvalue()).hexdigest()):
            linkedin = sp.summarize(sp.linkedin(archive), {})
        jobs = [dict(title=t, companyName=c, description=d) for t, c, d in rows]
        page = json.dumps(dict(jobs=jobs, offset=0, limit=20, totalCount=len(jobs))).encode()
        with patch.object(sp, "QUERIES", {"database engineer": 1, "data engineer": 1}), \
             patch.object(sp.urllib.request, "urlopen", side_effect=lambda *a, **k: io.BytesIO(page)), \
             patch.object(sp.time, "sleep"):
            himalayas = sp.summarize(sp.himalayas({}), {})
        self.assertEqual(himalayas["groups"], linkedin["groups"])
        self.assertEqual(len(linkedin["groups"]), 4)
        # Each group keeps exactly one ad; its marker word shows which one survived.
        markers = ("Backup and recovery", "Data modeling and schema", "Spark, Databricks, Snowflake",
                   "High availability and DR")
        for group, theme in zip(sp.TITLE_PATTERNS, markers):
            self.assertEqual(linkedin["groups"][group]["n"], 1)
            self.assertEqual(linkedin["groups"][group]["mentions"][theme], 1, group)
            self.assertEqual(linkedin["groups"][group]["mentions"]["Pipelines"], 1)
        self.assertEqual(linkedin["groups"]["Database Engineer"]["mentions"]["Backup and recovery"], 0)


if __name__ == "__main__":
    unittest.main()
