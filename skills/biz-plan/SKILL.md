---
name: biz-plan
description: >-
  Compiles everything the crew has worked out into one business plan. Checks
  which sections exist, offers to run the skills for the missing ones or marks
  them as gaps, writes a one-page executive summary from the saved sections
  (no new facts), then builds the plan as Markdown, HTML and PDF. Ends with the
  remaining gaps and the next three actions. Good for prompts like "business
  plan", "compile my plan", "pull everything into one document", "plan for the bank",
  "investor document", "executive summary", or "compile the plan". Has an
  investor version that adds market size, the model, the team and the ask.
---

# biz-plan

**You get:** a one-page executive summary, the full business plan as
Markdown, HTML and PDF, the gaps still open, and the next three actions.

Toolkit: `python3 ../biz/bin/biz.py <command>` (the `biz` folder sits next to
this one; on Windows, use `py` instead of `python3` if `python3` is not found).

## 1. Load the business

`python3 ../biz/bin/biz.py profile --json`: use `business_name`,
`what_you_sell`, `customer`, `stage`, `currency`, `country` and `language`.
No profile? Run the `biz` skill's setup first. Ask who the plan is for (the
user, a partner, a bank, an investor): it changes what to stress, not the
facts.

## 2. See what exists

First ask who will read it: the user themselves, a bank or partner, or
investors. Investors get the investor version (extra rows below).

```bash
python3 ../biz/bin/biz.py plan --list
```

This lists the sections written and missing without compiling. Show a table:

| Section | Status | Skill that writes it |
|---|---|---|
| review | written / missing | `biz-panel` |
| market, competitors | ... | `biz-market` |
| buyers | ... | `biz-panel` |
| pricing | ... | `biz-pricing` |
| offer | ... | `biz-offer` |
| numbers | ... | `biz-numbers` |
| brand | ... | `biz-brand` |
| marketing | ... | none in this pack; write it from what the user tells you, or leave it as a gap |
| ops | ... | `biz-launch` |
| launch | ... | `biz-launch` |

Investor version only, four more rows:

| Section | Status | Skill that writes it |
|---|---|---|
| market-size | ... | `biz-model` (TAM, SAM, SOM with sources) |
| model | ... | `biz-model` (36 months, runway, unit economics) |
| team | ... | write it with the user: who does what, why them, the gaps they will hire for |
| ask | ... | `biz-raise` (amount, instrument, use of funds, the milestones it buys) |

If `biz-model` or `biz-raise` is not installed (they live in Business Crew
Fund), write those sections only from numbers the user gives, or mark them as
gaps.

## 3. Fill the gaps, or name them

For each missing section, offer: run its skill now, or leave it as a gap. A
bank or investor plan nearly always needs market, pricing and numbers; say so.
Only suggest skills that are installed beside this one. Never write a missing
section by inventing its contents.

## 4. Write the executive summary

Read every saved section, then write `summary.md` in the `plan` folder, one
page, headed `# Executive summary`:

- the problem and who has it, with what it costs them today
- what the business sells and at what price
- why buyers would choose it over the alternatives
- the numbers: margin, break-even, cash needed, payback
- where it stands now (stage, any real customers or tests)
- what the next three months look like

Every sentence must trace back to a saved section or the profile. No new
facts, no new numbers, no stronger claims than the sections make. Keep the
labels: an estimate stays an estimate, a simulated panel stays "simulation,
not evidence". Show the summary and get the user's yes before compiling.

## 5. Compile

```bash
python3 ../biz/bin/biz.py plan
```

It joins the sections in a fixed order (summary first) into
`business-plan.md`, `business-plan.html` and, if Chrome is installed,
`business-plan.pdf`, in the brand colour, and lists the sections not written
yet. If no PDF appears, open the HTML and use Print, then Save as PDF. Show
the paths.

## 6. Read it as the audience would

Skim the compiled plan once as its reader. Flag:

- numbers that disagree between sections (a different price in offer and
  numbers, for example), and fix them at the source section, then recompile
- claims resting only on estimates or simulations
- a section the audience will look for that is missing
- investor version: a spending plan whose total differs from the amount raised, unit
  economics missing, or numbers that differ from the model or the deck

## 7. Hand over

```
PLAN COMPILED
sections    8 of 11 written, summary on page one
files       business-plan.md, .html, .pdf
gaps        marketing, brand, competitors
next 3      1) run biz-market for competitors  2) start the pilot in biz-launch  3) recheck numbers after 5 sales
```

Always end with exactly three next actions, ordered by what most reduces risk.

Ask: **"Share this version, or fill a gap first?"** Log it:
`python3 ../biz/bin/biz.py log add --skill biz-plan --kind plan --summary "plan: N sections, gaps ..."`

## Never

- add facts, numbers or claims in the summary that no section contains
- drop the estimate or simulation labels to make the plan look stronger
- fill a missing section with made-up content
- send the plan to anyone; the user shares it themselves
