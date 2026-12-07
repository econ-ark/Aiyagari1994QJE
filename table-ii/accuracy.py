"""Every record in table-ii/ measured against the converged solution of Aiyagari's method (reference-converged.json),
and that method against the AR(1)'s own answer (reference-ar1.json), written to table-ii/accuracy.md. Runs with any
Python 3:

    python3 table-ii/accuracy.py

Differences are the record's value minus the converged one, in percentage points for the interest rate and as
fractions for the Gini, the share at the borrowing limit and the mean MPC.
"""

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
RECORDS = [  # (file, what it is)
    ("aiyagari-1994", "Aiyagari's published Table II"),
    ("hark-original", "HARK, version 1.1's settings (its own defaults in the first notebook)"),
    ("dolark-as-released-original", "DolARK as released, the first DolARK notebook's grid"),
    ("dolark-as-released-fine", "DolARK as released, 400 points to 150"),
    ("hark-low", "HARK, low level"), ("hark-medium", "HARK, medium level (the default)"), ("hark-high", "HARK, high level"),
    ("dolark-low", "dolo, low level"), ("dolark-medium", "dolo, medium level (the default)"), ("dolark-high", "dolo, high level"),
]
KNIFE_EDGE = (0.2, 0.9, 3)  # where the share at the limit turns on one kink (docs/model.md)


def cells(name):
    data = json.load(open(os.path.join(HERE, f"{name}.json")))
    out = {}
    for c in data["cells"]:
        key = (c["sigma"], c["rho"], c["mu"])
        if name == "aiyagari-1994":
            out[key] = {"interest_rate": c["interest_rate_percent"] / 100}
        elif not c.get("error"):
            out[key] = c
    return out


def ar1_section(converged):
    """The AR(1)'s own answer (reference-ar1.json) beside Aiyagari's method, converged and as published."""
    path = os.path.join(HERE, "reference-ar1.json")
    if not os.path.exists(path):
        return []
    states = json.load(open(path))["settings"]["states"]
    ar1, published = cells("reference-ar1"), cells("aiyagari-1994")
    coarse_path = os.path.join(HERE, "reference-ar1-15.json")
    coarser = cells("reference-ar1-15") if os.path.exists(coarse_path) else {}
    fewer = json.load(open(coarse_path))["settings"]["states"] if coarser else None
    pp = lambda a, b: 100 * (a["interest_rate"] - b["interest_rate"])
    method = [pp(converged[c], ar1[c]) for c in ar1]
    his = [pp(published[c], ar1[c]) for c in ar1]
    lines = ["", "## The AR(1)'s own answer", "",
             f"The economy's income process is the AR(1) of Aiyagari's equation (9); his seven-state Tauchen chain is his "
             f"method of solving it, and Table II, his and every record above, is that method's answer. "
             f"`reference-ar1.json` solves the AR(1) itself: the same reference, with Rouwenhorst's chain at {states} states, "
             f"whose standard deviation and autocorrelation are the AR(1)'s, in place of his chain. Below, his method "
             f"converged (`reference-converged.json`) and as published, each minus the AR(1)'s interest rate, in "
             f"percentage points.", "",
             f"Over the {len(ar1)} cells: his method, converged, differs from the AR(1)'s rate by up to "
             f"{max(method, key=abs):+.4f} (mean absolute {sum(map(abs, method)) / len(method):.4f}); his published table by up "
             f"to {max(his, key=abs):+.4f} (mean absolute {sum(map(abs, his)) / len(his):.4f})."]
    if coarser:
        change = [pp(ar1[c], coarser[c]) for c in ar1 if c in coarser]
        lines += ["", f"How far {states} states is from the AR(1)'s limit: from {fewer} states (`reference-ar1-15.json`) to "
                  f"{states} the rate changes by at most {max(map(abs, change)):.4f} percentage points. The rate's error "
                  f"falls about as one over the number of states, so at {states} states it is about "
                  f"{fewer / (states - fewer):.1f} times that change. The share at the limit converges less evenly, because "
                  f"whether households with no assets in a state are at the limit turns on where the state falls "
                  f"relative to the kink."]
    lines += ["", f"| σ | ρ | μ | AR(1), percent | his method, converged | Aiyagari (1994) | {fewer or 'fewer'} states | "
              "share at the limit: AR(1) | his method |", "|---|---|---|---|---|---|---|---|---|"]
    for c in sorted(ar1):
        lines.append(f"| {c[0]} | {c[1]} | {c[2]} | {100 * ar1[c]['interest_rate']:.4f} | {pp(converged[c], ar1[c]):+.4f} | "
                     f"{pp(published[c], ar1[c]):+.4f} | {'' if c not in coarser else f'{pp(coarser[c], ar1[c]):+.4f}'} | "
                     f"{ar1[c]['share_at_borrowing_constraint']:.4f} | {converged[c]['share_at_borrowing_constraint']:.4f} |")
    return lines


