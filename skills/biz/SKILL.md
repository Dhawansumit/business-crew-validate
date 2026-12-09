---
name: biz
description: >-
  Business Crew home base. Sets up the business profile every Business Crew
  skill shares (what you sell, to whom, your price, currency, country, sender
  details and proof), shows today's sales to-do list from the sales board, and
  points to the right skill for what the user wants next: testing an idea,
  pricing it, finding customers, following up or closing. Good for prompts like
   "set up my business", "start Business Crew", "/biz", "what should I do
  today", "where do I start", "I have a business idea", or before any other
  Business Crew skill runs for the first time.
---

# biz

The home base for the whole Business Crew. Three jobs:

1. **Setup**: one profile every crew skill reads.
2. **Today**: what needs doing on the sales board right now.
3. **Guide**: the right skill for what the user wants.

All tools live in `bin/biz.py` next to this file (Python 3.8+, nothing to
install). Other crew skills call it as `../biz/bin/biz.py`. On Windows, use `py`
instead of `python3` if `python3` is not found. `python3 bin/biz.py -h` lists
every command.

**If `../biz/bin/biz.py` is missing** (some apps install skills in separate
folders), find it once: `find ~ /mnt -path '*biz/bin/biz.py' 2>/dev/null | head -1`.

## Files the crew keeps

```
~/.claude/business/            (override with BUSINESS_CREW_HOME)
  profile.md        what you sell, to whom, price, currency, sender details, proof
  board.json        the sales board: every deal, stage, follow-up and note
  log.csv           what was done, when
  plan/*.md         sections the validate skills write (market, pricing, numbers...)
  business-plan.*   the compiled plan (md, html, pdf)
```

Nothing here is uploaded anywhere.

## Job 1: setup (first run)

Run `python3 bin/biz.py profile`. If it says `NO PROFILE YET`, set it up in two
short rounds, never more:

Round 1, in one message:
- What do you sell (or plan to), and who buys it?
- What problem does it solve for them, in one line?
- Your price, or your best guess, and the currency (any currency works).
- Which country are you selling in? (sets currency, tax and anti-spam norms)
- Idea stage, first customers, or already selling?

Round 2:
- Name and email you send from, and your business address (needed in the
  footer of any cold email in most countries).
- Any real results, numbers or client quotes you can use as proof.
- Anything off limits (claims, clients, industries).

Then `python3 bin/biz.py profile init`, fill in `~/.claude/business/profile.md`,
run `python3 bin/biz.py profile` and show the summary. Never invent proof: the
**Proof I can use** section holds only what the user gave.

## Job 2: today

```bash
python3 bin/biz.py due
python3 bin/biz.py forecast
```

Show who replied (answer them first), who is due a follow-up, and what is
likely to close this month. Offer `python3 bin/biz.py ics` to put follow-ups in
their calendar.

## Job 3: guide

| They want to | Skill |
|---|---|
| know if an idea is worth it | `biz-market`, `biz-panel` (or `biz-start` for the whole path) |
| set a price | `biz-pricing` |
| know the money works | `biz-numbers` |
| write an offer people say yes to | `biz-offer` |
| name and brand it | `biz-brand` |
| get ready to open and launch | `biz-launch` |
| show the idea before it exists | `biz-demo` |
| a business plan | `biz-plan` |
| find customers | `biz-leads`, `biz-pitch` (also briefs you before a call) |
| keep deals moving | `biz-board` (with the forecast), `biz-followup` (with win-backs), `biz-objections` |
| close | `biz-proposal`, `biz-contract` |
| get proof from happy customers | `biz-casestudy` |
| a weekly sales review | `biz-week` |
| decide whether to raise money | `biz-raise` |
| investor numbers and a deck | `biz-model`, `biz-deck` |
| find and reach investors | `biz-investors`, `biz-intro`, `biz-pitchprep` |
| close a round, keep investors updated | `biz-close`, `biz-updates` |

Only suggest skills that are installed (the folders beside `biz/`).

## Rules for every Business Crew skill

- **Read the profile first.** Use its currency, country and language.
- **Nothing is sent without the user's yes.** Skills draft; the user sends.
- **No payments are created for the user.** Skills write terms and prices; the
  user creates any payment link or invoice in their own account.
- **Honest numbers only.** No invented customers, results, quotes or market
  figures. Estimates are labelled as estimates, with the working shown.
- **Simulations are labelled.** Simulated buyers or reviewers are rehearsals,
  never evidence.
- **Legal documents are drafts.** Contracts carry "not legal advice".
- **Cold outreach follows anti-spam rules:** public business information only,
  the sender's real name and address, an easy way to say no, no deception.

## Never

- invent proof, customers or numbers
- send, post or charge anything
- store personal data beyond what the sales board needs
- assume a country, currency or language the profile does not give
