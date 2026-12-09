---
name: biz-buyers
description: >-
  Rehearses the pitch on a simulated panel of buyers before talking to real
  ones. Builds 20 to 60 varied personas from the profile's customer (different
  budgets, situations and objections), has each react to the pitch with a yes,
  maybe or no, their main objection and four price answers, then summarises
  intent, top objections and an acceptable price range. A rehearsal, never
  evidence: it ends with a cheap real-world test. Good for prompts like "will
  anyone pay for this", "test my pitch", "simulate customers", "buyer panel", "what
  objections will I get", or "focus group".
---

# biz-buyers

**You get:** a simulated buyer panel with intent, the objections to prepare
for, a rough price range, and a cheap real test to run next.

Toolkit: `python3 ../biz/bin/biz.py <command>` (the `biz` folder sits next to
this one; on Windows, use `py` instead of `python3` if `python3` is not found).

**Say this first, every time:** this is a simulation, not evidence. It shows
which objections to prepare for. Only real buyers paying real money prove
demand.

## 1. Load the business

`python3 ../biz/bin/biz.py profile --json`: use `what_you_sell`, `customer`,
`problem_you_solve`, `price`, `currency`, `country` and `language`. No
profile? Run the `biz` skill's setup first. If `plan/market.md` or
`plan/pricing.md` exist, use them for the buyer's current spend and the price.

## 2. Agree the pitch

Write the pitch as the buyer would hear it: the problem, what they get, the
price, and how they start. Three to five sentences. Get the user's yes on it
before the panel sees it.

## 3. Build the panel

Default 30 personas (20 for a quick look, up to 60 for a wide market). Spread
them deliberately so the panel is not a crowd of fans:

- budget: tight, average, comfortable
- situation: just started, growing, established, struggling
- current fix: does it by hand, uses a rival, pays someone, ignores it
- attitude: early adopter, cautious, burned before, happy with what they have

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

## 4. Summarise

```bash
python3 ../biz/bin/biz.py panel panel.json
```

Show the output. It needs at least 5 buyers for a price range. Then add:

- the three objections to answer before any real sales call, each with an
  honest answer the user can give
- which persona types said yes, and which said no (the likely first buyers)
- how the profile price sits against the simulated range

## 5. Turn it into a real test

End by recommending one cheap real-world test, sized to the user's stage: ten
conversations with real buyers using the same pitch, a waitlist page with the
real price on it, or a paid pilot with honest terms. Say what result would
count as a pass (for example, 3 of 10 ask how to start).

## 6. Save and hand over

On the user's yes, save `~/.claude/business/plan/buyers.md`, headed "Simulated
buyer panel: a rehearsal, not evidence", with the pitch, the summary, the
objections and answers, and the real test.

```
BUYER PANEL (simulation, not evidence)
panel       30 simulated buyers: yes 40%, maybe 33%, no 27%
objections  setup time, already pay a freelancer, price
range       about 45 to 110, sweet spot near 70 (simulated)
real test   10 buyer conversations this week, pass = 3 ask to start
next        biz-pricing to set the price, or biz-launch to plan the real test
```

Ask: **"Run the real test next, or adjust the pitch and rehearse again?"**
Log it:
`python3 ../biz/bin/biz.py log add --skill biz-buyers --kind simulation --summary "panel: ..."`

## Never

- call the panel research, a survey or customer feedback
- quote a simulated persona as if a real person said it
- use the simulated range as proof a price will sell
- skip the real-world test at the end
