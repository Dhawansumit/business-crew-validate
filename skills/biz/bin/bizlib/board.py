"""The sales board: a small CRM in one JSON file, with follow-up rules, a forecast and calendar export.

Stages, in order:  lead > contacted > replied > call > proposal > contract > won   (or lost / paused)
Follow-up rules:   after contact, nudge on day 3, 7 and 14; stop at the first reply, a booked call,
                   a clear no, three follow-ups, or 30 days, whichever comes first.
"""

import datetime as dt
import json
import os
import re
import uuid

from . import common

FILE = "board.json"
STAGES = ["lead", "contacted", "replied", "call", "proposal", "contract", "won", "lost", "paused"]
OPEN = ["lead", "contacted", "replied", "call", "proposal", "contract"]
CHANCE = {"lead": 0.05, "contacted": 0.1, "replied": 0.2, "call": 0.35, "proposal": 0.5, "contract": 0.8,
          "won": 1.0, "lost": 0.0, "paused": 0.0}
CADENCE = [3, 7, 14]
MAX_FOLLOWUPS = 3
MAX_DAYS = 30
FIRST, START, WON, LOST, PAUSED = "contacted", "lead", "won", "lost", "paused"
ENGAGED = ["replied", "call", "proposal", "contract"]
COMMIT_STAGE = "contract"
NAME = "sales"

# The investor pipeline: same machinery, its own stages and a gentler follow-up rhythm.
BOARDS = {
    "sales": dict(FILE="board.json", STAGES=STAGES, OPEN=OPEN, CHANCE=CHANCE, CADENCE=CADENCE,
                  MAX_FOLLOWUPS=MAX_FOLLOWUPS, MAX_DAYS=MAX_DAYS, FIRST="contacted", START="lead", WON="won",
                  LOST="lost", PAUSED="paused", ENGAGED=ENGAGED, COMMIT_STAGE="contract"),
    "investors": dict(
        FILE="investors.json",
        STAGES=["researching", "intro-asked", "contacted", "replied", "call", "diligence", "term-sheet", "committed",
                "passed", "paused"],
        OPEN=["researching", "intro-asked", "contacted", "replied", "call", "diligence", "term-sheet"],
        CHANCE={"researching": 0.02, "intro-asked": 0.05, "contacted": 0.05, "replied": 0.15, "call": 0.25,
                "diligence": 0.4, "term-sheet": 0.7, "committed": 1.0, "passed": 0.0, "paused": 0.0},
        CADENCE=[5, 12], MAX_FOLLOWUPS=2, MAX_DAYS=30, FIRST="contacted", START="researching", WON="committed",
        LOST="passed", PAUSED="paused", ENGAGED=["intro-asked", "replied", "call", "diligence", "term-sheet"],
        COMMIT_STAGE="term-sheet"),
}
ALL_STAGES = sorted(set(BOARDS["sales"]["STAGES"]) | set(BOARDS["investors"]["STAGES"]))


def use(name):
    """Point every command at one board (sales or investors)."""
    global NAME
    NAME = name or "sales"
    globals().update(BOARDS[NAME])


def path():
    return os.path.join(common.home(), FILE)


def load():
    p = path()
    if not os.path.exists(p):
        return {"deals": []}
    with open(p, encoding="utf-8") as fh:
        return json.load(fh)


def save(board):
    common.ensure_home()
    tmp = path() + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(board, fh, indent=2, ensure_ascii=False)
    os.replace(tmp, path())


def today():
    return dt.date.today()


def make_id(name, company, existing):
    base = re.sub(r"[^a-z0-9]+", "-", (company or name or "deal").lower()).strip("-")[:20] or "deal"
    cand, i = base, 2
    while cand in existing:
        cand, i = f"{base}-{i}", i + 1
    return cand


def find(board, key):
    key = key.lower()
    for d in board["deals"]:
        if d["id"] == key:
            return d
    matches = [d for d in board["deals"] if key in d["id"] or key in (d.get("company") or "").lower()
               or key in (d.get("name") or "").lower()]
    return matches[0] if len(matches) == 1 else None


def event(deal, kind, note=""):
    deal.setdefault("history", []).append({"date": today().isoformat(), "kind": kind, "note": note})


# ------------------------------------------------------------- follow-ups

