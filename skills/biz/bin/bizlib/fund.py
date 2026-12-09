"""Fundraising tools: market size, a 36-month model, pitch-deck slides, round maths, the data room and
investor updates. Pure arithmetic and file work: nothing here contacts anyone or uploads anything.
"""

import datetime as dt
import html
import json
import os
import re

from . import common
from .profile import value as pv

VAGUE = {"", "internet", "google", "online", "research", "estimate", "my estimate", "guess", "various", "web",
         "chatgpt", "ai", "common knowledge", "everyone knows", "industry data", "reports"}


# ------------------------------------------------------------------ size

def _sourced(block, key, where, problems):
    item = (block or {}).get(key)
    if isinstance(item, (int, float)):
        problems.append(f"{where}.{key}: needs a source (use {{\"value\": ..., \"source\": \"...\"}})")
        return float(item), ""
    if not isinstance(item, dict) or common.num(item.get("value")) is None:
        problems.append(f"{where}.{key}: missing")
        return None, ""
    src = str(item.get("source", "")).strip()
    low = src.lower()
    if low in VAGUE or len(src) < 8:
        problems.append(f"{where}.{key}: source '{src or 'none'}' is too vague. Give a link, a named publication, "
                        f"or 'assumption: <your reasoning>'")
    elif low.startswith("assumption") and len(src) < 25:
        problems.append(f"{where}.{key}: say why you assume it ('assumption: ...' with the reasoning)")
    return common.num(item.get("value")), src


def size(spec):
    problems = []
    tb, tbs = _sourced(spec.get("tam"), "buyers", "tam", problems)
    ts, tss = _sourced(spec.get("tam"), "spend_per_year", "tam", problems)
    sb, sbs = _sourced(spec.get("sam"), "buyers", "sam", problems)
    ss, sss = _sourced(spec.get("sam"), "spend_per_year", "sam", problems)
    sh, shs = _sourced(spec.get("som"), "share", "som", problems)
    years = int(common.num((spec.get("som") or {}).get("years"), 3) or 3)
    tam = (tb or 0) * (ts or 0)
    sam = (sb or 0) * (ss or 0)
    som = sam * (sh or 0) / 100.0
    if tam and sam > tam:
        problems.append("SAM is bigger than TAM: the part you can reach cannot exceed the whole market")
    if sh is not None and sh > 20:
        problems.append(f"SOM share {sh:g}% of SAM in {years} years is very high; investors will push back. "
                        "Under 5% is typical early on unless you can show why")
    sources = [("TAM buyers", tbs), ("TAM spend a year", tss), ("SAM buyers", sbs), ("SAM spend a year", sss),
               ("SOM share", shs)]
    return {"tam": tam, "sam": sam, "som": som, "years": years, "share": sh, "problems": problems,
            "sources": [{"input": k, "source": v} for k, v in sources if v]}


def cmd_size(args):
    spec = json.loads(common.read_input(args.file))
    r = size(spec)
    if args.json:
        common.emit_json(r)
        return 1 if r["problems"] else 0
    sym = common.currency_symbol()
    print("MARKET SIZE  (a year)")
    print(f"  TAM  {common.money(r['tam'], sym):>16}   everyone who has the problem x what they spend")
    print(f"  SAM  {common.money(r['sam'], sym):>16}   the buyers you can actually reach and serve")
    print(f"  SOM  {common.money(r['som'], sym):>16}   {r['share'] or 0:g}% of SAM you aim to win in {r['years']} years")
    print("\n  SOURCES")
    for s in r["sources"]:
        print(f"    {s['input']:<17} {s['source']}")
    if r["problems"]:
        print("\n  FIX FIRST")
        for p in r["problems"]:
            print(f"    - {p}")
        return 1
    print("\n  READY: every input has a source and SOM <= SAM <= TAM")
    return 0


# ------------------------------------------------------------------ model

