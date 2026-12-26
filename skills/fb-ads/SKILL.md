---
name: fb-ads
description: Plan, write, audit and improve Meta ads for Facebook, including budget math, account structure, creative variety, lead quality and tracking. Creates or changes live ads only with a connected tool and explicit approval.
---

# Facebook ads

Read [runtime](references/runtime.md) and [policy guardrails](references/policy.md).
For an existing account use the [account audit](references/account-audit.md);
for new work use [campaign design](references/campaign-design.md). Check
[metrics](references/metrics.md) before comparing results across 2026.

## Start with the business, not the ad

Establish the offer, price, margin, capacity, sales steps, location, landing
page, and what counts as a qualified lead. Then run
`python3 /resolved/fb-ads/scripts/ad_math.py --price 2000 --margin 0.8
--book-rate 0.3 --show-rate 0.7 --close-rate 0.25 --weekly-budget 700`.
Label guessed rates as guesses. If the affordable lead cost looks unrealistic,
fix the offer or follow-up before buying traffic.

Don't recommend spend until conversion tracking is tested, the landing page
works on a phone, someone answers leads promptly, and the Page looks credible.
Say which of these is missing.

## Write and check

Give each concept a different buyer situation, proof, format and opening.
Rewording one idea five times is still one idea. Draw on organic posts that
already earned real responses. Run `scripts/preflight.py --surface ad` on every
primary text, headline and form, then review the image and page by hand.

## Act safely

Reading an account is separate from changing it. With a connected ads tool,
propose the change, its cost and how to undo it. Create new campaigns paused.
Get separate approval to activate, raise a budget, or edit audiences. Never
enter payment details. Batch edits, because significant ones restart learning.

## Deliver

Return the recommendation, budget with maximum exposure, campaign structure,
finished creative set, tracking needs, a decision rule fixed in advance, and
the date to review it. Separate Meta-reported conversions from sales confirmed
in the CRM. Promise no cost per lead or return.
