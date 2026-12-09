"""The numbers: unit economics and a 12-month view, price ladders, price ranges, buyer-panel summaries,
and ranking problems by what people already spend on them."""

import csv
import io
import statistics

from . import common


# ------------------------------------------------------------------ numbers

def cmd_numbers(args):
    if getattr(args, "scenarios", False):
        return scenarios(args)
    price, unit_cost = args.price, args.unit_cost or 0.0
    fixed, start_units = args.fixed or 0.0, args.units or 0.0
    growth = (args.growth or 0.0) / 100.0
    months = args.months
    sym = common.currency_symbol()
    unit_margin = price - unit_cost
    margin_pct = unit_margin / price * 100 if price else 0
    breakeven = fixed / unit_margin if unit_margin > 0 else None
    rows, cash, units = [], -(args.startup or 0.0), start_units
    payback = None
    for m in range(1, months + 1):
        revenue = units * price
        profit = units * unit_margin - fixed
        cash += profit
        rows.append({"month": m, "units": round(units, 1), "revenue": round(revenue, 2), "profit": round(profit, 2),
                     "cash": round(cash, 2)})
        if payback is None and cash >= 0:
            payback = m
        units *= 1 + growth
    low_point = min([r["cash"] for r in rows] + [-(args.startup or 0.0)])
    result = {"price": price, "unit_cost": unit_cost, "unit_margin": unit_margin, "margin_pct": round(margin_pct, 1),
              "fixed_monthly": fixed, "breakeven_units_month": round(breakeven, 1) if breakeven else None,
              "breakeven_units_day": round(breakeven / 30, 1) if breakeven else None,
              "cash_needed": round(-low_point, 2) if low_point < 0 else 0, "payback_month": payback, "months": rows}
    if args.json:
        common.emit_json(result)
        return 0
    print("NUMBERS  (estimates from your inputs; change any input and run again)")
    print(f"  one sale        {common.money(price, sym, 2)} price - {common.money(unit_cost, sym, 2)} direct cost = "
          f"{common.money(unit_margin, sym, 2)} ({margin_pct:.0f}% margin)")
    if unit_margin <= 0:
        print("  WARNING: each sale loses money before fixed costs. Raise the price or cut the direct cost first.")
    print(f"  fixed costs     {common.money(fixed, sym)} a month")
    if breakeven:
        print(f"  break-even      {breakeven:,.1f} sales a month (about {breakeven / 30:,.1f} a day)")
    print(f"\n  {'month':>5} {'sales':>8} {'revenue':>12} {'profit':>12} {'cash':>12}")
    for r in rows:
        print(f"  {r['month']:>5} {r['units']:>8,.0f} {common.money(r['revenue'], sym):>12} "
              f"{common.money(r['profit'], sym):>12} {common.money(r['cash'], sym):>12}")
    print(f"\n  cash you need   {common.money(result['cash_needed'], sym)} (the lowest point of the cash line)")
    print(f"  pays back       " + (f"in month {payback}" if payback else f"not within {months} months at these inputs"))
    return 0


def scenarios(args):
    """Worst / expected / best: sales 30% lower or higher, growth halved or raised by half."""
    import argparse
    sym = common.currency_symbol()
    rows = []
    for name, uf, gf in (("worst", 0.7, 0.5), ("expected", 1.0, 1.0), ("best", 1.3, 1.5)):
        a = argparse.Namespace(**vars(args))
        a.units, a.growth, a.json, a.scenarios = (args.units or 0) * uf, (args.growth or 0) * gf, True, False
        import io
        import contextlib
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            cmd_numbers(a)
        import json as _j
        d = _j.loads(buf.getvalue())
        rows.append((name, d))
    if args.json:
        common.emit_json({n: d for n, d in rows})
        return 0
    print("SCENARIOS  (worst: 30% fewer sales, half the growth; best: 30% more sales, 1.5x growth)")
    print(f"  {'':<9} {'month-1 sales':>14} {'year profit':>14} {'cash needed':>13} {'pays back':>11}")
    for name, d in rows:
        year_profit = sum(m["profit"] for m in d["months"])
        pay = f"month {d['payback_month']}" if d["payback_month"] else "not yet"
        print(f"  {name:<9} {d['months'][0]['units']:>14,.0f} {common.money(year_profit, sym):>14} "
              f"{common.money(d['cash_needed'], sym):>13} {pay:>11}")
    return 0


