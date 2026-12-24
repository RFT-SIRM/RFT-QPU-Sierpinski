# Calculated result summary

All values below are finite-graph or finite-circuit model outputs. The graph Hamiltonian is dimensionless; any physical frequency requires an explicitly stated scale for J/(2pi).

## SG2 — triangular gasket

| Level | Graph sites | Edges | Faces | Proposed modes | Ground-pair split / J | Leakage gap / J | Best local g_eff |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 6 | 9 | 3 | 12 | 3.28e-15 | 1.393713 | 0.177043 |
| 2 | 15 | 27 | 9 | 30 | 2.22e-16 | 0.397335 | 0.079709 |
| 3 | 42 | 81 | 27 | 84 | 5.27e-16 | 0.088608 | 0.034749 |
| 4 | 123 | 243 | 81 | 246 | 7.22e-16 | 0.015864 | 0.017990 |
| 5 | 366 | 729 | 243 | 732 | 1.17e-15 | 0.002986 | 0.015085 |

## SG3 — tetrahedral gasket

| Level | Graph sites | Edges | Cells | Proposed modes | Effective exchange elements | Leakage gap / J | Best local g_eff |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 10 | 24 | 4 | 20 | 54 | 2.082550 | 0.108721 |
| 2 | 34 | 96 | 16 | 68 | 214 | 0.521032 | 0.036536 |
| 3 | 130 | 384 | 64 | 260 | 854 | 0.100473 | 0.011666 |
| 4 | 514 | 1,536 | 256 | 1,028 | 3,414 | 0.016785 | 0.004223 |
| 5 | 2,050 | 6,144 | 1,024 | 4,100 | 13,654 | 0.003028 | 0.001909 |

## Level-1 thermal scale diagnostic

For SG2 at assumed J/(2pi) = 10 MHz, the level-1 leakage gap corresponds to Delta/(2pi) = 13.937 MHz. At 10 mK, kBT/h is about 208.366 MHz and the equilibrium Boltzmann benchmark exp(-Delta/kBT) is about 0.9353.

This is a thermal-scale diagnostic only. It shows that passive thermal suppression is not established at that assumed scale. It is not a measured chip population or a full bath model.

## Two-cell projected interaction

| Quantity | SG2 pair | SG3 pair |
|---|---:|---:|
| Modes per cell | 12 | 20 |
| Modes in two-cell model | 24 | 40 |
| Projected coefficient / chi | 0.00783608327 | 0.00295507982 |
| Canonical ideal ZZ phase-pi/4 time at chi/(2pi) = 10 MHz | 1.595 μs | 4.230 μs |
| Historical helper value, legacy only | 6.381 μs | 16.920 μs |

The canonical time follows the phase-pi/4 definition in the comparison JSON. The historical helper expression is four times larger. Both are static ideal projections; neither is a pulsed or measured gate duration.

## Disorder checks

For 250 seeded SG2 level-1 samples, positive scalar edge weights in 1±10%, with the matching weighted-degree diagonal, preserve the Kramers-like pair to numerical roundoff; the minimum sampled leakage gap was 1.31095 J. Random local-z fields deliberately break the effective antiunitary symmetry and split the pair.

These are restricted finite-model diagnostics, not fabricated-device tolerance claims.
