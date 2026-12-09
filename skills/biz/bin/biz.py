#!/usr/bin/env python3
"""biz.py - the Business Crew toolkit. Plain Python 3.8+, no installs, no network, no API keys.

  profile    your shared business profile
  numbers    one sale's profit, break-even and a month-by-month view
  ladder     three prices from what customers already spend on the problem
  range      acceptable price range from buyers' four price answers
  panel      summarise a simulated buyer panel (intent, objections, price range)
  market     rank problems by what buyers already spend on them
  board      the sales board (or --board investors): add, move, note, show, list
  due        who to follow up with today, who replied, who to stop
  forecast   what is likely to close (or be committed) this month
  ics        follow-up dates -> calendar file
  size       market size: TAM, SAM and SOM, every input sourced
  model      36-month financial model: runway, break-even, unit economics, use of funds
  deck       Markdown slides -> one HTML pitch deck, with slide checks
  terms      SAFE, convertible note and priced-round maths; term sheet scan
  dataroom   data room folders, checklist and index
  update     investor-update numbers: growth and runway
  dates      any dated plan (launch milestones) -> calendar file
  check      lint an email, a cold email or an offer before it goes out
  doc        Markdown -> branded HTML + PDF (proposals, contracts, plans, case studies)
  plan       compile the saved plan sections into one business plan
  demo       spec -> clickable demo page with sample data
  log        what you did, and when

Run any command with -h for its options.
"""

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from bizlib import board, checks, docs, fund, money, profile  # noqa: E402

VERSION = "1.0.0"


