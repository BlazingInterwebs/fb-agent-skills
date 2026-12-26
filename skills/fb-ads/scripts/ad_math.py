#!/usr/bin/env python3
"""Work out affordable lead cost and how many ad sets a budget can support."""

import argparse
import json
import math
import sys

RESULTS_PER_WEEK = 50  # Meta's published learning-phase guide, per ad set.


def positive(value, name):
    if isinstance(value, bool) or not math.isfinite(value) or value <= 0:
        raise ValueError(name + " must be a finite number above zero")
    return value


def rate(value, name):
    if positive(value, name) > 1:
        raise ValueError(name + " must be a fraction between 0 and 1, such as 0.25")
    return value


def plan(price, margin, book_rate, show_rate, close_rate, target_share=0.5,
         weekly_budget=None, cost_per_result=None):
    """target_share is the part of gross profit the user will spend to win a customer."""
    gross_profit = positive(price, "price") * rate(margin, "margin")
    lead_to_customer = (rate(book_rate, "book_rate") * rate(show_rate, "show_rate")
                        * rate(close_rate, "close_rate"))
    target_cost = gross_profit * rate(target_share, "target_share")
    result = {
        "gross_profit_per_customer": round(gross_profit, 2),
        "leads_per_customer": round(1 / lead_to_customer, 1),
        "breakeven_cost_per_lead": round(gross_profit * lead_to_customer, 2),
        "target_cost_per_customer": round(target_cost, 2),
        "target_cost_per_lead": round(target_cost * lead_to_customer, 2),
        "notice": "Arithmetic on supplied assumptions, not a forecast. Replace the rates with real ones as they arrive.",
    }
    if weekly_budget is not None:
        budget = positive(weekly_budget, "weekly_budget")
        cost = target_cost * lead_to_customer if cost_per_result is None else positive(cost_per_result, "cost_per_result")
        expected = budget / cost
        result["cost_per_result_used"] = round(cost, 2)
        result["expected_results_per_week"] = round(expected, 1)
        result["max_ad_sets"] = math.floor(expected / RESULTS_PER_WEEK + 1e-9)
        if result["max_ad_sets"] == 0:
            result["advice"] = ("The budget cannot fund about %d results a week, so use one ad set, expect "
                                "learning to stay limited, and judge it over several weeks." % RESULTS_PER_WEEK)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--price", type=float, required=True, help="first-purchase price")
    parser.add_argument("--margin", type=float, required=True, help="gross margin as a fraction")
    parser.add_argument("--book-rate", type=float, required=True, help="leads who book; use 1 if there is no call")
    parser.add_argument("--show-rate", type=float, required=True, help="booked calls attended; use 1 if none")
    parser.add_argument("--close-rate", type=float, required=True, help="attended calls that buy")
    parser.add_argument("--target-share", type=float, default=0.5, help="share of gross profit to spend per customer")
    parser.add_argument("--weekly-budget", type=float)
    parser.add_argument("--cost-per-result", type=float, help="observed cost; defaults to the target cost per lead")
    args = parser.parse_args()
    try:
        print(json.dumps(plan(**vars(args)), indent=2, allow_nan=False))
    except (ValueError, OverflowError, ZeroDivisionError) as exc:
        print("Input error: " + str(exc), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
