# Technical disclosure addendum — three-dimensional SG3-QPU embodiment

**For:** addition to the RFT-QPU-Sierpinski technical disclosure package and review by qualified patent counsel.
**Status:** engineering disclosure of a computed embodiment and proposed hardware mapping; not a patent application, claim set, legal opinion, novelty finding or assertion of patentability.
**Related base document:** repository-root `PATENT_SPEC.md`.

## 1. Subject of this addendum

This addendum records a three-dimensional embodiment of the RFT-QPU architecture in which a recursively generated Sierpiński tetrahedron graph carries a two-component internal degree of freedom and noncommuting SU(2)-valued edge transports.  Each graph vertex is represented by a pair of superconducting transmon modes, and selected graph-edge matrix elements are intended to be implemented by phase-controlled exchange interactions.

The subject matter is an engineering mapping of a three-dimensional self-similar graph to a dual-rail spinor network, including edge orientation, link-axis assignment, control projection, frequency allocation and a two-cell interaction interface.  It is not a claim to the abstract graph, SU(2) algebra, spectral identity or mathematical invariant alone.

## 2. Three-dimensional graph construction

Let `SG_3(m)` denote the level-`m` Sierpiński tetrahedron graph.  The initial simplex has four vertices and six edges.  Each refinement forms four copies of the previous graph, each scaled by one half toward one tetrahedral corner; copies meet at shared corner vertices.  The resulting structural counts are

\[
N_{\rm cell}=4^m,\qquad N_{\rm edge}=6\,4^m,
\qquad N_{\rm vertex}=\frac{4^{m+1}+4}{2}.
\]

The vertex coordinates can be represented by exact integer barycentric numerators summing to `2^m`, with a regular tetrahedral Cartesian embedding for device layout and visualization.  A fixed first-occurrence vertex order and local simplex order determine the selected edge of each cell; the QPU's canonical sorted vertex indices determine the direction in which its SU(2) matrix is stored.

## 3. Spinor Hamiltonian and edge assignment

Every graph vertex carries two modes, labelled up and down, forming a synthetic SU(2) degree of freedom in the single-excitation sector.  For an oriented edge `(a,b)`, the effective graph Hamiltonian is

\[
H=D\otimes I_2-\sum_{(a,b)\in E}
\bigl(|a\rangle\langle b|\otimes U_{ab}
+|b\rangle\langle a|\otimes U_{ab}^{\dagger}\bigr),
\]

with `D` the weighted or unweighted graph-degree operator.  The proposed designated link of elementary cell `k` is the graph edge with endpoints `cell[0]` and `cell[1]`, canonicalized as `(a,b)` with `a < b`; its transport is stored in that index direction and is

\[
U_k=\exp(-i\theta\sigma_{\alpha(k)}/2),\qquad
\theta=\pi/2,\qquad \alpha(k)=X,Y,Z,X,\ldots
\]

All other edges carry identity transport in this embodiment.  The reverse hopping block in the Hermitian Hamiltonian uses the adjoint.  The selected-edge matrix convention matches the existing SG2 QPU implementation: it is canonical-index-oriented, not cell-tuple-oriented.  This distinction from theorem-level cell-oriented `SG_d` trace conventions is part of the technical disclosure and must be preserved in any circuit export or calibration protocol.

## 4. Level-1 proposed device mapping

At `m=1`, the tetrahedral graph has 10 sites, 24 edges and four elementary tetrahedral cells.  The proposed dual-rail mapping has 20 data transmon modes.  The selected cell axes are X,Y,Z,X, giving two X links, one Y link and one Z link.  The 20 non-selected graph edges carry identity transport.

At `theta=pi/2`, one identity edge has two nonzero exchange matrix elements; each X or Y link has four; each Z link has two.  The resulting 54 nonzero effective exchange elements decompose as 40 identity, 8 X, 4 Y and 2 Z.  These are effective Hamiltonian matrix elements; the final physical coupler count and multiplexing layout depend on the chosen multi-path or shared-coupler circuit.

The proposed degree-only initial site-frequency convention is `omega_v=omega_ref+degree(v)J`.  With `omega_ref=5 GHz` and `J/(2pi)=10 MHz`, four degree-3 corners are assigned 5.03 GHz and six degree-6 edge sites 5.06 GHz.  This is an illustrative model plan, not a calibrated frequency specification.

## 5. Computed logical-subspace results

For the ideal `SG_3(1)` graph with unit edge weights and `theta=pi/2`, the computed lowest Kramers pair has a next-level gap of `2.082550082144489 J`.  The computed doublet splitting is at numerical roundoff.  The global projected X/Y/Z control matrix has rank three.  The best local control site is tetrahedral corner vertex 9, with `g_eff=0.10872129179921448` and rank-three projected controls.

