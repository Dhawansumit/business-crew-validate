<img src="assets/report.svg" width="100%" alt="Business Crew Validate: know if it will sell, before you spend a rupee">

<p>
<img src="https://img.shields.io/badge/free-MIT-4338ca?style=flat-square" alt="MIT">
<img src="https://img.shields.io/badge/any-currency-6f675c?style=flat-square" alt="Any currency">
<img src="https://img.shields.io/badge/API%20keys-none-6f675c?style=flat-square" alt="No API keys">
<img src="https://github.com/Dhawansumit/business-crew-validate/actions/workflows/tests.yml/badge.svg" alt="tests">
</p>

## The short version

Nine Claude skills that test a business idea before you spend money on it. They find what buyers already pay to solve the problem, put the idea in front of a simulated panel of sceptics and buyers, set a price from real spend, work out break-even and cash, write an offer that passes an honesty check, and plan a launch that starts with a real-money test.

## How a validation week goes

<img src="assets/journey.svg" width="100%" alt="Day 1 who pays, day 2 hard questions, day 3 the price and the money, day 4 the offer, week 2 a real test and the plan">

| When | You ask Claude | Skill | You walk away with |
|---|---|---|---|
| Day 1 | *"Do people already pay to fix this?"* | `/biz-market` | problems ranked by yearly spend, a competitor map |
| Day 2 | *"Poke holes in my idea"* | `/biz-panel` | scores, the biggest risk, buyer objections (simulated) |
| Day 3 | *"What should I charge?"* | `/biz-pricing` | three prices from what they spend today |
| Day 3 | *"When do I break even?"* | `/biz-numbers` | profit per sale, break-even, cash needed |
| Day 4 | *"Write my offer"* | `/biz-offer` | an offer that passes the honesty check |
| Week 2 | *"Plan the launch"* | `/biz-launch` | day-one operations and a dated real-money test |
| Week 2 | *"Put it all together"* | `/biz-plan` | one business plan as a PDF |

## Numbers, not hype

Prices come from what the problem already costs your buyer. A real run, for clinics spending ₹15,000 a month:

```
$ biz.py ladder --spend 15000

PRICE LADDER  from what they spend today: ₹1,80,000 a year
  entry         ₹3,750/month  (25% of today's spend, they keep ₹1,35,000 a year)
  standard      ₹6,750/month  (45% of today's spend, they keep ₹99,000 a year)
  premium      ₹10,500/month  (70% of today's spend, they keep ₹54,000 a year)
```

Then `biz.py numbers --scenarios` shows worst, expected and best cases side by side, and `biz.py check offer` refuses
an offer that leaves out the price, the timeline or the refund terms, or leans on fake urgency.

## What's inside

| Skill | What it does |
|---|---|
| `/biz-market` | Problems buyers already pay to solve, ranked by what they spend, plus a competitor map with sources. |
| `/biz-panel` | A simulated panel: sceptics score the idea and name the fix, then buyers react, object and name a fair price. |
| `/biz-pricing` | Three prices from what buyers spend today, checked against competitors and your margin. |
| `/biz-numbers` | Profit per sale, break-even, cash needed and a month-by-month view, with scenarios. |
| `/biz-offer` | What they get, the price, the timeline and the refund terms, checked for honesty. |
| `/biz-brand` | Name ideas with the domain and trademark checks to run, your promise, voice and colours. |
| `/biz-demo` | A clickable demo page with sample data, to show the idea before it exists. |
| `/biz-launch` | Day-one operations, then a dated launch that starts with a real-money test. |
| `/biz-plan` | Everything compiled into one business plan (Markdown, web page and PDF), with an investor version. |

## Install

**In the Claude desktop app**

1. Copy this page's address: `https://github.com/Dhawansumit/business-crew-validate`
2. In Claude, open **Plugins**, then **Add**, then **Add marketplace**
3. Paste the address and click **Sync**
4. Click **Install** next to *Business crew validate*.

Typing `/plugin` into a normal chat does not work: use the Plugins screen, or Claude Code below.

**In Claude Code** (the terminal, or the Code tab in the desktop app)

```
/plugin marketplace add Dhawansumit/business-crew-validate
/plugin install business-crew-validate@business-crew-validate
```

Then type `/biz` once and answer a few questions about what you sell. Every Business Crew skill reads that profile.

## The rules it follows

1. Drafts only. You send every email, proposal and contract from your own account.
2. No payments created for you. It writes prices and terms; you invoice.
3. Honest numbers. No invented customers, results or market figures; estimates show their working.
4. Simulations are labelled. A simulated buyer panel is a rehearsal, never proof.
5. Cold email follows anti-spam basics: public business information, your real name and address, an easy opt-out.
6. Raising money stays private and one to one. Contracts and term sheets are drafts, not legal advice.

## Questions

**Is the panel real customers?** No, it is a simulation to sharpen the pitch. Only real buyers paying real money count as proof, which is why the launch starts with a paid test.

**Where do the market numbers come from?** Public sources, linked. Estimates are labelled with the working shown.

**Can I skip steps?** Yes. Each skill works on its own; `biz-plan` lists any gaps.

## Part of Business Crew

| Pack | For |
|---|---|
| [Hub](https://github.com/Dhawansumit/business-crew) | your profile, the guided path, the weekly review |
| **Validate** | test the idea before you spend |
| [Sell](https://github.com/Dhawansumit/business-crew-sell) | find, follow up, close |
| [Fund](https://github.com/Dhawansumit/business-crew-fund) | raise when the numbers say so |

All four share one profile, one sales board and one toolkit (`skills/biz/bin/biz.py`, plain Python, nothing to install).

---

MIT licence, see [LICENSE](LICENSE) · Drafts and analysis, not legal, tax or financial advice.