def run_model(a, months=36):
    arpu = common.num(a.get("revenue_per_customer_month"), 0)
    margin = common.num(a.get("gross_margin_pct"), 70) / 100.0
    cac = common.num(a.get("cac"), 0)
    churn = common.num(a.get("churn_pct_month"), 3) / 100.0
    new1 = common.num(a.get("new_customers_month1"), 0)
    growth = common.num(a.get("new_customer_growth_pct"), 0) / 100.0
    customers = common.num(a.get("starting_customers"), 0)
    cash = common.num(a.get("starting_cash"), 0)
    other = common.num(a.get("other_fixed_month"), 0)
    team = a.get("team", [])
    raise_amt = common.num(a.get("raise"), 0)
    raise_month = int(common.num(a.get("raise_month"), 1) or 1)
    rows, new = [], new1
    for m in range(1, months + 1):
        if m > 1:
            new = new * (1 + growth)
        lost = customers * churn
        customers = customers + new - lost
        revenue = customers * arpu
        gross = revenue * margin
        payroll = sum(common.num(t.get("monthly"), 0) for t in team if int(common.num(t.get("start_month"), 1)) <= m)
        marketing = new * cac
        net = gross - payroll - marketing - other
        if m == raise_month:
            cash += raise_amt
        cash += net
        rows.append({"month": m, "new": round(new, 1), "customers": round(customers, 1), "revenue": round(revenue, 2),
                     "gross_profit": round(gross, 2), "payroll": round(payroll, 2), "marketing": round(marketing, 2),
                     "other": round(other, 2), "net": round(net, 2), "cash": round(cash, 2)})
    # break-even = the first month from which every later month is profitable too
    breakeven = next((r["month"] for i, r in enumerate(rows) if all(x["net"] > 0 for x in rows[i:])), None)
    out_month = next((r["month"] for r in rows if r["cash"] < 0), None)
    peak_burn = min([r["net"] for r in rows] + [0])
    ltv = (arpu * margin / churn) if churn > 0 else None
    payback = (cac / (arpu * margin)) if arpu * margin > 0 else None
    funds = a.get("use_of_funds") or {}
    funds_total = sum(common.num(v, 0) for v in funds.values())
    problems = []
    if funds and raise_amt and abs(funds_total - raise_amt) > max(1, raise_amt * 0.005):
        problems.append(f"use of funds adds up to {funds_total:,.0f} but the raise is {raise_amt:,.0f}")
    if ltv is not None and cac and ltv / cac < 3:
        problems.append(f"lifetime value is {ltv / cac:.1f}x the cost to win a customer; investors look for 3x or more")
    if margin <= 0:
        problems.append("gross margin is zero or negative: every sale loses money")
    return {"months": rows, "breakeven_month": breakeven, "cash_runs_out_month": out_month, "peak_burn": peak_burn,
            "year_revenue": [round(sum(r["revenue"] for r in rows[i * 12:(i + 1) * 12]), 2) for i in range(months // 12)],
            "ltv": ltv, "ltv_to_cac": (ltv / cac) if (ltv and cac) else None, "cac_payback_months": payback,
            "use_of_funds": funds, "use_of_funds_total": funds_total, "raise": raise_amt, "problems": problems}


def cmd_model(args):
    a = json.loads(common.read_input(args.file))
    sym = common.currency_symbol()
    if args.scenarios:
        res = {}
        for name, gf, cf in (("worst", 0.5, 1.5), ("expected", 1.0, 1.0), ("best", 1.5, 0.75)):
            b = dict(a)
            b["new_customer_growth_pct"] = common.num(a.get("new_customer_growth_pct"), 0) * gf
            b["churn_pct_month"] = common.num(a.get("churn_pct_month"), 3) * cf
            res[name] = run_model(b)
        if args.json:
            common.emit_json({k: {x: v[x] for x in v if x != "months"} for k, v in res.items()})
            return 0
        print("SCENARIOS  (worst: half the growth, 1.5x churn; best: 1.5x growth, churn cut by a quarter)")
        print(f"  {'':<9} {'year-1 revenue':>15} {'year-3 revenue':>15} {'break-even':>11} {'cash runs out':>14}")
        for k, r in res.items():
            be = f"month {r['breakeven_month']}" if r["breakeven_month"] else "not in 36"
            out = f"month {r['cash_runs_out_month']}" if r["cash_runs_out_month"] else "never"
            print(f"  {k:<9} {common.money(r['year_revenue'][0], sym):>15} {common.money(r['year_revenue'][-1], sym):>15} "
                  f"{be:>11} {out:>14}")
        return 0
    r = run_model(a)
    if args.csv:
        import csv
        with open(args.csv, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(r["months"][0].keys()))
            w.writeheader()
            w.writerows(r["months"])
    if args.json:
        common.emit_json(r)
        return 1 if r["problems"] else 0
    print("36-MONTH MODEL")
    print(f"  {'month':>5} {'customers':>10} {'revenue':>13} {'net':>13} {'cash':>14}")
    for row in r["months"]:
        if row["month"] in (1, 3, 6, 9, 12, 18, 24, 30, 36):
            print(f"  {row['month']:>5} {row['customers']:>10,.0f} {common.money(row['revenue'], sym):>13} "
                  f"{common.money(row['net'], sym):>13} {common.money(row['cash'], sym):>14}")
    print("\n  HEADLINES")
    print("  revenue by year   " + "   ".join(f"Y{i + 1} {common.money(v, sym)}" for i, v in enumerate(r["year_revenue"])))
    print(f"  break-even        {'month ' + str(r['breakeven_month']) if r['breakeven_month'] else 'not within 36 months'}")
    print(f"  cash runs out     {'month ' + str(r['cash_runs_out_month']) if r['cash_runs_out_month'] else 'not within 36 months'}")
    print(f"  peak monthly burn {common.money(-r['peak_burn'], sym)}")
    if r["ltv"]:
        print(f"  lifetime value    {common.money(r['ltv'], sym)} per customer"
              + (f"  ({r['ltv_to_cac']:.1f}x the cost to win one)" if r["ltv_to_cac"] else ""))
    if r["cac_payback_months"]:
        print(f"  pays back its cost in {r['cac_payback_months']:.1f} months of gross profit")
    if r["use_of_funds"]:
        print("\n  USE OF FUNDS")
        for k, v in r["use_of_funds"].items():
            share = common.num(v, 0) / r["use_of_funds_total"] * 100 if r["use_of_funds_total"] else 0
            print(f"    {k:<22} {common.money(common.num(v, 0), sym):>14}  {share:4.0f}%")
    if args.csv:
        print(f"\n  CSV  {args.csv}")
    if r["problems"]:
        print("\n  CHECK")
        for p in r["problems"]:
            print(f"    - {p}")
        return 1
    return 0


# ------------------------------------------------------------------ deck

NUM_RE = re.compile(r"(?<![\w.])(\d[\d,]*(?:\.\d+)?)(\s?(?:%|x|k|m|cr|crore|lakh|l)\b)?", re.I)


def _norm_num(s):
    return s.replace(",", "").rstrip("0").rstrip(".") if "." in s else s.replace(",", "")


def _bars(block):
    rows = []
    for line in block.strip().splitlines():
        if "|" in line:
            label, val = [x.strip() for x in line.split("|", 1)]
            v = common.num(val)
            if v is not None:
                rows.append((label, v, val))
    if not rows:
        return ""
    top = max(v for _, v, _ in rows) or 1
    w, h, gap = 640, 260, 18
    bw = (w - gap * (len(rows) + 1)) / len(rows)
    parts = [f'<svg viewBox="0 0 {w} {h + 50}" class="chart">']
    for i, (label, v, raw) in enumerate(rows):
        bh = max(2, v / top * h)
        x = gap + i * (bw + gap)
        parts.append(f'<rect x="{x:.1f}" y="{h - bh:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="6" fill="var(--c)"/>')
        parts.append(f'<text x="{x + bw / 2:.1f}" y="{h - bh - 8:.1f}" text-anchor="middle" font-size="16" '
                     f'font-weight="700">{html.escape(raw)}</text>')
        parts.append(f'<text x="{x + bw / 2:.1f}" y="{h + 28}" text-anchor="middle" font-size="15" '
                     f'fill="#5c6275">{html.escape(label)}</text>')
    parts.append("</svg>")
    return "".join(parts)


def lint_slides(slides, facts_text):
    issues = []
    facts = {_norm_num(m.group(1)) for m in NUM_RE.finditer(facts_text or "")}
    if not 8 <= len(slides) <= 14:
        issues.append(f"{len(slides)} slides: aim for 10 to 12 (8 to 14 at most)")
    for i, s in enumerate(slides, 1):
        body = re.sub(r"```.*?```", "", s, flags=re.S)
        text = re.sub(r"^#+\s.*$", "", body, flags=re.M)
        n = len(re.findall(r"[A-Za-z0-9']+", text))
        if n > 40:
            issues.append(f"slide {i}: {n} words; keep it to 40 or fewer (say the rest out loud)")
        if facts_text is not None:
            for m in NUM_RE.finditer(s):
                v = _norm_num(m.group(1))
                if len(v) >= 2 and v not in facts and not re.fullmatch(r"(19|20)\d\d", v):
                    issues.append(f"slide {i}: '{m.group(0).strip()}' is not in your plan files; trace it or remove it")
        pct = [common.num(x) for x in re.findall(r"(\d+(?:\.\d+)?)\s?%", s)]
        if re.search(r"use of funds", s, re.I) and pct and abs(sum(pct) - 100) > 1:
            issues.append(f"slide {i}: use-of-funds percentages add up to {sum(pct):g}%, not 100%")
    return issues


def cmd_deck(args):
    md = common.read_input(args.file)
    slides = [s.strip() for s in re.split(r"^\s*---\s*$", md, flags=re.M) if s.strip()]
    facts = None
    if not args.no_trace:
        folder = args.facts or os.path.join(common.home(), "plan")
        if os.path.isdir(folder):
            facts = ""
            for f in sorted(os.listdir(folder)):
                if f.endswith((".md", ".json", ".csv", ".txt")):
                    with open(os.path.join(folder, f), encoding="utf-8", errors="ignore") as fh:
                        facts += fh.read() + "\n"
    issues = lint_slides(slides, facts)
    from .docs import md_to_html
    color = "#" + (pv("brand_color") or "#2f6fe4").lstrip("#")
    name = pv("business_name") or "Pitch deck"
    secs = []
    for i, s in enumerate(slides, 1):
        s2 = re.sub(r"```bar\n(.*?)```", lambda m: "\n@@CHART" + str(len(secs)) + "@@\n", s, flags=re.S)
        charts = re.findall(r"```bar\n(.*?)```", s, flags=re.S)
        body = md_to_html(s2)
        for c in charts:
            body = re.sub(r"(<p>)?@@CHART\d+@@(</p>)?", _bars(c), body, count=1)
        secs.append(f'<section class="slide{" title" if i == 1 else ""}"><div class="inner">{body}</div>'
                    f'<div class="num">{i} / {len(slides)}</div></section>')
    page = f"""<!doctype html><html><head><meta charset="utf-8"><title>{html.escape(name)}</title>
<meta name="viewport" content="width=device-width, initial-scale=1"><style>
:root {{ --c: {color}; }}
* {{ box-sizing: border-box; }}
body {{ margin: 0; background: #11131a; font-family: -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif; color: #1d2230; }}
.slide {{ width: 100vw; height: 56.25vw; max-height: 100vh; max-width: 177.78vh; margin: auto; background: #fff; position: relative;
         display: none; overflow: hidden; border-top: 10px solid var(--c); }}
.slide.on {{ display: block; }}
.inner {{ position: absolute; inset: 7% 8% 10%; font-size: 2.1vmin; line-height: 1.45; }}
h1 {{ font-size: 6vmin; margin: 0 0 2vmin; letter-spacing: -0.02em; }}
h2 {{ font-size: 4.6vmin; margin: 0 0 3vmin; color: var(--c); letter-spacing: -0.01em; }}
p, li {{ font-size: 2.9vmin; }}
li {{ margin: 1.2vmin 0; }}
table {{ border-collapse: collapse; width: 100%; font-size: 2.4vmin; }}
th {{ background: var(--c); color: #fff; padding: 1vmin 1.4vmin; text-align: left; }}
td {{ border-bottom: 1px solid #e3e5ec; padding: 1vmin 1.4vmin; }}
.title {{ background: linear-gradient(135deg, var(--c), #11131a); color: #fff; }}
.title h1 {{ font-size: 9vmin; margin-top: 12vmin; }} .title h2, .title p {{ color: #fff; opacity: .9; }}
.chart {{ width: 70%; display: block; margin: 2vmin auto; }}
.num {{ position: absolute; right: 3%; bottom: 3%; font-size: 1.8vmin; color: #9aa0b4; }}
@media print {{ @page {{ size: 13.333in 7.5in; margin: 0; }} body {{ background: #fff; }}
  .slide {{ display: block !important; width: 13.333in; height: 7.5in; max-width: none; max-height: none;
           page-break-after: always; }} .inner {{ font-size: 15px; }} h1 {{ font-size: 44px; }} h2 {{ font-size: 32px; }}
  p, li {{ font-size: 21px; }} .title h1 {{ font-size: 64px; margin-top: 90px; }} }}
</style></head><body>
{''.join(secs)}
<script>
var s=document.querySelectorAll('.slide'),i=0;function go(n){{s[i].classList.remove('on');i=Math.max(0,Math.min(s.length-1,n));s[i].classList.add('on');}}
s[0].classList.add('on');document.addEventListener('keydown',function(e){{if(['ArrowRight','PageDown',' '].includes(e.key))go(i+1);if(['ArrowLeft','PageUp'].includes(e.key))go(i-1);}});
document.addEventListener('click',function(e){{go(e.clientX>innerWidth/2?i+1:i-1);}});
</script></body></html>"""
    out = args.out or os.path.join(common.ensure_home(), "deck.html")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(page)
    print(f"DECK  {len(slides)} slides -> {out}")
    print("  Arrow keys or click to move. Print to PDF for one slide a page.")
    if facts is None and not args.no_trace:
        print("  (no plan folder found, so numbers were not traced)")
    if issues:
        print("\n  FIX FIRST")
        for x in issues:
            print(f"    - {x}")
        return 1
    print("  READY: slide count, words per slide and numbers check out")
    return 0


# ------------------------------------------------------------------ terms

def _pct(x):
    return f"{x * 100:.2f}%"


def round_table(pre, investment, pool_pct, shares, holders):
    """Priced round with the option pool created before the money comes in (the usual ask)."""
    post = pre + investment
    p = pool_pct / 100.0
    k = p * post / pre
    if k >= 1:
        raise ValueError("pool too large for this round")
    pool_new = k * shares / (1 - k)
    price = pre / (shares + pool_new)
    inv_shares = investment / price
    total = shares + pool_new + inv_shares
    rows = [(h, n, n / total) for h, n in holders.items()]
    rows += [("new option pool", pool_new, pool_new / total), ("new investors", inv_shares, inv_shares / total)]
    return {"price_per_share": price, "post_money": post, "effective_pre_money": price * shares,
            "new_pool_shares": pool_new, "investor_shares": inv_shares, "total_shares": total, "table": rows}


def _holders(text, shares):
    if not text:
        return {"existing holders": shares}
    out = {}
    for part in text.split(","):
        if "=" in part:
            k, v = part.split("=", 1)
            out[k.strip()] = common.num(v, 0)
    return out


def convert(investment, cap, discount, round_pre, round_inv, interest_pct=0.0, months=0, post_money_cap=True):
    """What a SAFE or convertible note owns once a priced round happens (simplified, ownership based)."""
    principal = investment * (1 + interest_pct / 100.0 * months / 12.0)
    by_cap = principal / cap if cap else 0
    if not post_money_cap and cap:
        by_cap = principal / (cap + principal)
    by_disc = principal / (round_pre * (1 - discount / 100.0)) if discount and round_pre else 0
    before_round = max(by_cap, by_disc)
    after = before_round * (round_pre / (round_pre + round_inv)) if round_pre else before_round
    return {"converting_amount": principal, "by_cap": by_cap, "by_discount": by_disc,
            "method": "cap" if by_cap >= by_disc else "discount", "owns_before_round": before_round,
            "owns_after_round": after}


TRAPS = [
    (r"(\d+(?:\.\d+)?)\s*x\s*(?:(?:non-?\s?)?participating\s*)?liquidation preference|liquidation preference of (\d+(?:\.\d+)?)\s*x",
     "liquidation preference above 1x",
     "Investors get back more than they put in before anyone else is paid. 1x is the norm.",
     lambda m: float(m.group(1) or m.group(2) or 1) > 1),
    (r"(?<!non-)(?<!non )\bparticipating\b", "participating preferred",
     "Investors take their money back AND a share of what is left (double dip).", None),
    (r"full[- ]ratchet", "full-ratchet anti-dilution",
     "If a later round is cheaper, their price resets all the way down, at your expense. Broad-based weighted average is the norm.", None),
    (r"redemption|redeem(?:able)?", "redemption right",
     "Investors can force the company to buy back their shares after a date. Ask when and how it is paid for.", None),
    (r"cumulative dividend", "cumulative dividends",
     "Unpaid dividends pile up and are owed later, eating into what founders get.", None),
    (r"investors?.{0,40}(three of five|two of three|2 of 3|3 of 5|majority|control).{0,30}board|"
     r"board.{0,40}(majority|three of five|two of three|2 of 3|3 of 5).{0,40}investor",
     "investor control of the board", "Who controls the board decides who runs the company. Count the seats.", None),
    (r"protective provisions?|veto|consent of (?:the )?(?:majority of )?(?:preferred|investors?)", "investor vetoes",
     "List exactly what needs their consent; operating decisions (budget, hiring) should not.", None),
    (r"pay[- ]to[- ]play", "pay-to-play", "Investors who do not join later rounds lose rights; usually fine, check the details.", None),
    (r"drag[- ]along", "drag-along",
     "A majority can force everyone to sell. Check whose majority and any minimum price.", None),
    (r"no[- ]shop.{0,120}?(\d+)\s*days|exclusivity.{0,120}?(\d+)\s*days", "long no-shop",
     "You cannot talk to other investors for this period. Over 30 to 45 days is long.",
     lambda m: int(m.group(1) or m.group(2) or 0) > 45),
    (r"(?:expires?|valid|lapse).{0,40}?(\d+)\s*(hours?|business days?|days?)", "exploding offer",
     "A very short deadline is pressure. You can ask for time to get advice.",
     lambda m: int(m.group(1)) <= (72 if m.group(2).lower().startswith("hour") else 3)),
    (r"vesting.{0,60}(reset|re-?vest|restart)|re-?vest", "founder re-vesting",
     "Your existing shares start vesting again. Ask for credit for time already served.", None),
    (r"super pro[- ]rata", "super pro-rata",
     "They can buy more than their share in later rounds, which can crowd out new investors.", None),
]


def scan_terms(text):
    flat = re.sub(r"\s+", " ", text)
    hits = []
    for pat, title, why, test in TRAPS:
        m = re.search(pat, flat, re.I)
        if m and (test is None or test(m)):
            start = max(0, m.start() - 60)
            hits.append({"clause": title, "why": why, "text": flat[start:m.end() + 60].strip()})
    return hits


def cmd_terms(args):
    sym = common.currency_symbol()
    if args.kind == "scan":
        hits = scan_terms(common.read_input(args.file))
        if args.json:
            common.emit_json(hits)
            return 1 if hits else 0
        print("TERM SHEET SCAN  (plain-English flags, not legal advice)")
        if not hits:
            print("  No common traps found by this scan. A lawyer should still read every clause.")
            return 0
        for h in hits:
            print(f"\n  ASK YOUR LAWYER: {h['clause']}")
            print(f"    {h['why']}")
            print(f"    \"...{h['text']}...\"")
        return 1
    if args.kind == "round":
        if not (args.pre and args.investment and args.shares):
            print("round needs --pre, --investment and --shares (and optionally --pool, --holders)")
            return 1
        shares = common.num(args.shares)
        r = round_table(common.num(args.pre), common.num(args.investment), common.num(args.pool, 0) or 0, shares,
                        _holders(args.holders, shares))
        if args.json:
            common.emit_json(r)
            return 0
        print("PRICED ROUND  (estimate; your lawyer's cap table is the real one)")
        print(f"  price per share     {common.money(r['price_per_share'], sym, 4)}")
        print(f"  post-money          {common.money(r['post_money'], sym)}")
        print(f"  effective pre-money {common.money(r['effective_pre_money'], sym)}   "
              "(lower than the headline when the new pool comes out of the pre-money)")
        print("\n  CAP TABLE AFTER THE ROUND")
        for name, n, share in r["table"]:
            print(f"    {name:<20} {n:>14,.0f} shares  {_pct(share):>8}")
        return 0
    if args.kind in ("safe", "note"):
        if not args.investment or not (args.cap or args.discount):
            print(f"{args.kind} needs --investment and --cap and/or --discount")
            return 1
        r = convert(common.num(args.investment), common.num(args.cap, 0), common.num(args.discount, 0) or 0,
                    common.num(args.round_pre, 0) or 0, common.num(args.round_investment, 0) or 0,
                    common.num(args.interest, 0) or 0 if args.kind == "note" else 0,
                    common.num(args.months, 0) or 0 if args.kind == "note" else 0,
                    post_money_cap=(args.kind == "safe"))
        if args.json:
            common.emit_json(r)
            return 0
        label = "SAFE (post-money cap)" if args.kind == "safe" else "CONVERTIBLE NOTE (pre-money cap)"
        print(f"{label}  (simplified estimate, not legal advice)")
        if args.kind == "note":
            print(f"  converts with interest  {common.money(r['converting_amount'], sym)}")
        if args.cap:
            print(f"  at the cap              owns {_pct(r['by_cap'])}")
        if r["by_discount"]:
            print(f"  at the discount         owns {_pct(r['by_discount'])}")
        print(f"  converts by             the {r['method']} (whichever gives the investor more)")
        if args.round_pre:
            print(f"  after the priced round  owns {_pct(r['owns_after_round'])}  "
                  f"(new money dilutes everyone by {_pct(common.num(args.round_investment, 0) / (common.num(args.round_pre) + common.num(args.round_investment, 0)))})")
        return 0
    print("Kinds: safe, note, round, scan")
    return 1


# ------------------------------------------------------------------ data room

ROOM = ["01-company", "02-pitch-deck", "03-financials", "04-market", "05-product", "06-team", "07-legal",
        "08-cap-table", "09-customers"]
CHECKLIST = [
    ("01-company", "one-page company overview", r"overview|one-?pager|summary"),
    ("01-company", "incorporation certificate", r"incorporat|certificate|registration|coi"),
    ("01-company", "company constitution (articles, bylaws, MoA/AoA)", r"articles|bylaws|moa|aoa|constitution|charter"),
    ("02-pitch-deck", "current pitch deck", r"deck|pitch"),
    ("03-financials", "financial model", r"model"),
    ("03-financials", "monthly accounts (profit and loss)", r"p&?l|profit|income|accounts|management"),
    ("03-financials", "bank statement or cash position", r"bank|cash"),
    ("03-financials", "budget and use of funds", r"budget|use[- ]of[- ]funds"),
    ("03-financials", "tax filings", r"tax|gst|vat|itr"),
    ("04-market", "market size with sources", r"market|tam|size"),
    ("04-market", "competitor map", r"compet"),
    ("05-product", "product overview or demo", r"product|demo|roadmap"),
    ("05-product", "key metrics", r"metric|kpi|dashboard"),
    ("06-team", "team bios", r"team|bio|founder"),
    ("06-team", "employment or contractor agreements (signed)", r"employ|contract|offer"),
    ("06-team", "founder agreement and vesting", r"founder.{0,3}(agreement|sha|terms)|vesting|shareholder"),
    ("07-legal", "IP assignment from founders and contractors", r"\bip\b|intellectual|assign"),
    ("07-legal", "trademarks or patents", r"trademark|patent"),
    ("07-legal", "key contracts (customers, suppliers)", r"agreement|contract|msa"),
    ("07-legal", "licences and permits", r"licen[cs]e|permit|registration"),
    ("08-cap-table", "current cap table", r"cap[- ]?table|shareholding|captable"),
    ("08-cap-table", "past funding documents (SAFEs, notes, rounds)", r"safe|note|round|subscription|sha|ssa"),
    ("08-cap-table", "option plan (ESOP)", r"esop|option"),
    ("09-customers", "customer summary (no personal data)", r"summary|overview|customers?.{0,3}(count|metrics|by)"),
    ("09-customers", "case studies or references", r"case|reference|testimonial"),
]
NEVER = r"password|passwd|secret|\.env$|api[-_ ]?key|private[-_ ]?key|\.pem$|passport|aadhaar|aadhar|pan[-_ ]?card|" \
        r"driving|licen[cs]e[-_ ]scan|ssn|social[-_ ]security|bank[-_ ]?login|credential|raw[-_ ]customers?|" \
        r"customer[-_ ]emails?|contacts?\.csv"
EARLY = {"01-company", "02-pitch-deck", "04-market", "05-product", "06-team"}


def cmd_dataroom(args):
    root = args.dir or os.path.join(common.home(), "dataroom")
    if args.action == "init":
        for d in ROOM:
            os.makedirs(os.path.join(root, d), exist_ok=True)
        print(f"DATA ROOM  folders ready in {root}")
        for d in ROOM:
            print(f"  {d}")
        print("Put files in, then run: biz.py dataroom check")
        return 0
    if not os.path.isdir(root):
        print(f"No data room at {root}. Start one with: biz.py dataroom init")
        return 1
    files = {}
    for d in ROOM:
        p = os.path.join(root, d)
        files[d] = sorted(f for f in os.listdir(p) if not f.startswith(".") and f != "INDEX.md") if os.path.isdir(p) else []
    stale_days = int(args.stale_days)
    now = dt.datetime.now().timestamp()
    rows, danger, stale = [], [], []
    for d, fs in files.items():
        for f in fs:
            full = os.path.join(root, d, f)
            if re.search(NEVER, f, re.I):
                danger.append(f"{d}/{f}")
            age = (now - os.path.getmtime(full)) / 86400
            m = re.search(r"(20\d\d)[-_]?(\d\d)", f)
            if m:
                try:
                    age = (dt.datetime.now() - dt.datetime(int(m.group(1)), int(m.group(2)), 1)).days
                except ValueError:
                    pass
            if d == "03-financials" and age > stale_days:
                stale.append(f"{d}/{f}")
    for d, label, pat in CHECKLIST:
        hit = next((f for f in files.get(d, []) if re.search(pat, f, re.I) and not re.search(NEVER, f, re.I)), None)
        rows.append({"folder": d, "item": label, "file": hit, "share": "early" if d in EARLY else "after term sheet"})
    have = sum(1 for r in rows if r["file"])
    index = [f"# Data room index", "", f"{pv('business_name') or ''} . updated {dt.date.today().isoformat()}", ""]
    for d in ROOM:
        index.append(f"## {d}")
        index += [f"- {f}" for f in files[d]] or ["- (empty)"]
        index.append("")
    with open(os.path.join(root, "INDEX.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(index))
    if args.json:
        common.emit_json({"have": have, "of": len(rows), "items": rows, "never": danger, "stale": stale})
        return 1 if danger else 0
    print(f"DATA ROOM  {have} of {len(rows)} items  ({root})")
    for r in rows:
        mark = "ok  " if r["file"] else "MISS"
        print(f"  {mark} {r['folder']:<14} {r['item']:<48} {r['file'] or ''}")
    if stale:
        print(f"\n  OUT OF DATE (financials older than {stale_days} days)")
        for s in stale:
            print(f"    {s}")
    if danger:
        print("\n  REMOVE NOW (never belongs in a data room)")
        for s in danger:
            print(f"    {s}")
    print("\n  Share early: company, deck, market, product, team. After a term sheet: financial detail, legal, cap table, customers.")
    print(f"  Index written to {os.path.join(root, 'INDEX.md')}. Nothing was uploaded or shared.")
    return 1 if danger else 0


# ------------------------------------------------------------------ updates

def cmd_update(args):
    data = json.loads(common.read_input(args.file))
    months = sorted(data.get("months", []), key=lambda m: m["month"])
    if len(months) < 1:
        print("Need at least one month: {\"months\": [{\"month\": \"2026-11\", \"cash\": ..., \"net\": ..., \"metrics\": {...}}]}")
        return 1
    for i, m in enumerate(months):
        # no net given: work it out from the change in cash, leaving out money raised that month
        if m.get("net") is None and i > 0 and m.get("cash") is not None and months[i - 1].get("cash") is not None:
            m["net"] = common.num(m["cash"]) - common.num(months[i - 1]["cash"]) - common.num(m.get("raised"), 0)
    cur, prev = months[-1], (months[-2] if len(months) > 1 else None)
    sym = common.currency_symbol()
    growth = {}
    for k, v in cur.get("metrics", {}).items():
        pv_ = (prev or {}).get("metrics", {}).get(k)
        g = ((common.num(v) - common.num(pv_)) / common.num(pv_) * 100) if pv_ not in (None, 0, "0") and common.num(pv_) else None
        growth[k] = {"value": common.num(v), "previous": common.num(pv_) if pv_ is not None else None, "growth_pct": g}
    nets = [common.num(m.get("net"), 0) for m in months[-3:] if m.get("net") is not None]
    burn = -sum(nets) / len(nets) if nets else 0
    cash = common.num(cur.get("cash"))
    runway = (cash / burn) if (cash is not None and burn > 0) else None
    res = {"month": cur["month"], "metrics": growth, "cash": cash, "avg_net_burn": burn, "runway_months": runway}
    if args.json:
        common.emit_json(res)
        return 0
    print(f"INVESTOR UPDATE NUMBERS  {cur['month']}" + ("  (short version: no cash or runway)" if args.short else ""))
    for k, g in growth.items():
        gs = f"{g['growth_pct']:+.0f}% on last month" if g["growth_pct"] is not None else "first month"
        print(f"  {k:<20} {g['value']:>14,.0f}   {gs}")
    if not args.short:
        print(f"  {'cash':<20} {common.money(cash or 0, sym):>14}")
        if burn > 0:
            print(f"  {'avg net burn (3 mo)':<20} {common.money(burn, sym):>14}")
            print(f"  {'runway':<20} {runway:>11.1f} months" if runway is not None else "")
        else:
            print("  not burning cash (net positive on average)")
    return 0