# ------------------------------------------------------------------ pricing

def cmd_ladder(args):
    sym = common.currency_symbol()
    spend = args.spend
    period = args.period
    yearly = spend * (12 if period == "month" else 1)
    tiers = [("entry", 0.25), ("standard", 0.45), ("premium", 0.70)]
    out = []
    for name, share in tiers:
        price_year = yearly * share
        out.append({"tier": name, "share_of_current_spend": share, "price_per_year": round(price_year, 2),
                    "price_per_month": round(price_year / 12, 2), "they_keep_per_year": round(yearly - price_year, 2)})
    if args.json:
        common.emit_json({"current_spend_per_year": yearly, "tiers": out})
        return 0
    print(f"PRICE LADDER  from what they spend today: {common.money(yearly, sym)} a year")
    for t in out:
        print(f"  {t['tier']:<9} {common.money(t['price_per_month'], sym):>10}/month  "
              f"({int(t['share_of_current_spend'] * 100)}% of today's spend, they keep {common.money(t['they_keep_per_year'], sym)} a year)")
    print("\n  A price is easiest to say yes to when it is clearly less than what the problem already costs them.")
    return 0


def price_range(rows):
    """Price-sensitivity range from four answers per buyer: too cheap, cheap (a bargain), expensive, too expensive.
    Returns the acceptable range (where 'too cheap' and 'expensive' cross, to where 'cheap' and 'too expensive' cross)."""
    keys = ("too_cheap", "cheap", "expensive", "too_expensive")
    data = [[common.num(r.get(k)) for k in keys] for r in rows]
    data = [d for d in data if all(v is not None for v in d)]
    if len(data) < 5:
        return None
    prices = sorted({v for d in data for v in d})
    n = len(data)

    def share(i, p, below):
        return sum(1 for d in data if (d[i] >= p if below else d[i] <= p)) / n

    grid = [prices[0] + (prices[-1] - prices[0]) * i / 400 for i in range(401)]

    def cross(f, g):
        """Where two curves meet; if they touch along a flat stretch, the middle of that stretch."""
        diffs = [abs(f(p) - g(p)) for p in grid]
        lo = min(diffs)
        hits = [p for p, d in zip(grid, diffs) if d <= lo + 1e-9]
        return round((hits[0] + hits[-1]) / 2, 2)
    too_cheap = lambda p: share(0, p, True)          # falls as price rises
    not_bargain = lambda p: 1 - share(1, p, True)    # rises
    too_dear = lambda p: share(3, p, False)          # rises
    not_dear = lambda p: 1 - share(2, p, False)      # falls
    low = cross(too_cheap, not_bargain)
    high = cross(too_dear, not_dear)
    sweet = cross(too_cheap, too_dear)
    return {"buyers": n, "acceptable_low": low, "acceptable_high": high, "sweet_spot": sweet,
            "median_expensive": statistics.median(d[2] for d in data)}


def read_rows(text):
    text = text.lstrip("﻿")
    delim = "\t" if text[:2000].count("\t") > text[:2000].count(",") else ","
    return [{(k or "").strip().lower(): (v or "").strip() for k, v in r.items()}
            for r in csv.DictReader(io.StringIO(text), delimiter=delim)]


