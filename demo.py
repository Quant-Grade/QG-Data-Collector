"""Quant-Grade / Data Collector | Offline teaching edition, Python 3.11+."""
import argparse
import json
from pathlib import Path


def evaluate(cutoff, trades):
    latest, seen, repeats = {}, {}, 0
    for venue, trade, event, arrival, revision, qty in trades:
        if event > arrival or qty < 0:
            raise ValueError("invalid event")
        if arrival > cutoff or venue != "North":
            continue
        key = (trade, revision)
        if key in seen:
            if seen[key] != (event, qty):
                raise ValueError("conflicting revision")
            repeats += 1
            continue
        seen[key] = (event, qty)
        if trade not in latest or revision > latest[trade][0]:
            latest[trade] = revision, event, qty
    active = [(event, qty) for _, event, qty in latest.values() if 0 <= event < 60]
    total = sum(qty for _, qty in active)
    return f"{total} units", [
        ("Receipt cutoff", f"Second {cutoff}", True),
        ("Trade identifiers", str(len(active)), bool(active)),
        ("Duplicate deliveries", str(repeats), repeats == 0),
        ("Minute volume", str(total), True),
    ]


def cases():
    return json.loads(Path(__file__).with_name("cases.json").read_text(encoding="utf-8"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, help="a JSON object with the named inputs for one case")
    args = parser.parse_args()
    runs = cases() if not args.input else [
        {"title": "Custom", "input": json.loads(args.input.read_text(encoding="utf-8"))}
    ]
    for case in runs:
        answer, rows = evaluate(**case["input"])
        print(f"\n{case['title']} | {answer}")
        for key, value, ok in rows:
            print(f"  {key:24} {value}  [{'OK' if ok else 'CHECK'}]")


if __name__ == "__main__":
    main()
