# Repository status — software, engineering and publication baseline

**Review date:** 24 December 2026  
**Repository:** RFT-SIRM/RFT-QPU-Sierpinski  
**Default branch:** main  
**Release source version:** `1.1.0` (identified by the published Git tag)  
**Project author attribution:** Evgeny Zaprudnov

## Release and citation identifiers

- Source package version: **1.1.0**.
- Project-level Zenodo DOI: [10.5281/zenodo.25312063](https://doi.org/10.5281/zenodo.25312063). This concept DOI represents all versions and resolves to the latest archived version.
- Each archived release has its own version-specific DOI, shown in that version's Zenodo record.
- The GitHub Release is created only after the complete `test` job succeeds. The release job reads the 1.1.0 notes directly from `CHANGELOG.md` and tags the tested commit.
- Zenodo's GitHub integration archives each new GitHub release when this repository is enabled in the Zenodo account. The version history and exact DOI must be checked on Zenodo after processing.

The GitHub Releases page and Zenodo version history are authoritative for publication state; a package version or source metadata alone is not evidence that an archive has been published.

## Licence and publication terms

The source licence is BUSL-1.1 with no Additional Use Grant. It permits non-production use, copying, modification and redistribution under its terms. Production use requires a separate written commercial agreement. The Change Date and Change License are specified in LICENSE and IP_AND_LICENSING.md.

A separate patent grant accompanies BUSL-1.1. It is limited to claims the Licensor actually owns or lawfully controls and that are necessarily infringed by the Licensor's contributions; it is coextensive with the source-licence scope. It is a licence to recipients, not a patent or proof of exclusivity. See PATENTS.md before making legal or patentability assumptions.

## Engineering scope

The repository contains two peer finite Sierpiński graph families, SG2 and SG3; SU(2) spinor Hamiltonians; candidate low-energy doublets; projected logical controls; proposed level-1 transmon mappings; two-cell static interaction projections; first-order pump-collision screens; a three-mode SQUID-coupler model; exact Arithion audits; sparse spectral analysis; scripts, tests, reports and selected numerical archives.

Level-1 proposed mappings:
- SG2: 6 graph sites, 9 graph edges, 12 data transmon modes and 22 non-zero effective exchange matrix elements.
- SG3: 10 graph sites, 24 graph edges, 20 data transmon modes and 54 non-zero effective exchange matrix elements.

These exchange-element counts are not physical coupler-package counts. Neither mapping is a foundry-ready netlist.

## Current evidence

| Area | Evidence in repository | Status |
|---|---|---|
| SG2 and SG3 graph families | Finite levels 1–5, source and regression tests | Implemented numerical models |
| SU(2) graph Hamiltonian | Hermiticity, edge orientation, gauge and symmetry checks | Implemented ideal model |
| Candidate low-energy doublet | Near-degenerate in ideal finite-graph calculations | Candidate subspace, not measured device splitting |
| Matched geometry comparison | Gaps, local controls and resource counts through level 5 | Numerical trade-off |
| Level-1 transmon mappings | 12 SG2 modes and 20 SG3 modes | Proposed hardware |
| Two-cell interaction | Static coefficients 0.00783608327 chi (SG2) and 0.00295507982 chi (SG3) | Numerical projection, not executed gate |
| SG2 drive schedule | 73 primary and 653 conditional warnings | Not cleared |
| SG3 drive schedule | 2,156 primary / 16,580 total; exploratory search 135 / 3,452 with zero minimum primary margin | Not cleared |
| Stage 11B baseline | Tracked three-mode A–coupler–B JSON/NPZ and 120/240/480 comparisons | Closed-system model baseline |
| Stage 11B local retune | Five-level 480-grid metrics and six-level comparison | Reported result; raw fine-retune files not all tracked |
| Arithion + sparse SG2 integration | Exact graph/Laplacian and rational SU(2) audits; shared CSR/eigsh path; dense/sparse regression and benchmark | CI-validated software |
| Fabricated/measured hardware | No chip, measured T1/T2, measured gate fidelity or independent hardware qualification recorded | Not demonstrated |

## SG2 solver benchmark

The recorded before/after comparison used one warm-up and the median of three measurements on the same hosted Linux x86_64 runner:

| Level | Modes | Dense baseline | Shared path | Observed result | Matrix storage |
|---:|---:|---:|---:|---:|---:|
| 4 | 246 | 0.022234 s | 0.030643 s | Shared path 1.378× slower | 968,256 → 968,256 bytes |
| 5 | 732 | 0.187443 s | 0.093489 s | 2.005× faster | 8,573,184 → 88,852 bytes |

Level 5 shows 96.49× lower Hamiltonian storage, maximum first-eight-eigenvalue absolute difference 5.31e-15, maximum low-eigenpair residual 1.19e-13 and orthogonality error 2.04e-15. Level 4 shows no speedup. These are hosted-runner software measurements, not device performance.

The Arithion benchmark artifact is associated with [Actions run 51479040972](https://github.com/RFT-SIRM/RFT-QPU-Sierpinski/actions/runs/51479040972). The current regression and release gate are defined in [`.github/workflows/test.yml`](.github/workflows/test.yml); the release job depends on a successful test job.

## Stage 11B reproducibility boundary

The Stage 11B A–coupler–B calculation is a three-mode closed-system model. The initial 120/240/480 baseline is tracked. The later local retune is reported, but raw fine-retune JSON/NPZ outputs are not all tracked; seven-level convergence is incomplete. The result must not be represented as a fully reproducible full-tile simulation or measured gate fidelity.

## Open engineering gates

1. Archive raw Stage 11B local-retune files, manifests, exact commands and source commit.
2. Complete seven-level 240/480 temporal propagation and phase-aligned matrix comparisons.
3. Resolve resonant complex SG2 Z and SG3 Z/X links using explicit physical circuits.
4. Redesign and validate the SG2 and SG3 drive plans with circuit-aware multitone analysis.
5. Add flux-line transfer, delay, distortion, pump-phase-noise and crosstalk models.
6. Add open-system T1/T2, thermal, relaxation, dephasing, leakage and spectator models.
7. Replace assumed circuit parameters with layout extraction and independent EM/circuit-QED review.
8. Fabricate and characterize one-cell and two-cell demonstrators before making hardware or protection claims.

## Related documents

- [README](README.md)
- [CHANGELOG](CHANGELOG.md)
- [LICENSE](LICENSE)
- [Supplemental patent grant](PATENTS.md)
- [IP and licensing](IP_AND_LICENSING.md)
- [Public technical disclosure](PATENT_SPEC.md)
- [Evidence boundary](docs/DISCLOSURE_BOUNDARY.md)
- [Validation plan](docs/VALIDATION_PLAN.md)
- [Engineering package](engineering/physical_prototype/README.md)
