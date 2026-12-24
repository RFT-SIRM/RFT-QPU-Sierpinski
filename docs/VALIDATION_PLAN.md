# Validation plan — from mathematical model to measured device

**Review date:** 24 December 2026  
**Reviewed software baseline:** 89c861b253d14ff37c990ee4a5591fb26b88d55f  
**Recorded post-merge verification:** [GitHub Actions run 51480567616](https://github.com/RFT-SIRM/RFT-QPU-Sierpinski/actions/runs/51480567616) — successful  
**Scope:** finite-graph models, numerical software and proposed circuit mappings. No fabricated or measured device is recorded.

## Current position

The repository contains two finite-graph geometry families (SG2 and SG3), a shared SU(2) spinor Hamiltonian, low-energy doublet and projected-control calculations, proposed transmon-mode mappings, static two-cell projections, first-order drive screens, exact finite-structure audits, regression tests and CI benchmarks.

**Gate 0 is complete for the reviewed source baseline. Gate 1 remains open.** Software validation is necessary, but it is not circuit feasibility, fabrication readiness or experimental validation.

## Gate 0 — software and mathematical-model integrity

**Status: complete for the reviewed source baseline.**

- [x] Canonical SG2 and SG3 graph recursion and level counts through level 5.
- [x] SU(2) edge-transport Hamiltonian, canonical edge orientation and reverse-edge adjoint.
- [x] Hermiticity, effective antiunitary symmetry, time-reversal and projected-control regression checks.
- [x] Dense and sparse solver regression; SG2 and dimension-two simplex graph structure comparison through levels 0–5.
- [x] Arithion v0.2.1 exact SG2 graph and integer-Laplacian audit.
- [x] Exact rational SU(2) non-commutation and closed-face gauge-covariance checks at a separate Pythagorean point.
- [x] Rational interval enclosure for the default sqrt(2)/2 coefficient.
- [x] SG2 before/after benchmark with JSON/SVG CI artifact.
- [x] Post-merge Actions run 51480567616 passed on the reviewed source commit.

The exact rational gauge test uses a separate Pythagorean point. The default theta=pi/2 link coefficient sqrt(2)/2 is checked by interval enclosure; it is not represented as an exact matrix over Q(i).

## Gate 1 — physical circuit and complex-phase feasibility

**Status: open; active engineering bottleneck.**

- [ ] Derive a physical coupler Hamiltonian for each required complex exchange channel.
- [ ] Resolve the resonant complex SG2 Z link.
- [ ] Resolve the resonant complex SG3 Z and X links.
- [ ] Validate a multipath/static-flux or auxiliary Floquet phase-generation circuit, or revise the rotating-frame/frequency plan.
- [ ] Redesign the SG2 nine-tone drive allocation and clear first-order collision candidates.
- [ ] Redesign the SG3 multitone allocation and clear its zero-margin primary collisions.
- [ ] Extract residual ZZ, exchange, Stark shifts, sidebands and spectator interactions.
- [ ] Simulate multi-level transmons and couplers with declared approximations.
- [ ] Replace nominal parameters with layout-extracted values and independent EM/circuit-QED review.

Current first-order screens:
- SG2: 73 primary and 653 conditional warnings; simultaneous operation is not cleared.
- SG3: 2,156 primary and 16,580 total warnings in the degree-only plan. An exploratory 5,000-sample frame search gives 135 primary and 3,452 total, but the minimum primary margin remains zero.

These are resonance candidates, not transition probabilities or measured error rates. SG2 and SG3 counts come from different channel networks and are not directly comparable.

## Gate 2 — one-cell fabricated demonstrator

**Status: not fabricated or measured.**

Candidate level-1 mappings:
- SG2: 6 graph sites, 9 graph edges, 12 transmon modes and 22 non-zero effective exchange matrix elements.
- SG3: 10 graph sites, 24 graph edges, 20 transmon modes and 54 non-zero effective exchange matrix elements.

Acceptance requires fabrication and packaging; spectroscopy; complex-amplitude calibration; effective-Hamiltonian reconstruction; measurement of the doublet, leakage, T1/T2 and thermal population; projected-control tomography; and repeated-cooldown stability.

## Gate 3 — two-cell entangling demonstrator

**Status: static model projections only.**

The stored static logical-subspace projections give:
- SG2: 24 data modes, coefficient 0.00783608327 chi, canonical ideal ZZ phase-pi/4 time 1.595 μs at assumed chi/(2pi)=10 MHz.
- SG3: 40 data modes, coefficient 0.00295507982 chi, canonical ideal ZZ phase-pi/4 time 4.230 μs at the same assumed scale.

These are not pulse sequences or measured gate times.

Acceptance requires two calibrated cells, physical implementation of the cross-Kerr channels and sign pattern, calibrated pulse envelopes, process tomography or a suitable non-local invariant, and leakage/spectator/repeatability measurements.

## Gate 4 — open-system and circuit qualification

**Status: not qualified.**

Required work includes layout-extracted parameters, independent EM/circuit-QED review, flux-line transfer and distortion, pump phase/amplitude noise, T1/T2, thermal occupation, relaxation, dephasing, leakage, spectator/readout dynamics, fabrication variation and comparison against measured data with uncertainty budgets.

The Stage 11B A–coupler–B model is a three-mode closed-system calculation. The initial 120/240/480 baseline is tracked. The later local retune does not yet have all raw JSON/NPZ outputs and an exact reproduction runner in the repository.

## Gate 5 — modular scale-up

**Status: future work.**

Replicate calibrated level-1 cells, measure inter-cell coupling and correlated errors, validate simultaneous independent operations and readout, establish calibration automation, and evaluate larger graph modules only from measured resource and error data.

## Gate 6 — protection and fault-tolerance claims

**Status: not established.**

A fault-tolerance-compatible gate set, measured error-correction/leakage-reduction protocol, logical error suppression with increasing code size, and independently reproducible device data are required.

A passing software workflow is Gate 0 only. It is not a circuit-feasibility result, hardware qualification or fault-tolerance demonstration.
