---
name: biz-launch
description: >-
  Gets the business ready to open, then plans a launch that earns the big day.
  Day-one operations (tools and costs, roles and hours, routine checklists,
  licence and tax questions for a local accountant, not legal advice, and
  first-month risks), then a dated plan that opens with a cheap real-world
  test (waitlist, honest pre-order or paid pilot), a go/no-go rule, a
  countdown to the public launch and a calendar file. Good for prompts
  like "operations plan", "how will this run", "what do I need to start",
  "what tools do I need", "daily routine", "do I need a licence", "set up the
  business", "plan my launch", "launch plan", "when should I launch", "launch
  checklist", "go to market", "pre-orders", "waitlist", or "pilot".
---

# biz-launch

**You get:** a day-one operations plan, a dated plan from first test to public
launch with a go/no-go rule, a calendar file, and both saved to the plan.

Toolkit: `python3 ../biz/bin/biz.py <command>` (the `biz` folder sits next to
this one; on Windows, use `py` instead of `python3` if `python3` is not found).

**Modes:** the full run (default) does operations (steps 2 to 6), then the
launch (steps 7 to 11). "What tools do I need" prompts can run operations only;
"plan my launch" prompts the launch only. Say which mode is running.

## 1. Load the business

`python3 ../biz/bin/biz.py profile --json`: use `what_you_sell`, `customer`,
`price`, `stage`, `currency`, `country` and `timezone`. No profile? Run the
`biz` skill's setup first. Read `plan/offer.md` (what is promised),
`plan/numbers.md` (fixed costs, break-even), `plan/buyers.md` and `plan/ops.md`
if they exist, so the plan delivers the offer within the budget. Ask for the
user's hours a week and any fixed date (an event, a season, a notice period).

## 2. Walk one order through

Ask the user to describe one customer from first contact to paid and delivered.
Turn it into numbered steps, each marked with who does it and the tool it
needs. Gaps in this walk-through are the real to-do list.

## 3. Suppliers, tools, roles and hours

| Need | Option | Cost | Per | Source |
|---|---|---|---|---|
| payments | ... | ... | month or per sale | pricing page, date checked |

Cover what this business actually needs: payments, accounting, email and
domain, scheduling, delivery or stock, insurance. Costs come from the
supplier's public price page (look it up if a browser tool is available,
otherwise the user checks), or are marked `to confirm`. Note where a free plan
is enough for now. Compare the total with the fixed costs in `plan/numbers.md`
and flag any gap.

List the roles (sales, delivery, support, admin, bookkeeping), who fills each
today, and hours per week. If one person holds everything, add up the hours
and say plainly if the week does not fit. Mark which role to hand off first
and what it would cost (estimate, working shown).

## 4. Routines as checklists

```
DAILY    [ ] answer customer messages   [ ] ...
WEEKLY   [ ] send invoices and chase unpaid ones   [ ] ...
MONTHLY  [ ] reconcile the books   [ ] ...
```

Keep each list short enough to do, pulled from the walk-through, not a template.

## 5. Licences, registrations and taxes

Write these as questions for the user to verify with a local accountant or the
official government business portal for their country, for example: Which
business structure fits, and what does registering it involve? Is a sales tax
or VAT registration needed, and from what turnover? Does this activity need a
licence or permit, nationally or locally? What records must be kept, and for
how long? Is insurance required or advisable for this work? Add questions
specific to the industry (food, health, finance, data and privacy). Say
clearly: this is a checklist of questions, not legal or tax advice.

## 6. First-month risks

List 3 to 6 risks (a key supplier fails, the founder is ill, a payment
dispute, more orders than capacity), each with one cheap step taken now.

## 7. Choose the real-world test

Before any public launch, prove someone pays. Pick one with the user:

| Test | Good when | What counts |
|---|---|---|
| Waitlist | the product is weeks away | sign-ups who saw the real price |
| Pre-order | delivery date is known | paid orders, with a stated ship date and a full refund if it slips |
| Paid pilot | a service or B2B product | a few buyers paying a real, possibly reduced price |

Pre-order and pilot terms are written plainly: what they get, when, and the
refund terms if it does not happen. The user takes payments in their own
account; this skill does not create payment links or invoices.

## 8. Set the go/no-go rule

One sentence, agreed before the test starts, with a number and a date: "Go
public only if 5 customers have paid by 2027-01-31; otherwise change the offer
and test again." Base the number on the break-even in `plan/numbers.md` if it
exists, and say what "no-go" leads to: a changed offer, a new audience, or
stopping.

## 9. Write the dated plan and export it

Work forward from today's date, one milestone per line, in this exact format:

```
2026-12-14 | Test page live with real price
2026-12-21 | 20 buyer conversations done
2027-01-04 | First paid pilot starts
2027-01-31 | Go/no-go: 5 paying customers?
2027-02-07 | Fix the top 3 issues pilots raised
2027-02-21 | Public launch
2027-03-07 | Two-week review: sales, refunds, support load
```

Keep the steps realistic for the hours available; every milestone has a single
clear check. Show it as a table with owner and status too. Save the lines to
`launch-dates.txt`, then:

```bash
python3 ../biz/bin/biz.py dates -o launch.ics launch-dates.txt
```

The user imports `launch.ics` into their own calendar (no `-o`: `~/.claude/business/plan.ics`).

## 10. The launch countdown

For the week before the public launch, list the checks as a checklist: the
offer passes `python3 ../biz/bin/biz.py check offer offer.md`, payment and
refund process tested by the user, support routine ready (from step 4),
first customers asked (not told) if they will share their honest experience.

If Creator Crew is installed (a `crew-everywhere` folder beside this one),
offer to hand it the launch to draft the posts. Drafts only; the user posts.

## 11. Save and hand over

On the user's yes, save `~/.claude/business/plan/ops.md` (steps 2 to 6) and
`~/.claude/business/plan/launch.md` (the test, its terms, the go/no-go rule,
the dated plan and the countdown); a single-half mode saves only its own.

```
READY TO LAUNCH
tools       6 tools, about 4,200 a month (2 still to confirm)
hours       52 a week on one person: hand off bookkeeping first
routines    daily 4 items, weekly 5, monthly 3
to verify   5 registration questions for a local accountant
test        paid pilot, from 2027-01-04
rule        go public only if 5 have paid by 2027-01-31
launch      2027-02-21, if the rule is met
calendar    launch.ics, 7 dates
next        biz-demo for the sales calls, then biz-plan to compile it all
```

Operations only keeps the first four lines with `next` set to the launch half
of this skill to set the dates; launch only keeps the last five. Ask, by mode:

- full run: **"Run the business this way and start the test on these dates, or change a part?"**
- operations only: **"Run the business this way, or change a part?"**
- launch only: **"Start the test on these dates, or move them?"**

Log what ran: `python3 ../biz/bin/biz.py log add --skill biz-launch --kind plan --summary "ops: ..."`
`python3 ../biz/bin/biz.py log add --skill biz-launch --kind plan --summary "launch: ..."`

## Never

- state what the law requires in the user's country as fact
- invent a supplier price; mark it `to confirm`
- skip the real-world test, or move the go/no-go number after the fact
- write pre-order terms without a delivery date and a refund
- sign up for tools, accept terms, buy anything, create payment links, post on
  social media or email anyone for the user
- invent sign-ups, orders or launch results
