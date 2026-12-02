# SG3-QPU extension — release contents and integration

This folder tree is an additive research extension for the existing RFT-QPU-Sierpinski repository.  It was prepared against `main` commit `8817ee68769a8bfd56ec5af2be20d928a5cb30bf` and does not modify the existing Stage 11B files.

## Added components

- `src/rft_qpu/sg3.py` — generic Sierpiński simplex graph helper, spinor Hamiltonian, SU(2) links, spectrum, projected controls, covariance checks, hardware channel export, first-order multi-tone screen and two-cell static projection.
- `scripts/run_sg3_qpu.py` — generates level 1–5 spectral results, level-1 hardware exports, resource scaling and two-cell calculations.
- `scripts/optimize_sg3_frame_screen.py` — reproducible exploratory 5,000-sample rotating-frame screen search. Its candidate is not cleared.
- `scripts/make_sg3_assets.py` — generates six figure pairs (SVG and PNG).
- `tests/test_sg3_qpu.py` — cross-checks the new implementation against SG2 v0.4-rc1 reference values, collision counts and two-cell projection, then verifies SG3.
- `docs/SG3_QPU_ARCHITECTURE.md` — engineering architecture and gate plan.
- `docs/SG3_QPU_PATENT_ADDENDUM.md` — technical disclosure addendum for counsel review.
- `results/sg3/` — generated JSON/CSV/Markdown outputs.
- `design/` — SVG/PNG topology and scaling images.

## Sparse Kramers basis and NumPy portability audit

The first macOS run exposed a platform-sensitive numerical issue at SG3 level 5: SciPy's complex-Hermitian `eigsh` route can return normalized Ritz vectors with a measurable nonzero overlap inside an exactly degenerate Kramers pair. The production analysis now retains one Ritz representative, constructs its time-reversal partner, orthogonalizes successive pairs and calculates separate Rayleigh quotients. The test suite includes a deliberately non-orthogonal synthetic Kramers basis and checks that reconstruction restores orthonormality and the eigen-equation residual.

The original macOS run also emitted `divide by zero`, `overflow` and `invalid` warnings at dense `ndarray @ ndarray` operations. This signature matches a reported NumPy/BLAS issue on Apple Silicon (see NumPy issues [#28687](https://github.com/numpy/numpy/issues/28687) and [#31776](https://github.com/numpy/numpy/issues/31776)). Critical dense products in `sg3.py` now use `einsum` contractions instead of dispatching to vendor BLAS. The graph's bounded barycentric embedding also uses elementwise contraction. The package must still be rerun on the target Mac; no claim is made that a platform-specific BLAS issue has been independently resolved on every macOS build.

## Two-cell timing convention audit

The existing SG2 helper's projected interaction coefficient is reproduced, but its reported time expression is four times the canonical controlled-phase time for a `ZZ` angle of `pi/4`. This is checked directly against the logical two-qubit evolution: concurrence is one at the canonical time and zero at the legacy time. The SG3 report therefore provides both `ideal_maximally_entangling_time_us` (canonical phase convention) and `legacy_repository_formula_time_us` (historical expression). A direct two-logical-qubit evolution/concurrence test is included. This audit does not change the projected interaction Hamiltonian coefficient.

## What was deliberately left unchanged

The original 2D graph builder, Stage 11A/11B coupler model, tracked baseline archives and root licensing files are unchanged.  The one-time `integrate_sg3_docs.py` script idempotently appends a short SG3 index section to the current root README, engineering README and root `PATENT_SPEC.md`; the full technical disclosure remains in the separate counsel addendum.

## Reproduction commands

Run from the repository root after merging/copying the additive files:

```bash
python -m pip install -e 'engineering/physical_prototype[test]'
python -m pip install 'matplotlib>=3.8'  # only needed to regenerate the included figures
python engineering/physical_prototype/scripts/run_sg3_qpu.py
python engineering/physical_prototype/scripts/optimize_sg3_frame_screen.py
python engineering/physical_prototype/scripts/make_sg3_assets.py
python engineering/physical_prototype/scripts/integrate_sg3_docs.py  # one-time, idempotent README/PATENT_SPEC index update
PYTHONPATH=engineering/physical_prototype/src python -m pytest -q engineering/physical_prototype/tests/test_sg3_qpu.py
```

Generated analysis output is placed in `engineering/physical_prototype/results/sg3/`.  Generated figures are placed in `engineering/physical_prototype/design/`.

## Evidence boundary

The new results cover an ideal single-excitation SU(2) graph model, projected logical controls, a static two-cell interaction and a first-order collision screen.  They do not contain a full driven 20-transmon tile simulation, full multi-tone Floquet propagation, measured hardware, open-system gate qualification or tape-out netlist.
