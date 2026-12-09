---
name: biz-offer
description: >-
  Packages what the user sells into one clear offer a buyer can say yes to: the
  buyer's problem in their own numbers, exactly what they get, the price, when
  it starts and finishes, and the refund or cancel terms (the user
  chooses), with optional honest bonuses. It must pass the offer check and uses
  no fake urgency or scarcity. Can be rendered as a proposal page. Good for prompts
  like  "write my offer", "package this", "what should I include", "make
  an offer", "one-pager", "sales page copy", or "proposal".
---

# biz-offer

**You get:** a one-page offer that passes the offer check, an optional
branded proposal file, and the offer saved to the business plan.

Toolkit: `python3 ../biz/bin/biz.py <command>` (the `biz` folder sits next to
this one; on Windows, use `py` instead of `python3` if `python3` is not found).

## 1. Load the business

`python3 ../biz/bin/biz.py profile --json`: use `what_you_sell`, `customer`,
`problem_you_solve`, `price`, `currency`, `country` and the **Proof I can
use** section. No profile? Run the `biz` skill's setup first.

Read `plan/pricing.md` for the price and `plan/market.md` for what the problem
costs. No price yet? Run `biz-pricing` first.

## 2. Collect the five parts

Every offer needs all five. Ask only for what is missing:

1. **The problem in their numbers**: what it costs the buyer now, from the
   market section or the buyer's own figures. Labelled if it is an estimate.
2. **What they get**: concrete deliverables, counted ("3 pages", "weekly
   report"), not adjectives.
3. **The price**: from `biz-pricing`, with the format (monthly, one-time,
   setup plus monthly).
4. **The timeline**: when it starts after a yes, when the first result lands.
5. **Refund or cancel terms**: The user chooses them; offer
   options (cancel any time, a refund if a stated result is missed by a date,
   a paid pilot first) and write down exactly the one they pick.

## 3. Bonuses, only if honest

A bonus is fine if it is real, useful and something the user will actually
deliver: a setup call, a template, an extra month. Give its real value or none.
No inflated "worth" figures, no bonuses that disappear tomorrow unless that is
literally true and the reason is stated.

## 4. Write the offer

Plain Markdown, in the profile's language, one page:

```
# [Outcome] for [buyer]
The problem today: ... (their numbers)
What you get: ...
Price: ...
Timeline: we start within ... of your yes; first ... by ...
Refund or cancel: ...
Next step: ...
```

Proof only from **Proof I can use**. No proof yet? Leave it out; a clear way
out does the reassuring instead.

## 5. Check it

```bash
python3 ../biz/bin/biz.py check offer offer.md
```

Fix every `FIX` line and rerun until it says `READY`. Treat `WARN` lines
seriously: a "guarantee" needs exact terms, a quote needs real permission.
Never remove an honest line just to pass; rewrite it.

## 6. Render it (optional)

```bash
python3 ../biz/bin/biz.py doc --kind proposal --out offer offer.md
```

Makes `offer.html` and, if Chrome is installed, `offer.pdf`, in the brand
colour. The user sends it from their own account.

## 7. Save and hand over

On the user's yes, save the offer to `~/.claude/business/plan/offer.md`.

```
OFFER READY
problem     about 40,000 a month in missed bookings (their numbers)
gets        booking form fix, speed fixes, monthly checks
price       4,999 a month, start within 7 days
refund      cancel any time; full refund if bookings do not improve in 60 days
check       READY, score 100
next        biz-demo to show how it works, or biz-launch to plan the first sales
```

Ask: **"Use this offer as it is, or change a part?"** Log it:
`python3 ../biz/bin/biz.py log add --skill biz-offer --kind offer --summary "offer: ..."`

## Never

- add countdowns, "only N left" or deadlines that are not literally true
- invent proof, results, testimonials or bonus values
- promise a result the user cannot control without clear terms
- create a payment link or invoice; the user does that in their own account