def build():
    p = argparse.ArgumentParser(prog="biz.py", description="Business Crew toolkit",
                                formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__.split("\n\n")[1])
    p.add_argument("--version", action="version", version=f"Business Crew toolkit {VERSION}")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("profile", help="your business profile")
    s.add_argument("action", nargs="?", default="show", choices=["show", "init", "path", "home", "get", "set"])
    s.add_argument("key", nargs="?")
    s.add_argument("value", nargs="*")
    s.add_argument("--force", action="store_true")
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=profile.cmd_profile)

    s = sub.add_parser("numbers", help="unit economics and a monthly view")
    s.add_argument("--price", type=float, required=True, help="price of one sale")
    s.add_argument("--unit-cost", type=float, help="direct cost of one sale")
    s.add_argument("--fixed", type=float, help="fixed costs per month")
    s.add_argument("--units", type=float, help="sales in month 1")
    s.add_argument("--growth", type=float, help="monthly growth in sales, percent")
    s.add_argument("--startup", type=float, help="one-time cost before opening")
    s.add_argument("--months", type=int, default=12)
    s.add_argument("--scenarios", action="store_true", help="worst / expected / best side by side")
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=money.cmd_numbers)

    s = sub.add_parser("ladder", help="three prices from current spend")
    s.add_argument("--spend", type=float, required=True, help="what one customer spends on the problem today")
    s.add_argument("--period", choices=["month", "year"], default="month")
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=money.cmd_ladder)

    s = sub.add_parser("range", help="acceptable price range from four price answers")
    s.add_argument("file", nargs="?", default="-", help="CSV/TSV: too_cheap, cheap, expensive, too_expensive")
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=money.cmd_range)

    s = sub.add_parser("panel", help="summarise a simulated buyer panel")
    s.add_argument("file", nargs="?", default="-", help="JSON list of buyers")
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=money.cmd_panel)

    s = sub.add_parser("market", help="rank problems by current spend")
    s.add_argument("file", nargs="?", default="-", help="CSV/TSV: problem, who_pays, spend, per, buyers, source")
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=money.cmd_market)

    s = sub.add_parser("board", help="the sales board")
    s.add_argument("action", nargs="?", default="list", choices=["list", "add", "move", "note", "show", "update", "followed-up"])
    s.add_argument("deal", nargs="?", help="deal id or a unique part of the name/company")
    s.add_argument("stage", nargs="?", help="for move: " + ", ".join(board.STAGES))
    for flag in ("--name", "--company", "--email", "--role", "--value", "--source", "--next-date", "--next-step",
                 "--close-date", "--note"):
        s.add_argument(flag)
    s.add_argument("--stage", dest="stage_opt", choices=board.ALL_STAGES, help="stage for add or list")
    s.add_argument("--board", dest="board_name", choices=list(board.BOARDS), default="sales",
                   help="sales (default) or investors")
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=board.cmd_board)

    s = sub.add_parser("due", help="today's follow-ups")
    s.add_argument("--board", dest="board_name", choices=list(board.BOARDS), default="sales")
    s.add_argument("--on", help="pretend today is YYYY-MM-DD")
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=board.cmd_due)

    s = sub.add_parser("forecast", help="this month's likely close")
    s.add_argument("--board", dest="board_name", choices=list(board.BOARDS), default="sales")
    s.add_argument("--month", help="YYYY-MM, default this month")
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=board.cmd_forecast)

    s = sub.add_parser("ics", help="follow-ups -> calendar file")
    s.add_argument("--board", dest="board_name", choices=list(board.BOARDS), default="sales")
    s.add_argument("-o", "--output")
    s.set_defaults(fn=board.cmd_ics)

    s = sub.add_parser("size", help="market size: TAM, SAM, SOM with sources")
    s.add_argument("file", nargs="?", default="-")
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=fund.cmd_size)

    s = sub.add_parser("model", help="36-month financial model, runway, unit economics, use of funds")
    s.add_argument("file", nargs="?", default="-")
    s.add_argument("--scenarios", action="store_true")
    s.add_argument("--csv")
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=fund.cmd_model)

    s = sub.add_parser("deck", help="Markdown slides -> one HTML pitch deck, with slide checks")
    s.add_argument("file", nargs="?", default="-")
    s.add_argument("--out")
    s.add_argument("--facts", help="folder of files the numbers must come from (default: the plan folder)")
    s.add_argument("--no-trace", action="store_true")
    s.set_defaults(fn=fund.cmd_deck)

    s = sub.add_parser("terms", help="SAFE / note / priced-round maths, term sheet scan")
    s.add_argument("kind", choices=["safe", "note", "round", "scan"])
    s.add_argument("file", nargs="?", default="-", help="for scan: the term sheet text")
    for flag in ("--investment", "--cap", "--discount", "--round-pre", "--round-investment", "--interest", "--months",
                 "--pre", "--pool", "--shares", "--holders"):
        s.add_argument(flag)
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=fund.cmd_terms)

    s = sub.add_parser("dataroom", help="data room folders and checklist")
    s.add_argument("action", nargs="?", default="check", choices=["init", "check"])
    s.add_argument("--dir")
    s.add_argument("--stale-days", default="90")
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=fund.cmd_dataroom)

    s = sub.add_parser("update", help="investor-update numbers: growth and runway")
    s.add_argument("file", nargs="?", default="-")
    s.add_argument("--short", action="store_true", help="version for prospects: no cash or runway")
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=fund.cmd_update)

    s = sub.add_parser("dates", help="dated plan -> calendar file")
    s.add_argument("file", nargs="?", default="-")
    s.add_argument("-o", "--output")
    s.set_defaults(fn=board.cmd_dates)

    s = sub.add_parser("check", help="lint an email or offer")
    s.add_argument("kind", choices=["email", "cold", "offer"])
    s.add_argument("file", nargs="?", default="-")
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=checks.cmd_check)

    s = sub.add_parser("doc", help="Markdown -> HTML + PDF")
    s.add_argument("file", nargs="?", default="-")
    s.add_argument("--kind", choices=["proposal", "contract", "plan", "case-study", "none"], default="none")
    s.add_argument("--out", help="output base name (no extension)")
    s.set_defaults(fn=docs.cmd_doc)

    s = sub.add_parser("plan", help="compile the business plan")
    s.add_argument("--list", action="store_true", help="only show which sections exist and which are missing")
    s.set_defaults(fn=docs.cmd_plan)

    s = sub.add_parser("demo", help="clickable demo page")
    s.add_argument("file", nargs="?", default="-", help="demo spec JSON")
    s.add_argument("--out", default="demo.html")
    s.set_defaults(fn=docs.cmd_demo)

    s = sub.add_parser("log", help="what you did")
    s.add_argument("action", nargs="?", default="list", choices=["add", "list"])
    s.add_argument("--skill")
    s.add_argument("--kind")
    s.add_argument("--deal")
    s.add_argument("--summary")
    s.add_argument("--last", type=int, default=20)
    s.set_defaults(fn=board.cmd_log)
    return p


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    args = build().parse_args(argv)
    board.use(getattr(args, "board_name", None) or "sales")
    try:
        return args.fn(args) or 0
    except FileNotFoundError as exc:
        print(f"File not found: {exc.filename}")
        return 1
    except json.JSONDecodeError as exc:
        print(f"That file is not valid JSON (line {exc.lineno}, column {exc.colno}): {exc.msg}.")
        print('Tip: amounts with letters need quotes, for example "45k" or "2cr".')
        return 1


if __name__ == "__main__":
    sys.exit(main())
