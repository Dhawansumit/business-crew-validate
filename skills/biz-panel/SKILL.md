---
name: biz-panel
description: >-
  One simulated panel before real money goes in. Three or four independent
  lenses (sceptical investor, operator, target customer, rival) score the idea
  1 to 10 with their biggest risk and one change; then 20 to 60 varied
  simulated buyers react to the pitch with yes, maybe or no, an objection and
  four price answers. One combined verdict: go, change first, or stop. A
  rehearsal, never evidence: it ends with a cheap real-world test. Good for
  prompts like "review my idea", "is this a good idea", "poke holes in this",
  "what am I missing", "stress-test this", "be brutal", "should I do this",
  "will anyone pay for this", "test my pitch", "simulate customers", "buyer
  panel", "what objections will I get", or "focus group".
---

# biz-panel

**You get:** four scored reviews, a simulated buyer panel (intent, objections,
price range), one verdict with the key changes, a cheap real test, both saved.

Toolkit: `python3 ../biz/bin/biz.py <command>` (the `biz` folder sits next to
this one; on Windows, use `py` instead of `python3` if `python3` is not found).

**Say this first, every time:** this is a simulation, not evidence. It shows the
risks and objections to prepare for; only real buyers paying real money prove
demand.

**Modes:** the full session (default) runs both halves. "Review my idea" style
prompts with no pitch yet can run the lenses only (steps 1 to 4, 7 to 9,
brief only in step 2); "test my pitch" style prompts can run the buyers only
(steps 1, 2, 5, 6, 8, 9, pitch only in step 2). Say which mode is running.

## 1. Load the business

`python3 ../biz/bin/biz.py profile --json`: use `what_you_sell`, `customer`,
`problem_you_solve`, `price`, `stage`, `currency`, `country` and `language`.
No profile? Run the `biz` skill's setup first. Read any plan sections in
`~/.claude/business/plan/` (market, competitors, pricing, numbers) so the
panel reviews what is known, not a guess; market and pricing give the buyer's
current spend and the price.

## 2. Write the brief and agree the pitch

**The brief** is one short paragraph every lens receives, identical for all:
what is sold, to whom, the problem, the price, how it reaches buyers, and the
facts on file (with their sources). **The pitch** is three to five sentences as
the buyer would hear it: the problem, what they get, the price, and how they
start. Show both; fix anything wrong and get the user's yes before the panel
starts.

## 3. Run the lenses

One sub-agent per lens keeps the views independent (without sub-agents, write
each review in turn without looking back). Each lens gets the brief and a role:

| Lens | Looks at |
|---|---|
| Sceptical investor | is the market real, can it grow, why this founder, why now |
| Operator | can it be delivered at this price, what breaks at 10x the orders |
| Target customer | would I switch from what I do today, what would stop me paying |
| Rival | how would I copy or undercut this, what can I not easily copy |

Each lens returns:

```
lens        operator
score       5/10
risk        delivery depends on one person; 20 clients would swamp it
change      write the setup as a checklist a contractor can follow
```

Scores must follow from the brief. A lens that needs a missing fact says so
("unknown: churn") instead of assuming one.

## 4. Weigh the lenses

Average the scores and show each one; one very low score matters more than a
good average. Rank the risks by how likely and how costly they are. Merge the
suggested changes into the two or three that would lift the most scores.

## 5. Build the buyer panel

Default 30 personas (20 for a quick look, up to 60 for a wide market), spread
deliberately so the panel is not a crowd of fans: budget (tight, average,
comfortable), situation (just started, growing, established, struggling),
current fix (does it by hand, uses a rival, pays someone, ignores it) and
attitude (early adopter, cautious, burned before, happy with what they have).

Each persona reacts to the pitch from its own situation. Write them to
`panel.json` in this shape, prices in the profile's currency:

```json
{"buyers": [
  {"persona": "owner of a two-person agency, tight budget, does it by hand",
   "would_buy": "maybe", "objection": "not sure I have time to set it up",
   "too_cheap": 20, "cheap": 40, "expensive": 90, "too_expensive": 140}
]}
```

`would_buy` is `yes`, `maybe` or `no`; `objection` is short, in the buyer's
words, empty only for a clear yes. The four prices answer: at what price is it
so cheap you would doubt it, a bargain, getting expensive, too expensive to
consider. Keep them consistent with each persona's budget and current spend.

## 6. Summarise the buyers

```bash
python3 ../biz/bin/biz.py panel panel.json
```

Show the output (it needs at least 5 buyers for a price range), then add:

- the three objections to answer before any real sales call, each with an
  honest answer the user can give
- which persona types said yes, and which said no (the likely first buyers)
- how the profile price sits against the simulated range

## 7. One combined verdict

- **Go**: lens average 7 or more and no lens below 5.
- **Change first**: fixable risks; list the changes, then run the panel again.
- **Stop**: a lens finds a risk no change fixes (nobody pays for this today,
  the price cannot cover delivery). Say it plainly and kindly.

The buyers can pull the verdict down, never up: a Go becomes Change first if
most buyers say no, the profile price sits outside the simulated range, or a
top objection has no honest answer yet. Name which half drove the verdict.

## 8. Turn it into a real test

Recommend one cheap real-world test, sized to the user's stage: ten
conversations with real buyers using the same pitch, a waitlist page with the
real price on it, or a paid pilot with honest terms. Say what result would
count as a pass (for example, 3 of 10 ask how to start).

## 9. Save and hand over

On the user's yes, save both plan sections (the plan compiler expects both;
a single-half mode saves only its own):

- `~/.claude/business/plan/review.md`, headed "Simulated review panel: a
  rehearsal, not evidence": the brief, the four reviews, the ranked risks,
  the changes and the verdict.
- `~/.claude/business/plan/buyers.md`, headed "Simulated buyer panel: a
  rehearsal, not evidence": the pitch, the summary, the objections and
  answers, and the real test.

```
PANEL DONE (simulation, not evidence)
scores      investor 6, operator 5, customer 7, rival 6  (average 6)
top risk    delivery depends on one person
panel       30 simulated buyers: yes 40%, maybe 33%, no 27%
objections  setup time, already pay a freelancer, price
range       about 45 to 110, sweet spot near 70 (simulated)
verdict     change first (lenses): checklist the setup, then run the panel again
real test   10 buyer conversations this week, pass = 3 ask to start
next        biz-pricing to set the price, biz-launch to plan the real test,
            or biz-market if demand is unproven
```

In lenses only, drop panel, objections and range; in buyers only, drop scores
and top risk and give the buyers' read instead of a verdict. Ask, by mode:

- full session: **"Make these changes and run the panel again, or start the real test?"**
- lenses only: **"Make these changes and review again, or move on?"**
- buyers only: **"Run the real test next, or adjust the pitch and rehearse again?"**

Log what ran (lenses as `review`, buyers as `simulation`):
`python3 ../biz/bin/biz.py log add --skill biz-panel --kind review --summary "verdict: ..."`
`python3 ../biz/bin/biz.py log add --skill biz-panel --kind simulation --summary "panel: ..."`

## Never

- present the panel as real investors, customers or experts, or call it
  research, a survey or customer feedback
- quote a simulated persona as if a real person said it
- let a lens or persona invent market figures, customers or competitor facts
- use the simulated range as proof a price will sell, or skip the real test
- soften a stop verdict into a go to please the user
- name real people or imitate a known person's views as a lens
