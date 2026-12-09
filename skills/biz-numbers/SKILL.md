---
name: biz-numbers
description: >-
  Checks that the money works before the user commits. Takes the price, the
  direct cost of one sale, fixed monthly costs, first-month sales, growth and
  start-up cost, then shows profit per sale, break-even, a 12-month view, the
  cash needed and when it pays back, in plain words. Flags any input that loses
  money and offers best, expected and worst cases. Good for prompts like  "do
  the numbers work", "unit economics", "break-even", "how much money do I
  need", "is this profitable", "financial projection", or "cash flow".
---

# biz-numbers

**You get:** profit per sale, break-even, a month-by-month view for a year,
the cash to have ready, three scenarios, and the numbers saved to the plan.

Toolkit: `python3 ../biz/bin/biz.py <command>` (the `biz` folder sits next to
this one; on Windows, use `py` instead of `python3` if `python3` is not found).

## 1. Load the business

`python3 ../biz/bin/biz.py profile --json`: use `price`, `what_you_sell`,
`currency` and `country`. No profile? Run the `biz` skill's setup first. If
`plan/pricing.md` exists, take the price from it.

## 2. Gather six inputs

Ask in one message, and accept "not sure" (then work it out together):

| Input | Means | Example of what goes in it |
|---|---|---|
| price | what one sale brings in | the monthly fee, or one order |
| unit cost | direct cost of one sale | materials, delivery, payment fees, contractor hours |
| fixed | costs per month whatever you sell | tools, rent, your own pay if you take one |
| units | sales in month 1 | be honest: first months are slow |
| growth | monthly growth in sales, percent | 0 if unsure |
| startup | one-time cost before opening | equipment, set-up, first stock |

Every input is the user's figure or an estimate with its working written next
to it. If the user does not know a cost, list what usually goes into it and
let them put numbers on each line. Never fill one in silently.

## 3. Run it

```bash
python3 ../biz/bin/biz.py numbers --price 4999 --unit-cost 800 --fixed 30000 --units 5 --growth 20 --startup 50000
```

Show the output, then explain it in plain words:

- **margin**: what each sale leaves after its direct cost, and the percent
- **break-even**: how many sales a month cover the fixed costs
- **cash needed**: the lowest point of the cash line, the money to have ready
  before the business carries itself
- **payback**: the month the cash line turns positive, or "not within 12
  months at these inputs"

## 4. Flag the danger signs

- The output says `WARNING: each sale loses money`: stop and say so first.
  More sales make it worse. Fix the price or the direct cost before anything
  else (`biz-pricing` can help).
- Break-even needs more sales than the user can realistically make or deliver.
- Cash needed is more than the user has or can raise.
- Growth above about 15% a month for a whole year: ask what makes it likely.

## 5. Three scenarios

Offer best, expected and worst runs. Change only the uncertain inputs (usually
units and growth, sometimes unit cost) and agree each value with the user:

```bash
python3 ../biz/bin/biz.py numbers --price 4999 --unit-cost 800 --fixed 30000 --units 2 --growth 5 --startup 50000
```

| Case | Month-1 sales | Growth | Break-even month | Cash needed |
|---|---|---|---|---|
| Worst | ... | ... | from the output | from the output |
| Expected | ... | ... | ... | ... |
| Best | ... | ... | ... | ... |

Plan around the worst case being survivable.

## 6. Save and hand over

On the user's yes, save `~/.claude/business/plan/numbers.md`: the inputs with
their sources, the expected run, the scenario table and the warnings.

```
NUMBERS CHECKED (estimates from your inputs)
one sale     4,199 profit, 84% margin
break-even   about 7 sales a month
cash needed  63,811 in the expected case, more in the worst
payback      month 7 expected, not within 12 months in the worst case
next         biz-offer to package it, or biz-pricing if the margin is thin
```

Ask: **"Plan around these numbers, or change an input and run again?"** Log it:
`python3 ../biz/bin/biz.py log add --skill biz-numbers --kind decision --summary "break-even ..."`

## Never

- invent a cost, a sales figure or a growth rate
- hide a loss-making input or bury the warning below the table
- present a projection as a forecast of what will happen
- give tax or investment advice; point to a local accountant for tax
