# RFT-QPU — three-dimensional Sierpiński tetrahedron embodiment (SG3)

**Status:** new numerical research extension on top of the v0.4-rc1 QPU baseline.
**Model target:** `SG_3(m)` with one oriented SU(2) transport edge per elementary tetrahedral cell.
**Evidence class:** computed ideal finite-graph spectrum and static logical projections; proposed hardware mapping; no physical SG3 tile has been fabricated or measured.

## 1. Purpose and relation to the existing tile

The existing QPU prototype maps the two-dimensional level-1 Sierpiński gasket to six graph sites, nine graph edges and twelve transmon modes.  This extension moves the same two-component SU(2) site degree of freedom to the three-dimensional Sierpiński tetrahedron.  It preserves the Hamiltonian convention, one-excitation encoding, Pauli-axis rotations, degree term, projected-control analysis and differential-density two-cell interaction used by the existing engineering package.

The graph construction follows the arbitrary-dimensional simplex recursion in `RFT-SIRM/Evgeny-Theorem/src/graph/sg_simplex_graph.py`.  For `d=3`, every refinement replaces a tetrahedral cell by four half-scale tetrahedral copies.  The elementary cells have disjoint edge sets and meet at shared corner vertices.

The transport assignment is the three-dimensional counterpart of the existing model-one QPU mapping: one edge selected by `(cell[0], cell[1])` in each elementary cell carries one SU(2) rotation, while all other edges carry identity transport.  The matrix is attached in the canonical sorted-vertex-index direction `(min(a,b),max(a,b))`, exactly as in the current SG2 QPU source; the cell tuple is used to select the edge but does not add an adjoint when its local order is reversed.  Axes cycle by cell index `X,Y,Z,X,...`.  For level one this gives the four selected links `X,Y,Z,X`.

## 2. Graph and Hilbert-space definitions

For `m >= 0`, let `SG_3(m)` be the level-`m` Sierpiński tetrahedron graph.  Its structural counts are

\[
N_{\rm cell}(m)=4^m,\qquad
N_{\rm edge}(m)=6\,4^m,\qquad
N_{\rm vertex}(m)=\frac{4^{m+1}+4}{2}.
\]

Each graph site carries two synthetic spinor modes.  In the single-excitation sector,

\[
\mathcal H_m=\mathbb C^{N_{\rm vertex}(m)}\otimes\mathbb C^2,
\qquad \dim\mathcal H_m=2N_{\rm vertex}(m).
\]

The dimensionless graph Hamiltonian is

\[
H=D\otimes I_2-\sum_{(a,b)\in E}
\left(|a\rangle\langle b|\otimes U_{ab}
+|b\rangle\langle a|\otimes U_{ab}^{\dagger}\right),
\]

where `D` is the graph-degree operator and

\[
U_{ab}=\exp\!\left(-i\frac{\theta}{2}\,\boldsymbol n_{ab}\cdot\boldsymbol\sigma\right),
\qquad \theta=\pi/2,
\qquad \boldsymbol n_{ab}\in\{\hat x,\hat y,\hat z\}.
\]

The link-matrix orientation is fixed by the current QPU's canonical vertex indices: each sorted graph edge `a < b` stores `U_axis` in the `(a,b)` block and `U_axis†` in the reverse block.  This intentionally matches the SG2 engineering source.  It is distinct from the cell-oriented transport convention used in some theorem-level `SG_d` trace calculations; the two models must not be mixed when comparing deeper-level spectra.

## 3. Level-1 tetrahedral tile

The first nontrivial three-dimensional tile contains:

| Quantity | SG3(1) value |
|---|---:|
| Graph sites | 10 |
| Graph edges | 24 |
| Elementary tetrahedral cells | 4 |
| Selected non-commuting links | 4 (`X,Y,Z,X`) |
| Identity-transport edges | 20 |
| Dual-rail data transmon modes | 20 |
| Single-excitation Hamiltonian dimension | 20 |
| Nonzero effective exchange matrix elements | 54 |
| Intra-site logical control pairs | 10 |
| Target readout modes | 20 |

The 54 exchange elements decompose as 40 identity channels, 8 X-link matrix elements, 4 Y-link matrix elements and 2 Z-link matrix elements.  This is the number of nonzero entries in the effective hopping matrices.  It is **not** a claim that the chip requires exactly 54 separate physical coupler packages: physical coupler topology, sharing, routing and control multiplexing remain to be designed.

![SG3 level-1 topology](../design/sg3_level1_topology.svg)

The degree distribution is four degree-3 outer corners and six degree-6 edge-midpoint sites.  Under the illustrative `omega_v = omega_ref + degree(v) J` plan, with `omega_ref=5 GHz` and `J/(2 pi)=10 MHz`, these give nominal rotating-frame frequencies of 5.03 GHz and 5.06 GHz respectively.  Those values are assumptions for the first screen, not calibrated device frequencies.

## 4. Link matrices and channel requirements

With `c=s=1/sqrt(2)`, the selected links have

