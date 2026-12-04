"""A reference solution of the Aiyagari economy, independent of HARK and of dolo, to measure their errors against.

The economy's income process is the AR(1) Aiyagari states, his equation (9). The reference solves it on a chain that
discretizes it:
- by default, Aiyagari's own discretization: Tauchen's method with 7 states, the outermost 3 unconditional standard
  deviations out, built here step for step as docs/model.md states it, not with HARK's make_tauchen_ar1. Table II is
  that method's answer, and table-ii/reference-converged.json is its converged solution;
- with discretization="rouwenhorst" and more states, Rouwenhorst's chain, whose variance and autocorrelation equal the
  AR(1)'s at every number of states and which approaches the AR(1) as states are added. That solves the AR(1) itself
  (table-ii/reference-ar1.json). Tauchen's chain with its bound held fixed does not approach the AR(1): its support
  stays within the bound.

The household's rule is solved by the endogenous grid method in plain numpy, on a fine grid of end-of-period assets in
levels, to a relative change of 1e-13 in consumption. The labor endowment is normalized to a mean of one, as Aiyagari's
is: each chain's endowments are divided by the chain's own mean, so that labor supply is one (normalize=False gives
version 2.0's economy, whose mean endowment is about 1.02). The population is the REMARK's stationary histogram
(population.py) on a grid of its own. Only numpy and scipy are used, so it runs in every environment of the REMARK.

    from aiyagari1994qje.reference import Household, solve_equilibrium
    hh = Household(sigma=0.2, rho=0.6, mu=3).solve(r, w)   # the rule at prices (r, w)
    hh.next_assets(a, j)                                    # end-of-period assets of a household arriving with a in state j
    eq = solve_equilibrium(0.2, 0.6, 3)                     # about a minute at the defaults
    eq = solve_equilibrium(0.2, 0.9, 3, states=21, discretization="rouwenhorst")   # the AR(1) itself

Measured on 2026-11-25 at three cells of Table II, at fixed prices: doubling the rule's points from 4,000 to 8,000 moves
the interest rate by under 0.000005 percentage points, and the population's grid of 6,000 points is within 0.000015 of
its limit. Against it, the toolkits' linearly interpolated rules at the medium level understate the interest rate by
up to 0.0076 percentage points (docs/model.md, "A register of conventions").

The population's sparse direct solve fills in steeply once the number of states times the population's points
passes about 90,000: at 21 states one solve takes 2.7 s and 1 GB on 4,000 points, and 88 s and 3 GB on 6,000; at 31
states on 6,000 points a cell needs up to 12 GB.
"""

import numpy as np
from scipy import stats
from scipy.optimize import brentq

from aiyagari1994qje.population import Population, asset_grid

BETA, ALPHA, DELTA = 0.96, 0.36, 0.08


def tauchen_chain(n=7, rho=0.6, sigma=0.2, bound=3.0):
    """Aiyagari's chain: n log endowments evenly spaced bound unconditional standard deviations either side of zero,
    and Tauchen's transition probabilities for an AR(1) with persistence rho and unconditional standard deviation
    sigma. Returns (x, P)."""
    innovation = sigma * (1 - rho**2) ** 0.5
    x = np.linspace(-bound * sigma, bound * sigma, n)
    cuts = np.concatenate(([-np.inf], (x[1:] + x[:-1]) / 2.0, [np.inf]))
    dist = (cuts[None, :] - rho * x[:, None]) / innovation
    cdf, sf = stats.norm.cdf(dist), stats.norm.sf(dist)
    P = np.maximum(cdf[:, 1:] - cdf[:, :-1], sf[:, :-1] - sf[:, 1:])
    return x, P / P.sum(axis=1, keepdims=True)


def rouwenhorst_chain(n=31, rho=0.6, sigma=0.2):
    """Rouwenhorst's chain: n log endowments evenly spaced sigma sqrt(n - 1) either side of zero, with transition
    probabilities built by Rouwenhorst's recursion for persistence rho. Its stationary distribution is binomial, and its
    variance and first-order autocorrelation equal the AR(1)'s at every n. Returns (x, P)."""
    p = (1 + rho) / 2
    P = np.array([[p, 1 - p], [1 - p, p]])
    for m in range(3, n + 1):
        Z = np.zeros((m, m))
        Z[:-1, :-1] += p * P
        Z[:-1, 1:] += (1 - p) * P
        Z[1:, :-1] += (1 - p) * P
        Z[1:, 1:] += p * P
        Z[1:-1] /= 2
        P = Z
    psi = sigma * np.sqrt(n - 1)
    return np.linspace(-psi, psi, n), P


