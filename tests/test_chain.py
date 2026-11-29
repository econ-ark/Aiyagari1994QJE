"""The calibration's income chain against Aiyagari's Table I, in both environments:

    .venv-hark/bin/python   tests/test_chain.py
    .venv-dolark/bin/python tests/test_chain.py

Aiyagari's Table I reports, for each σ and ρ, the coefficient of variation and the serial correlation of the labor
endowment l in levels, rounded to two decimals; his Working Paper 502 (note 33) states the chain: seven log
endowments at −3σ to 3σ, Tauchen's probabilities, and l normalized to a mean of one. The chains of the package
(HARK's make_tauchen_ar1), of the DolARK module and of the reference solution reproduce all eight cells, each with
a mean endowment of one, and are the same chain.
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


if __name__ == "__main__":
    test_the_chains_reproduce_table_i()
    print("passed: test_the_chains_reproduce_table_i")
