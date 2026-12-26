#!/usr/bin/env python3
"""Flag Facebook policy risks in a draft. Never rewrites, scores, or certifies."""

import argparse
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

SURFACES = ("post", "comment", "dm", "ad")
ALL = SURFACES
META_HOSTS = ("facebook.com", "fb.com", "fb.me", "fb.watch", "instagram.com",
              "threads.net", "threads.com", "whatsapp.com", "wa.me", "m.me", "messenger.com")
SENSITIVE = (r"(?:broke|bankrupt|in debt|drowning in debt|struggling financially|depressed|anxious|"
             r"overweight|obese|diabetic|disabled|divorced|unemployed|jobless|addicted|lonely)")

# (kind, level, surfaces, pattern, reason)
RULES = (
    ("personal_attribute", "high", ("ad",),
     r"\b(?:are you|you are|you're|if you're|tired of being|still)\s+(?:\w+\s+){0,2}" + SENSITIVE + r"\b",
     "States or implies a sensitive attribute of the viewer. Describe the offer or situation instead."),
    ("personal_attribute", "high", ("ad",),
     r"\byour\s+(?:\w+\s+){0,2}(?:debt|bankruptcy|bad credit|depression|anxiety|diabetes|addiction|disability|weight problem)\b",
     "Assigns a sensitive condition to the viewer. Describe the offer or situation instead."),
    ("income_promise", "high", ALL,
     r"\b(?:guaranteed? (?:\w+ ){0,2}(?:income|results|returns|clients|sales|leads|growth)|get rich|"
     r"passive income|be your own boss|quit your (?:job|9.?to.?5)|financial freedom|risk[- ]free (?:income|profit|returns?))\b",
     "Reads as a guaranteed, easy or get-rich-quick result, which ads may not promise. Use a specific, provable claim."),
    ("income_figure", "review", ALL,
     r"[$\u00a3\u20ac]\s?\d[\d,.]*\s?[km]?\s?(?:/|per |a |in |every )\s?(?:\d+ )?(?:day|week|month|mo|year)s?\b",
     "An earnings figure needs proof, context and what buyers can generally expect."),
    ("timed_result", "review", ALL,
     r"\b(?:in|within) (?:just |only )?\d+ (?:minutes|hours|days|weeks)\b",
     "A result tied to a deadline can read as unrealistic. Confirm it is true and typical."),
    ("engagement_gate", "high", ("post", "comment", "ad"),
     r"\b(?:like|share|follow)(?:\s*(?:and|&|,|\+)\s*(?:like|share|follow|comment))*\s+to\s+(?:see|get|unlock|win|receive|access)\b",
     "Requiring engagement to get content breaks the spam policy."),
    ("engagement_bait", "review", ("post", "comment", "ad"),
     r"\b(?:tag (?:\d+|a|your|three|two) friends?|share if|like if|like and share|comment (?:yes|below if|\"?[A-Z]{3,}\"?))",
     "May be demoted as bait. Prefer a real question, or offer the resource another way too."),
    ("scarcity", "review", ALL,
     r"\b(?:only \d+ (?:spots?|seats?|left)|last chance|ends (?:tonight|today)|doors clos\w+)\b",
     "Urgency must be literally true. Confirm the number or deadline."),
    ("meta_affiliation", "high", ALL,
     r"\b(?:facebook|meta)[- ](?:approved|certified|endorsed|official partner)\b",
     "Do not imply Meta endorses the business unless it is documented."),
    ("before_after", "review", ("ad",), r"\bbefore (?:and|&) after\b",
     "Before-and-after claims are restricted in health and body contexts and need proof elsewhere."),
)

CHECKS = {
    "post": ("Is realistic AI imagery, video or audio labeled?", "Is the content the user's own or materially transformed?",
             "Is there permission for every person, client and screenshot shown?"),
    "comment": ("Does it respond to this specific post?", "Has the same text been posted elsewhere?"),
    "dm": ("Is the person inside the 24-hour window, or is this the one private reply within 7 days?",
           "Did the person ask for this, and have they not opted out?"),
    "ad": ("Does the landing page repeat the same offer, price and terms?", "Is a special ad category required?",
           "Is every result documented and typical, or clearly qualified?",
           "Is realistic AI imagery, video or audio labeled?"),
}


def external_links(text):
    found = []
    for match in re.finditer(r"(?:https?://|www\.)[^\s<>()\[\]\"']+", text, re.I):
        url = match.group().rstrip(".,;:!?")
        try:
            host = (urlsplit(url if "://" in url else "https://" + url).hostname or "").lower()
        except ValueError:
            host = ""
        if not any(host == item or host.endswith("." + item) for item in META_HOSTS):
            found.append((match.start(), url))
    return found


def check(text, surface):
    if surface not in SURFACES:
        raise ValueError("surface must be one of: " + ", ".join(SURFACES))
    flags = []
    for kind, level, surfaces, pattern, reason in RULES:
        if surface not in surfaces:
            continue
        # Keyword CTAs are recognized by capitals, so that rule alone keeps case for the keyword.
        for match in re.finditer(pattern, text, re.I):
            if kind == "engagement_bait" and match.group().lower().startswith("comment "):
                word = match.group().split(None, 1)[1].strip('"')
                if word.lower() not in ("yes", "below if") and not word.isupper():
                    continue
            flags.append({"kind": kind, "level": level, "start": match.start(),
                          "excerpt": match.group(), "reason": reason})
    if surface in ("post", "comment"):
        for start, url in external_links(text):
            flags.append({"kind": "external_link", "level": "review", "start": start, "excerpt": url,
                          "reason": "May use the Page's monthly link allowance. Confirm the cap and that this is worth it."})
    hashtags = re.findall(r"(?<!\w)#\w+", text)
    if surface == "post" and len(hashtags) > 5:
        flags.append({"kind": "hashtags", "level": "review", "start": text.index(hashtags[0]),
                      "excerpt": " ".join(hashtags),
                      "reason": "Meta limits excessive hashtags but gives no number; more than 5 is this tool's heuristic."})
    flags.sort(key=lambda item: (item["start"], item["kind"]))
    return {"surface": surface, "flags": flags, "manual_checks": list(CHECKS[surface]),
            "notice": "Pattern check only. No flags does not mean compliant or approved by Meta."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="UTF-8 text file, or - for stdin")
    parser.add_argument("--surface", required=True, choices=SURFACES)
    args = parser.parse_args()
    try:
        text = sys.stdin.read() if args.input == "-" else Path(args.input).read_text(encoding="utf-8-sig")
        print(json.dumps(check(text, args.surface), indent=2))
    except (OSError, ValueError) as exc:
        print("Input error: " + str(exc), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
