"""Table II of Aiyagari (1994) solved cell by cell by one toolkit at one level, written to table-ii/<toolkit>-<level>.json.

    .venv-hark/bin/python   table-ii/record.py hark high      [--processes N]
    .venv-dolark/bin/python table-ii/record.py dolark high    [--processes N]
    .venv-hark/bin/python   table-ii/record.py reference converged|ar1|ar1-15
    .venv-dolark/bin/python table-ii/record.py dolark-as-released original|fine

hark solves with the package aiyagari1994qje at the level's Settings (aiyagari1994qje.LEVELS: original,
low, medium, high); dolark with dolark-environment/aiyagari_dolark.py at its own LEVELS (low, medium,
high); reference with aiyagari1994qje.reference, the rule on 4,000 points in levels, the population on 6,000, the
interest rate to 1e-12, at two levels: "converged", Aiyagari's discretization of the AR(1) (Tauchen's method, 7 states,
3 standard deviations), so the converged solution of his method; "ar1", Rouwenhorst's chain with AR1_STATES states,
so the AR(1) itself (the economy his equation (9) states), with the population on 4,000 points; and "ar1-15", the
same with 15 states, to show how far "ar1" is from its limit; dolark-as-released with
DolARK's own route, find_steady_state (dolark-environment/as_released.py, its LEVELS: original, fine). Each cell is solved in its own single-threaded process. The file records, beside each cell's
numbers, the commit and whether the tree was dirty, the versions, the machine and each cell's duration:
a duration is read with its machine beside it.
"""

import argparse
import json
import os
import platform
import subprocess
import sys
import time

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ.setdefault(name, "1")

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
CELLS = [(s, r, m) for s in (0.2, 0.4) for r in (0.0, 0.3, 0.6, 0.9) for m in (1, 3, 5)]

# The reference's levels: the chain that discretizes the AR(1). The number of Rouwenhorst states for "ar1" is where the
# answers stop moving (docs/model.md, "The AR(1)'s own answer").
# The population's sparse direct solve fills in steeply once states times points pass about 90,000: at 21 states, one
# solve takes 2.7 s on 4,000 points and 88 s on 6,000. So the AR(1)'s levels put the population on 4,000 points, the
# medium level's grid, whose error in the interest rate is a few hundred-thousandths of a percentage point.
AR1_STATES = 21
REFERENCE_LEVELS = {
    "converged": dict(states=7, bound=3.0, discretization="tauchen"),
    "ar1": dict(states=AR1_STATES, discretization="rouwenhorst", population_points=4000),
    "ar1-15": dict(states=15, discretization="rouwenhorst", population_points=4000),
}


def solve_hark(cell, level):
    import warnings
    warnings.filterwarnings("ignore")
    from aiyagari1994qje import LEVELS, Calibration, solve_equilibrium

    σ, ρ, μ = cell
    eq = solve_equilibrium(Calibration(income_standard_deviation=σ, income_persistence=ρ, relative_risk_aversion=μ),
                           settings=LEVELS[level])
    member = eq.effective_member()
    return {
        "interest_rate": eq.interest_rate, "wage": eq.wage, "capital": eq.capital, "labor_supply": float(eq.labor_supply),
        "capital_relative_to_complete_markets": eq.capital / eq.capital_complete_markets,
        "saving_rate": float(eq.saving_rate), "saving_rate_from_capital": eq.saving_rate_from_capital,
        "gini": float(eq.gini),
        "share_of_richest": {f"{round(100 * q)}_percent": float(eq.share_of_richest(q)) for q in (0.01, 0.05, 0.10, 0.20, 0.30)},
        "share_at_borrowing_constraint": float(eq.share_at_borrowing_constraint),
        "average_marginal_propensity_to_consume": float(eq.average_marginal_propensity_to_consume),
        "chain": {k: member[k] for k in ("mean_labor_endowment", "standard_deviation_of_log_endowment",
                                         "autocorrelation_of_log_endowment")},
        "diagnostics": eq.diagnostics(),
    }


def solve_dolark(cell, level):
    import warnings
    warnings.filterwarnings("ignore")
    sys.path.insert(0, os.path.join(REPO, "dolark-environment"))
    from aiyagari_dolark import Economy

    σ, ρ, μ = cell
    out = Economy(σ, ρ, μ, level=level).equilibrium()
    return {k: v for k, v in out.items() if k not in ("sigma", "rho", "mu", "level", "settings")}


def _moments(x, P, labor):
    import numpy as np
    pi = np.linalg.matrix_power(np.asarray(P).T, 4000)[:, 0]
    d = x - pi @ x
    sd = float(np.sqrt(pi @ d**2))
    return {"states": len(x), "mean_labor_endowment": float(pi @ labor), "standard_deviation_of_log_endowment": sd,
            "autocorrelation_of_log_endowment": float((pi * d) @ (P @ d)) / sd**2}


