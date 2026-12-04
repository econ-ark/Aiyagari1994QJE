# Table II's records against the converged solution

Every record here solves the economy by Aiyagari's method, his seven-state chain for the AR(1); the last section measures that method against the AR(1)'s own answer.

Written by `table-ii/accuracy.py` from the records in this folder. The converged solution is `reference-converged.json`: `aiyagari1994qje.reference`, the rule on 4,000 points, the population on 6,000 and the interest rate to 1e-12, within about 0.0001 percentage points of the limit that every method approaches. Differences are each record's value minus the converged one: in percentage points for the interest rate, as fractions for the others.

## Each record, over the 24 cells

| record | interest rate: largest difference | mean absolute | cells below, of those solved | Gini: largest | share at the limit: largest | mean MPC: largest |
|---|---|---|---|---|---|---|
| Aiyagari's published Table II | -0.26013 | 0.07121 | 16 of 24 |  |  |  |
| HARK, version 1.1's settings (its own defaults in the first notebook) | +0.04772 | 0.01579 | 14 of 24 | -0.03043 | -0.00072 | -0.00167 |
| DolARK as released, the first DolARK notebook's grid | -1.16776 | 0.53709 | 23 of 23 (1 failed) | +0.06901 | +0.09565 |  |
| DolARK as released, 400 points to 150 | -0.02736 | 0.01610 | 24 of 24 | +0.02086 | +0.01750 |  |
| HARK, low level | -0.00015 | 0.00006 | 23 of 24 | +0.00056 | -0.00004 | -0.00008 |
| HARK, medium level (the default) | +0.00002 | 0.00001 | 13 of 24 | +0.00007 | -0.00003 | -0.00006 |
| HARK, high level | +0.00003 | 0.00001 | 0 of 24 | +0.00001 | -0.00001 | -0.00002 |
| dolo, low level | -0.00970 | 0.00324 | 24 of 24 | -0.00250 | -0.00083 | -0.00075 |
| dolo, medium level (the default) | -0.00052 | 0.00020 | 24 of 24 | -0.00017 | -0.00009 | -0.00013 |
| dolo, high level | -0.00010 | 0.00004 | 24 of 24 | -0.00004 | -0.00004 | -0.00008 |

The share at the limit and the mean MPC leave out the cell σ = 0.2, ρ = 0.9, μ = 3, where the share turns on where one income state's kink falls (`docs/model.md`, "A knife edge at the limit"). In that cell:

| record | share at the limit | mean MPC |
|---|---|---|
| converged | 0.02728 | 0.08100 |
| HARK, version 1.1's settings (its own defaults in the first notebook) | 0.02711 | 0.08067 |
| DolARK as released, the first DolARK notebook's grid | 0.04254 |  |
| DolARK as released, 400 points to 150 | 0.01980 |  |
| HARK, low level | 0.02725 | 0.08099 |
| HARK, medium level (the default) | 0.02732 | 0.08105 |
| HARK, high level | 0.02730 | 0.08103 |
| dolo, low level | 0.01557 | 0.07256 |
| dolo, medium level (the default) | 0.02724 | 0.08095 |
| dolo, high level | 0.02726 | 0.08098 |

## The interest rate, cell by cell

The converged rate in percent, then each record's difference from it in percentage points.