def chain(rho, sigma, states=7, bound=3.0, discretization="tauchen"):
    """The chain that discretizes the AR(1): "tauchen", Aiyagari's method (states, and the bound in unconditional
    standard deviations), or "rouwenhorst" (states; the bound does not apply). Returns (x, P)."""
    if discretization == "tauchen":
        return tauchen_chain(states, rho, sigma, bound)
    if discretization == "rouwenhorst":
        return rouwenhorst_chain(states, rho, sigma)
    raise ValueError(f"discretization must be 'tauchen' or 'rouwenhorst', not {discretization!r}")


def prices(r):
    """Capital per unit of labor k and the wage w that go with the net interest rate r."""
    k = ((r + DELTA) / ALPHA) ** (1 / (ALPHA - 1))
    return k, (1 - ALPHA) * k**ALPHA


class Household:
    """The household's problem for one cell of Table II, with no borrowing; assets and income in levels."""

    def __init__(self, sigma=0.2, rho=0.6, mu=3, rule_points=4000, rule_top=500.0, curvature=3.0, normalize=True,
                 states=7, bound=3.0, discretization="tauchen"):
        self.mu = mu
        self.x, self.P = chain(rho, sigma, states, bound, discretization)
        self.labor = np.exp(self.x)
        if normalize:  # mean labor endowment one
            self.labor = self.labor / (np.linalg.matrix_power(self.P.T, 4000)[:, 0] @ self.labor)
        self.a_end = asset_grid(rule_top, rule_points, curvature)  # end-of-period assets; a_end[0] = 0, the limit
        self.knots = None  # in each state, (m, c) at the endogenous points, one for each of a_end

    def consumption(self, m, j):
        """c(m) in state j: c = m below the first endogenous point (where the limit binds), linear between the
        points, and extended linearly beyond the last."""
        mk, ck = self.knots[j]
        m = np.asarray(m, dtype=float)
        c = np.interp(m, mk, ck)
        above = m > mk[-1]
        if np.any(above):
            slope = (ck[-1] - ck[-2]) / (mk[-1] - mk[-2])
            c = np.where(above, ck[-1] + slope * (m - mk[-1]), c)
        return np.where(m < mk[0], m, c)

    def solve(self, r, w, tol=1e-13, maxit=200000):
        """The rule at prices (r, w), from the last rule solved if there is one. Returns self."""
        R, mu, S = 1 + r, self.mu, len(self.x)
        if self.knots is None:  # start from consuming labor income and a small share of assets (positive at any r)
            self.knots = [(self.a_end + w * self.labor[j], 0.05 * self.a_end + w * self.labor[j]) for j in range(S)]
        for it in range(maxit):
            marginal = np.column_stack([self.consumption(R * self.a_end + w * self.labor[k], k) ** (-mu) for k in range(S)])
            c_now = (BETA * R * (marginal @ self.P.T)) ** (-1 / mu)  # c_now[:, j], from the Euler equation
            new = [(c_now[:, j] + self.a_end, c_now[:, j]) for j in range(S)]
            change = max(np.max(np.abs(new[j][1] - self.knots[j][1]) / new[j][1]) for j in range(S))
            self.knots = new
            if not np.isfinite(change):
                raise FloatingPointError(f"the iteration produced non-finite consumption at iteration {it}")
            if change < tol:
                break
        else:
            raise RuntimeError(f"no convergence in {maxit} iterations (last relative change {change:.1e})")
        self.R, self.w, self.iterations = R, w, it + 1
        return self

    def next_assets(self, a, j):
        m = self.R * np.asarray(a, dtype=float) + self.w * self.labor[j]
        return m - self.consumption(m, j)

    def population(self, points=6000, top=300.0):
        """The stationary population of the last rule solved, on asset_grid(top, points) in levels."""
        return Population(self.next_assets, self.P, asset_grid(top, points, 3.0))


def solve_equilibrium(sigma=0.2, rho=0.6, mu=3, rule_points=4000, population_points=6000, xtol=1e-12, normalize=True,
                      states=7, bound=3.0, discretization="tauchen"):
    """The stationary equilibrium, by Brent's method on r. Returns a dict of the interest rate, capital, wage and
    labor supply, with the population (population.Population) and the household (Household) at r*. states, bound and
    discretization choose the chain (see chain); the defaults are Aiyagari's."""
    hh = Household(sigma, rho, mu, rule_points=rule_points, normalize=normalize, states=states, bound=bound,
                   discretization=discretization)
    pi = np.linalg.matrix_power(hh.P.T, 4000)[:, 0]  # the chain's stationary probabilities
    L = float(pi @ hh.labor)

    def excess(r):
        k, w = prices(r)
        return hh.solve(r, w).population(population_points).mean_assets - L * k

    r = brentq(excess, -0.01, 1 / BETA - 1 - 1e-4, xtol=xtol)
    k, w = prices(r)
    population = hh.solve(r, w).population(population_points)
    return {"interest_rate": r, "capital": L * k, "wage": w, "labor_supply": L, "population": population, "household": hh}