def solve_reference(cell, level):
    import numpy as np
    from aiyagari1994qje.reference import ALPHA, BETA, DELTA, prices, solve_equilibrium

    assert level in REFERENCE_LEVELS, f"the reference's levels are {sorted(REFERENCE_LEVELS)}"
    σ, ρ, μ = cell
    eq = solve_equilibrium(σ, ρ, μ, **REFERENCE_LEVELS[level])
    r, w, K, L = eq["interest_rate"], eq["wage"], eq["capital"], eq["labor_supply"]
    pop, hh, R = eq["population"], eq["household"], 1 + eq["interest_rate"]
    f = hh.next_assets
    h = 1e-7
    C = pop.mean_over_arrivals(lambda a, j: R * a + w * hh.labor[j] - f(a, j))
    mpc = pop.mean_over_arrivals(lambda a, j: 1 - (f(a + h, j) - f(a, j)) / (h * R))
    A, Y = pop.mean_assets, K**ALPHA * L ** (1 - ALPHA)
    Kc = L * prices(1 / BETA - 1)[0]
    return {
        "interest_rate": r, "wage": w, "capital": K, "labor_supply": L, "capital_relative_to_complete_markets": K / Kc,
        "saving_rate": 1 - C / ((r + DELTA) * A + w * L), "saving_rate_from_capital": DELTA * K / Y,
        "gini": pop.gini,
        "share_of_richest": {f"{round(100 * q)}_percent": pop.share_of_richest(q) for q in (0.01, 0.05, 0.10, 0.20, 0.30)},
        "share_at_borrowing_constraint": pop.mass_at_or_below(0.0),
        "average_marginal_propensity_to_consume": mpc,
        "chain": _moments(hh.x, hh.P, hh.labor),
        "diagnostics": {"market_clearing_residual": A / K - 1,
                        "share_beyond_the_population_s_grid": pop.mass_beyond_top,
                        "rule_iterations": hh.iterations},
    }


def solve_dolark_as_released(cell, level):
    import warnings
    warnings.filterwarnings("ignore")
    sys.path.insert(0, os.path.join(REPO, "dolark-environment"))
    from as_released import LEVELS, steady_state

    return steady_state(*cell, **LEVELS[level])


SOLVERS = {"hark": solve_hark, "dolark": solve_dolark, "reference": solve_reference,
           "dolark-as-released": solve_dolark_as_released}


def _solve(job):
    toolkit, level, cell = job
    start = time.time()
    try:
        result = SOLVERS[toolkit](cell, level)
        result["error"] = None
    except Exception as err:  # a cell that fails is recorded as failed, and the others still run
        result = {"error": f"{type(err).__name__}: {err}"}
    result.update({"sigma": cell[0], "rho": cell[1], "mu": cell[2], "seconds": round(time.time() - start, 1)})
    print(f"{toolkit} {level} σ={cell[0]} ρ={cell[1]} μ={cell[2]}: "
          + (f"r* = {100 * result['interest_rate']:.4f}%" if result["error"] is None else result["error"])
          + f", {result['seconds']:.0f}s", flush=True)
    return result


def _provenance(toolkit):
    git = lambda *args: subprocess.run(["git", "-C", REPO, *args], capture_output=True, text=True).stdout.strip()
    from importlib.metadata import version, PackageNotFoundError

    def v(name):
        try:
            return version(name)
        except PackageNotFoundError:
            return None

    packages = ["numpy", "scipy"] + {"hark": ["econ-ark"], "reference": []}.get(toolkit, ["dolo", "dolark", "dolang"])
    return {
        "commit": git("rev-parse", "HEAD") or None,
        "dirty": bool(git("status", "--porcelain", "--", ".", ":!table-ii/*.json")),
        "python": platform.python_version(),
        "packages": {p: v(p) for p in packages},
        "machine": {"system": platform.system(), "machine": platform.machine(), "processor": platform.processor() or None,
                    "cpus": os.cpu_count()},
        "threads_per_process": 1,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("toolkit", choices=sorted(SOLVERS))
    parser.add_argument("level")
    parser.add_argument("--processes", type=int, default=min(12, os.cpu_count() or 1))
    args = parser.parse_args()
    from multiprocessing import get_context

    started = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    t = time.time()
    with get_context("spawn").Pool(args.processes) as pool:
        cells = pool.map(_solve, [(args.toolkit, args.level, c) for c in CELLS], chunksize=1)
    settings = None
    if args.toolkit == "hark":
        from dataclasses import asdict
        from aiyagari1994qje import LEVELS
        settings = {k: (list(v) if isinstance(v, tuple) else v) for k, v in asdict(LEVELS[args.level]).items()}
    elif args.toolkit == "dolark":
        sys.path.insert(0, os.path.join(REPO, "dolark-environment"))
        from aiyagari_dolark import LEVELS
        settings = LEVELS[args.level]
    elif args.toolkit == "dolark-as-released":
        sys.path.insert(0, os.path.join(REPO, "dolark-environment"))
        from as_released import LEVELS
        settings = dict(LEVELS[args.level], grid="evenly spaced over [-1e-10, top]", interpolation="cubic",
                        population="dolo's ergodic_distribution on the rule's grid", root="find_steady_state's")
    else:
        settings = {"rule_points": 4000, "rule_top": 500.0, "population_points": 6000, "population_top": 300.0,
                    "interest_rate_tolerance": 1e-12, **REFERENCE_LEVELS[args.level]}
    record = {
        "description": f"Aiyagari (1994), Table II, every cell solved by {args.toolkit} at the level {args.level!r}",
        "toolkit": args.toolkit, "level": args.level, "settings": settings,
        "units": "Rates and shares are fractions; capital, the wage and labor supply are levels for a population of mass one",
        "provenance": dict(_provenance(args.toolkit), started=started, processes=args.processes,
                           wall_seconds=round(time.time() - t, 1)),
        "cells": cells,
    }
    path = os.path.join(HERE, f"{args.toolkit}-{args.level}.json")
    with open(path, "w") as f:
        json.dump(record, f, indent=1, ensure_ascii=False)
        f.write("\n")
    failed = [c for c in cells if c["error"]]
    print(f"wrote {path}: {len(cells) - len(failed)} cells solved, {len(failed)} failed, {time.time() - t:.0f}s")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