def cmd_range(args):
    rows = read_rows(common.read_input(args.file))
    res = price_range(rows)
    if not res:
        print("Need at least 5 rows with columns: too_cheap, cheap, expensive, too_expensive")
        return 1
    if args.json:
        common.emit_json(res)
        return 0
    sym = common.currency_symbol()
    print(f"PRICE RANGE  from {res['buyers']} answers (four price questions each)")
    print(f"  acceptable  {common.money(res['acceptable_low'], sym)} to {common.money(res['acceptable_high'], sym)}")
    print(f"  sweet spot  about {common.money(res['sweet_spot'], sym)}")
    print("  Simulated answers are a starting point; confirm with real buyers before you commit.")
    return 0


# -------------------------------------------------------------------- panel

def cmd_panel(args):
    import json
    data = json.loads(common.read_input(args.file))
    buyers = data["buyers"] if isinstance(data, dict) else data
    n = len(buyers)
    if not n:
        print("No buyers in the file.")
        return 1
    intent = {"yes": 0, "maybe": 0, "no": 0}
    objections = {}
    for b in buyers:
        v = str(b.get("would_buy", b.get("buy", "maybe"))).lower()
        intent[v if v in intent else "maybe"] += 1
        o = (b.get("objection") or "").strip().lower()
        if o:
            objections[o] = objections.get(o, 0) + 1
    pr = price_range([{k: b.get(k) for k in ("too_cheap", "cheap", "expensive", "too_expensive")} for b in buyers])
    res = {"buyers": n, "yes_pct": round(intent["yes"] / n * 100), "maybe_pct": round(intent["maybe"] / n * 100),
           "no_pct": round(intent["no"] / n * 100),
           "top_objections": sorted(objections.items(), key=lambda kv: -kv[1])[:5], "price_range": pr}
    if args.json:
        common.emit_json(res)
        return 0
    print(f"BUYER PANEL  {n} simulated buyers (a simulation, not real customers)")
    print(f"  would buy   yes {res['yes_pct']}%   maybe {res['maybe_pct']}%   no {res['no_pct']}%")
    if res["top_objections"]:
        print("  top objections:")
        for o, c in res["top_objections"]:
            print(f"    {c:>3}  {o}")
    if pr:
        sym = common.currency_symbol()
        print(f"  price range {common.money(pr['acceptable_low'], sym)} to {common.money(pr['acceptable_high'], sym)}, "
              f"sweet spot about {common.money(pr['sweet_spot'], sym)}")
    print("\n  Treat this as a rehearsal. Real buyers paying real money is the only proof.")
    return 0


# ------------------------------------------------------------------- market

def cmd_market(args):
    rows = read_rows(common.read_input(args.file))
    items = []
    for r in rows:
        spend = common.num(r.get("spend") or r.get("current_spend") or r.get("cost"))
        per = (r.get("per") or "year").lower()
        buyers = common.num(r.get("buyers") or r.get("businesses") or 1, 1)
        if spend is None:
            continue
        yearly = spend * (12 if per.startswith("m") else 1)
        items.append({"problem": r.get("problem", "?"), "who_pays": r.get("who_pays") or r.get("who") or "",
                      "spend_per_year": yearly, "buyers": buyers, "market_per_year": yearly * buyers,
                      "source": r.get("source") or "estimate (show your working)"})
    if not items:
        print("No rows. Columns: problem, who_pays, spend, per (month|year), buyers, source")
        return 1
    items.sort(key=lambda i: -i["spend_per_year"])
    if args.json:
        common.emit_json(items)
        return 0
    sym = common.currency_symbol()
    print("PROBLEMS RANKED  by what one buyer already spends on them each year")
    for i, it in enumerate(items, 1):
        print(f"  {i}. {common.money(it['spend_per_year'], sym):>10}/yr  {it['problem'][:46]:<46} {it['who_pays'][:24]}")
        if it["buyers"] and it["buyers"] > 1:
            print(f"       {it['buyers']:,.0f} buyers you could reach -> about {common.money(it['market_per_year'], sym)} a year in total")
        print(f"       source: {it['source'][:80]}")
    print("\n  Money already leaving their account is the strongest sign someone will pay you instead.")
    return 0
