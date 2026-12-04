# Table II: the results of record

Aiyagari's (1994) Table II solved cell by cell, by two toolkits at named levels of settings, by DolARK's own route
as released, and by a converged reference solution, beside his published table. Each of these solves the economy by
Aiyagari's method, his seven-state Tauchen chain for the AR(1). Two more records solve the AR(1) itself, with
Rouwenhorst's chain refined. Each file but `aiyagari-1994.json`
and `accuracy.md` was written by `record.py`, which solves the 24 cells in parallel, each in its own single-threaded
process:

```bash
.venv-hark/bin/python   table-ii/record.py hark   original|low|medium|high   [--processes N]
.venv-dolark/bin/python table-ii/record.py dolark low|medium|high            [--processes N]
.venv-dolark/bin/python table-ii/record.py dolark-as-released original|fine  [--processes N]
.venv-hark/bin/python   table-ii/record.py reference converged|ar1|ar1-15    [--processes N]
python3 table-ii/accuracy.py                                                 # writes accuracy.md
```

| file | what it holds |
|---|---|
| `aiyagari-1994.json` | Aiyagari's published Table II: the interest rate and saving rate of each cell, in percent |
| `hark-original.json` | HARK with version 1.1's settings: the rule on 48 points to 20 wage units, the population simulated |
| `hark-low.json`, `hark-medium.json`, `hark-high.json` | HARK at the package's levels (`aiyagari1994qje.LEVELS`): the rule interpolated cubically, the population as the stationary histogram on a grid in levels |
| `dolark-low.json`, `dolark-medium.json`, `dolark-high.json` | dolo and DolARK at the levels of `dolark-environment/aiyagari_dolark.py`, with the kink restored and the same population code and grids |
| `dolark-as-released-original.json`, `dolark-as-released-fine.json` | DolARK's own route as released (`dolark-environment/as_released.py`): `find_steady_state`, the rule and the population on one evenly spaced grid, 75 points to 300 (the first DolARK notebook's) or 400 points to 150 |
| `reference-converged.json` | The converged solution of Aiyagari's method, `aiyagari1994qje.reference` on his chain: the rule on 4,000 points in levels, the population on 6,000, the interest rate to 1e-12 |
| `reference-ar1.json` | The AR(1)'s own answer: the same reference with Rouwenhorst's chain at 21 states in place of Aiyagari's, and the population on 4,000 points |
| `reference-ar1-15.json` | The same at 15 states, to show how far 21 states is from the limit |
| `accuracy.md` | Every record above against the converged solution, and his method against the AR(1)'s own answer, written by `accuracy.py` |

Each cell records the equilibrium interest rate, wage, capital and labor supply; capital relative to its
complete-markets level; the saving rate both ways (δK/Y and 1 − C/Y); the wealth Gini, the shares of the richest 1,
5, 10, 20 and 30 percent and the share at the borrowing limit; the mean MPC; the diagnostics (Euler equation errors,
the residuals of the markets for capital and goods, the shares beyond the rule's grid and the population's); and how
long the cell took. Each file records the settings, the commit and whether the tree was dirty, the versions of the
toolkit and of numpy and scipy, the machine, and the wall time. A duration is read with its machine beside it: the
cells ran in parallel, and their times include the contention between them.

Since version 2.1 every economy has the labor endowment normalized to a mean of one, as Aiyagari's is, so labor
supply is one; version 2.0's records had it at about 1.02, with capital larger by that factor and every rate and
share the same.

## What they establish

[`accuracy.md`](accuracy.md) has the numbers behind each of these.

- **The default level is accurate.** Against the converged solution, HARK's medium level is within 0.00002
  percentage points in every cell, and dolo's within 0.0006. HARK's low level is within 0.00015 and its high level
  within 0.00003; dolo's low level within 0.0097 and its high level within 0.0001.
- **dolo approaches the converged solution from below.** Its rule is interpolated linearly, so households save a
  little too much and its interest rate is below the converged one in every cell, at every level, by about a quarter
  as much with each doubling of the rule's points. HARK's cubic rule is on either side, within the population
  grid's error.
- **The toolkits agree because both are accurate.** Their interest rates differ by at most 0.0097 percentage points
  at the low level, 0.0006 at the medium level and 0.00013 at the high level. In version 2.0 they agreed to 0.0032 at
  the medium level while both understated the rate by up to 0.009, an error they shared.
- **Each toolkit at its own defaults is far less accurate.** HARK with version 1.1's settings is within 0.048
  percentage points (0.016 on average; 0.12 and 0.037 with econ-ark 0.17.2, whose coarse rule erred more); its
  coarse rule and short simulation pull in opposite directions. DolARK as
  released, on the first DolARK notebook's grid, understates the rate by up to 1.17 percentage points, and in the
  riskiest cell finds no steady state in 30 minutes; on 400 points to 150 it understates it by up to 0.027.
- **Aiyagari's numbers are not exact.** They differ from the converged solution by up to 0.26 percentage points, 0.07
  on average: above it in 8 cells, mostly where income is least persistent and least volatile, and below it in the
  other 16, most where income is most persistent and volatile and households most averse to risk. His saving rates
  are δα/(r + δ) at his interest rates, rounded, in every cell. Why his numbers differ is in
  [`../docs/model.md`](../docs/model.md), "How Aiyagari solved it".
- **Aiyagari's method understates the AR(1)'s interest rate.** Against the AR(1)'s own answer (`reference-ar1.json`),
  his method's converged solution is lower in every cell, by 0.12 percentage points on average and up to 0.74 (σ =
  0.4, ρ = 0.9, μ = 5), and his published table by up to 1.00. His chain's standard deviation exceeds the AR(1)'s
  most where income is persistent, so households save against more risk than the AR(1) has.
- **The diagnostics are clean.** At the medium level, HARK's largest Euler equation error is 0.05 percent and dolo's
  0.16 percent; HARK's goods-market residual is below 1e-10 and dolo's below 3e-6; and no household lies beyond
  either grid.

## What they do not establish

- **That the converged solution is exact.** In the three cells where every method was solved at rising precision,
  the converged solution is within about 0.0001 percentage points of the limit all of them approach. Its population
  grid, 6,000 points, is also HARK's high level's, so the two share that grid's error.
- **The share at the borrowing limit at σ = 0.2, ρ = 0.9, μ = 3, in dolo's low level and DolARK as released.** That
  share is a knife edge in this cell (`docs/model.md`). The converged solution gives 2.73 percent; HARK's levels give
  2.73 on HARK's main branch, and dolo's medium and high levels, with the kink restored, 2.72 and 2.73. dolo's low
  level reports 1.56: it misplaces one income state's kink and leaves out the 1.16 percent of households who have no
  assets and are in the third-lowest income state. With econ-ark 0.17.2 (version 2.1's records) HARK's levels did the
  same and reported about 1.57, because HARK laid out each income state's grid from its own natural limit
  (econ-ark/HARK#1858 fixed that).
- **Why Aiyagari's numbers differ.** His Working Paper 502 describes his method, but a reimplementation from that
  description does not reproduce his table (`docs/model.md`).
- **The AR(1)'s answer exactly.** `reference-ar1.json` is Rouwenhorst's chain at 21 states, with the population on
  4,000 points. From 15 states to 21 its rate changes by at most 0.013 percentage points, in the riskiest cell, and
  the error falls as about one over the number of states. So at 21 states the rate is within about 0.03 percentage
  points of its limit there, and 0.013 in the other cells. Its share at the borrowing limit converges less evenly: at
  σ = 0.2, ρ = 0.9, μ = 3 it moves between about 2.0 and 2.3 percent as states are added from 11 to 31.
