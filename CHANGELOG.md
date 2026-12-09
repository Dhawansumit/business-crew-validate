# Changelog

## 1.1.0 (2026-12)

- New pack: Business Crew Fund (8 skills) for raising money: whether to raise, market size and a 36-month model,
  pitch deck, investor list, intros and outreach, pitch practice, term sheets and data room, investor updates.
- Validate is now 9 skills: the review panel and simulated buyers run as one session (`biz-panel`), and day-one
  operations are part of `biz-launch`.
- Sell is now 8 skills: pre-call research is part of `biz-pitch`, the forecast is part of `biz-board`, and
  win-backs are part of `biz-followup`.
- Toolkit: `size`, `model`, `deck`, `terms`, `dataroom`, `update`, an investor board (`--board investors`),
  `numbers --scenarios`, `plan --list`, `board list --stage`, amounts like 5l and 2cr.
- Fixes: `board list --stage` now filters; reopening a lost deal restarts its follow-up count.

## 1.0.0 (2026-12)

First release of Business Crew.

- Shared business profile (`/biz`) read by every skill: what you sell, to whom, price, currency, country, sender details, proof.
- `biz.py` toolkit: unit economics and cash, price ladder from current spend, price-sensitivity range, buyer-panel
  summary, market ranking, a sales board with follow-up rules, forecast, calendar export, email/cold-email/offer
  checks, Markdown to branded HTML and PDF, business-plan compiler, clickable demo pages.
- Indian number grouping for INR (12,00,000) and symbols for common currencies.
- Safety built in: drafts only, no payments created, contracts marked not legal advice, anti-spam checks for cold email,
  simulations labelled.
- Tests run on Windows, macOS and Linux.
