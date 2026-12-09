"""The shared business profile: one file every Business Crew skill reads."""

import os
import re

from . import common

FILE = "profile.md"

TEMPLATE = """# My Business Crew profile

<!--
Every Business Crew skill reads this one file. Fill it in once, edit any time.
Leave a line empty if it does not apply. Easier: run /biz and answer the questions.
-->

## Basics

business_name:
what_you_sell:
customer:
problem_you_solve:
price:
currency: USD
country:
language: en
timezone: auto
website:
sender_name:
sender_email:
business_address:
brand_color:
stage: idea

## Proof I can use

<!-- Real results, numbers, client quotes you have permission to use. The crew never invents proof. -->

## What makes me different

## Off limits

<!-- Claims you cannot make, clients you cannot name, industries you will not work with. -->
"""

REQUIRED = ["what_you_sell", "customer", "currency", "country"]
SECTION_RE = re.compile(r"^##\s+(.+?)\s*$", re.M)
KV_RE = re.compile(r"^([a-z_]+):[ \t]*(.*?)\s*$", re.M)


def path():
    return os.path.join(common.home(), FILE)


def parse(text):
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    parts = SECTION_RE.split(text)
    sections = {parts[i].strip(): parts[i + 1].strip() for i in range(1, len(parts) - 1, 2)}
    basics = dict(KV_RE.findall(sections.get("Basics", text)))
    empty = [n for n, b in sections.items() if n != "Basics" and not b.strip()]
    return {"basics": basics, "sections": sections, "empty_sections": empty}


def load():
    p = path()
    if not os.path.exists(p):
        return None
    with open(p, encoding="utf-8") as fh:
        return parse(fh.read())


def value(key, default=None):
    prof = load()
    if not prof:
        return default
    return prof["basics"].get(key) or default


def cmd_profile(args):
    p = path()
    if args.action == "path":
        print(p)
        return 0
    if args.action == "home":
        print(common.home())
        return 0
    if args.action == "init":
        common.ensure_home()
        if os.path.exists(p) and not args.force:
            print(f"Profile already exists: {p}")
            return 0
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(TEMPLATE)
        print(f"Created {p}")
        return 0
    prof = load()
    if prof is None:
        print("NO PROFILE YET")
        print(f"  expected at: {p}")
        print("  next step:   run the /biz skill (a few questions), or: biz.py profile init")
        return 2
    if args.action == "get":
        print(prof["basics"].get(args.key, ""))
        return 0
    if args.action == "set":
        with open(p, encoding="utf-8") as fh:
            text = fh.read()
        val = " ".join(args.value or [])
        pat = re.compile(rf"^{re.escape(args.key)}:.*$", re.M)
        text = pat.sub(f"{args.key}: {val}", text, count=1) if pat.search(text) else \
            text.replace("## Basics\n", f"## Basics\n\n{args.key}: {val}", 1)
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(text)
        print(f"{args.key}: {val}")
        return 0
    missing = [k for k in REQUIRED if not prof["basics"].get(k)]
    if args.json:
        common.emit_json({"path": p, **prof, "missing_required": missing})
        return 0
    print(f"PROFILE  {p}")
    for k, v in prof["basics"].items():
        if v:
            print(f"  {k:<18} {v}")
    print("\n  missing basics:  " + (", ".join(missing) if missing else "none"))
    print("  empty sections:  " + (", ".join(prof["empty_sections"]) if prof["empty_sections"] else "none"))
    return 0 if not missing else 3
