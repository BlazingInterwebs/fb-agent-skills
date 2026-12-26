# Changelog

Versioning follows semantic versioning. During 0.x, record breaking changes
explicitly and provide migration notes; don't imply stable host compatibility.

## 0.2.0 - 2026-12-26

- Added `fb-grow` (operating rhythm and launch ramp), `fb-ads` (audit, budget
  math, campaign design) and `fb-policy` (pre-publication and rejection checks).
- Added a policy reference covering original content, AI labels, link caps, spam,
  ads and Messenger windows. Rebuilt the evidence register with read levels.
- Added opening patterns, a coaching-call workflow with permission rules, a
  pre-ad Page check, a content ledger and a weekly review template.
- Added helpers: policy preflight, ad math, and CSV export import for comparisons.
- Added Claude Code plugin and marketplace manifests.
- Changed: the pack was draft-only. It may now use a host's authorized tools for
  individually approved actions. Ads are created paused.
- Validation now checks that versions agree and warns when evidence is over 30
  days old.

## 0.1.0 - 2026-10-08

- Initial independently authored pilot with 13 modular Facebook capabilities.
- First-class audience-growth workflow, native repurposing, and surface-aware decisions.
- Evidence, privacy, metric-definition and optional-context references.
- Standard-library comparison, editorial-review and speech-estimation helpers.
- Self-contained resource bundling, no-overwrite installer, structural/unit tests,
  behavioral evaluation cases, and CI.
- Portable skills-only plugin manifest. GitHub publication is not directory approval.
- No sending, publishing, rendering, scraping, account mutation, or required connectors.
