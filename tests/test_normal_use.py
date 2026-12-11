"""Normal-use checks. Run from the app folder: python3 -m unittest
They should pass before AND after a security fix."""
import os
import tempfile
import unittest

from financial_app import auth, config, db
from financial_app.services import practice_price, reports, settings, watchlist


class NormalUse(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        config.DB_PATH = os.path.join(self.tmp.name, "test.db")
        db.init_db()
        self.budi = db.query_one("SELECT id, username, role FROM users WHERE username = 'budi'")

    def tearDown(self):
        self.tmp.cleanup()

    def test_price_shows_with_last_update(self):
        status, body = practice_price.get_price("BBCA")
        self.assertEqual(status, 200)
        self.assertEqual(body["price"], 9250)
        self.assertEqual(body["updated"], "10:15")

    def test_missing_price_still_fails(self):
        status, body = practice_price.get_price("XXXX")
        self.assertGreaterEqual(status, 400)
        self.assertTrue(body["message"].startswith("Price unavailable"))

    def test_sign_in_needs_the_right_password(self):
        self.assertIsNotNone(auth.sign_in("budi", "practice"))
        self.assertIsNone(auth.sign_in("budi", "wrong"))

    def test_watchlist_add_and_remove_own_item(self):
        self.assertEqual(watchlist.add_symbol(self.budi, "BBRI")[0], 201)
        item = watchlist.get_watchlist(self.budi)[1]["items"][0]
        self.assertEqual(watchlist.remove_item(self.budi, item["id"])[0], 200)

    def test_admin_can_change_refresh(self):
        self.assertEqual(settings.change_setting(self.budi, "refresh_minutes", "5")[0], 200)

    def test_report_for_valid_dates(self):
        status, body = reports.price_report("BBCA", "2026-06-10", "2026-06-20")
        self.assertEqual(status, 200)
        self.assertEqual(body["days"], 11)


if __name__ == "__main__":
    unittest.main()