def main():
    converged = cells("reference-converged")
    available = [(n, d) for n, d in RECORDS if os.path.exists(os.path.join(HERE, f"{n}.json"))]
    data = {n: cells(n) for n, _ in available}
    lines = ["# Table II's records against the converged solution", "",
             "Every record here solves the economy by Aiyagari's method, his seven-state chain for the AR(1); the last "
             "section measures that method against the AR(1)'s own answer.", "",
             "Written by `table-ii/accuracy.py` from the records in this folder. The converged solution is "
             "`reference-converged.json`: `aiyagari1994qje.reference`, the rule on 4,000 points, the population on 6,000 "
             "and the interest rate to 1e-12, within about 0.0001 percentage points of the limit that every method "
             "approaches. Differences are each record's value minus the converged one: in percentage points for the "
             "interest rate, as fractions for the others.", "",
             "## Each record, over the 24 cells", "",
             "| record | interest rate: largest difference | mean absolute | cells below, of those solved | Gini: largest | share at the limit: largest | mean MPC: largest |",
             "|---|---|---|---|---|---|---|"]

    def largest(name, key, skip=()):
        diffs = [data[name][c][key] - converged[c][key] for c in data[name] if c not in skip and key in data[name][c]]
        return max(diffs, key=abs) if diffs else None

    for name, what in available:
        dr = [100 * (data[name][c]["interest_rate"] - converged[c]["interest_rate"]) for c in data[name]]
        g, s, m = (largest(name, "gini"), largest(name, "share_at_borrowing_constraint", (KNIFE_EDGE,)),
                   largest(name, "average_marginal_propensity_to_consume", (KNIFE_EDGE,)))
        fmt = lambda v: "" if v is None else f"{v:+.5f}"
        lines.append(f"| {what} | {max(dr, key=abs):+.5f} | {sum(map(abs, dr)) / len(dr):.5f} | "
                     f"{sum(d < 0 for d in dr)} of {len(dr)}{'' if len(dr) == 24 else f' ({24 - len(dr)} failed)'} | {fmt(g)} | {fmt(s)} | {fmt(m)} |")
    lines += ["", "The share at the limit and the mean MPC leave out the cell σ = 0.2, ρ = 0.9, μ = 3, where the share turns on "
              "where one income state's kink falls (`docs/model.md`, \"A knife edge at the limit\"). In that cell:", "",
              "| record | share at the limit | mean MPC |", "|---|---|---|",
              f"| converged | {converged[KNIFE_EDGE]['share_at_borrowing_constraint']:.5f} | "
              f"{converged[KNIFE_EDGE]['average_marginal_propensity_to_consume']:.5f} |"]
    for name, what in available:
        c = data[name].get(KNIFE_EDGE, {})
        if "share_at_borrowing_constraint" in c:
            mpc = c.get("average_marginal_propensity_to_consume")
            lines.append(f"| {what} | {c['share_at_borrowing_constraint']:.5f} | {'' if mpc is None else f'{mpc:.5f}'} |")
    lines += ["", "## The interest rate, cell by cell", "",
              "The converged rate in percent, then each record's difference from it in percentage points.", "",
              "| σ | ρ | μ | converged | " + " | ".join(n for n, _ in available) + " |",
              "|---|---|---|---|" + "---|" * len(available)]
    for c in sorted(converged):
        row = [f"{c[0]}", f"{c[1]}", f"{c[2]}", f"{100 * converged[c]['interest_rate']:.4f}"]
        for name, _ in available:
            row.append(f"{100 * (data[name][c]['interest_rate'] - converged[c]['interest_rate']):+.5f}" if c in data[name] else "failed")
        lines.append("| " + " | ".join(row) + " |")
    lines += ar1_section(converged)
    text = "\n".join(lines) + "\n"
    open(os.path.join(HERE, "accuracy.md"), "w").write(text)
    print(text)


if __name__ == "__main__":
    main()
