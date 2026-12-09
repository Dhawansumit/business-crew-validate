"""check: lint an email or an offer before it goes out.

Email checks catch what gets cold emails ignored or flagged: length, a vague subject, spam-trigger
phrases, too many links, leftover {{placeholders}}, and, for cold email, the missing sender
details and opt-out line that anti-spam rules in most countries expect.

Offer checks make sure the essentials are there (the problem in numbers, what they get, the
price, when, and the way out) and that nothing leans on fake urgency, fake scarcity or claims
nobody can back up.
"""

import re

from . import common
from .profile import value as pv

SPAMMY = ["act now", "limited time", "urgent", "100% free", "risk-free", "guaranteed", "no obligation", "click here",
          "buy now", "once in a lifetime", "winner", "congratulations", "cash bonus", "double your", "earn money",
          "make money fast", "miracle", "no catch", "100% satisfied", "best price", "dear friend", "apply now",
          "this isn't spam", "exclusive deal", "instant access", "lowest price", "special promotion"]
FAKE_URGENCY = [r"\bonly \d+ (?:spots?|seats?|left)\b", r"\boffer ends (?:tonight|today|soon)\b", r"\blast chance\b",
                r"\bexpires? in \d+ (?:hours?|minutes?)\b", r"\bhurry\b", r"\bbefore it'?s gone\b"]
BIG_CLAIMS = [r"#1\b", r"\bnumber one\b", r"\bguarantee[sd]?\b", r"\b\d{3,}% (?:roi|return|growth)\b", r"\bbest in the world\b",
              r"\bno risk\b", r"\bproven to\b", r"\bclinically\b"]
OPT_OUT = re.compile(r"\b(?:unsubscribe|opt out|opt-out|not interested\?|reply (?:stop|no)|let me know if you'?d rather not)\b", re.I)


def check_email(text, cold=False):
    lines = text.strip().splitlines()
    subject = ""
    if lines and lines[0].lower().startswith("subject:"):
        subject = lines[0].split(":", 1)[1].strip()
        body = "\n".join(lines[1:]).strip()
    else:
        body = text.strip()
    w = common.words(body)
    low = text.lower()
    results = []

    def add(ok, label, detail):
        results.append(("ok" if ok is True else ("WARN" if ok is None else "FIX"), label, detail))

    limit = 120 if cold else 220
    add(len(w) <= limit or (None if len(w) <= limit * 1.4 else False), "length", f"{len(w)} words (aim for {limit} or fewer)")
    if subject:
        sw = len(common.words(subject))
        add(2 <= sw <= 8 or None, "subject", f"{sw} words: \"{subject[:60]}\"")
        add(not subject.isupper() and "!" not in subject or False, "subject tone", "no shouting or exclamation marks"
            if not subject.isupper() and "!" not in subject else "all caps or '!' in the subject")
    else:
        add(None, "subject", "no 'Subject:' line found")
    spam = [s for s in SPAMMY if s in low]
    add(not spam or False, "spam phrases", "none" if not spam else ", ".join(spam[:5]))
    links = len(re.findall(r"https?://", text))
    add(links <= (1 if cold else 3) or None, "links", f"{links} link(s)" + (" (one is plenty in a cold email)" if cold else ""))
    placeholders = re.findall(r"\{\{[^}]+\}\}|\[(?:name|company|first name)\]", text, re.I)
    add(not placeholders or False, "placeholders", "none" if not placeholders else "unfilled: " + ", ".join(placeholders[:4]))
    asks = len(re.findall(r"\?", body))
    add(1 <= asks <= 2 or None, "the ask", f"{asks} question(s): one clear, easy ask works best")
    you = len(re.findall(r"\b(?:you|your)\b", low))
    me = len(re.findall(r"\b(?:i|we|our|my)\b", low))
    add(you >= me or None, "about them", f"'you/your' {you} vs 'I/we' {me}")
    if cold:
        name, addr = pv("sender_name"), pv("business_address")
        has_addr = bool(addr and addr.lower()[:12] in low) or bool(re.search(r"\d{1,5}\s+\w+.*\b(street|st|road|rd|ave|avenue|lane|marg|nagar|floor)\b", low))
        add(has_addr or False, "sender address", "found" if has_addr else
            "add your business address in the footer (most anti-spam laws expect it; set business_address in your profile)")
        add(bool(OPT_OUT.search(text)) or False, "opt-out", "found" if OPT_OUT.search(text) else
            "add an easy way to say no, e.g. 'Not for you? Reply no and I won't follow up.'")
        if name:
            add(name.split()[0].lower() in low or None, "your name", "signed" if name.split()[0].lower() in low else "not signed with your name")
    fails = sum(1 for r in results if r[0] == "FIX")
    warns = sum(1 for r in results if r[0] == "WARN")
    score = max(0, 100 - fails * 20 - warns * 7)
    return {"score": score, "verdict": "READY" if fails == 0 else "FIX FIRST", "checks": results, "words": len(w)}


OFFER_PARTS = {
    "the problem in numbers": r"[$€£₹]\s?\d|\d+\s?(?:hours?|days?|%|per (?:month|year))",
    "what they get": r"\b(?:you get|includes?|what you(?:'ll)? get|deliverables?|we will|you will receive)\b",
    "the price": r"\b(?:price|cost|fee|investment|per month|/month|one-time|\$|€|£|₹)",
    "when": r"\b(?:by|within|ships?|delivered|start(?:s|ing)?|launch(?:es)?|weeks?|days?|date)\b",
    "refund or cancel terms": r"\b(?:refund|money back|cancel|no lock-?in|walk away|full refund|pause)\b",
}


def check_offer(text):
    low = text.lower()
    results = []
    for label, pat in OFFER_PARTS.items():
        ok = re.search(pat, low, re.I) is not None
        results.append(("ok" if ok else "FIX", label, "found" if ok else "missing"))
    urgency = [p for p in FAKE_URGENCY if re.search(p, low)]
    results.append(("ok" if not urgency else "FIX", "fake urgency", "none" if not urgency else "remove countdown/scarcity unless it is literally true"))
    claims = [p for p in BIG_CLAIMS if re.search(p, low)]
    results.append(("ok" if not claims else "WARN", "big claims", "none" if not claims else
                    f"{len(claims)} claim(s) to back up with proof or soften (e.g. 'guarantee' needs exact terms)"))
    testimonials = re.findall(r"\"[^\"]{20,}\"\s*[-—]\s*\w+", text)
    results.append(("WARN" if testimonials else "ok", "quotes", f"{len(testimonials)} quote(s): use only real ones you have permission for"
                    if testimonials else "none"))
    fails = sum(1 for r in results if r[0] == "FIX")
    warns = sum(1 for r in results if r[0] == "WARN")
    return {"score": max(0, 100 - fails * 15 - warns * 6), "verdict": "READY" if fails == 0 else "FIX FIRST", "checks": results}


def cmd_check(args):
    text = common.read_input(args.file)
    res = check_offer(text) if args.kind == "offer" else check_email(text, cold=args.kind == "cold")
    if args.json:
        common.emit_json(res)
        return 0
    title = {"offer": "OFFER CHECK", "cold": "COLD EMAIL CHECK", "email": "EMAIL CHECK"}[args.kind]
    print(f"{title}  score {res['score']}  {res['verdict']}")
    for status, label, detail in res["checks"]:
        print(f"  [{status:>4}] {label:<22} {detail}")
    return 0 if res["verdict"] == "READY" else 1