def followup_state(deal, on=None):
    """Return (status, next_date, reason)."""
    on = on or today()
    stage = deal["stage"]
    if stage == PAUSED and deal.get("next_date"):
        nxt = deal["next_date"]
        if dt.date.fromisoformat(nxt) <= on:
            return "due", nxt, f"check back in: {deal.get('next_step') or 'they asked to hear from you about now'}"
        return "scheduled", nxt, "paused until then"
    if stage in (WON, LOST, PAUSED):
        return "stopped", None, f"deal is {stage}"
    if stage in ENGAGED:
        nxt = deal.get("next_date")
        if nxt and dt.date.fromisoformat(nxt) <= on:
            return "due", nxt, f"your move: {deal.get('next_step') or 'next step'}"
        return "waiting-on-you" if stage == "replied" else "in-progress", nxt, \
            "they replied; answer them" if stage == "replied" else f"at {stage}"
    contacted = deal.get("contacted_on")
    if not contacted:
        return "not-started", None, "no first message logged yet"
    start = dt.date.fromisoformat(contacted)
    sent = deal.get("followups", 0)
    if sent >= MAX_FOLLOWUPS:
        return "stopped", None, f"{MAX_FOLLOWUPS} follow-ups sent, no reply: stop (try win-back later)"
    if (on - start).days > MAX_DAYS:
        return "stopped", None, f"{MAX_DAYS} days without a reply: stop"
    nxt = start + dt.timedelta(days=CADENCE[sent])
    return ("due" if nxt <= on else "scheduled"), nxt.isoformat(), f"follow-up {sent + 1} of {MAX_FOLLOWUPS}"


# --------------------------------------------------------------- commands

def cmd_board(args):
    board = load()
    a = args.action
    if a == "add":
        if not (args.name or args.company):
            print("Give at least --name or --company.")
            return 1
        stage = getattr(args, "stage_opt", None) or args.stage or START
        if stage not in STAGES:
            print("Stage must be one of: " + ", ".join(STAGES))
            return 1
        d = {"id": make_id(args.name, args.company, {x["id"] for x in board["deals"]}), "name": args.name or "",
             "company": args.company or "", "email": args.email or "", "role": args.role or "",
             "value": common.num(args.value, 0) or 0, "stage": stage, "source": args.source or "",
             "created": today().isoformat(), "followups": 0, "next_date": args.next_date or "",
             "next_step": args.next_step or "", "close_date": args.close_date or ""}
        if stage == FIRST:
            d["contacted_on"] = today().isoformat()
        event(d, "added", args.note or "")
        board["deals"].append(d)
        save(board)
        print(f"added  {d['id']}  ({stage})")
        return 0
    if a in ("move", "note", "show", "followed-up", "update"):
        d = find(board, args.deal or "")
        if not d:
            print(f"No single deal matches '{args.deal}'. Run: biz.py board list")
            return 1
        if a == "move":
            args.stage = args.stage or getattr(args, "stage_opt", None)
            if args.stage not in STAGES:
                print("Stage must be one of: " + ", ".join(STAGES))
                return 1
            old = d["stage"]
            d["stage"] = args.stage
            if args.stage == FIRST and (not d.get("contacted_on") or old in (LOST, PAUSED)):
                # a fresh start (or a reopened deal) restarts the follow-up clock
                d["contacted_on"] = today().isoformat()
                d["followups"] = 0
            for k in ("next_date", "next_step", "close_date"):
                if getattr(args, k, None):
                    d[k] = getattr(args, k)
            event(d, "moved", f"{old} -> {args.stage}" + (f": {args.note}" if args.note else ""))
            save(board)
            print(f"moved  {d['id']}  {old} -> {args.stage}")
            return 0
        if a == "followed-up":
            d["followups"] = d.get("followups", 0) + 1
            event(d, "follow-up", args.note or f"follow-up {d['followups']}")
            save(board)
            st = followup_state(d)
            print(f"logged follow-up {d['followups']} for {d['id']}. Next: {st[1] or '-'} ({st[2]})")
            return 0
        if a == "note":
            event(d, "note", args.note or "")
            save(board)
            print(f"noted  {d['id']}")
            return 0
        if a == "update":
            for k in ("name", "company", "email", "role", "source", "next_date", "next_step", "close_date"):
                if getattr(args, k, None):
                    d[k] = getattr(args, k)
            if args.value:
                d["value"] = common.num(args.value, d["value"])
            event(d, "updated", args.note or "")
            save(board)
            print(f"updated {d['id']}")
            return 0
        if args.json:
            common.emit_json(d)
            return 0
        sym = common.currency_symbol()
        print(f"{d['id']}  {d['name']}  {d['company']}  [{d['stage']}]  {common.money(d['value'], sym)}")
        print(f"  email {d['email'] or '-'}  role {d['role'] or '-'}  source {d['source'] or '-'}")
        st = followup_state(d)
        print(f"  follow-up: {st[0]}  next {st[1] or '-'}  ({st[2]})")
        for h in d.get("history", [])[-10:]:
            print(f"    {h['date']}  {h['kind']:<10} {h['note']}")
        return 0
    deals = board["deals"]
    wanted = getattr(args, "stage_opt", None) or args.stage
    if wanted:
        deals = [d for d in deals if d["stage"] == wanted]
    if args.json:
        common.emit_json(deals)
        return 0
    if not deals:
        if NAME == "investors":
            print("The investor board is empty. Add one: biz.py board add --board investors --company \"Fund\" --name \"Partner\" --value 2500000")
        else:
            print("The board is empty. Add a deal: biz.py board add --company \"Acme\" --name \"Jo\" --value 2000")
        return 0
    sym = common.currency_symbol()
    print("INVESTOR BOARD  (value = cheque size)" if NAME == "investors" else "BOARD")
    for stage in STAGES:
        group = [d for d in deals if d["stage"] == stage]
        if not group:
            continue
        total = sum(d["value"] for d in group)
        unit = "investor(s)" if NAME == "investors" else "deal(s)"
        print(f"  {stage.upper():<10} {len(group):>2} {unit}  {common.money(total, sym)}")
        for d in group:
            st = followup_state(d)
            flag = "  <- due" if st[0] == "due" else ("  <- reply waiting" if st[0] == "waiting-on-you" else "")
            print(f"     {d['id']:<22} {(d['company'] or d['name'])[:24]:<24} {common.money(d['value'], sym):>10}{flag}")
    return 0


