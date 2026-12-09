"""Tests for the Business Crew toolkit. Run:  python3 -m unittest discover tests"""

import datetime as dt
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
BIZ = os.path.join(os.path.dirname(HERE), "skills", "biz", "bin", "biz.py")
FIX = os.path.join(HERE, "fixtures")
sys.path.insert(0, os.path.dirname(BIZ))
os.environ.setdefault("BUSINESS_CREW_HOME", tempfile.mkdtemp())

from bizlib import board, checks, common, money  # noqa: E402


def run(*args, home=None):
    env = dict(os.environ, BUSINESS_CREW_HOME=home or tempfile.mkdtemp(), PYTHONIOENCODING="utf-8")
    p = subprocess.run([sys.executable, BIZ, *args], capture_output=True, text=True, env=env,
                       encoding="utf-8", errors="replace")
    return p.returncode, p.stdout + p.stderr


def setup_profile(home, currency="INR"):
    run("profile", "init", home=home)
    for k, v in (("currency", currency), ("sender_name", "Sumit"), ("business_address", "12 MG Road, Pune"),
                 ("business_name", "Pixel Care")):
        run("profile", "set", k, v, home=home)


class MoneyTests(unittest.TestCase):
    def test_indian_grouping(self):
        self.assertEqual(common._indian(1200000, 0), "12,00,000")
        self.assertEqual(common._indian(99000, 0), "99,000")
        self.assertEqual(common.money(1234567.5, "₹", 2), "₹12,34,567.50")
        self.assertEqual(common.money(-1500, "$"), "-$1,500")

    def test_numbers_breakeven_and_cash(self):
        home = tempfile.mkdtemp()
        setup_profile(home, "USD")
        code, out = run("numbers", "--price", "100", "--unit-cost", "40", "--fixed", "3000", "--units", "40",
                        "--growth", "10", "--startup", "2000", "--months", "6", "--json", home=home)
        data = json.loads(out)
        self.assertEqual(data["unit_margin"], 60)
        self.assertEqual(data["breakeven_units_month"], 50.0)
        self.assertGreater(data["cash_needed"], 2000)

    def test_ladder(self):
        code, out = run("ladder", "--spend", "1000", "--json")
        tiers = json.loads(out)["tiers"]
        self.assertEqual([t["tier"] for t in tiers], ["entry", "standard", "premium"])
        self.assertLess(tiers[0]["price_per_year"], tiers[2]["price_per_year"])

    def test_price_range_is_ordered(self):
        rows = money.read_rows(open(os.path.join(FIX, "prices.csv"), encoding="utf-8").read())
        r = money.price_range(rows)
        self.assertLess(r["acceptable_low"], r["sweet_spot"])
        self.assertLess(r["sweet_spot"], r["acceptable_high"])

    def test_panel_and_market(self):
        code, out = run("panel", os.path.join(FIX, "panel.json"))
        self.assertIn("simulated", out)
        code, out = run("market", os.path.join(FIX, "problems.tsv"), "--json")
        self.assertEqual(json.loads(out)[0]["problem"], "Missed mobile bookings")


class BoardTests(unittest.TestCase):
    def test_follow_up_rules(self):
        d = {"stage": "contacted", "contacted_on": "2026-01-01", "followups": 0}
        on = dt.date(2026, 1, 4)
        self.assertEqual(board.followup_state(d, on)[0], "due")
        self.assertEqual(board.followup_state(d, dt.date(2026, 1, 2))[0], "scheduled")
        d["followups"] = 3
        self.assertEqual(board.followup_state(d, on)[0], "stopped")
        d = {"stage": "contacted", "contacted_on": "2026-01-01", "followups": 1}
        self.assertEqual(board.followup_state(d, dt.date(2026, 2, 15))[0], "stopped")
        self.assertEqual(board.followup_state({"stage": "won"}, on)[0], "stopped")
        self.assertEqual(board.followup_state({"stage": "replied"}, on)[0], "waiting-on-you")

    def test_board_flow_and_forecast(self):
        home = tempfile.mkdtemp()
        setup_profile(home)
        run("board", "add", "--company", "Acme", "--value", "100000", "--stage", "proposal", home=home)
        run("board", "add", "--company", "Beta Labs", "--value", "50000", "--stage", "contacted", home=home)
        code, out = run("board", "move", "acme", "contract", home=home)
        self.assertIn("proposal -> contract", out)
        code, out = run("forecast", "--json", home=home)
        f = json.loads(out)
        self.assertEqual(f["commit"], 100000)
        self.assertAlmostEqual(f["likely"], 100000 * 0.8 + 50000 * 0.1)
        code, out = run("board", "followed-up", "beta", home=home)
        self.assertIn("follow-up 1", out)
        code, out = run("ics", "-o", os.path.join(home, "f.ics"), home=home)
        self.assertIn("follow-up", out)


