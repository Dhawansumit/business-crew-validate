---
name: biz-market
description: >-
  Finds the problems buyers already pay to solve and maps who else is solving
  them. Lists what buyers spend on each problem now (tools, agencies, staff
  time, lost revenue), ranks the problems by that spend, and builds a
  competitor table with prices, positioning and gaps, every fact tied to a
  public source. Good for prompts like  "is there a market for this", "market
  research", "who would pay for this", "what problem should I solve", "who are
  my competitors", "competitor analysis", or "validate my idea".
---

# biz-market

**You get:** a ranked list of problems by what buyers spend on them today, a
sourced competitor table, and both saved to the business plan.

Toolkit: `python3 ../biz/bin/biz.py <command>` (the `biz` folder sits next to
this one; on Windows, use `py` instead of `python3` if `python3` is not found).

## 1. Load the business

`python3 ../biz/bin/biz.py profile --json`: use `what_you_sell`, `customer`,
`problem_you_solve`, `currency` and `country`. No profile? Run the `biz`
skill's setup first.

## 2. List the problems with a price tag

A problem is worth solving when the buyer already pays for it. With the user,
list 3 to 8 problems this customer has, and for each one find where the money
goes now:

- a tool or subscription bought for it
- an agency, freelancer or contractor hired for it
- staff hours spent on it (hours x a fair hourly cost)
- sales or customers lost because of it

Ask the user what they know first. If a browser tool is available, look up
public price pages, job ads and business listings; if not, ask the user to
paste what they find. Every figure gets a source: a link, "user's own
experience", or `estimate:` followed by the arithmetic. Never fill a gap with a
guess presented as a fact.

## 3. Rank them

Write the rows to a tab-separated file, one problem per line:

```
problem	who_pays	spend	per	buyers	source
Chasing late invoices	small agencies	1200	month	400	estimate: 10 hrs x 120 hourly cost
```

`per` is `month` or `year`; `buyers` is how many such buyers the user could
realistically reach (say where that count came from). Then:

```bash
python3 ../biz/bin/biz.py market problems.tsv
python3 ../biz/bin/biz.py market problems.tsv --json
```

The first ranks by yearly spend per buyer; the JSON adds `market_per_year`
(spend x buyers), a reachable pool, not a market size claim. Show the output and
point out which rows rest on estimates.

## 4. Map the competitors

For the top problem, list 3 to 6 alternatives the buyer could choose today,
including "do nothing" and "do it by hand":

| Competitor | Price | Who it is for | Gap we could fill | Source |
|---|---|---|---|---|
| ... | ... as listed | their own words, short | what buyers still lack | page URL, date checked |

Only public facts: their pricing page, their site, public reviews. Mark
anything unconfirmed as `not found`. Write positioning in your own short words,
never copied marketing text. The gap must come from evidence (reviews, missing
features, price), not hope.

## 5. Pick the problem

Recommend one problem to go after and say why in one line: high spend, many
reachable buyers, and a real gap. Name the runner-up.

## 6. Save and hand over

On the user's yes, save `~/.claude/business/plan/market.md` (the ranked table,
the chosen problem, which numbers are estimates) and
`~/.claude/business/plan/competitors.md` (the table with sources).

```
MARKET MAPPED
top problem   chasing late invoices, about 14,400 a year per buyer (estimate, working shown)
reachable     400 buyers, about 5,760,000 a year in current spend
competitors   4 mapped, gap: nobody handles the follow-up calls
next          biz-review to stress-test it, or biz-pricing to price against that spend
```

Ask: **"Go after this problem, or look at the runner-up?"** Log it:
`python3 ../biz/bin/biz.py log add --skill biz-market --kind decision --summary "problem: ..."`

## Never

- invent a spend figure, a buyer count or a market size
- state a competitor fact without the public page it came from
- copy a competitor's wording, or call a gap real without evidence
- present `market_per_year` as the size of the whole market
