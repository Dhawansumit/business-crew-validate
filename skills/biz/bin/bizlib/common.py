"""Shared helpers for the Business Crew toolkit. Standard library only."""

import json
import os
import re
import sys

BIN_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_DIR = os.path.dirname(BIN_DIR)
DATA_DIR = os.path.join(SKILL_DIR, "data")

CURRENCY = {"USD": "$", "EUR": "€", "GBP": "£", "INR": "₹", "JPY": "¥", "AUD": "A$", "CAD": "C$",
            "SGD": "S$", "AED": "AED ", "BRL": "R$", "MXN": "MX$", "ZAR": "R", "NZD": "NZ$", "CHF": "CHF "}


def home():
    return os.environ.get("BUSINESS_CREW_HOME") or os.path.join(os.path.expanduser("~"), ".claude", "business")


def ensure_home():
    path = home()
    os.makedirs(path, exist_ok=True)
    return path


def read_input(path):
    if not path or path == "-":
        return sys.stdin.read()
    with open(path, encoding="utf-8-sig") as fh:
        return fh.read()


def emit_json(obj):
    print(json.dumps(obj, indent=2, ensure_ascii=False))


def load_data(name):
    with open(os.path.join(DATA_DIR, name), encoding="utf-8") as fh:
        return json.load(fh)


def num(value, default=None):
    if value is None:
        return default
    s = str(value).strip().lower().replace(",", "").replace("_", "")
    s = re.sub(r"^[^\d\-.]+", "", s)
    mult = 1
    if s.endswith("crore") or s.endswith("cr"):
        mult, s = 10000000, s[:-5] if s.endswith("crore") else s[:-2]
    elif s.endswith("lakh") or s.endswith("l"):
        mult, s = 100000, s[:-4] if s.endswith("lakh") else s[:-1]
    elif s.endswith("k"):
        mult, s = 1000, s[:-1]
    elif s.endswith("m"):
        mult, s = 1000000, s[:-1]
    try:
        return float(s) * mult
    except ValueError:
        return default


def _indian(n, decimals):
    """1234567.5 -> 12,34,567.50 (lakh/crore grouping)."""
    whole, _, frac = f"{abs(n):.{decimals}f}".partition(".")
    head, tail = whole[:-3], whole[-3:]
    groups = []
    while len(head) > 2:
        groups.insert(0, head[-2:])
        head = head[:-2]
    if head:
        groups.insert(0, head)
    out = ",".join(groups + [tail]) if groups else tail
    return out + (f".{frac}" if decimals else "")


def money(value, symbol=None, decimals=0):
    symbol = symbol if symbol is not None else currency_symbol()
    sign = "-" if value < 0 else ""
    if symbol == "\u20b9":
        return f"{sign}{symbol}{_indian(value, decimals)}"
    return f"{sign}{symbol}{abs(value):,.{decimals}f}"


def currency_symbol():
    from .profile import value as pv
    code = (pv("currency") or "USD").upper()
    return CURRENCY.get(code, code + " ")


def words(text):
    return re.findall(r"[^\W_]+(?:['’][^\W_]+)*", text)


def meter(score, width=20):
    filled = int(round(max(0, min(100, score)) / 100 * width))
    return "#" * filled + "." * (width - filled)
