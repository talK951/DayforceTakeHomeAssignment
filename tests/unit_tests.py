import os
import sqlite3
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "api_src"))

from database_manager import DatabaseManager


def make_incident(id, **overrides):
    incident = {
        "id": id,
        "created_at": "2026-07-22T00:00:00+00:00",
        "environment": "dev",
        "service": "service1",
        "severity": "low",
        "title": "Default title",
        "description": "Default description",
        "resolution_summary": "Default resolution",
        "tags": [],
    }
    incident.update(overrides)
    return incident


class SearchQueryBuildingTests(unittest.TestCase):
    def setUp(self):
        self.db = DatabaseManager.__new__(DatabaseManager)
        self.db.connection = sqlite3.connect(":memory:") # a special SQLite connection string that creates a brand-new database that lives entirely in RAM, not on disk. It exists only for the lifetime of that connection object, and disappears the moment the test finishes (nothing is written to any file).
        self.db.cursor = self.db.connection.cursor()
        self.db.create_table()

        self.db.insert_incidents([
            make_incident(0, environment="dev", severity="high", title="Database outage"),
            make_incident(1, environment="prod", severity="critical", title="Login failure"),
            make_incident(2, environment="prod", severity="high", title="Payment timeout"),
        ])

    def test_no_query_or_filters_returns_all_rows(self):
        results = self.db.search_incidents("")
        self.assertEqual(results["count"], 3)

    def test_keyword_matches_against_title(self):
        results = self.db.search_incidents("Database")
        ids = [row["id"] for row in results["results"]]
        self.assertEqual(ids, [0])

    def test_single_filter_narrows_results(self):
        results = self.db.search_incidents("", env_filters=["dev"])
        ids = [row["id"] for row in results["results"]]
        self.assertEqual(ids, [0])

    def test_multiple_values_for_same_filter_key_are_ored(self):
        results = self.db.search_incidents("", severity_filters=["high"])
        ids = sorted(row["id"] for row in results["results"])
        self.assertEqual(ids, [0, 2])

    def test_different_filter_keys_are_anded(self):
        results = self.db.search_incidents("", env_filters=["prod"], severity_filters=["high"])
        ids = [row["id"] for row in results["results"]]
        self.assertEqual(ids, [2])

    def test_keyword_and_filter_combine(self):
        results = self.db.search_incidents("timeout", env_filters=["prod"])
        ids = [row["id"] for row in results["results"]]
        self.assertEqual(ids, [2])


if __name__ == "__main__":
    unittest.main()
