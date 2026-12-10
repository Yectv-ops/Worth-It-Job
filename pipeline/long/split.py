"""Compute "where every $100 goes" (revenue, a paycheck, a fee) from sourced numbers, recomputed in Python.

    python pipeline/long/split.py <slug>

Reads work/<slug>/split.json:
  {"base": {"label": "Total revenue FY2025", "amount": 123.4, "claim": "C1"},
   "slices": [{"label": "Paid to suppliers", "amount": 100.0, "claim": "C2"},
              {"label": "Profit", "amount": 2.0, "claim": "C5", "profit": true}, ...]}
Amounts in the same unit (e.g. $ millions) straight from the filing. Slices must add up to the base
(within 0.5%) — otherwise something is missing or double counted, and the script stops.
Writes the per-$100 values into work/<slug>/episode.json -> split.slices and prints a table for claims.md.
"""
import sys

from common import WORK, load_json, save_json


def per_hundred(amounts: list[float], base: float) -> list[float]:
    raw = [a / base * 100 for a in amounts]
    cents = [int(r * 100) for r in raw]  # floor to cents, then hand out the remainder (largest remainder)
    left = 10000 - sum(cents)
    order = sorted(range(len(raw)), key=lambda i: raw[i] * 100 - cents[i], reverse=True)
    for i in order[: max(left, 0)]:
        cents[i] += 1
    return [c / 100 for c in cents]


def main(slug: str) -> None:
    d = load_json(WORK / slug / "split.json")
    base = d["base"]["amount"]
    amounts = [s["amount"] for s in d["slices"]]
    gap = (sum(amounts) - base) / base
    if abs(gap) > 0.005:
        sys.exit(f"Slices add up to {sum(amounts):,.2f} but base is {base:,.2f} ({gap:+.2%}). Fix split.json.")
    vals = per_hundred(amounts, base)
    assert abs(sum(vals) - 100) < 1e-9
    print(f"| Slice | Amount | Of $100 | Claim |\n|---|---:|---:|---|")
    for s, v in zip(d["slices"], vals):
        print(f"| {s['label']} | {s['amount']:,.2f} | ${v:.2f} | {s.get('claim', '?')} |")
    ep_path = WORK / slug / "episode.json"
    ep = load_json(ep_path)
    ep["split"] = {"slices": [{"label": s["label"], "value": v, **({"profit": True} if s.get("profit") else {})} for s, v in zip(d["slices"], vals)]}
    save_json(ep_path, ep)
    print(f"updated {ep_path.relative_to(WORK.parent)}")


if __name__ == "__main__":
    main(sys.argv[1])