\[
U_X=\begin{pmatrix}c&-is\\-is&c\end{pmatrix},\quad
U_Y=\begin{pmatrix}c&-s\\s&c\end{pmatrix},\quad
U_Z=\begin{pmatrix}c-is&0\\0&c+is\end{pmatrix}.
\]

The corresponding hopping coefficients are `-J U`.  X and Y links therefore have four nonzero matrix elements; Z has two.  The three pairwise Pauli-axis commutators have Frobenius norm `1.4142135623730947` at `theta=pi/2`, confirming that the assigned transports are noncommuting.

At level one the selected oriented cell edges are:

| Cell | Oriented edge | Axis | Endpoint degrees | Degree-plan detuning |
|---:|---:|---|---:|---:|
| 0 | (0, 1) | X | 3 → 6 | −30 MHz |
| 1 | (1, 4) | Y | 6 → 3 | +30 MHz |
| 2 | (2, 5) | Z | 6 → 6 | 0 MHz |
| 3 | (3, 6) | X | 6 → 6 | 0 MHz |

This exposes a three-dimensional circuit-planning issue: the degree-only frequency assignment leaves both the Z link and the second X link resonant.  The Z link requires opposite complex diagonal phases; the resonant X link requires complex spin-mixing matrix elements.  A single real static exchange path is insufficient for those resonant complex amplitudes.  A phase-engineered multi-path/static-flux or auxiliary parametric/Floquet implementation, or a redesigned rotating-frame/frequency plan, must be evaluated for the complete link set.

The generated engineering tables are in `results/sg3/sg3_level1_exchange_channels.csv`, `sg3_level1_selected_links.csv` and `sg3_level1_site_frequency_plan.csv`.

## 5. Logical doublet and controls

The model is invariant under the spin-1/2 antiunitary time-reversal operator

\[
T=(I_{N_{\rm vertex}}\otimes i\sigma_y)K,\qquad T^2=-I.
\]

For the ideal SU(2) graph Hamiltonian, Kramers' theorem therefore gives a twofold degeneracy of every energy level.  The computed splitting of the lowest pair is at floating-point roundoff.  This is a property of the ideal model; device disorder, non-SU(2) terms and calibration errors can break the symmetry and must be measured.

At SG3(1), the lower doublet and next level are separated by `2.082550082144489 J`.  The three global projected-control directions have rank three, with smallest singular value `0.9532579977510973`.  The best local control is the tetrahedral corner at vertex 9, with local `g_eff=0.10872129179921448` and rank-three projected X/Y/Z controls.

The current control-analysis code also uses the Kramers-pair Gram identity as a fast path: when each local block satisfies `Q_v† Q_v = w_v I₂`, the three local projected-control singular values equal `w_v`. It ranks sites from these scalar weights and performs one full 3×3 SVD at the winning site, retaining the original per-vertex SVD path for a basis that fails the identity check. This is a numerical-analysis optimization; it does not alter the Hamiltonian or the hardware mapping.

The current source routes Hamiltonians of dimension up to 512 through dense diagonalization and larger systems through SciPy's sparse Hermitian eigensolver (`scipy.sparse.linalg.eigsh`). For SG3 levels 1–5 this means dense diagonalization at levels 1–3, and sparse diagonalization at levels 4 (1,028 dimensions) and 5 (4,100 dimensions). SciPy routes complex-Hermitian `eigsh` through its general complex `eigs` path; returned vectors inside an exactly degenerate Kramers pair therefore require an explicit orthonormal basis. The SG3 solver reconstructs the second vector as the antiunitary time-reversal partner, orthogonalizes successive pairs and retains the two separate Rayleigh quotients as a numerical Kramers-splitting check.

The checked-in `sg3_spectral_results.json` preserves the provenance of its original pre-PR-#9 run (dense levels 1–4, sparse level 5); PR #9 did not regenerate that archive. The new level-4 sparse route is covered by a regression test that checks the reference gap (`0.016785072334502993 J`), eigenpair residual below `1e-10`, and orthogonality error below `1e-10`.

| SG3 level | Sites | Modes | Gap / J | Best local `g_eff` | Anchor vertex |
|---:|---:|---:|---:|---:|---:|
| 1 | 10 | 20 | 2.0825500821 | 0.1087212918 | 9 |
| 2 | 34 | 68 | 0.5210315908 | 0.0365360342 | 24 |
| 3 | 130 | 260 | 0.1004733900 | 0.0116657024 | 89 |
| 4 | 514 | 1,028 | 0.0167850723 | 0.0042229050 | 346 |
| 5 | 2,050 | 4,100 | 0.0030276185 | 0.0019091901 | 1,371 |

Across the five tested levels the SG3 gap is larger than the same-level SG2 QPU reference, while the best local-control scale is smaller.  The difference narrows in the spectral gap (ratio SG3/SG2 from about 1.49 at level 1 to about 1.01 at level 5), while local control weakens more strongly.  These are ideal model comparisons, not device performance predictions.  The gap and local-control scaling are plotted separately in `design/sg3_leakage_gap.svg` and `design/sg3_local_control.svg`.