| σ | ρ | μ | converged | aiyagari-1994 | hark-original | dolark-as-released-original | dolark-as-released-fine | hark-low | hark-medium | hark-high | dolark-low | dolark-medium | dolark-high |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.2 | 0.0 | 1 | 4.1451 | +0.02154 | +0.01200 | -0.20608 | -0.00596 | -0.00003 | -0.00000 | +0.00000 | -0.00026 | -0.00002 | -0.00000 |
| 0.2 | 0.0 | 3 | 4.0882 | +0.05743 | +0.03229 | -0.54066 | -0.01726 | -0.00009 | -0.00000 | +0.00001 | -0.00085 | -0.00008 | -0.00001 |
| 0.2 | 0.0 | 5 | 4.0142 | +0.07159 | +0.04772 | -0.79747 | -0.02736 | -0.00015 | -0.00001 | +0.00001 | -0.00153 | -0.00014 | -0.00002 |
| 0.2 | 0.3 | 1 | 4.1272 | +0.00926 | +0.00842 | -0.20139 | -0.00615 | -0.00003 | -0.00000 | +0.00000 | -0.00038 | -0.00003 | -0.00000 |
| 0.2 | 0.3 | 3 | 4.0237 | +0.01952 | +0.02032 | -0.52382 | -0.01739 | -0.00008 | -0.00001 | +0.00001 | -0.00131 | -0.00011 | -0.00002 |
| 0.2 | 0.3 | 5 | 3.8910 | +0.01441 | +0.02624 | -0.77305 | -0.02667 | -0.00012 | -0.00001 | +0.00001 | -0.00238 | -0.00020 | -0.00003 |
| 0.2 | 0.6 | 1 | 4.0872 | +0.00401 | +0.00348 | -0.18670 | -0.00652 | -0.00003 | -0.00000 | +0.00000 | -0.00059 | -0.00005 | -0.00001 |
| 0.2 | 0.6 | 3 | 3.8785 | -0.00179 | +0.00488 | -0.48455 | -0.01765 | -0.00007 | -0.00000 | +0.00001 | -0.00191 | -0.00016 | -0.00003 |
| 0.2 | 0.6 | 5 | 3.6177 | -0.03198 | +0.00050 | -0.69676 | -0.02616 | -0.00010 | -0.00001 | +0.00001 | -0.00340 | -0.00030 | -0.00005 |
| 0.2 | 0.9 | 1 | 3.9535 | -0.02301 | +0.00024 | -0.11027 | -0.00627 | -0.00002 | -0.00000 | +0.00000 | -0.00069 | -0.00005 | -0.00001 |
| 0.2 | 0.9 | 3 | 3.3728 | -0.08248 | -0.00439 | -0.28065 | -0.01602 | -0.00005 | +0.00000 | +0.00001 | -0.00278 | -0.00014 | -0.00003 |
| 0.2 | 0.9 | 5 | 2.6762 | -0.15017 | -0.01331 | -0.39514 | -0.02256 | -0.00005 | +0.00001 | +0.00002 | -0.00474 | -0.00028 | -0.00006 |
| 0.4 | 0.0 | 1 | 4.0598 | +0.00510 | -0.00084 | -0.39634 | -0.00529 | -0.00003 | -0.00000 | +0.00000 | -0.00127 | -0.00008 | -0.00001 |
| 0.4 | 0.0 | 3 | 3.7853 | -0.00366 | -0.00805 | -0.89737 | -0.01449 | -0.00009 | -0.00000 | +0.00001 | -0.00433 | -0.00026 | -0.00004 |
| 0.4 | 0.0 | 5 | 3.4518 | -0.03412 | -0.02045 | -1.16776 | -0.02063 | -0.00013 | +0.00000 | +0.00002 | -0.00777 | -0.00047 | -0.00007 |
| 0.4 | 0.3 | 1 | 3.9760 | -0.02057 | -0.00435 | -0.39017 | -0.00580 | -0.00003 | -0.00000 | +0.00001 | -0.00166 | -0.00010 | -0.00002 |
| 0.4 | 0.3 | 3 | 3.4933 | -0.07450 | -0.01836 | -0.85247 | -0.01437 | -0.00007 | +0.00000 | +0.00002 | -0.00535 | -0.00032 | -0.00006 |
| 0.4 | 0.3 | 5 | 2.9384 | -0.13519 | -0.03522 | -1.04044 | -0.02094 | -0.00009 | +0.00001 | +0.00003 | -0.00864 | -0.00052 | -0.00010 |
| 0.4 | 0.6 | 1 | 3.8037 | -0.04698 | -0.00793 | -0.35112 | -0.00837 | -0.00002 | +0.00000 | +0.00001 | -0.00187 | -0.00010 | -0.00002 |
| 0.4 | 0.6 | 3 | 2.9163 | -0.13283 | -0.02681 | -0.72187 | -0.01915 | -0.00004 | +0.00001 | +0.00002 | -0.00629 | -0.00030 | -0.00006 |
| 0.4 | 0.6 | 5 | 1.9990 | -0.19201 | -0.04351 | -0.78689 | -0.02294 | -0.00004 | +0.00002 | +0.00003 | -0.00970 | -0.00044 | -0.00010 |
| 0.4 | 0.9 | 1 | 3.3966 | -0.09125 | -0.00187 | -0.18148 | -0.01030 | -0.00001 | +0.00000 | +0.00000 | -0.00146 | -0.00008 | -0.00002 |
| 0.4 | 0.9 | 3 | 1.5150 | -0.22558 | -0.01399 | -0.37066 | -0.02267 | -0.00003 | +0.00001 | +0.00001 | -0.00410 | -0.00023 | -0.00005 |
| 0.4 | 0.9 | 5 | -0.0855 | -0.26013 | -0.02388 | failed | -0.02547 | +0.00004 | +0.00002 | +0.00002 | -0.00443 | -0.00031 | -0.00006 |

## The AR(1)'s own answer

