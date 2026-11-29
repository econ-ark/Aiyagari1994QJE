"""DolARK's own route, as released: the REMARK's model file solved by dolark's find_steady_state.

The REMARK's own route (aiyagari_dolark.py) uses dolo for the household's rule only, and computes the population and
the equilibrium with code shared with HARK. This module leaves those to DolARK, as a DolARK user would:

  - the model file, ../Aiyagari.yaml, with the cell's chain put in (the endowment normalized to mean one, L = 1) and
    its rule grid replaced by the only kind DolARK's route accepts, `!Cartesian orders: [points]`, evenly spaced over
    [-B, top];
  - find_steady_state: time iteration and improved time iteration with cubic interpolation (its default, which it
    offers no way to change), the population by dolo's ergodic_distribution on the rule's own grid, and scipy's root
    on capital.

One change from the release is needed. find_steady_state's default starting rule, improved time iteration from the
model file's rule, reaches NaN on this model and runs its 1,000 iterations (about 20 minutes) before returning it, and
the equilibrium that follows is NaN too. The release's alternative, get_starting_rule(method="time_iteration"), is
passed as the starting rule instead. The root search is find_steady_state's own (return_fun=True, then
scipy.optimize.root as it calls it), so that its success flag can be checked; the distribution is then dolark's
equilibrium() at the root, as find_steady_state computes it. The search starts from the capital firms demand at
Aiyagari's published interest rate for the cell, and a cell gets time_limit seconds (30 minutes by default): on the
first notebook's grid, one cell's search ran for more than 90 minutes without an answer.

    from as_released import steady_state
    steady_state(0.2, 0.6, 3, points=75, top=300.0)    # the first DolARK notebook's grid: about two minutes

The levels: "original", the first notebook's grid, 75 points to 300, four units apart; "fine", 400 points to 150.
"""

import contextlib
import io
import json
import os
import re
import signal
import tempfile
import warnings

import numpy as np

from aiyagari_dolark import MODEL_FILE, stationary_probabilities, tauchen_chain

LEVELS = {"original": dict(points=75, top=300.0), "fine": dict(points=400, top=150.0)}
ALPHA, DELTA, BETA = 0.36, 0.08, 0.96


def model_text(x, P, points, top, path=MODEL_FILE):
    """The model file's text with the chain (x, P), L = 1 and an evenly spaced grid of `points` points to `top`."""
    text = open(path).read()
    values = "[" + ", ".join(f"[{float(v)!r}]" for v in x) + "]"
    rows = "[\n            " + ",\n            ".join("[" + ", ".join(repr(float(p)) for p in row) + "]" for row in P) + "]"
    text, n1 = re.subn(r"values: \[.*?\]\]\n", f"values: {values}\n", text, flags=re.S)
    text, n2 = re.subn(r"transitions: \[\n.*?\]\]\n", f"transitions: {rows}\n", text, flags=re.S)
    text, n3 = re.subn(r"grid: !NonUniformCartesian\n\s+- \[.*?\]\n", f"grid: !Cartesian\n        orders: [{points}]\n",
                       text, flags=re.S)
    text, n4 = re.subn(r"a_max: [0-9.]+", f"a_max: {top}", text)
    assert (n1, n2, n3, n4) == (1, 1, 1, 1), "the model file's layout changed: values, transitions, grid and a_max not found"
    return text


def _shares(values, weights):
    """The Gini coefficient and the richest shares of a discrete distribution of wealth."""
    order = np.argsort(values)
    v, w = values[order], weights[order] / weights.sum()
    cum_w, cum_vw = np.cumsum(w), np.cumsum(v * w)
    total = cum_vw[-1]
    lorenz = np.concatenate(([0.0], cum_vw / total))
    pop = np.concatenate(([0.0], cum_w))
    gini = 1 - np.sum((pop[1:] - pop[:-1]) * (lorenz[1:] + lorenz[:-1]))
    richest = {f"{round(100 * q)}_percent": float(1 - np.interp(1 - q, pop, lorenz)) for q in (0.01, 0.05, 0.10, 0.20, 0.30)}
    return float(gini), richest


