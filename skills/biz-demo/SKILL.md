---
name: biz-demo
description: >-
  Lets buyers see how the product will work while it is still an idea. From a
  small JSON description of the buyer's list, the action and the result, it
  makes a local web page in the brand colour where one click walks sample
  items to done and adds up the result, always labelled DEMO with sample data.
  Includes how to use it honestly in a sales call. Good for prompts like
  "make a demo page", "mock it up", "show how it works", "prototype", "I need
  something to show buyers", or "clickable demo".
---

# biz-demo

**You get:** a single demo page the user can open, share or screen-share, and
a short honest script for showing it.

Toolkit: `python3 ../biz/bin/biz.py <command>` (the `biz` folder sits next to
this one; on Windows, use `py` instead of `python3` if `python3` is not found).

## 1. Load the business

`python3 ../biz/bin/biz.py profile --json`: use `what_you_sell`, `customer`,
`problem_you_solve`, `currency` and `brand_color`. No profile? Run the `biz`
skill's setup first. Read `plan/offer.md` if it exists: the demo should show
what the offer promises, nothing more.

## 2. Find the one moment

A good demo shows one thing: the buyer's problem being handled. Ask the user:

- What does the buyer have in front of them today (a list of what)?
- What single action would they take (the button)?
- What steps does each item go through?
- What number goes up at the end (money recovered, hours saved, orders sent)?

## 3. Write the spec

Save as `demo.json`:

```json
{
  "title": "Invoice follow-up",
  "problem": "Watch overdue invoices get chased and paid",
  "button": "Chase overdue invoices",
  "steps": ["overdue", "reminder sent", "replied", "paid"],
  "columns": ["client", "invoice", "amount"],
  "records": [
    {"client": "Sample Co A", "invoice": "INV-101", "amount": 1200},
    {"client": "Sample Co B", "invoice": "INV-102", "amount": 850}
  ],
  "metric": "collected (sample)",
  "metric_from": "amount",
  "metric_prefix": ""
}
```

- `title`, `records` and `steps` are required.
- `columns` picks which record fields show (default: all of them).
- `metric_from` is the field added to the total as each record finishes;
  `metric_prefix` (or `metric_suffix`) adds the currency symbol or a unit.
- Optional: `color` overrides the brand colour, `step_ms` sets the speed.

Records are clearly made-up sample data: invented names like "Sample Co A",
round figures, never real customers or real people's details. 5 to 10 records
is plenty. Keep amounts realistic for this buyer.

## 4. Build it

```bash
python3 ../biz/bin/biz.py demo demo.json --out demo.html
```

Open `demo.html` in a browser and click the button. The banner saying it is a
demo with sample data is always there; never remove or hide it. If the user
wants it to look closer to the real product (layout, wording, extra screens),
edit the page, keeping the banner and the sample labels.

## 5. Use it honestly

A short script for a sales call:

1. "This is a demo with sample data, to show how it will work."
2. Name their problem in their numbers, then click the button.
3. "With your data, this list would be your overdue invoices."
4. Ask: "Is this the part that would matter most to you?"

Say what exists today and what does not. Never let a buyer believe the product
is live if it is not. If they want it, move to the offer and its timeline.

## 6. Hand over

```
DEMO BUILT
file        demo.html (opens in any browser, no server)
shows       8 sample invoices moving overdue to paid, total collected
label       DEMO with sample data, on every view
next        biz-launch to book the first calls, or biz-offer to send after the demo
```

Ask: **"Use this demo in your next call, or change what it shows?"** Log it:
`python3 ../biz/bin/biz.py log add --skill biz-demo --kind demo --summary "demo: ..."`

## Never

- use real customer data or real people's names in the records
- remove the DEMO banner or present the demo as the live product
- show a feature or result the offer does not promise
- claim the sample numbers are results anyone achieved
