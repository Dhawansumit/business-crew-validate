---
name: biz-pricing
description: >-
  Sets a price people will pay, with the working shown. Starts from what buyers
  already spend on the problem (tools, agencies, staff time, lost revenue),
  turns that into three prices with what each leaves the buyer, checks it
  against competitors and, if a buyer panel or survey exists, against the range
  buyers find acceptable. Good for prompts like "help me price this",
  "pricing", "is my price too low", "am I undercharging", "pick a price",
  "price tiers", or before writing an offer or proposal.
---

# biz-pricing

**You get:** a recommended price with two alternatives, the reasoning in
numbers, and the price saved to the business plan.

Toolkit: `python3 ../biz/bin/biz.py <command>` (the `biz` folder sits next to
this one; on Windows, use `py` instead of `python3` if `python3` is not found).

## 1. Load the business

`python3 ../biz/bin/biz.py profile --json`: use `what_you_sell`, `customer`,
`currency` and `country`. No profile? Run the `biz` skill's setup first.

## 2. Find what the problem costs them today

The strongest price anchor is money already leaving the buyer's account. Ask,
or estimate with the user, what one buyer spends per month or year on:

- tools or software they pay for
- agencies, freelancers or contractors
- staff time (hours x a fair hourly cost)
- revenue lost because the problem exists

If `~/.claude/business/plan/market.md` exists, use its figures. Label every
estimate as an estimate and show the arithmetic. Never invent a figure.

## 3. Build the ladder

```bash
python3 ../biz/bin/biz.py ladder --spend 15000 --period month
```

Three prices at 25%, 45% and 70% of today's spend, each with what the buyer
keeps. Lower shares make the yes easier; higher ones suit proven results.

## 4. Check it against the real world

- **Competitors**: if `plan/competitors.md` exists, place the ladder against
  their prices. Being cheapest is a position, not a strategy; say which one the
  user is choosing.
- **Buyer answers**: if a panel or survey exists with the four price questions
  (so cheap it feels suspect, good value, starting to feel pricey, more than they would pay):

```bash
python3 ../biz/bin/biz.py range answers.csv
```

The acceptable range and sweet spot come from those answers. Simulated answers
are a rehearsal; say so.

- **The margin**: run `biz-numbers` (or `python3 ../biz/bin/biz.py numbers ...`)
  to confirm the chosen price covers direct costs with room to spare.

## 5. Recommend

| Option | Price | Why |
|---|---|---|
| Recommended | ... | the one line that makes it right for this buyer |
| Lower | ... | when to use it (first customers, a pilot) |
| Higher | ... | when it is earned (proof, guarantees) |

Mention the format too: monthly, one-time, per seat, or a setup fee plus a
monthly plan, whichever matches how the buyer already pays for the problem.

## 6. Save and hand over

On the user's yes, save the decision to `~/.claude/business/plan/pricing.md`
(a short section: the anchor, the ladder, the choice and why) and set the
profile price: `python3 ../biz/bin/biz.py profile set price "4999 per month"`.

```
PRICE SET
anchor      buyers spend about 1,80,000 a year on this today (estimate, working shown)
price       4,999 a month, 33% of today's spend
margin      84% after direct costs
next        biz-offer to package it, or biz-numbers for the full month-by-month view
```

Ask: **"Lock this price in, or adjust it?"** Log it:
`python3 ../biz/bin/biz.py log add --skill biz-pricing --kind decision --summary "price: ..."`

## Never

- invent what buyers spend or what competitors charge
- present a simulated range as proof
- set a price that loses money on each sale without saying so plainly