For levels 1–5 the computed leakage gaps are approximately 2.0825500821, 0.5210315908, 0.10047338998, 0.01678507233 and 0.00302761850 in units of `J`; the corresponding best local-control scales are approximately 0.1087212918, 0.0365360342, 0.0116657024, 0.00422290505 and 0.00190919012.  Level 5 is computed with a sparse Hermitian eigensolver on the 4,100-dimensional spinor Hamiltonian.  These values are ideal graph calculations.  They do not predict the splitting, gap or control fidelity of a fabricated device.

The two-cell static projection uses `S_z(v)=(n_up-n_down)/2` at the selected anchor corner of each cell.  For two SG3(1) cells (40 data transmon modes), the projected differential-density interaction coefficient is `0.0029550798226224855 chi`.  At the illustrative `chi/(2pi)=10 MHz`, the canonical controlled-phase time for a ZZ angle `pi/4` is `4.23000417934798 microseconds`.  The previous SG2 helper's formula returns a value four times larger; this 3D package records that legacy value separately and checks the two-qubit concurrence directly.  The physical four-channel cross-Kerr implementation and pulsed gate remain to be engineered and measured.

## 6. Circuit-specific matters requiring further engineering

The level-1 selected edges are `(0,1):X`, `(1,4):Y`, `(2,5):Z` and `(3,6):X`.  Under the degree-only frequency plan, the first two have 30 MHz endpoint detuning, while the Z edge and second X edge are resonant.  At `theta=pi/2`, the resonant Z link has complex diagonal hopping phases and the resonant X link has complex spin-mixing amplitudes.  A single real static resonant exchange path does not implement these amplitudes.  A phase-engineered multi-path/static-flux coupler, auxiliary parametric/Floquet implementation, or redesigned rotating-frame plan is required and remains an open implementation problem.

The current first-order degree-plan collision screen gives 2,156 primary warnings and 16,580 total warnings in a 10 MHz window.  A reproducible discrete frame-offset search reduces this to 135 primary and 3,452 total warnings in one exploratory candidate, but the minimum primary margin remains zero.  Neither plan is approved for simultaneous operation.  A full multi-tone Floquet calculation, measured pump-transfer matrix, open-system model and layout extraction are still required.

The existing Stage 11B A–coupler–B circuit study is a three-mode link-level model.  It must not be described as a circuit simulation of the complete 20-transmon SG3 tile.

## 7. Possible technical implementation topics for counsel

The following are subjects for counsel to evaluate, not proposed claims and not representations of patentability:

1. a specified tetrahedral graph-to-dual-rail transmon mapping with a fixed recursive cell ordering and designated oriented edge per cell;
2. a four-cell level-1 noncommuting transport assignment and its complex channel-to-coupler mapping;
3. a phase-calibration method for the resonant complex Z and X edge channels, including measured loop-transport reconstruction;
4. a procedure for identifying and controlling the lowest two-dimensional logical subspace using projected local/global control matrices and measured leakage criteria;
5. a two-cell differential-density interaction interface tied to a selected tetrahedral anchor site and a specified cross-Kerr channel pattern;
6. a device acceptance procedure combining measured spectra, coupling phases, projected controls, leakage and multitone collision validation.

Claims should be limited to concrete technical means and their supported technical effects.  The ideal spectral calculations alone do not establish a physical technical effect, novelty, inventive step, utility or freedom to operate.

## 8. Evidence exhibits

The associated SG3 engineering extension records:

- `engineering/physical_prototype/src/rft_qpu/sg3.py` — graph, Hamiltonian, spectrum, controls and projection calculations;
- `engineering/physical_prototype/results/sg3/sg3_spectral_results.json` — level 1–5 spectral and symmetry data;
- `engineering/physical_prototype/results/sg3/sg3_level1_exchange_channels.csv` — 54 effective channel rows;
- `engineering/physical_prototype/results/sg3/sg3_level1_site_frequency_plan.csv` — ten-site coordinates and illustrative frequencies;
- `engineering/physical_prototype/results/sg3/sg3_level1_floquet_screen.json` — first-order collision screen;
- `engineering/physical_prototype/results/sg3/sg3_two_cell_projection.json` — static two-cell projection;
- `engineering/physical_prototype/design/sg3_level1_topology.svg` and the SG2/SG3 comparison figures.

## 9. Disclosure and legal status

This addendum is an engineering disclosure document.  It does not identify legal inventors, establish assignment or title, create a patent application, provide a priority date, assert a granted right or determine patentability.  The project record itself is public, so qualified counsel should assess the timing and content of prior disclosures before any filing strategy is chosen.  Inventorship, ownership, prior art, freedom to operate, claim scope and jurisdiction-specific disclosure consequences must be reviewed by qualified patent counsel.
