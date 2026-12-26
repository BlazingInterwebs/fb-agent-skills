---
name: fb-policy
description: Check a Facebook post, comment, message, ad or landing page against current Meta rules before it goes out, or diagnose a rejection, reach limit or restriction. Not legal advice or a guarantee of approval.
---

# Facebook policy check

Read [runtime](references/runtime.md) and [policy guardrails](references/policy.md).
Use [evidence](references/evidence.md) for source strength and
[privacy](references/privacy.md) when real people or clients appear.

## Before publishing

1. Establish the surface: post, comment, message or ad. Ask for the visual and
   landing page when they matter; copy alone cannot clear an ad.
2. Run `python3 /resolved/fb-policy/scripts/preflight.py draft.txt --surface ad`.
   Without execution, review by hand and say so.
3. Judge each flag in context. A flag is not a violation, and no flags is not
   clearance. Answer the listed manual checks from evidence, not assumption.
4. If the item depends on a rule that is marked reported or conflicting, or
   that was reviewed more than 30 days ago, open the current source first.

Return a verdict of **ready**, **fix first** or **needs a decision**; the exact
line at issue; the rule and source; and a rewrite that keeps the selling point.
Don't blunt harmless copy to look careful.

## After a problem

For a rejection, reach limit or restriction, collect the exact notice, date,
item and account. Separate what Meta stated from guesses. Fix the cause in the
copy, creative, page or behavior, then recommend one factual appeal or review
request. Don't suggest tricks to evade review, duplicate accounts, cloaked
pages, or repeated resubmission of the same ad. Reach that merely fell is not
proof of a penalty: check Page or profile status, then route to `fb-audit`.
