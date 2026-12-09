---
name: biz-brand
description: >-
  Names and brands the business. Suggests name ideas with the checks to run
  before choosing one (domain, trademark search in the official registry of the
  user's country, social handles), then a one-line promise, a tagline, a brand
  voice, and colour and type direction, and saves the brand colour so every
  document and demo uses it. Good for prompts like "help me pick a name", "brand
  name ideas", "I need a tagline", "brand voice", "what colours should I use",
  "branding", or "logo direction".
---

# biz-brand

**You get:** a short list of names with the checks each still needs, a
promise, a tagline, a voice guide, colour and type direction, and the brand
saved to the plan and profile.

Toolkit: `python3 ../biz/bin/biz.py <command>` (the `biz` folder sits next to
this one; on Windows, use `py` instead of `python3` if `python3` is not found).

## 1. Load the business

`python3 ../biz/bin/biz.py profile --json`: use `business_name`,
`what_you_sell`, `customer`, `problem_you_solve`, `country`, `language` and
**What makes me different**. No profile? Run the `biz` skill's setup first.
Read `plan/competitors.md` if it exists, so the brand stands apart from them.

## 2. Agree the feel

Ask three quick questions: three words the buyer should feel, a brand they
admire (any industry) and one they do not want to resemble, and any names
already in mind. Already have a name they love? Skip to step 4.

## 3. Name ideas

Write 8 to 12 names across different styles, so the user sees real choices:

- descriptive (says what it does)
- invented or blended words
- a metaphor or image
- a founder or place name, if the user wants that

For each: one line on why it fits, how it sounds said aloud, and whether it
reads cleanly in the profile's language. Drop anything close to a competitor's
name.

## 4. Checks before choosing

A name is not available until checked. For the top 3, list the checks and
mark each `not checked yet`:

| Check | Where |
|---|---|
| domain | any domain registrar's search, the main extension and the country one |
| trademark | the official trademark registry of the user's country, in the classes for what they sell |
| social handles | each platform the business will use |
| plain search | a web search for the name plus the industry |

If a browser tool is available, offer to run the domain, handle and plain
searches and report what each page showed, with the date. Otherwise the user
runs them and tells you the results. Never call a name available, free or
safe from a guess. Trademark results are a first look, not clearance: for
anything important, suggest a trademark professional.

## 5. Promise, tagline, voice

- **Promise**: one line, the outcome for the buyer, no hype.
- **Tagline**: 3 to 7 words; give three options.
- **Voice**: three traits, each with a "we say / we never say" pair taken from
  how this business would really talk to its customer.

## 6. Colour and type

- one main colour as a hex code, with a reason tied to the feel words, plus a
  neutral and an accent
- check the main colour has strong contrast with white text on buttons
- type direction: a heading style and a body style, naming free fonts the user
  can use

## 7. Save and hand over

On the user's yes, save `~/.claude/business/plan/brand.md` (name and check
status, promise, tagline, voice, colours, type) and update the profile:

```bash
python3 ../biz/bin/biz.py profile set brand_color "#1f6feb"
python3 ../biz/bin/biz.py profile set business_name "Chosen Name"
```

Set the name only once its checks are done and the user confirms it.

```
BRAND SET
name        Chosen Name (domain checked, trademark not checked yet)
promise     paid on time without chasing
tagline     Invoices that collect themselves
colour      #1f6feb, saved to the profile for documents and demos
next        biz-offer or biz-demo, which now use the brand colour
```

Ask: **"Go with this brand, or try another direction?"** Log it:
`python3 ../biz/bin/biz.py log add --skill biz-brand --kind decision --summary "brand: ..."`

## Never

- say a domain, handle or trademark is available without a check
- give legal clearance on a name; a registry search is a first look only
- suggest a name that copies or closely mimics an existing brand
- register anything or buy a domain for the user