## 6. Two-cell static interaction

For two independently calibrated SG3(1) logical cells, use the same proposed differential-density interaction as the 2D QPU model:

\[
H_{AB}/\hbar=\chi S_z(A,v)S_z(B,w),\qquad
S_z(v)=\frac{n_{v,\uparrow}-n_{v,\downarrow}}{2}.
\]

Selecting the best local-control corner (vertex 9) in each cell and projecting into the product of the two lowest doublets gives

\[
\frac{J_{ZZ}^{\rm logical}}{\chi}=0.0029550798226224855.
\]

For the illustrative assumption `chi/(2 pi)=10 MHz`, the canonical controlled-phase time for a ZZ angle `pi/4` is `4.23000417934798 microseconds`, using `H_eff/hbar = 2*pi*(chi/2pi)*0.0029550798226*ZZ`.  The historical SG2 helper formula reports `16.920016717391917 microseconds`, exactly four times longer; the new JSON preserves that legacy value separately for auditability.  A direct two-logical-qubit state-evolution check gives unit concurrence at the canonical time and zero concurrence at the legacy time. The full 400-dimensional product one-excitation Hamiltonian was diagonalized for `chi/J=0.01, 0.05, 0.10`; the gap after the logical quartet remains approximately 2.08248 J, 2.08219 J and 2.08183 J.  The off-subspace interaction norms are included in the JSON report.

This is a static projection, not a pulse-level or measured two-cell gate.  The four cross-Kerr sign pattern and physical coupler implementation still need to be converted into a circuit design and validated.

## 7. SQUID-coupler and multitone status

The existing Stage 11B A–coupler–B re-quantized three-mode model remains the available link-level circuit baseline.  It is useful as a candidate primitive for a single exchange channel and its phase-controlled drive.  It is **not** a full 20-transmon SG3 tile simulation and does not validate simultaneous operation of the 54 effective channels.

The initial degree-based SG3(1) multi-tone screen yields 2,156 primary warnings and 16,580 total warnings (including conditional harmonics and pairwise intermodulation products) within the 10 MHz warning window; its minimum primary margin is zero.  This is a conservative first-order resonance screen, not a full Floquet solution or a transition-probability calculation.

A reproducible 5,000-sample discrete rotating-frame screen search found an exploratory candidate with 135 primary warnings and 3,452 total warnings.  It uses site frame offsets from 0 to 960 MHz on a 5 MHz grid.  The minimum primary margin remains zero and the conditional warning count remains high.  The candidate is therefore **not cleared** and is not a proposed device frequency plan; it is saved only as a starting point for a more constrained physical optimisation.

## 8. Validation record and engineering gates

The new SG3 numerical code is validated by:

1. reproducing the existing SG2(1) reference gap, local-control coefficient, best control vertex, mode count and channel count;
2. reproducing the existing SG2(1) first-order collision audit exactly (73 primary / 653 total warnings) when supplied the v0.4-rc1 rotating-frame offsets;
3. checking SG3 graph counts, cell ordering, 3D edge lengths, channel counts and axis assignment;
4. checking Hermiticity, SU(2) unitarity/determinants, time-reversal symmetry, Kramers pairing, low-eigenpair residuals and random-gauge covariance;
5. reproducing the existing SG2 two-cell static interaction coefficient, auditing its historical time formula against the canonical ZZ phase, then computing the SG3 two-cell projection.

The following are the next engineering gates for an SG3 tile:

- define a constrained 10-site rotating-frame plan and redesign the 54-channel allocation;
- solve the two resonant complex-link cases (Z and X) in an explicit phase-engineered circuit;
- extend the A–coupler–B circuit model to the channel types required by the 3D tile and re-quantize/retune those operating points;
- run full simultaneous multi-tone Floquet and spectator/leakage studies;
- assemble the complete 20-mode tile with circuit-derived parameters and open-system noise;
- validate the two-cell 40-mode entangler with pulses, leakage and crosstalk;
- replace assumptions with layout-extracted parameters and independent EM/circuit-QED review.

A software pass is a model-integrity result only.  No SG3 device, physical gate fidelity, noise protection or fault-tolerance result is claimed.

## 9. Reproduction

From the repository root:

```bash
python -m pip install -e 'engineering/physical_prototype[test]'
python -m pip install 'matplotlib>=3.8'  # only needed to regenerate the included figures
python engineering/physical_prototype/scripts/run_sg3_qpu.py
python engineering/physical_prototype/scripts/optimize_sg3_frame_screen.py
python engineering/physical_prototype/scripts/make_sg3_assets.py
python engineering/physical_prototype/scripts/integrate_sg3_docs.py  # one-time, idempotent docs integration
PYTHONPATH=engineering/physical_prototype/src python -m pytest -q engineering/physical_prototype/tests/test_sg3_qpu.py
```

Outputs are written to `engineering/physical_prototype/results/sg3/` and vector/raster figures to `engineering/physical_prototype/design/`.