def _published_rate(sigma, rho, mu):
    path = os.path.join(os.path.dirname(MODEL_FILE), "table-ii", "aiyagari-1994.json")
    cell = next(c for c in json.load(open(path))["cells"] if (c["sigma"], c["rho"], c["mu"]) == (sigma, rho, mu))
    return cell["interest_rate_percent"] / 100


def _out_of_time(signum, frame):
    raise TimeoutError("find_steady_state found no steady state within the time limit")


def steady_state(sigma=0.2, rho=0.6, mu=3, points=75, top=300.0, time_limit=1800):
    """DolARK's steady state for one cell of Table II, as a dict."""
    import scipy.optimize
    import dolark.equilibrium as deq
    from dolark import HModel

    K_start = ((_published_rate(sigma, rho, mu) + DELTA) / ALPHA) ** (1 / (ALPHA - 1))
    x, P = tauchen_chain(7, rho, sigma)
    x = x - np.log(stationary_probabilities(P) @ np.exp(x))  # mean labor endowment one
    with tempfile.NamedTemporaryFile("w", suffix=".yaml", delete=False) as f:
        f.write(model_text(x, P, points, top))
    previous = signal.signal(signal.SIGALRM, _out_of_time)
    signal.alarm(int(time_limit))
    try:
        with contextlib.redirect_stdout(io.StringIO()), warnings.catch_warnings():
            warnings.simplefilter("ignore")
            model = HModel(f.name)
            model.model.set_calibration(θ=mu)
            model.set_calibration(L=1.0, K=K_start)
            dr0 = model.get_starting_rule(method="time_iteration")
            fun, X0 = deq.find_steady_state(model, dr0=dr0, verbose=False, return_fun=True)
            solution = scipy.optimize.root(fun, x0=X0)
            residual, sol, mu_ss, _ = deq.equilibrium(model, model.calibration["exogenous"], X0=solution.x, dr0=dr0,
                                                      return_equilibrium=True)
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, previous)
        os.unlink(f.name)
    if not solution.success:
        raise RuntimeError(f"find_steady_state's root search failed: {solution.message}")
    nodes = sol.dr.endo_grid.nodes
    saved = np.concatenate([sol.dr(j, nodes)[:, 0] for j in range(len(x))])  # end-of-period assets, by (state, node)
    held = np.tile(nodes[:, 0], len(x))  # beginning-of-period assets at those points
    weight = np.asarray(mu_ss.data, dtype=float).ravel()
    K = float(solution.x[0])
    r = ALPHA * K ** (ALPHA - 1) - DELTA
    w = (1 - ALPHA) * K**ALPHA
    gini, richest = _shares(np.maximum(held, 0.0), weight)
    return {
        "interest_rate": r, "wage": w, "capital": K, "labor_supply": 1.0,
        "capital_relative_to_complete_markets": K / ((1 / BETA - 1 + DELTA) / ALPHA) ** (1 / (ALPHA - 1)),
        "saving_rate_from_capital": DELTA * ALPHA / (r + DELTA),
        "gini": gini, "share_of_richest": richest,
        # households whose end-of-period assets are at most 1e-8: dolo's limit is -1e-10, and the share is the same
        # for any threshold from 1e-12 to 1e-6
        "share_at_borrowing_constraint": float(weight[saved <= 1e-8].sum()),
        "diagnostics": {"root_success": bool(solution.success), "root_evaluations": int(solution.nfev),
                        "rule_converged": bool(sol.x_converged), "market_clearing_residual": float(np.atleast_1d(residual)[0]),
                        "mass_at_the_lowest_node": float(weight[held <= nodes[0, 0]].sum()),
                        "mass_at_the_top_node": float(weight[held >= nodes[-1, 0]].sum())},
    }
