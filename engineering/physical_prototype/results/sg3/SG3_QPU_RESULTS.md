# SG3-QPU numerical results

**Model:** ideal finite SU(2) spinor graph, \(\theta=\pi/2\), unit edge weights. Illustrative scale: \(J/(2\pi)=10\,\mathrm{MHz}\).

| m | sites | edges | cells | transmon modes | exchange channels | gap/J | gap MHz | local g_eff | best anchor | Kramers split/J |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 10 | 24 | 4 | 20 | 54 | 2.082550082 | 20.825501 | 0.108721292 | 9 | 2.276e-15 |
| 2 | 34 | 96 | 16 | 68 | 214 | 0.521031591 | 5.210316 | 0.036536034 | 24 | 1.027e-15 |
| 3 | 130 | 384 | 64 | 260 | 854 | 0.100473390 | 1.004734 | 0.011665702 | 89 | 1.277e-15 |
| 4 | 514 | 1536 | 256 | 1028 | 3414 | 0.016785072 | 0.167851 | 0.004222905 | 346 | 5.246e-15 |
| 5 | 2050 | 6144 | 1024 | 4100 | 13654 | 0.003027619 | 0.030276 | 0.001909190 | 1371 | 1.110e-16 |

## Numerical cross-checks

- The same core was first run at d=2, levels 1–5. It reproduces the existing QPU architecture reference table, including the level-1 gap 1.3937126930868375 J and g_eff 0.17704330851507563, and the rounded levels 2–5 values.
- The d=2 level-1 qutrit collision screen with the repository frame offsets reproduces 73 primary and 653 total warnings, matching the v0.4-rc1 baseline.

| m | SG2 gap/J | SG3 gap/J | SG3/SG2 gap | SG2 local g_eff | SG3 local g_eff | SG3/SG2 local |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 1.393712693 | 2.082550082 | 1.494 | 0.177043309 | 0.108721292 | 0.614 |
| 2 | 0.397334970 | 0.521031591 | 1.311 | 0.079708551 | 0.036536034 | 0.458 |
| 3 | 0.088607876 | 0.100473390 | 1.134 | 0.034749357 | 0.011665702 | 0.336 |
| 4 | 0.015863591 | 0.016785072 | 1.058 | 0.017990018 | 0.004222905 | 0.235 |
| 5 | 0.002985511 | 0.003027619 | 1.014 | 0.015085177 | 0.001909190 | 0.127 |
- SG3 levels 1–5 have Hermiticity error 0, active-link unitarity error below 1.5e-17, determinant error 0 and low-eigenpair residual below 1.3e-13.
- The antiunitary time-reversal check is zero at displayed precision; Kramers doublet splittings are numerical roundoff. Random SU(2) gauge-covariance checks were run at SG3 levels 1 and 2 (residuals are in JSON).
- Each pair of distinct Pauli-axis transports has commutator Frobenius norm 1.4142135623730947 at theta=pi/2.

## Level-1 architecture

SG3(1) contains 10 graph sites, 24 graph edges and four tetrahedral cells. The four designated cell edges carry axes X,Y,Z,X, with SU(2) matrices attached in the existing QPU sorted-vertex-index orientation. The dual-rail mapping has 20 data transmon modes and 54 nonzero effective exchange matrix elements (40 identity, 8 X, 4 Y, 2 Z). Effective channel count is not a physical coupler-package count.

The degree-only illustrative site plan puts the four degree-3 corner sites at 5.03 GHz and the six degree-6 edge-midpoint sites at 5.06 GHz, assuming a 5 GHz reference and J/(2pi)=10 MHz. This is only a starting frame/frequency assignment.

## Initial multi-tone collision screen

- 54 effective channels across 24 graph edges.
- Degree-based frame plan: 2156 primary warnings within 10 MHz; 16580 total warnings including conditional harmonics/intermodulation.
- Minimum primary collision margin: 0.0 MHz.
- The plan is not cleared for simultaneous operation; the audit is a conservative first-order resonance screen, not a Floquet propagation or a transition-probability calculation.

## Two-cell logical interaction

- Two SG3(1) cells: 40 transmon modes; anchor vertex 9.
- Projected differential-density interaction coefficient / chi: 0.002955079823.
- Canonical ZZ controlled-phase time (angle pi/4) at chi/(2pi)=10 MHz: 4.230004 us.
- Historical SG2 helper formula: 16.920017 us (4x larger); retained in JSON as a legacy comparison, not the canonical pi/4 time.
- A direct logical two-qubit evolution check gives unit concurrence at the canonical time and zero concurrence at the legacy time.
- Static product-space diagonalization at chi/J=0.01, 0.05 and 0.10 is included in JSON. These are ideal projections, not pulsed or measured two-cell gates.

## Evidence boundary

- The single-excitation graph spectrum and two-cell static projection are newly computed for SG3.
- The existing Stage 11B A–coupler–B three-mode gate model remains a reusable link-level circuit baseline. It is not a simulation of the complete 20-transmon SG3 tile or its simultaneous 54-channel drive.
- No full SG3 multitone Floquet propagation, open-system tile simulation, fabricated device, or measured gate is claimed.

## Exploratory frame-offset candidate

A seeded 5,000-sample search over unique per-site frame offsets on a 5 MHz grid in [0, 1000] MHz selected `[0.0, 795.0, 45.0, 955.0, 440.0, 960.0, 80.0, 565.0, 60.0, 420.0]`. The full first-order screen has 135 primary warnings and 3452 total warnings; minimum primary margin is 0.0 MHz. This candidate is exploratory, not cleared, and is not a physical transmon frequency plan.
