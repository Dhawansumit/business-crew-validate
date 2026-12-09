---
name: biz-ops
description: >-
  Plans how the business runs on day one: the suppliers and tools it needs and
  what they cost, who does what and for how many hours, the daily and weekly
  routines as checklists, the licences, registrations and taxes to look into
  for the user's country (as questions for a local accountant, not legal
  advice), and the risks of the first month. Good for prompts like 
  "operations plan", "how will this run", "what do I need to start", "what
  tools do I need", "daily routine", "do I need a licence", or "set up the
  business".
---

# biz-ops

**You get:** a day-one operations plan with costs, roles, routine checklists,
a list of registration questions for an accountant, and the first-month risks,
saved to the business plan.

Toolkit: `python3 ../biz/bin/biz.py <command>` (the `biz` folder sits next to
this one; on Windows, use `py` instead of `python3` if `python3` is not found).

## 1. Load the business

`python3 ../biz/bin/biz.py profile --json`: use `what_you_sell`, `customer`,
`stage`, `currency` and `country`. No profile? Run the `biz` skill's setup
first. Read `plan/offer.md` (what is promised) and `plan/numbers.md` (the
fixed costs) if they exist, so the plan delivers the offer within the budget.

## 2. Walk one order through

Ask the user to describe one customer from first contact to paid and
delivered. Turn it into numbered steps, and mark each step with who does it
and the tool it needs. Gaps in this walk-through are the real to-do list.

## 3. Suppliers and tools

| Need | Option | Cost | Per | Source |
|---|---|---|---|---|
| payments | ... | ... | month or per sale | pricing page, date checked |

Cover what this business actually needs: payments, accounting, email and
domain, scheduling, delivery or stock, insurance. Costs come from the
supplier's public price page (look it up if a browser tool is available,
otherwise the user checks), or are marked `to confirm`. Note where a free plan
is enough for now. Compare the total with the fixed costs in `plan/numbers.md`
and flag any gap.

## 4. Roles and hours

List the roles (sales, delivery, support, admin, bookkeeping), who fills each
today, and hours per week. If one person holds everything, add up the hours
and say plainly if the week does not fit. Mark which role to hand off first
and what it would cost (estimate, working shown).

## 5. Routines as checklists

```
DAILY
[ ] answer customer messages
[ ] ...
WEEKLY
[ ] send invoices and chase unpaid ones
[ ] ...
MONTHLY
[ ] reconcile the books
[ ] ...
```

Keep each list short enough to actually do. Pull items from the order
walk-through, not from a generic template.

## 6. Licences, registrations and taxes

Write these as questions for the user to verify with a local accountant or the
official government business portal for their country. For example:

- Which business structure fits, and what does registering it involve?
- Is a sales tax or VAT registration needed, and from what turnover?
- Does this activity need a licence or permit, nationally or locally?
- What records must be kept, and for how long?
- Is insurance required or advisable for this work?

Add questions specific to the industry (food, health, finance, data and
privacy). Say clearly: this is a checklist of questions, not legal or tax
advice.

## 7. First-month risks

List 3 to 6 risks (a key supplier fails, the founder is ill, a payment
dispute, more orders than capacity), each with one cheap step taken now.

## 8. Save and hand over

On the user's yes, save `~/.claude/business/plan/ops.md` with all sections.

```
OPS PLANNED
tools       6 tools, about 4,200 a month (2 still to confirm)
hours       52 a week on one person: hand off bookkeeping first
routines    daily 4 items, weekly 5, monthly 3
to verify   5 registration questions for a local accountant
next        biz-launch to set the dates
```

Ask: **"Run the business this way, or change a part?"** Log it:
`python3 ../biz/bin/biz.py log add --skill biz-ops --kind plan --summary "ops: ..."`

## Never

- state what the law requires in the user's country as fact
- invent a supplier price; mark it `to confirm`
- sign up for tools, accept terms or buy anything for the user
