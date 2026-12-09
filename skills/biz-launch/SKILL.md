---
name: biz-launch
description: >-
  Plans a dated launch that starts small and earns the big day. Opens with a
  cheap real-world test (a waitlist, a pre-order with honest terms, or a paid
  pilot at a real price), sets a go/no-go rule such as a number of paying
  customers, then counts down to the public launch, and exports every date to
  a calendar file. Good for prompts like  "plan my launch", "launch plan",
  "when should I launch", "launch checklist", "go to market", "pre-orders",
  "waitlist", or "pilot".
---

# biz-launch

**You get:** a dated plan from first test to public launch, a clear go/no-go
rule, a calendar file with every milestone, and the plan saved.

Toolkit: `python3 ../biz/bin/biz.py <command>` (the `biz` folder sits next to
this one; on Windows, use `py` instead of `python3` if `python3` is not found).

## 1. Load the business

`python3 ../biz/bin/biz.py profile --json`: use `what_you_sell`, `customer`,
`price`, `stage`, `country` and `timezone`. No profile? Run the `biz` skill's
setup first. Read `plan/offer.md`, `plan/buyers.md` and `plan/ops.md` if they
exist. Ask for the hours a week the user can give and any fixed date (an
event, a season, a notice period).

## 2. Choose the real-world test

Before any public launch, prove someone pays. Pick one with the user:

| Test | Good when | What counts |
|---|---|---|
| Waitlist | the product is weeks away | sign-ups who saw the real price |
| Pre-order | delivery date is known | paid orders, with a stated ship date and a full refund if it slips |
| Paid pilot | a service or B2B product | a few buyers paying a real, possibly reduced price |

Pre-order and pilot terms are written plainly: what they get, when, and the
refund terms if it does not happen. The user takes payments in their own account; this
skill does not create payment links or invoices.

## 3. Set the go/no-go rule

One sentence, agreed before the test starts, with a number and a date:
"Go public only if 5 customers have paid by 2027-01-31; otherwise change the
offer and test again." Base the number on the break-even in
`plan/numbers.md` if it exists. Also say what "no-go" leads to: a changed
offer, a new audience, or stopping.

## 4. Write the dated plan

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

Keep the steps realistic for the hours available. Every milestone has a single
clear check. Show the plan in a table with owner and status too.

## 5. Export to the calendar

Save the lines to `launch-dates.txt`, then:

```bash
python3 ../biz/bin/biz.py dates -o launch.ics launch-dates.txt
```

The user imports `launch.ics` into their own calendar. Without `-o`, the file
goes to `~/.claude/business/plan.ics`.

## 6. The launch countdown

For the week before the public launch, list the checks as a checklist: the
offer passes `python3 ../biz/bin/biz.py check offer offer.md`, payment and
refund process tested by the user, support routine ready (from `biz-ops`),
first customers asked (not told) if they will share their honest experience.

If Creator Crew is installed (a `crew-everywhere` folder beside this one),
offer to hand the launch over to it to draft the launch posts. Drafts only;
the user posts them.

## 7. Save and hand over

On the user's yes, save `~/.claude/business/plan/launch.md`: the test, its
terms, the go/no-go rule, the dated plan and the countdown.

```
LAUNCH PLANNED
test        paid pilot, from 2027-01-04
rule        go public only if 5 have paid by 2027-01-31
launch      2027-02-21, if the rule is met
calendar    launch.ics, 7 dates
next        biz-demo for the sales calls, then biz-plan to compile it all
```

Ask: **"Start the test on these dates, or move them?"** Log it:
`python3 ../biz/bin/biz.py log add --skill biz-launch --kind plan --summary "launch: ..."`

## Never

- skip the real-world test, or move the go/no-go number after the fact
- write pre-order terms without a delivery date and a refund
- create payment links, post on social media or email anyone for the user
- invent sign-ups, orders or launch results
