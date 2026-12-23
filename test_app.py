import tempfile
import unittest
from pathlib import Path

from app import create_app


class ExpenseTrackerTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.client = create_app(Path(self.folder.name) / "test.db").test_client()

    def tearDown(self):
        self.folder.cleanup()

    def add(self, **changes):
        expense = {"title": "Lunch", "amount": "120.50", "category": "Food", "date": "2026-12-01"}
        return self.client.post("/api/expenses", json={**expense, **changes})

    def test_home_page_loads(self):
        response = self.client.get("/")
        self.assertIn(b"Expense Tracker", response.data)

    def test_add_list_and_totals(self):
        self.assertEqual(self.add().status_code, 201)
        self.add(title="Bus", amount="30", category="Travel", date="2026-11-15")
        data = self.client.get("/api/expenses").get_json()
        self.assertEqual(data["total"], 150.5)
        self.assertEqual(data["by_category"], {"Food": 120.5, "Travel": 30.0})
        self.assertEqual(data["by_month"], {"2026-12": 120.5, "2026-11": 30.0})
        december = self.client.get("/api/expenses?month=2026-12").get_json()
        self.assertEqual(december["total"], 120.5)

    def test_rejects_bad_input(self):
        for changes in (
            {"title": " "}, {"amount": "-5"}, {"amount": "abc"}, {"amount": "NaN"},
            {"category": "Unknown"}, {"date": "2026-02-30"},
        ):
            with self.subTest(changes=changes):
                self.assertEqual(self.add(**changes).status_code, 400)

    def test_delete(self):
        expense_id = self.add().get_json()["id"]
        self.assertEqual(self.client.delete(f"/api/expenses/{expense_id}").status_code, 204)
        self.assertEqual(self.client.delete(f"/api/expenses/{expense_id}").status_code, 404)


if __name__ == "__main__":
    unittest.main()