The economy's income process is the AR(1) of Aiyagari's equation (9); his seven-state Tauchen chain is his method of solving it, and Table II, his and every record above, is that method's answer. `reference-ar1.json` solves the AR(1) itself: the same reference, with Rouwenhorst's chain at 21 states, whose standard deviation and autocorrelation are the AR(1)'s, in place of his chain. Below, his method converged (`reference-converged.json`) and as published, each minus the AR(1)'s interest rate, in percentage points.

Over the 24 cells: his method, converged, differs from the AR(1)'s rate by up to -0.7438 (mean absolute 0.1247); his published table by up to -1.0039 (mean absolute 0.1909).

How far 21 states is from the AR(1)'s limit: from 15 states (`reference-ar1-15.json`) to 21 the rate changes by at most 0.0129 percentage points. The rate's error falls about as one over the number of states, so at 21 states it is about 2.5 times that change. The share at the limit converges less evenly, because whether households with no assets in a state are at the limit turns on where the state falls relative to the kink.

| σ | ρ | μ | AR(1), percent | his method, converged | Aiyagari (1994) | 15 states | share at the limit: AR(1) | his method |
|---|---|---|---|---|---|---|---|---|
| 0.2 | 0.0 | 1 | 4.1468 | -0.0018 | +0.0198 | +0.0000 | 0.0012 | 0.0013 |
| 0.2 | 0.0 | 3 | 4.0945 | -0.0063 | +0.0511 | +0.0001 | 0.0008 | 0.0008 |
| 0.2 | 0.0 | 5 | 4.0264 | -0.0122 | +0.0594 | +0.0001 | 0.0004 | 0.0004 |
| 0.2 | 0.3 | 1 | 4.1307 | -0.0035 | +0.0058 | +0.0000 | 0.0024 | 0.0026 |
| 0.2 | 0.3 | 3 | 4.0361 | -0.0124 | +0.0071 | +0.0001 | 0.0013 | 0.0014 |
| 0.2 | 0.3 | 5 | 3.9145 | -0.0235 | -0.0091 | +0.0002 | 0.0005 | 0.0006 |
| 0.2 | 0.6 | 1 | 4.0964 | -0.0092 | -0.0052 | +0.0001 | 0.0058 | 0.0068 |
| 0.2 | 0.6 | 3 | 3.9116 | -0.0331 | -0.0349 | +0.0002 | 0.0031 | 0.0034 |
| 0.2 | 0.6 | 5 | 3.6789 | -0.0613 | -0.0932 | +0.0006 | 0.0012 | 0.0009 |
| 0.2 | 0.9 | 1 | 4.0094 | -0.0559 | -0.0789 | +0.0000 | 0.0394 | 0.0512 |
| 0.2 | 0.9 | 3 | 3.5787 | -0.2059 | -0.2884 | +0.0004 | 0.0231 | 0.0273 |
| 0.2 | 0.9 | 5 | 3.0420 | -0.3658 | -0.5160 | +0.0017 | 0.0097 | 0.0079 |
| 0.4 | 0.0 | 1 | 4.0696 | -0.0098 | -0.0047 | +0.0003 | 0.0024 | 0.0026 |
| 0.4 | 0.0 | 3 | 3.8195 | -0.0343 | -0.0379 | +0.0011 | 0.0008 | 0.0008 |
| 0.4 | 0.0 | 5 | 3.5137 | -0.0619 | -0.0960 | +0.0020 | 0.0001 | 0.0001 |
| 0.4 | 0.3 | 1 | 3.9940 | -0.0180 | -0.0386 | +0.0004 | 0.0044 | 0.0049 |
| 0.4 | 0.3 | 3 | 3.5549 | -0.0616 | -0.1361 | +0.0015 | 0.0010 | 0.0011 |
| 0.4 | 0.3 | 5 | 3.0430 | -0.1046 | -0.2398 | +0.0028 | 0.0001 | 0.0001 |
| 0.4 | 0.6 | 1 | 3.8467 | -0.0430 | -0.0900 | +0.0006 | 0.0102 | 0.0117 |
| 0.4 | 0.6 | 3 | 3.0539 | -0.1375 | -0.2704 | +0.0023 | 0.0020 | 0.0015 |
| 0.4 | 0.6 | 5 | 2.2078 | -0.2087 | -0.4008 | +0.0052 | 0.0002 | 0.0002 |
| 0.4 | 0.9 | 1 | 3.5866 | -0.1900 | -0.2812 | +0.0007 | 0.0578 | 0.0710 |
| 0.4 | 0.9 | 3 | 2.1033 | -0.5883 | -0.8139 | +0.0038 | 0.0144 | 0.0110 |
| 0.4 | 0.9 | 5 | 0.6583 | -0.7438 | -1.0039 | +0.0129 | 0.0020 | 0.0011 |
