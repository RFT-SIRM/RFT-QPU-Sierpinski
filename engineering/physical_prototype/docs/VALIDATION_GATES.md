# Hardware and model validation gates

## Gate 0 — software and model integrity

**Status: complete for the reviewed main source baseline.**

- [x] Canonical SG2 and SG3 graph recursion and level counts through level 5.
- [x] SU(2) edge transport, graph Hamiltonian, canonical orientation and reverse-edge adjoint.
- [x] Hermiticity, effective antiunitary symmetry, candidate Kramers pair and projected-control regression checks.
- [x] SG2/SG3 matched-level spectra and control reference values.
- [x] Shared dense/sparse solver regression and SG2 level-5 sparse path.
- [x] Arithion exact SG2 graph and integer-Laplacian checks.
- [x] Exact rational SU(2) non-commutation and closed-face gauge-covariance checks.
- [x] Rational interval enclosure for the default sqrt(2)/2 coefficient.
- [x] Two-cell static projection checks for SG2 and SG3.
- [x] Post-merge CI run 51480567616 passed on the reviewed main commit.

Gate 0 validates code and the declared finite mathematical/numerical models only. It does not validate a fabricated circuit.

## Gate 1 — circuit feasibility

**Status: open.**

- [ ] Derive a physical coupler Hamiltonian for every required complex exchange channel.
- [ ] Resolve the resonant SG2 complex Z link.
- [ ] Resolve the resonant SG3 complex Z and X links.
- [ ] Validate a multipath/static-flux or auxiliary Floquet phase-engineering circuit, or revise the rotating-frame/frequency plan.
- [ ] Redesign SG2 and SG3 drive allocations and clear first-order collision candidates.
- [ ] Extract static/driven ZZ, residual exchange, Stark shifts, sidebands and spectator interactions.
- [ ] Simulate multi-level transmons and coupler dynamics.
- [ ] Add open-system T1/T2, thermal-population, flux-line, pump-noise and crosstalk models.
- [ ] Replace assumed circuit parameters with layout extraction and independent EM/circuit-QED review.

Current first-order screens:
- SG2: 73 primary and 653 conditional warnings; simultaneous operation is not cleared.
- SG3: 2,156 primary and 16,580 total warnings in the degree-only plan. The exploratory 5,000-sample frame search gives 135 primary and 3,452 total, but a zero minimum primary margin remains.

These are resonance-candidate counts, not transition probabilities or measured error rates.

## Gate 2 — one-cell fabricated demonstrator

**Status: not fabricated or measured.**

Candidate level-1 mappings:
- SG2: 6 graph sites, 9 graph edges, 12 proposed data modes and 22 non-zero effective exchange matrix elements.
- SG3: 10 graph sites, 24 graph edges, 20 proposed data modes and 54 non-zero effective exchange matrix elements.

Acceptance requires fabrication and packaging; spectroscopy; complex-amplitude calibration; effective-Hamiltonian reconstruction; measurement of the doublet, leakage, T1/T2 and thermal population; projected-control tomography; and repeated-cooldown stability.

## Gate 3 — two-cell entangling demonstrator

**Status: static model projections only.**

The stored static logical-subspace projections give:
- SG2: 24 data modes, coefficient 0.00783608327 chi, canonical ideal ZZ phase-pi/4 time 1.595 μs at assumed chi/(2pi)=10 MHz.
- SG3: 40 data modes, coefficient 0.00295507982 chi, canonical ideal ZZ phase-pi/4 time 4.230 μs at the same assumed scale.

These are not pulsed or measured gates. Acceptance requires two calibrated cells, physical implementation of the cross-Kerr channels and sign pattern, calibrated pulse envelopes, process tomography or a suitable non-local invariant, and leakage/spectator/repeatability measurements.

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
