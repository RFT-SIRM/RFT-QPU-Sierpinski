# Engineering risk register — reviewed 24 December 2026

| Risk | Current evidence | Impact | Mitigation / decision |
|---|---|---|---|
| SG2 resonant complex Z link | Selected Z face edge joins equal-degree sites and requires a complex diagonal hopping phase | A single real static resonant coupler cannot realize the required link | Design and simulate a multipath/static-flux or auxiliary Floquet implementation, or revise the rotating-frame/frequency plan; validate before tape-out |
| SG3 resonant complex links | Selected Z and second X links are resonant in the degree-only assignment and require complex amplitudes | Current degree-only schedule does not specify a physical phase network | Derive an explicit phase-generation circuit and validate every complex channel |
| SG2 pump collisions | First-order screen: 73 primary and 653 conditional warnings | Nine-tone assignment is not cleared for simultaneous operation | Redesign frame offsets; obtain channel-transfer data; run multitone circuit/Floquet and open-system analysis |
| SG3 pump collisions | Degree-only screen: 2,156 primary / 16,580 total warnings; exploratory search: 135 / 3,452 and zero minimum primary margin | No simultaneous schedule is cleared | Continue frame/frequency optimization, then run full circuit-aware and multitone validation |
| Thermal scale | At assumed SG2 J/(2pi)=10 MHz, level-1 gap is 13.94 MHz; at 10 mK, kBT/h is 208.37 MHz and the equilibrium benchmark is 0.935 | Passive thermal suppression is not established at this illustrative scale | Measure bath and thermal repopulation; evaluate operating scale, active cooling and alternate strategies |
| Stage 11B retune archive | Initial 120/240/480 baseline is tracked; local retune metrics are reported but raw fine-retune JSON/NPZ files are incomplete | Best local point is not fully reproducible from tracked artifacts | Add original outputs, manifests, environment, exact command and deterministic runner |
| Retained-level convergence | Five-level and six-level 480-grid results are recorded; seven-level convergence is incomplete | Truncation error at the selected point is not fully bounded | Complete seven-level 240/480 propagation and matched phase-aligned matrix comparisons |
| Pulse robustness | Local deterministic search selected a nominal point; no full worst-case uncertainty envelope | Nominal overlap may not survive calibration drift or parameter uncertainty | Sweep bias, frequency, amplitude, duration, transfer function and correlated perturbations; report worst-case/confidence bounds |
| Closed-system approximation | Stage 11B omits T1/T2, thermal bath, flux-line transfer, pump phase noise, delay, distortion and crosstalk | Closed-system process overlap can overstate physical performance | Add open-system and control-transfer models, then replace assumptions with measurements |
| Assumed circuit parameters | Stage-3 capacitances, EC/EJ and SQUID asymmetry are declared assumptions, not layout-extracted values | Spectrum and pulse response may shift after layout and fabrication | Layout extraction, EM simulation, independent circuit-QED review and uncertainty propagation |
| Effective antiunitary symmetry breaking | Ideal SU(2) model has a Kramers-like pair; random local-z fields split it | Mode detuning and pump-phase errors can split or rotate the candidate subspace | Calibrate mode offsets/phases; test symmetry-breaking perturbations; do not claim arbitrary-noise immunity |
| Restricted disorder model | 250 seeded positive scalar edge-weight samples up to ±10% preserve the pair with weighted-degree diagonal | Does not model independent frequency, phase, parasitic or lossy-coupler fabrication errors | Extend to independent amplitude/phase/frequency/parasitic distributions |
| Projected-control scaling | SG2 g_eff falls from 0.177043 at level 1 to 0.015085 at level 5; SG3 reaches 0.001909 at level 5 | Larger graph level does not automatically improve practical controllability | Prefer level-1 proof-of-principle; compare control routing and calibration cost before scale-up |
| Two-cell interaction | Static coefficients are 0.00783608327 chi (SG2) and 0.00295507982 chi (SG3) | No calibrated two-logical-qubit gate exists | Implement the cross-Kerr channels; measure the process matrix, leakage, spectator effects and repeatability |
| Readout and reset | Candidate logical states are distributed over 12 (SG2) or 20 (SG3) modes per cell; no measured readout map | State preparation, assignment and tomography may dominate | Design multiplexed readout; measure reset, assignment, leakage discrimination and logical tomography |
| Scaling overhead | Level 5 maps to 732 proposed SG2 modes and 4,100 SG3 modes | Resource burden grows before a hardware advantage is demonstrated | Keep first prototype at level 1; validate modular cells before increasing graph refinement |
| Solver benchmark interpretation | Level 5 shows a hosted-runner 2.005x speedup; level 4 is 1.378x slower with unchanged storage | A single timing point must not become a universal performance claim | Keep both levels in the report; state environment and protocol; benchmark only when code or environment changes |
| Source/release alignment | Main source metadata is prepared for 1.1.0, while the published GitHub tag remains v1.0.1 | Documentation or citation may imply an archive that does not exist | Verify tag, GitHub Release and Zenodo archive before changing public release status |
| IP/title and disclosure | Repository contains public technical material and its own licence notices; repo inspection does not establish filing/assignment conclusions | Ownership, inventorship and filing strategy need external verification | Review assignments, disclosure dates and legal status with qualified counsel |

## Disorder-study interpretation

The SG2 level-1 Monte Carlo study changes positive scalar edge weights together with the corresponding weighted-degree diagonal. This preserves the SU(2) form and Kramers-like degeneracy in that restricted model. It does not model independent vertex-frequency offsets, arbitrary complex phase errors, lossy couplers, pump phase noise or open-system dynamics.

The local-z-field study deliberately breaks the effective antiunitary symmetry. It is a sensitivity diagnostic, not a calibrated field-to-flux response for a fabricated transmon chip.

## Decision summary

- The finite-graph software and current shared SG2/SG3 spectral-analysis path pass the reviewed regression suite and post-merge CI workflow.
- Exact Arithion checks cover finite graph structure, the rational gauge test point and interval enclosure for the default coefficient.
- The SG2 level-5 shared sparse path has a recorded hosted-runner speedup and lower matrix storage; level 4 shows no speedup.
- The proposed SG2 and SG3 circuits still have unresolved complex-link and drive-allocation issues.
- The Stage 11B local retune is not fully reproducible from tracked artifacts.
- Thermal, open-system, layout, fabrication, readout and measured two-cell gate evidence remain outstanding.
- No hardware-readiness, fault-tolerance, quantum-advantage or measured-noise-resilience claim is supported.