class CheckTests(unittest.TestCase):
    def test_cold_email(self):
        home = tempfile.mkdtemp()
        setup_profile(home)
        code, out = run("check", "cold", os.path.join(FIX, "cold-bad.txt"), home=home)
        self.assertEqual(code, 1)
        self.assertIn("spam phrases", out)
        self.assertIn("opt-out", out)
        code, out = run("check", "cold", os.path.join(FIX, "cold-good.txt"), home=home)
        self.assertEqual(code, 0, out)

    def test_offer(self):
        r = checks.check_offer(open(os.path.join(FIX, "offer.md"), encoding="utf-8").read())
        self.assertEqual(r["verdict"], "READY")
        r = checks.check_offer("Only 3 spots left! We guarantee results.")
        self.assertEqual(r["verdict"], "FIX FIRST")


class DocTests(unittest.TestCase):
    def test_doc_demo_plan(self):
        home = tempfile.mkdtemp()
        setup_profile(home)
        code, out = run("doc", os.path.join(FIX, "offer.md"), "--kind", "contract", "--out", os.path.join(home, "c"), home=home)
        with open(os.path.join(home, "c.html"), encoding="utf-8") as fh:
            self.assertIn("Not legal advice", fh.read())
        code, out = run("demo", os.path.join(FIX, "demo.json"), "--out", os.path.join(home, "d.html"), home=home)
        with open(os.path.join(home, "d.html"), encoding="utf-8") as fh:
            self.assertIn("DEMO with sample data", fh.read())
        os.makedirs(os.path.join(home, "plan"))
        with open(os.path.join(home, "plan", "pricing.md"), "w", encoding="utf-8") as fh:
            fh.write("# Pricing\nStandard plan.\n")
        code, out = run("plan", home=home)
        self.assertIn("pricing", out)
        self.assertTrue(os.path.exists(os.path.join(home, "business-plan.md")))

    def test_dates_calendar(self):
        home = tempfile.mkdtemp()
        f = os.path.join(home, "launch.md")
        with open(f, "w", encoding="utf-8") as fh:
            fh.write("2026-12-20 | Waitlist live\n2027-01-10 | First customer starts\n")
        code, out = run("dates", f, "-o", os.path.join(home, "p.ics"), home=home)
        with open(os.path.join(home, "p.ics"), encoding="utf-8") as fh:
            self.assertEqual(fh.read().count("BEGIN:VEVENT"), 2)

    def test_board_stage_filter_and_reopen(self):
        home = tempfile.mkdtemp()
        run("board", "add", "--company", "Acme", "--stage", "contacted", home=home)
        run("board", "add", "--company", "Beta", "--stage", "lead", home=home)
        code, out = run("board", "list", "--stage", "lead", home=home)
        self.assertIn("beta", out)
        self.assertNotIn("acme", out)
        run("board", "followed-up", "acme", home=home)
        run("board", "followed-up", "acme", home=home)
        run("board", "move", "acme", "lost", home=home)
        run("board", "move", "acme", "contacted", home=home)
        code, out = run("board", "show", "acme", home=home)
        self.assertIn("follow-up 1 of 3", out)

    def test_numbers_scenarios_and_plan_list(self):
        home = tempfile.mkdtemp()
        code, out = run("numbers", "--price", "100", "--unit-cost", "40", "--fixed", "3000",
                        "--units", "40", "--growth", "10", "--scenarios", home=home)
        for name in ("worst", "expected", "best"):
            self.assertIn(name, out)
        os.makedirs(os.path.join(home, "plan"))
        with open(os.path.join(home, "plan", "pricing.md"), "w", encoding="utf-8") as fh:
            fh.write("# Pricing\n")
        code, out = run("plan", "--list", home=home)
        self.assertIn("written: pricing", out)
        self.assertIn("missing:", out)
        self.assertFalse(os.path.exists(os.path.join(home, "business-plan.md")))

    def test_profile_roundtrip(self):
        home = tempfile.mkdtemp()
        self.assertEqual(run("profile", home=home)[0], 2)
        setup_profile(home)
        self.assertEqual(run("profile", "get", "currency", home=home)[1].strip(), "INR")


if __name__ == "__main__":
    unittest.main()
