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

    def test_fund_size_and_model(self):
        home = tempfile.mkdtemp()
        f = os.path.join(home, "s.json")
        good = {"tam": {"buyers": {"value": 1000, "source": "https://example.org/registry"},
                        "spend_per_year": {"value": 100, "source": "assumption: 10 interviews, median spend"}},
                "sam": {"buyers": {"value": 200, "source": "https://example.org/registry-city"},
                        "spend_per_year": {"value": 100, "source": "assumption: 10 interviews, median spend"}},
                "som": {"share": {"value": 5, "source": "assumption: two sales people for three years"}, "years": 3}}
        with open(f, "w", encoding="utf-8") as fh:
            json.dump(good, fh)
        code, out = run("size", f, "--json", home=home)
        r = json.loads(out)
        self.assertEqual((r["tam"], r["sam"], r["som"], code), (100000, 20000, 1000, 0))
        good["tam"]["buyers"]["source"] = "google"
        good["sam"]["buyers"]["value"] = 5000
        with open(f, "w", encoding="utf-8") as fh:
            json.dump(good, fh)
        code, out = run("size", f, home=home)
        self.assertEqual(code, 1)
        self.assertIn("too vague", out)
        self.assertIn("bigger than TAM", out)
        m = os.path.join(home, "m.json")
        with open(m, "w", encoding="utf-8") as fh:
            json.dump({"revenue_per_customer_month": 1000, "gross_margin_pct": 80, "cac": 2000, "churn_pct_month": 2,
                       "new_customers_month1": 10, "new_customer_growth_pct": 5, "starting_cash": "10l",
                       "other_fixed_month": 50000, "raise": "1cr", "raise_month": 1,
                       "use_of_funds": {"team": "60l", "growth": "30l"}}, fh)
        code, out = run("model", m, "--json", home=home)
        r = json.loads(out)
        self.assertEqual(len(r["months"]), 36)
        self.assertEqual(r["raise"], 10000000)
        self.assertTrue(any("use of funds" in p for p in r["problems"]))
        self.assertAlmostEqual(r["ltv"], 40000)

    def test_fund_terms(self):
        home = tempfile.mkdtemp()
        code, out = run("terms", "safe", "--investment", "100000", "--cap", "2000000", "--discount", "20",
                        "--round-pre", "8000000", "--round-investment", "2000000", "--json", home=home)
        r = json.loads(out)
        self.assertAlmostEqual(r["by_cap"], 0.05)
        self.assertAlmostEqual(r["owns_after_round"], 0.04)
        code, out = run("terms", "round", "--pre", "8000000", "--investment", "2000000", "--pool", "10",
                        "--shares", "1000000", "--json", home=home)
        r = json.loads(out)
        shares = {n: s for n, _, s in r["table"]}
        self.assertAlmostEqual(shares["new investors"], 0.2)
        self.assertAlmostEqual(shares["new option pool"], 0.1)
        bad = os.path.join(home, "ts.txt")
        with open(bad, "w", encoding="utf-8") as fh:
            fh.write("2x participating liquidation preference. Full ratchet. No-shop 60 days. Expires in 24 hours.")
        code, out = run("terms", "scan", bad, "--json", home=home)
        names = {h["clause"] for h in json.loads(out)}
        self.assertTrue({"liquidation preference above 1x", "participating preferred", "full-ratchet anti-dilution",
                         "long no-shop", "exploding offer"} <= names)
        ok = os.path.join(home, "ok.txt")
        with open(ok, "w", encoding="utf-8") as fh:
            fh.write("1x non-participating liquidation preference. Broad-based weighted average. No-shop 30 days.")
        self.assertEqual(run("terms", "scan", ok, home=home)[0], 0)

    def test_fund_deck_dataroom_update_investors(self):
        home = tempfile.mkdtemp()
        os.makedirs(os.path.join(home, "plan"))
        with open(os.path.join(home, "plan", "model.md"), "w", encoding="utf-8") as fh:
            fh.write("Revenue 120,000 in year one. Use of funds 60% team, 40% growth.\n")
        deck = os.path.join(home, "deck.md")
        with open(deck, "w", encoding="utf-8") as fh:
            fh.write("# Co\n---\n## Money\nRevenue 120,000\n---\n## Use of funds\nTeam 60%, growth 50%\n")
        code, out = run("deck", deck, "--out", os.path.join(home, "d.html"), home=home)
        self.assertEqual(code, 1)
        self.assertIn("add up to 110%", out)
        self.assertNotIn("'120,000'", out)
        run("dataroom", "init", home=home)
        open(os.path.join(home, "dataroom", "07-legal", "api-key.txt"), "w").close()
        code, out = run("dataroom", "check", home=home)
        self.assertEqual(code, 1)
        self.assertIn("api-key.txt", out)
        mt = os.path.join(home, "mt.json")
        with open(mt, "w", encoding="utf-8") as fh:
            json.dump({"months": [{"month": "2026-10", "cash": 100000, "net": -10000, "metrics": {"users": 100}},
                                  {"month": "2026-11", "cash": 90000, "net": -10000, "metrics": {"users": 150}}]}, fh)
        r = json.loads(run("update", mt, "--json", home=home)[1])
        self.assertAlmostEqual(r["metrics"]["users"]["growth_pct"], 50)
        self.assertAlmostEqual(r["runway_months"], 9)
        self.assertNotIn("90,000", run("update", mt, "--short", home=home)[1])
        run("board", "add", "--board", "investors", "--company", "Fund One", "--stage", "contacted", home=home)
        self.assertIn("fund-one", run("board", "--board", "investors", home=home)[1])
        self.assertNotIn("fund-one", run("board", home=home)[1])
        self.assertIn("follow-up 1 of 2", run("due", "--board", "investors", "--on", "2099-01-01", home=home)[1] +
                      run("board", "show", "fund-one", "--board", "investors", home=home)[1])

    def test_fund_fixes(self):
        home = tempfile.mkdtemp()
        bad = os.path.join(home, "bad.json")
        with open(bad, "w", encoding="utf-8") as fh:
            fh.write('{"raise": 45k}')
        code, out = run("model", bad, home=home)
        self.assertEqual(code, 1)
        self.assertIn("not valid JSON", out)
        ts = os.path.join(home, "ts.txt")
        with open(ts, "w", encoding="utf-8") as fh:
            fh.write("No-shop: the company will not solicit or encourage any other offers for a period of 60 days.")
        self.assertIn("long no-shop", run("terms", "scan", ts, home=home)[1])
        run("dataroom", "init", home=home)
        for f in ("06-team/founder-bios.pdf", "09-customers/customer-emails.csv"):
            open(os.path.join(home, "dataroom", f), "w").close()
        r = json.loads(run("dataroom", "check", "--json", home=home)[1])
        got = {i["item"]: i["file"] for i in r["items"]}
        self.assertIsNone(got["founder agreement and vesting"])
        self.assertIsNone(got["customer summary (no personal data)"])
        mt = os.path.join(home, "mt.json")
        with open(mt, "w", encoding="utf-8") as fh:
            json.dump({"months": [{"month": "2026-10", "cash": 100000, "metrics": {"users": 10}},
                                  {"month": "2026-11", "cash": 90000, "metrics": {"users": 12}}]}, fh)
        self.assertAlmostEqual(json.loads(run("update", mt, "--json", home=home)[1])["runway_months"], 9)
        run("board", "add", "--board", "investors", "--company", "Later Fund", "--stage", "paused",
            "--next-date", "2026-01-01", home=home)
        self.assertIn("later-fund", run("due", "--board", "investors", home=home)[1])

    def test_profile_roundtrip(self):
        home = tempfile.mkdtemp()
        self.assertEqual(run("profile", home=home)[0], 2)
        setup_profile(home)
        self.assertEqual(run("profile", "get", "currency", home=home)[1].strip(), "INR")


if __name__ == "__main__":
    unittest.main()
