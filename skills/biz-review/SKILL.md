---
name: biz-review
description: >-
  Puts the idea in front of a simulated review panel before real money goes in.
  Three or four independent lenses (a sceptical investor, the operator who has
  to deliver it, a target customer, a rival) each score it 1 to 10, name the
  biggest risk and the one change that would raise their score, then the panel
  gives a verdict: go, change first, or stop. A rehearsal, not evidence. Good
  for prompts like  "review my idea", "is this a good idea", "poke holes in
  this", "what am I missing", "stress-test this", "be brutal", or "should I do
  this".
---

# biz-review

**You get:** four scored reviews from different angles, the risks ranked, a
verdict with the changes that matter most, and the review saved to the plan.

Toolkit: `python3 ../biz/bin/biz.py <command>` (the `biz` folder sits next to
this one; on Windows, use `py` instead of `python3` if `python3` is not found).

## 1. Load the business

`python3 ../biz/bin/biz.py profile --json`: use `what_you_sell`, `customer`,
`problem_you_solve`, `price`, `stage`, `currency` and `country`. No profile?
Run the `biz` skill's setup first.

Read any plan sections that exist in `~/.claude/business/plan/` (market,
competitors, pricing, numbers) so the panel reviews what is known, not a guess.

## 2. Write the brief

One short paragraph every lens receives, identical for all: what is sold, to
whom, the problem, the price, how it reaches buyers, and the facts on file
(with their sources). Show it to the user and fix anything wrong before the
panel starts.

## 3. Run the panel

Start one sub-agent per lens so the views stay independent (if sub-agents are
not available, write each review in turn without looking back at the others).
Each lens gets the brief and its own role:

| Lens | Looks at |
|---|---|
| Sceptical investor | is the market real, can it grow, why this founder, why now |
| Operator | can it be delivered at this price, what breaks at 10x the orders |
| Target customer | would I switch from what I do today, what would stop me paying |
| Rival | how would I copy or undercut this, what can I not easily copy |

Each lens returns, in this format:

```
lens        operator
score       5/10
risk        delivery depends on one person; 20 clients would swamp it
change      write the setup as a checklist a contractor can follow
```

Scores must follow from the brief. A lens that needs a fact the brief lacks
says so ("unknown: churn") instead of assuming one.

## 4. Weigh it

- Average the scores and show each one; one very low score matters more than
  a good average.
- Rank the risks by how likely and how costly they are.
- Merge the suggested changes into the two or three that would lift the most
  scores.

Verdict:

- **Go**: average 7 or more and no lens below 5.
- **Change first**: fixable risks; list the changes, then review again.
- **Stop**: a lens finds a risk no change fixes (nobody pays for this today,
  the price cannot cover delivery). Say it plainly and kindly.

## 5. Save and hand over

Head the section with: "Simulated review panel: a rehearsal, not evidence."
On the user's yes, save `~/.claude/business/plan/review.md` with the brief, the
four reviews, the ranked risks, the changes and the verdict.

```
REVIEW DONE (simulation, not evidence)
scores      investor 6, operator 5, customer 7, rival 6  (average 6)
top risk    delivery depends on one person
verdict     change first: checklist the setup, then review again
next        biz-buyers to rehearse the pitch, or biz-market if demand is unproven
```

Ask: **"Make these changes and review again, or move on?"** Log it:
`python3 ../biz/bin/biz.py log add --skill biz-review --kind review --summary "verdict: ..."`

## Never

- present the panel as real investors, customers or experts
- let a lens invent market figures, customers or competitor facts
- soften a stop verdict into a go to please the user
- name real people or imitate a known person's views as a lens