def cmd_due(args):
    board = load()
    on = dt.date.fromisoformat(args.on) if args.on else today()
    groups = {"due": [], "waiting-on-you": [], "stopped": [], "scheduled": []}
    for d in board["deals"]:
        st = followup_state(d, on)
        if st[0] in groups:
            groups[st[0]].append((d, st))
    if args.json:
        common.emit_json({k: [{"id": d["id"], "next": s[1], "why": s[2]} for d, s in v] for k, v in groups.items()})
        return 0
    print(f"TODAY  {on.isoformat()}")
    labels = {"due": "FOLLOW UP NOW", "waiting-on-you": "THEY REPLIED, YOUR MOVE", "scheduled": "COMING UP",
              "stopped": "STOPPED (no more follow-ups)"}
    for key in ("waiting-on-you", "due", "scheduled", "stopped"):
        items = groups[key]
        if not items:
            continue
        print(f"\n  {labels[key]}")
        for d, st in items:
            print(f"    {d['id']:<22} {st[1] or '':<10} {st[2]}")
    if not any(groups.values()):
        print("  Nothing to do. Add deals with: biz.py board add ...")
    return 0


def cmd_forecast(args):
    board = load()
    month = args.month or today().strftime("%Y-%m")
    sym = common.currency_symbol()
    rows = []
    for d in board["deals"]:
        if d["stage"] not in OPEN and d["stage"] != WON:
            continue
        close = d.get("close_date") or ""
        if d["stage"] != WON and close and not close.startswith(month):
            continue
        if d["stage"] == WON and not any(h["kind"] == "moved" and h["date"].startswith(month) and WON in h["note"]
                                         for h in d.get("history", [])):
            continue
        rows.append(d)
    won = sum(d["value"] for d in rows if d["stage"] == WON)
    commit = won + sum(d["value"] for d in rows if d["stage"] == COMMIT_STAGE)
    likely = won + sum(d["value"] * CHANCE[d["stage"]] for d in rows if d["stage"] in OPEN)
    best = won + sum(d["value"] for d in rows if d["stage"] in OPEN)
    res = {"month": month, "won": won, "commit": commit, "likely": round(likely, 2), "best": best,
           "deals": [{"id": d["id"], "stage": d["stage"], "value": d["value"], "chance": CHANCE[d["stage"]]} for d in rows]}
    if args.json:
        common.emit_json(res)
        return 0
    inv = NAME == "investors"
    print(f"{'RAISE FORECAST' if inv else 'FORECAST'}  {month}")
    print(f"  {'committed   ' if inv else 'already won '} {common.money(won, sym)}")
    print(f"  commit       {common.money(commit, sym)}   ({'committed + term sheets' if inv else 'won + contracts out'})")
    print(f"  likely       {common.money(likely, sym)}   (each open deal weighted by its stage)")
    print(f"  best case    {common.money(best, sym)}   (every open deal closes)")
    print("\n  Chance by stage: " + ", ".join(f"{s} {int(CHANCE[s] * 100)}%" for s in OPEN))
    print("  Deals with no close date count toward this month. Set one with: biz.py board update ID --close-date YYYY-MM-DD")
    return 0


