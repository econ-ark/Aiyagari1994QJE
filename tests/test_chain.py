"""Aiyagari's discretization of the calibration's AR(1) against his Table I, and the other discretizations, in both
environments:

    .venv-hark/bin/python   tests/test_chain.py
    .venv-dolark/bin/python tests/test_chain.py

Aiyagari's Table I reports, for each σ and ρ, the coefficient of variation and the serial correlation of the labor
endowment l in levels, rounded to two decimals; his Working Paper 502 (note 33) states the chain: seven log
endowments at −3σ to 3σ, Tauchen's probabilities, and l normalized to a mean of one. The chains of the package
(HARK's make_tauchen_ar1), of the DolARK module and of the reference solution reproduce all eight cells, each with
a mean endowment of one, and are the same chain.

The economy's income process is the AR(1) (his equation (9)); the chain is his method, and its number of states and
bound are settings (Settings.income_states, Settings.tauchen_bound). Rouwenhorst's chain, the reference's
discretization for the AR(1)'s own answer, has the AR(1)'s standard deviation and autocorrelation at every number of
states.
"""

import importlib.util
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
sys.path.insert(0, os.path.join(HERE, "..", "dolark-environment"))

TABLE_I = {(0.2, 0.0): (0.21, 0.0), (0.2, 0.3): (0.21, 0.3), (0.2, 0.6): (0.21, 0.59), (0.2, 0.9): (0.24, 0.9),
           (0.4, 0.0): (0.43, 0.0), (0.4, 0.3): (0.43, 0.28), (0.4, 0.6): (0.44, 0.58), (0.4, 0.9): (0.49, 0.89)}


def chains(sigma, rho):
    """(name, labor endowments in levels, P) from each implementation available in this environment."""
    found = []
    if importlib.util.find_spec("HARK") is not None:
        from aiyagari1994qje import Calibration
        from aiyagari1994qje.model import _chain
        x, P = _chain(Calibration(income_standard_deviation=sigma, income_persistence=rho))
        found.append(("package", np.exp(x), np.asarray(P)))
    if importlib.util.find_spec("dolark") is not None:
        from aiyagari_dolark import Economy
        economy = Economy(sigma, rho, 3, level="low")
        found.append(("DolARK module", np.exp(economy.x), economy.P))
    from aiyagari1994qje.reference import Household
    household = Household(sigma, rho, 3, rule_points=10)
    found.append(("reference", household.labor, household.P))
    return found


def test_the_chains_reproduce_table_i():
    for (sigma, rho), (cv, ac) in TABLE_I.items():
        found = chains(sigma, rho)
        for name, l, P in found:
            pi = np.linalg.matrix_power(P.T, 4000)[:, 0]
            assert abs(pi @ l - 1) < 1e-12, f"{name}: the mean endowment is {pi @ l}, not one"
            sd = np.sqrt(pi @ (l - 1) ** 2)
            autocorrelation = (pi * (l - 1)) @ (P @ (l - 1)) / sd**2
            assert (round(sd, 2), round(autocorrelation, 2)) == (cv, ac), (name, sigma, rho, sd, autocorrelation)
        for name, l, P in found[1:]:
            assert np.allclose(l, found[0][1], rtol=1e-12) and np.allclose(P, found[0][2], atol=1e-14), name


def _moments(x, P):
    pi = np.linalg.matrix_power(np.asarray(P).T, 4000)[:, 0]
    d = x - pi @ x
    sd = np.sqrt(pi @ d**2)
    return pi, sd, (pi * d) @ (P @ d) / sd**2


def test_rouwenhorst_has_the_ar1s_moments():
    from aiyagari1994qje.reference import Household, rouwenhorst_chain
    for sigma, rho in TABLE_I:
        for n in (7, 15, 31):
            x, P = rouwenhorst_chain(n, rho, sigma)
            assert np.allclose(P.sum(axis=1), 1, atol=1e-14) and P.min() >= 0
            _, sd, autocorrelation = _moments(x, P)
            assert abs(sd - sigma) < 1e-12 and abs(autocorrelation - rho) < 1e-12, (sigma, rho, n, sd, autocorrelation)
    household = Household(0.2, 0.9, 3, rule_points=10, states=15, discretization="rouwenhorst")
    pi, _, _ = _moments(household.x, household.P)
    assert household.labor.size == 15 and abs(pi @ household.labor - 1) < 1e-12


def test_the_discretization_is_a_setting():
    if importlib.util.find_spec("HARK") is None:
        return
    from aiyagari1994qje import Calibration, Settings
    from aiyagari1994qje.model import _chain, discretization
    assert discretization(Calibration()) == (7, 3.0)
    x, P = _chain(Calibration(), Settings(income_states=9, tauchen_bound=2.5))
    assert len(x) == 9
    # code written for version 2.2 gives them in the calibration, and they are used
    assert discretization(Calibration(income_states=9), Settings()) == (9, 3.0)
    assert "income_states" not in repr(Calibration())


if __name__ == "__main__":
    for test in (test_the_chains_reproduce_table_i, test_rouwenhorst_has_the_ar1s_moments,
                 test_the_discretization_is_a_setting):
        test()
        print(f"passed: {test.__name__}")
