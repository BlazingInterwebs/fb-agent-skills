#!/usr/bin/env python3
"""Convert a post-level Facebook CSV export into observations for compare.py."""

import argparse
import csv
from datetime import datetime
import io
import json
from pathlib import Path
import sys

TIME_FORMATS = ("%m/%d/%Y %H:%M", "%m/%d/%Y %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d %H:%M:%S")


def parse_time(value, offset):
    value = value.strip()
    try:
        result = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        for pattern in TIME_FORMATS:
            try:
                result = datetime.strptime(value, pattern)
                break
            except ValueError:
                continue
        else:
            raise ValueError("unrecognized time: " + repr(value)) from None
    if result.tzinfo is None:
        result = result.replace(tzinfo=datetime.strptime(offset, "%z").tzinfo)
    return result


def convert(rows, account, metrics, observed_at, utc_offset, surface="page", visibility="public",
            distribution="unknown", id_col="Post ID", time_col="Publish time", type_col="Post type",
            link_col="Permalink", min_age_hours=0):
    observed = datetime.fromisoformat(observed_at.replace("Z", "+00:00"))
    if observed.tzinfo is None:
        raise ValueError("observed_at must include a timezone")
    if not metrics:
        raise ValueError("name at least one metric column")
    output = []
    for index, row in enumerate(rows, 2):
        missing = [name for name in (id_col, time_col, type_col, link_col, *metrics) if name not in row]
        if missing:
            raise ValueError("columns not found: %s. This file has: %s"
                             % (", ".join(missing), ", ".join(str(key) for key in row)))
        published = parse_time(row[time_col] or "", utc_offset)
        age = (observed - published).total_seconds() / 3600
        if age < 0:
            raise ValueError("line %d was published after observed_at; check the date and UTC offset" % index)
        if age < min_age_hours:
            continue
        for metric in metrics:
            output.append({
                "account": account, "post_id": row[id_col].strip(), "surface": surface,
                "format": (row[type_col] or "").strip().lower() or "unknown",
                "visibility": visibility, "distribution": distribution, "metric": metric,
                "unit": "count", "definition": "export column: " + metric,
                # Blank means not reported. It must not become zero.
                "value": (row[metric] or "").replace(",", "").strip(),
                "age_hours": round(age, 2), "source_url": (row[link_col] or "").strip() or "export:" + row[id_col].strip(),
                "observed_at": observed_at,
            })
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="CSV export")
    parser.add_argument("--account", required=True, help="label or pseudonym")
    parser.add_argument("--metrics", required=True, nargs="+", help="count columns, exactly as named in the export")
    parser.add_argument("--observed-at", required=True, help="export time, ISO 8601 with timezone")
    parser.add_argument("--utc-offset", required=True, help="offset of publish times without a timezone, such as -0800")
    parser.add_argument("--surface", default="page")
    parser.add_argument("--visibility", default="public", choices=("public", "friends", "private", "unknown"))
    parser.add_argument("--distribution", default="unknown", choices=("organic", "paid", "unknown"),
                        help="say organic only if none of these posts were boosted")
    parser.add_argument("--id-col", default="Post ID")
    parser.add_argument("--time-col", default="Publish time")
    parser.add_argument("--type-col", default="Post type")
    parser.add_argument("--link-col", default="Permalink")
    parser.add_argument("--min-age-hours", type=float, default=0)
    args = vars(parser.parse_args())
    try:
        text = Path(args.pop("input")).read_text(encoding="utf-8-sig")
        rows = convert(list(csv.DictReader(io.StringIO(text))), **args)
        print(json.dumps(rows, indent=2))
    except (OSError, ValueError) as exc:
        print("Input error: " + str(exc), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
