import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

from issuepilot.api import make_app


class ReviewFlow(unittest.TestCase):
    def test_submission_duplicate_and_restart(self):
        with tempfile.TemporaryDirectory() as directory:
            db = Path(directory) / "test.sqlite3"
            with TestClient(make_app(db)) as client:
                self.assertIn("Issue routing console", client.get("/").text)
                self.assertEqual(client.get("/health").json(), {"status": "ok"})
                self.assertEqual(client.post("/api/issues", json={"title": " ", "description": " "}).status_code, 422)
                payload = {"title": "Login API returns 500", "description": "Login endpoint fails for a valid session token", "priority": "High"}
                first = client.post("/api/issues", json=payload)
                self.assertEqual(first.status_code, 201)
                self.assertEqual(first.json()["recommended_team"], "Backend")
                self.assertTrue(first.json()["supporting_terms"])
                self.assertIsNone(first.json()["possible_duplicate"])
                second = client.post("/api/issues", json=payload).json()
                self.assertEqual(second["status"], "Needs review")
                self.assertEqual(second["possible_duplicate"]["id"], first.json()["id"])
                unknown = client.post("/api/issues", json={"title": "Zorb", "description": "Flarble"}).json()
                self.assertIsNone(unknown["recommended_team"])
                self.assertEqual(unknown["status"], "Needs review")
            with TestClient(make_app(db)) as client:
                history = client.get("/api/issues").json()
                self.assertEqual(len(history), 3)
                self.assertEqual(history[-1]["priority"], "High")


if __name__ == "__main__":
    unittest.main()