def _esc(s):
    return s.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def cmd_ics(args):
    board = load()
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Business Crew//Follow-ups//EN"]
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    n = 0
    for d in board["deals"]:
        st = followup_state(d)
        if st[1] and st[0] in ("due", "scheduled", "in-progress"):
            day = st[1].replace("-", "")
            lines += ["BEGIN:VEVENT", f"UID:{uuid.uuid4()}@business-crew", f"DTSTAMP:{stamp}",
                      f"DTSTART;VALUE=DATE:{day}", f"SUMMARY:{_esc('Follow up: ' + (d['company'] or d['name']))}",
                      f"DESCRIPTION:{_esc(st[2])}", "END:VEVENT"]
            n += 1
    lines.append("END:VCALENDAR")
    out = args.output or os.path.join(common.ensure_home(),
                                      "investor-followups.ics" if NAME == "investors" else "followups.ics")
    with open(out, "w", encoding="utf-8", newline="") as fh:
        fh.write("\r\n".join(lines) + "\r\n")
    print(f"CALENDAR  {n} follow-up(s) -> {out}")
    return 0


def cmd_dates(args):
    """Any dated plan (launch milestones) -> calendar file. Lines: 2026-12-20 | milestone"""
    text = common.read_input(args.file)
    items = re.findall(r"(\d{4}-\d{2}-\d{2})\s*\|\s*([^\n|]+)", text)
    if not items:
        print("No dated lines found. Format: 2026-12-20 | Waitlist page live")
        return 1
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Business Crew//Plan//EN"]
    for date, what in items:
        lines += ["BEGIN:VEVENT", f"UID:{uuid.uuid4()}@business-crew", f"DTSTAMP:{stamp}",
                  f"DTSTART;VALUE=DATE:{date.replace('-', '')}", f"SUMMARY:{_esc(what.strip())}", "END:VEVENT"]
    lines.append("END:VCALENDAR")
    out = args.output or os.path.join(common.ensure_home(), "plan.ics")
    with open(out, "w", encoding="utf-8", newline="") as fh:
        fh.write("\r\n".join(lines) + "\r\n")
    print(f"CALENDAR  {len(items)} date(s) -> {out}")
    return 0


# --------------------------------------------------------------------- log

def cmd_log(args):
    import csv
    p = os.path.join(common.home(), "log.csv")
    fields = ["date", "skill", "kind", "deal", "summary"]
    if args.action == "add":
        common.ensure_home()
        new = not os.path.exists(p)
        with open(p, "a", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=fields)
            if new:
                w.writeheader()
            w.writerow({"date": today().isoformat(), "skill": args.skill or "", "kind": args.kind or "",
                        "deal": args.deal or "", "summary": (args.summary or "")[:200]})
        print("logged")
        return 0
    if not os.path.exists(p):
        print("Log is empty.")
        return 0
    with open(p, encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))[-args.last:]
    for r in rows:
        print(f"{r['date']}  {r['skill']:<16} {r['kind']:<10} {r['deal']:<16} {r['summary'][:60]}")
    return 0
