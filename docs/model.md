# The Aiyagari economy, stated exactly

This is the economy the REMARK solves, stated so that any toolkit can solve it and two toolkits' solutions can be
compared: the statement, the objects that make up the solution, the conditions under which it exists, the members
(the cells of Aiyagari's Table II), what a solution reports, how Aiyagari solved it, how this REMARK solves it, and a
register of the conventions that, left unstated, made two solutions differ. [The HARK notebook](../AiyagariMarkovHARK.ipynb) states
the same economy for a reader. A comparison of toolkits, such as those of
[SCE Working Group 1](https://github.com/econ-ark/sce-wg-1), would start from this.

## The household

A continuum of households of mass one, each infinitely lived. A household's state at the start of a period is its
assets $a$ and its log labor endowment $x$; it chooses consumption $c$ and end-of-period assets $a'$:

$$
V(a, x) = \max_{c,\, a'} \; u(c) + \beta\, \mathbb{E}\left[V(a', x') \mid x\right]
\quad \text{subject to} \quad c + a' = (1 + r)\,a + w\,\ell(x), \qquad a' \geq 0,
$$

with $u(c) = (c^{1-\mu} - 1)/(1 - \mu)$, and $u(c) = \log c$ when $\mu = 1$. Aiyagari's borrowing limit is
$a' \geq -\phi$ with $\phi = \min\{b, w \ell_{\min}/r\}$ for $r > 0$; Table II sets $b = 0$, so the limit is zero,
as tight as the natural limit or tighter at every interest rate. A period is a year.

## The income process

The log labor endowment follows the AR(1) of Aiyagari's equation (9):

$$
x' = \rho\, x + \sigma (1 - \rho^2)^{1/2} \varepsilon', \qquad \varepsilon' \sim N(0, 1),
$$

so that $x$ is normal with mean zero, unconditional standard deviation $\sigma$ and autocorrelation $\rho$. The
labor endowment is $\ell(x) = e^{x} / \mathbb{E}\, e^{x} = e^{x - \sigma^2/2}$, with a mean of one, as Aiyagari states
it ("Per capita labor endowment is normalized to unity", Working Paper 502, note 33), so labor supply is $L = 1$.
The normal draw is not truncated. Aiyagari calls $\sigma$ the coefficient of variation of earnings; it is the
standard deviation of their log, and the coefficient of variation of $\ell$ is $(e^{\sigma^2} - 1)^{1/2}$, 0.202 at
$\sigma = 0.2$ and 0.417 at $\sigma = 0.4$.

This is the economy, since version 2.3. Through version 2.2 the REMARK took Aiyagari's seven-state chain, below, to be
the economy, and left open whether a comparison of toolkits should take the AR(1) or the chain; version 2.3 takes the
AR(1), and the chain is a method of solving it.

### Aiyagari's discretization, a method

Aiyagari computed with a seven-state chain that discretizes the AR(1), "to match" it (QJE p. 675): Tauchen's (1986)
method, as his Working Paper 502 (note 33) states it. The log endowments are evenly spaced, $x_j = -3\sigma + (j -
1)\sigma$ for $j = 1, \ldots, 7$, and the transition probability $P_{ij}$ is the probability, under the AR(1) from
$x_i$, of the interval around $x_j$ bounded by the midpoints to its neighbors, with what lies beyond the outermost
midpoints assigned to the outermost states. The chain's endowments are divided by the chain's own mean, $\ell_j =
e^{x_j} / \sum_i \pi_i e^{x_i}$ with $\pi$ its stationary distribution ("we define $l'_i = l_i/El$"), so that labor
supply is exactly one in the economy computed. Its two numbers, the 7 states and the bound of 3 standard deviations,
are settings (`Settings.income_states`, `Settings.tauchen_bound`). `tauchen_chain` in the package and in
`dolark-environment/aiyagari_dolark.py` build the chain identically (HARK's `make_tauchen_ar1`), and the reference
solution builds it from this statement; `tests/test_chain.py` checks that all three reproduce Aiyagari's Table I,
the coefficient of variation and serial correlation of $\ell$ under the chain, in all eight cells.

**The chain is not the AR(1).** Its moments differ from the AR(1)'s, most at high persistence: at $\sigma = 0.4$ and
$\rho = 0.9$ the chain's log endowment has a standard deviation of 0.468 and an autocorrelation of 0.902, against
0.4 and 0.9; at the baseline, 0.212 and 0.599. Aiyagari's footnote 38 says as much: Table II's $\sigma$ and $\rho$
"are the ones used in computing the Markov chain approximation ... not the values ... implied by the Markov chain".
So Table II is the answer of his method, not of the AR(1). With its bound held at 3 standard deviations, Tauchen's
chain does not approach the AR(1) as states are added: its support stays within the bound, with the tails lumped
on the outermost states. The AR(1)'s own answer is below ("The AR(1)'s own answer").

**The normalization.** Until version 2.1 the REMARK did not normalize the endowment, and $L$ was 1.0227 at the
baseline. Normalizing scales every household's income, assets and consumption by one number, so it divides capital
and the other levels by 1.0227 there and leaves the interest rate, the wage and every share and ratio as they were.
Dividing a chain's endowments by its own mean, rather than by the AR(1)'s $e^{\sigma^2/2}$, keeps $L$ exactly one
in the economy computed, and moves no rate or share.

## Firms and prices

Output is $Y = K^\alpha L^{1-\alpha}$ with $\alpha = 0.36$; capital depreciates at $\delta = 0.08$. Firms pay
$r = \alpha (K/L)^{\alpha - 1} - \delta$ and $w = (1 - \alpha)(K/L)^\alpha$. Complete markets would give
$r = \vartheta = 1/\beta - 1$ and capital $K^\vartheta = L\,((\vartheta + \delta)/\alpha)^{1/(\alpha - 1)}$.

## The solution: a stationary equilibrium

The solution consists of three objects:

- **the rule** $a'(a, x)$, or equivalently $c(m, x)$ with market resources $m = (1 + r)a + w\ell(x)$;
- **the stationary distribution** $\lambda$ of households over end-of-period assets and the income in which
  they were chosen, $(a', x)$;
- **the interest rate** $r^*$, with the wage $w^*$ and capital $K^*$ that go with it,

such that the rule solves the household's problem at $(r^*, w^*)$; $\lambda$ is the stationary distribution on
$(a', x)$ that the AR(1) and the rule generate; households hold the capital firms use, $K^* = \int a' \, d\lambda$;
and $(r^*, w^*)$ are firms' marginal products at $(K^*, L)$. The saving rate is gross investment over output,
$\delta K/Y = \delta\alpha/(r + \delta)$, a function of $r$; since $C + \delta K = Y$ in a stationary equilibrium,
$1 - C/Y$ equals it.

An approximation approaches the solution in three senses: the rule uniformly on bounded sets of assets, the
distribution weakly, and $r^*$ as a number. A method that discretizes the AR(1) by a chain solves the economy of that
chain, with the rule at the chain's states, $a'(a, x_j)$; it approaches the solution only as its chain approaches the
AR(1).

## When it exists

- **$\beta(1 + r^*) < 1$**, the absolute impatience condition $\text{Þ} = (R\beta)^{1/\mu} < 1$ with $R = 1 + r$;
  with no growth it is also the growth impatience condition. Under it households' assets are bounded and the
  stationary distribution is unique (Aiyagari 1994). As $r$ rises to $\vartheta$, mean assets grow without limit,
  so $r^* < \vartheta$.
- **Income is positive**, so the zero borrowing limit can be met at every income. Aiyagari's proof assumes income
  bounded and bounded away from zero, as every finite chain is; the AR(1)'s normal draw is neither. For the AR(1)
  itself the REMARK relies on the convergence of its discretized solutions, found, not proven.
- **One root.** Households' supply of capital rises with $r$ in every cell computed, so the market for capital
  clears at one rate; this is found, not proven.

## The members

Table II's 24 cells: $\sigma \in \{0.2, 0.4\}$, $\rho \in \{0, 0.3, 0.6, 0.9\}$, $\mu \in \{1, 3, 5\}$, with
$\beta = 0.96$, $\alpha = 0.36$ and $\delta = 0.08$. The baseline is $\sigma = 0.2$, $\rho = 0.6$, $\mu = 3$.
Aiyagari's published values ([`../table-ii/aiyagari-1994.json`](../table-ii/aiyagari-1994.json)) are his numerical
solutions, by his method, on his chain: published values, not a reference. The next section says how he computed
them, how far they lie from his method's converged solution, and how far that lies from the AR(1)'s own answer.

## What a solution reports

As the package's `numbers.json` and the records in [`../table-ii/`](../table-ii/README.md) report them:

- the equilibrium: $r^*$, $w^*$, $K^*$, $L$, $K^*/K^\vartheta$, and the saving rate both ways;
- the distribution of wealth: its Gini coefficient, the shares of the richest 1, 5, 10, 20 and 30 percent, the Lorenz
  curve, and the share of households at the borrowing limit;
- the mean marginal propensity to consume out of market resources;
- the economy actually computed, the *effective member*: the chain that discretizes the AR(1), with its stationary
  distribution, its moments and each state's labor endowment;
- diagnostics that need no reference solution: Euler equation errors where households hold assets, the residual of
  the market for capital, the goods-market residual $(1 - C/Y) - \delta K/Y$, and the share of households beyond the
  rule's grid and beyond the population's.

A comparison would add the rule at stated points of $(a, j)$ and households' supply of capital at stated interest
rates: the household compared as a household, before the economy is closed.

## How Aiyagari solved it

His Working Paper 502 (Federal Reserve Bank of Minneapolis, 1993, doi:10.21034/wp.502), whose "Computation"
section the published paper shortens, states the method:

- **The income process:** the AR(1) discretized by his seven-state Tauchen chain (above, "Aiyagari's discretization,
  a method").
- **The rule:** asset demand as a continuous, piecewise linear function of total resources, for each of the seven
  income states, on an interval from the lowest income at the lowest wage to the largest resources the economy can
  sustain, divided into 25 sub-intervals, finer at the lower end.
- **The population:** one simulated series of 10,000 draws of the income chain, run through the rule; the series'
  mean assets are the households' supply of capital. He reports that 20,000 draws changed the results very little.
- **The equilibrium:** bisection on the interest rate, starting just below the time-preference rate, "typically
  ... within ten iterations".
- **The saving rate:** $\delta\alpha/(r + \delta)$ at his interest rate. Every saving rate in Table II is that formula,
  rounded.

The paper does not say where the sub-intervals' ends are, how the rule was computed or to what tolerance, or how the
series was started and seeded. No code from 1994 has been found. The nearest is the Fortran of Aiyagari and
McGrattan (1998), which solves a similar rule by Galerkin's method with linear finite elements.

**His table cannot be reproduced from this description.** A reimplementation that fills the gaps with the 1998
code's choices puts his rate within two standard deviations of its own, across 40 random series, in 22 of the 24
cells. But as a whole his table tilts against it: his rates are higher than the reimplementation's where income risk
is smallest (σ = 0.2, ρ = 0) and lower where it is largest. Neither reusing one series across cells, nor the
bisection's start, nor solving the rule by time iteration instead of Galerkin's method explains the whole tilt.
Without a reproduction of his table there is no reliable stand-in for his solution, so the reimplementation is not
part of the REMARK, and the REMARK reports his table as published and measures it, like every solution here,
against the converged solution.

**Every method converges to one solution of his chain's economy.** HARK's endogenous grid method, linear or cubic, dolo's time iteration,
and the reimplementation of his method (the rule by Galerkin's method or by time iteration, the population exact or
simulated) were solved at rising precision in three cells (the baseline; σ = 0.4, ρ = 0.9, μ = 5; and σ = 0.2,
ρ = 0, μ = 3). As the precision rises, all of them approach the converged solution:
- at their finest, HARK's rules, dolo's and his rule by Galerkin's method are within 0.0002 percentage points of it;
- linearly interpolated rules approach it from below, losing about three quarters of their error with each doubling
  of points; HARK's cubic rule and the Galerkin rule are within 0.0015 percentage points at 25 points;
- a simulated population's spread falls with the square root of its length: in the riskiest cell, 0.20 percentage
  points at 10,000 draws and 0.015 at a million.

**Aiyagari's rates lie away from that solution:** by 0.26 percentage points at most and 0.07 on average. They are
above it in 8 cells, mostly where income is least persistent and least volatile, and below it in the other 16, most
where income is most persistent and volatile ([`../table-ii/accuracy.md`](../table-ii/accuracy.md)). A single series
of 10,000 draws has a spread of about 0.2 percentage points in the riskiest cell, which could account for that cell,
but not for the pattern across the table.

### The AR(1)'s own answer

The reference solves the AR(1) itself when Rouwenhorst's chain replaces Aiyagari's
([`../table-ii/reference-ar1.json`](../table-ii/reference-ar1.json)). That record uses 21 states, whose standard deviation
and autocorrelation are the AR(1)'s at every number of states, and puts the population on 4,000 points, the medium
level's grid. Against it ([`../table-ii/accuracy.md`](../table-ii/accuracy.md), "The AR(1)'s own answer"):

- **His method understates the AR(1)'s interest rate in every cell.** His chain's standard deviation exceeds the
  AR(1)'s, most where income is persistent (above), so households save against more risk than the AR(1) has.
  - **His method, converged:** lower by 0.12 percentage points on average, and by up to 0.74, at σ = 0.4, ρ = 0.9,
    μ = 5. There the saving rate is 36.39 percent, against the AR(1)'s 33.26.
  - **His published table:** lower by 0.19 on average and by up to 1.00. It is above the AR(1)'s rate only in five
    cells, all at σ = 0.2 and ρ ≤ 0.3, where risk is smallest.
- **Where income is little persistent, the method costs little:** at most 0.024 percentage points at σ = 0.2 and
  ρ ≤ 0.3, and 0.105 at σ = 0.4. At the baseline the AR(1)'s rate is 3.9116 percent, against his method's 3.8785.
- **21 states is close to the limit.**
  - From 15 states ([`../table-ii/reference-ar1-15.json`](../table-ii/reference-ar1-15.json)) to 21, the rate falls by
    at most 0.013 percentage points, in the riskiest cell, and by at most 0.0052 in the others.
  - At σ = 0.2, ρ = 0.9, μ = 3, solved at 7, 11, 15, 21 and 31 states with the population on 6,000 points, the rate
    falls as about one over the number of states: 3.5810, 3.5797, 3.5791, 3.5787 and 3.5783 percent.
  - So at 21 states the error is about 2.5 times the change from 15. That is about 0.03 percentage points in the
    riskiest cell and at most 0.013 in the others, far below his method's gap in each.
- **The share at the borrowing limit converges unevenly.** Whether the households in a state who have no assets are
  at the limit turns on where that state falls relative to the kink. That is the knife edge of the register below,
  among many states. At σ = 0.2, ρ = 0.9, μ = 3 the share is 2.96, 2.10, 2.20, 2.31 and 2.05 percent at 7 to 31
  states, so the AR(1)'s share there is about 2.0 to 2.3 percent, below his method's 2.73.

So Table II, his and the REMARK's, is the answer of Aiyagari's method, not of the AR(1). The REMARK keeps it as the
toolkits' common target, since both are given his chain, and records the AR(1)'s own answer beside it.

## How this REMARK solves it

Two toolkits solve the household's problem on Aiyagari's discretization of the AR(1), his seven-state chain: HARK's
`MarkovConsumerType`, by the endogenous grid method, and dolo's time iteration, through DolARK's model file. Given
the same chain, they solve one economy, so their differences are their solutions' errors. One code computes the population from either toolkit's rule
([`src/aiyagari1994qje/population.py`](../src/aiyagari1994qje/population.py)): the stationary distribution on a grid
of end-of-period assets of its own, by Young's (2010) lottery, solved directly. The rule's grid and the population's
grid are unrelated, and each is refined on its own. The equilibrium is found by Brent's method, on the interest
factor (HARK) or on capital (DolARK).

The settings are named levels (since version 2.1; version 2.0's are `LEVELS_2_0` in both):

| level | HARK's rule | dolo's rule | population |
|---|---|---|---|
| original (HARK only) | 48 points to 20 wage units, linear | — | 1,000 households simulated for 1,000 periods, the last 700 averaged |
| low | 100 points to 100 wage units, cubic | 200 points to 150, linear | 2,000 points |
| medium (the default) | 200 points to 100 wage units, cubic | 800 points to 150, linear | 4,000 points |
| high | 400 points to 200 wage units, cubic | 1,600 points to 150, linear | 6,000 points |

The population's grid runs to 300 in levels for both toolkits, so at each level their populations lie on the same
points and differ only because their rules do. dolo's rule has its kink restored (the register below).

**Accuracy is measured against the converged solution,** not by the toolkits' agreement. A third solution,
independent of both toolkits ([`src/aiyagari1994qje/reference.py`](../src/aiyagari1994qje/reference.py): the
endogenous grid method in plain numpy on Aiyagari's chain, the rule on 4,000 points in levels, the population on
6,000, the interest rate to 1e-12), is within about 0.0001 percentage points of the limit every method approaches on
that chain.
It has solved all 24 cells ([`../table-ii/reference-converged.json`](../table-ii/reference-converged.json)). Against it
([`../table-ii/accuracy.md`](../table-ii/accuracy.md)):
- **At the medium level** HARK's interest rate is within 0.00002 percentage points in every cell and dolo's within
  0.0006. dolo's is below it in every cell, as linear interpolation implies; HARK's cubic rule is on either side.
- **At the high level** both are within 0.0001.
- **The Gini coefficient** is within 0.0002 at the medium level, and the population's grid sets that error.
- **Version 2.0's medium level** understated the interest rate by up to 0.0094 (HARK) and 0.0085 (dolo), the same
  linear-interpolation error in both (the register below); the toolkits agreed with each other to 0.0032 because they
  shared it.

**Each toolkit at its own defaults.** A user who takes each toolkit as it comes gets less:
- **HARK with version 1.1's settings** (the rule on 48 points to 20 wage units, linear, the population simulated) is
  off by up to 0.048 percentage points on HARK's main branch, and was off by up to 0.12 with econ-ark 0.17.2.
- **DolARK's own route, as released** ([`../dolark-environment/as_released.py`](../dolark-environment/as_released.py)):
  dolark's `find_steady_state`, with the rule and the population on one evenly spaced grid and cubic interpolation.
  On the first DolARK notebook's grid, 75 points to 300, it understates the interest rate in every cell it solves,
  by up to 1.17 percentage points, four times Aiyagari's own table's largest gap, and in the riskiest cell it finds
  no steady state within 30 minutes. On 400 points to 150 it is low by up to 0.027. Its population sits on the
  rule's grid, whose first cell, four units wide on the first notebook's grid, collects a fifth of the households at
  the baseline.

## A register of conventions

Each of these made two solutions of the economy differ before it was found; each is now stated or fixed.

- **The form of the Euler equation.** The first DolARK model file wrote it $1 - (\beta(1 + r'))^{1/\theta}\, c/c'$,
  which is the CRRA Euler equation only when $\theta = 1$. Fixed: $1 - \beta(1 + r')(c'/c)^{-\theta}$.
- **The discretization of the AR(1).** The first DolARK model file gave dolo a `VAR1`, which dolo discretizes, by
  default, as a three-state Rouwenhorst chain, while HARK used Aiyagari's seven-state Tauchen chain. The toolkits
  were solving one economy, the AR(1), by different methods, and part of their difference was the methods'. Fixed:
  both are given Aiyagari's chain, written out, so that they solve one discretized economy and their difference is
  their solutions' (version 2.0); and the AR(1)'s own answer is computed apart, with the chain refined (version 2.3).
- **Tauchen's bound.** With the bound held at 3 standard deviations, Tauchen's chain does not approach the AR(1) as
  states are added: its support stays within the bound, and its standard deviation stays above the AR(1)'s. Refined
  with its bound widened, it approaches the AR(1) slowly; Rouwenhorst's chain has the AR(1)'s standard deviation and
  autocorrelation at every number of states, and is the reference's for the AR(1)'s own answer.
- **One grid for the rule and the population.** dolark's `find_steady_state` computes the population on the rule's
  grid, with a dense linear system whose size grows with the square of the grid's; the first version used 75 points
  evenly spaced to 300, four units apart, where households hold six to twelve on average. Fixed: separate grids.
- **The labor supply used to report.** The first DolARK notebook solved with $L = e^{\sigma^2/2}$, the AR(1)'s mean
  endowment before normalization, and reported an interest rate recomputed with the chain's. Fixed: the chain's mean
  endowment throughout, one since version 2.1.
- **A simulation's burn-in.** The original HARK settings simulated 1,000 households, starting poor, and averaged
  periods 300 to 998. At the baseline $\beta(1 + r) = 0.997$, the distribution's upper tail fills in over centuries,
  and those periods' mean assets fall 3.5 percent short of the stationary mean. Fixed: the stationary distribution,
  computed directly.
- **The rule's grid.** The original HARK settings computed the rule on 48 points up to 20 wage units; at the original
  equilibrium's interest rate that rule overstates mean assets by about 2 percent on HARK's main branch, and overstated
  them by about 9 percent with econ-ark 0.17.2. The two errors pulled in opposite directions, and the first version's
  equilibrium, 3.862 percent, was within 0.02 of Aiyagari's for that reason.
- **The kink.** dolo's rule is linear between fixed points of assets and has no point at the kink where households
  begin to save, so its Euler equation errors are largest there (up to 3.4 percent at the medium level) and its share
  of households at the borrowing limit converges more slowly than HARK's, whose endogenous grid has a point at the
  kink. `Economy(..., restore_kink=True)` in `dolark-environment/aiyagari_dolark.py` puts the kink back when the rule
  is evaluated:
  - in each income state, the first saving segment is extended down to the limit;
  - this cuts the error in the share at the limit about fivefold, against the reference;
  - it leaves the interest rate and the Gini unchanged.

  It is on by default since version 2.1.
- **Linear interpolation of the rule.** Both toolkits interpolate the rule linearly between their points. Consumption
  is concave in resources, so a straight line between two points lies below it: households consume too little and
  save too much, and the interest rate comes out too low.
  - **The size of the error:** each toolkit's falls fourfold when its points double. At version 2.0's medium level,
    200 points for both, it was 0.0018 percentage points at the baseline for both, and 0.0076 (HARK) and 0.0043
    (dolo) at σ = 0.4, ρ = 0.9, μ = 5.
  - **So agreement says little:** the toolkits agreed at version 2.0's medium level largely because they made the
    same error.
  - **HARK's remedy:** cubic interpolation (`Settings.cubic_interpolation`, HARK's `CubicBool`) matches the rule's
    slopes at its points and is within about 0.00001 at 200 points, at twice the cost of a solve. Linear
    interpolation needs about 3,200 points for that. The default since version 2.1.
  - **dolo's remedy:** dolo offers cubic interpolation only on evenly spaced grids, so it needs more points: 800,
    the medium level since version 2.1, for about 0.0006.
- **The population's grid, in different units.** Until version 2.1 the two toolkits' populations were on grids of
  the same number of points, in units of the wage for HARK and in levels for dolo. That was a difference between the
  toolkits that had nothing to do with their rules; it accounted for about a fifth of their gap at the baseline and
  less elsewhere. Fixed: both in levels (`Settings.histogram_units`), so the two populations lie on the same points.
- **The population's grid sets the Gini's error.** With the rule exact, the Gini on 2,000 points is about 0.0006 too
  high where income is least persistent, on 4,000 points about 0.00014. Version 2.1's medium level has 4,000.
- **The population's solve.** The stationary distribution was found by replacing one of its equations with "the
  masses sum to one", a row with no zeros in an otherwise sparse matrix. That made the solve take 25 seconds on
  3,000 points and more than 7 GB on 20,000.
  - Fixed: one mass is fixed instead (the largest, from a few hundred steps of the chain), and the result is scaled
    to sum to one.
  - The answer is the same to round-off, about 16 times faster at 3,000 points, so finer population grids are cheap.
- **The normalization of the endowment.** Aiyagari's endowment has a mean of one, so $L = 1$; until version 2.1
  the REMARK's did not, and its $L$ was 1.0227 at the baseline. Rates and shares are the same either way; capital and
  every other level are not, so version 2.0's capital, 5.78 at the baseline, is 5.65 in Aiyagari's units. Fixed:
  normalized (`Calibration.normalize_labor_endowment`), in the economy, $\ell(x) = e^{x - \sigma^2/2}$; a chain keeps
  the mean exactly one by dividing its endowments by its own mean, as Aiyagari's computation does.
- **DolARK's starting rule.** dolark's `find_steady_state` starts from `get_starting_rule()`, improved time iteration
  with cubic interpolation from the model file's rule. On this model it reaches NaN within about 20 iterations, runs
  its 1,000 iterations and returns the NaN rule without an error, after about 20 minutes, and the steady state that
  follows is NaN too. The release's alternative, `get_starting_rule(method="time_iteration")`, works, and
  `dolark-environment/as_released.py` passes it.
- **dolo's convergence.** dolo's improved time iteration returns its last iterate, without an error, when it does not
  converge. Fixed: the dolo route now requires its convergence flag, and falls back to plain time iteration when it is
  not set.
- **The threshold for the borrowing limit.** The dolo route counted a household at the limit if it ended the period
  with assets of at most 1e-8, which is improved time iteration's own tolerance, so solver noise could decide who was
  counted. Fixed: at most zero, as HARK's are counted. dolo's limit is −1e-10.
- **A knife edge at the limit.** In the cell σ = 0.2, ρ = 0.9, μ = 3, the share of households at the borrowing limit
  turns on where one income state's kink falls.
  - In the third-lowest income state, a household with no assets has market resources only 0.000014 below the kink
    at which households start to save, so it is (just) at the limit.
  - Households with no assets in that state are about 1.16 percent of the population. Every solution that misplaces
    that kink by more than 0.000014 moves them out of the share at the limit.
  - The converged solution's share at the limit is 2.73 percent. HARK's levels report 2.73 on HARK's main branch, and
    dolo with its kink restored 2.72 at the medium level; dolo's low level misplaces that kink and reports 1.56
    (`table-ii/accuracy.md` leaves this cell out of the largest differences in the share and the MPC).
  - With econ-ark 0.17.2, which version 2.1 used, HARK's levels, linear or cubic, misplaced it and reported about
    1.57, with a mean MPC 0.007 too low (see "HARK's grid where the limit binds", below).
  - An interest rate about 0.003 percentage points higher would put those households on the other side.
- **HARK's grid where the limit binds.** econ-ark 0.17.2 laid out each income state's grid of end-of-period assets
  from that state's own natural limit, and interpolated each next state's marginal value from that state's grid onto
  the current one. Where the artificial limit binds, zero assets was then resolved on neither grid: not on the
  current one, where the kink is, nor on the grid of a next state whose marginal value kinks there. In the knife-edge
  cell that misplaced the third-lowest state's kink at every grid tried, up to 3,200 points. Fixed: HARK's main
  branch starts each state's grid at a binding limit (econ-ark/HARK#1858). The fix is in no release yet, so the
  package requires HARK's main branch at a pinned commit.
- **HARK's Markov rule.** On HARK's main branch at the commit this REMARK pins, `MarkovConsumerType`'s unconstrained
  consumption function for a state in which the artificial limit binds starts with a knot at the one-period natural
  limit, where consumption is zero, and continues from the binding limit, so the kink is a knot (econ-ark/HARK#1858).
  In econ-ark 0.17.2, which version 2.1 used, the first knot was $(0, 0)$ and the next ones lay at negative market
  resources, out of order. HARK finds a segment by a binary search that is right for every positive
  $m$, which is all a household ever has (`Equilibrium.rule` writes the knots out, and
  `aiyagari1994qje.evaluate_rule` reads them as HARK does).
