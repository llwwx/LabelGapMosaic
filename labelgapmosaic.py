"""Find underlabelled groups and missing feature-label combinations."""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

__version__ = "0.1.0"


def num(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError("expected finite number")
    return float(value)


def integer(value, lo, hi):
    if isinstance(value, bool) or not isinstance(value, int) or not lo <= value <= hi:
        raise ValueError(f"expected integer between {lo} and {hi}")
    return value


def rows(data, key):
    value = data[key]
    if not isinstance(value, list) or any(not isinstance(row, dict) for row in value):
        raise ValueError(f"{key} must be a list of objects")
    return value


def report(ok, summary, details):
    return {"schema_version": 1, "ok": bool(ok), "summary": summary, "details": details}


def _object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _constant(value):
    raise ValueError(f"invalid JSON constant: {value}")


PROJECT = "LabelGapMosaic"
TAGLINE = "Find underlabelled groups and missing feature-label combinations."


def _needed(total, labeled, floor):
    """Match the exact coverage comparison, including thresholds like 0.14."""
    low, high = labeled, total
    while low < high:
        mid = (low + high) // 2
        if mid / total >= floor:
            high = mid
        else:
            low = mid + 1
    return low - labeled


def _label_plan(groups, floor, budget):
    """Fund the lowest-cost complete repairs first to maximize restored groups."""
    remaining = integer(budget, 0, 10**12)
    costs = []
    absent = []
    for row in groups:
        if "absent" in row["flags"]:
            absent.append(row["group"])
        elif row["flags"] == ["underlabelled"]:
            costs.append((_needed(row["total"], row["labeled"], floor), row["group"]))
    proposals = []
    for cost, name in sorted(costs):
        funded = cost <= remaining
        if funded:
            remaining -= cost
        proposals.append({"group": name, "labels_needed": cost, "funded": funded})
    return {"proposals": proposals, "absent": absent, "unspent": remaining}


def analyze(data, base_dir):
    exp = data["expected_groups"]
    mincov = num(data.get("min_coverage", 1))
    if (
        not isinstance(exp, list)
        or any(not isinstance(g, str) or not g for g in exp)
        or len(set(exp)) != len(exp)
        or not 0 <= mincov <= 1
    ):
        raise ValueError("invalid groups or coverage floor")
    exp = set(exp)
    counts = {g: [0, 0] for g in exp}
    for r in rows(data, "records"):
        g = r["group"]
        lab = r["labeled"]
        if not isinstance(g, str) or not g or not isinstance(lab, bool):
            raise ValueError("invalid record")
        v = counts.setdefault(g, [0, 0])
        v[0] += 1
        v[1] += int(lab)
    groups = []
    bad = []
    for g, (n, k) in sorted(counts.items()):
        c = k / n if n else None
        flags = []
        if g not in exp:
            flags.append("unexpected")
        if c is None:
            flags.append("absent")
        elif c < mincov:
            flags.append("underlabelled")
        if flags:
            bad.append(g)
        groups.append({"group": g, "total": n, "labeled": k, "coverage": c, "flags": flags})
    result = report(
        not bad,
        {
            "groups": len(groups),
            "records": sum(v[0] for v in counts.values()),
            "labeled": sum(v[1] for v in counts.values()),
            "flagged_groups": len(bad),
        },
        {"groups": groups},
    )

    if "label_budget" in data:
        plan = _label_plan(groups, mincov, data["label_budget"])
        result["details"]["label_plan"] = plan
        result["summary"]["funded_groups"] = sum(item["funded"] for item in plan["proposals"])
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=TAGLINE)
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("input", type=Path, help="UTF-8 JSON input")
    parser.add_argument("--json", action="store_true", help="machine-readable JSON")
    ns = parser.parse_args(argv)
    try:
        data = json.loads(
            ns.input.read_text(encoding="utf-8"),
            object_pairs_hook=_object,
            parse_constant=_constant,
        )
        if not isinstance(data, dict):
            raise ValueError("input must be JSON object")
        result = analyze(data, ns.input.parent)
        rendered = json.dumps(result, ensure_ascii=True, allow_nan=False, indent=2)
    except (ValueError, KeyError, TypeError, OverflowError, OSError, RecursionError) as exc:
        print(f"input error: {exc}", file=sys.stderr)
        return 2
    if ns.json:
        print(rendered)
    else:
        print(f"{PROJECT}  |  {'PASS' if result['ok'] else 'REVIEW'}")
        for key, val in result["summary"].items():
            print(f"  {key:<26} {val}")
        print("  use --json for diagnostic details")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
