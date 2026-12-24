# Architecture — one SU(2) spinor model, two Sierpiński geometries

![The shared spinor-network model and its two peer geometries](assets/research-overview.svg)

## 1. Scope

RFT-QPU-Sierpinski studies one matrix-valued graph-Hamiltonian framework on two peer finite-graph families:

- **SG2:** the two-dimensional triangular Sierpiński gasket.
- **SG3:** the three-dimensional tetrahedral Sierpiński gasket.

The geometries share the SU(2) spinor Hamiltonian and canonical edge-orientation rule. They differ in connectivity, selected face links, graph spectra, projected-control scale, resource growth and circuit constraints.

The proposed physical embodiment is a dual-rail superconducting-transmon network. Each graph site is represented by a pair of transmon modes in the single-excitation model. This is a proposed encoding, not a claim that the two modes already form an independently protected physical qubit.

## 2. Common mathematical substrate

Let $G=(V,E)$ be a finite graph. Each vertex $a$ carries a two-component state $\psi_a\in\mathbb C^2$. For an oriented edge $a\to b$, the model assigns an SU(2) transport matrix:

```math
U_{ab}
= \exp\!\left(
    -\,i\,\frac{\theta}{2}\,
    \boldsymbol n_{ab}\cdot\boldsymbol\sigma
  \right),
\qquad
\theta=\frac{\pi}{2},
\qquad
\boldsymbol n_{ab}\in
\left\{
  \hat{\boldsymbol x},
  \hat{\boldsymbol y},
  \hat{\boldsymbol z}
\right\}.
```

The vector $\boldsymbol n_{ab}$ selects the Pauli rotation axis. Reversing the orientation takes the adjoint, $U_{ba}=U_{ab}^{\dagger}$.

The graph Hamiltonian is

```math
\begin{aligned}
H &= D\otimes I_2\\
&\quad-\sum_{(a,b)\in E}
\Bigl(
  |a\rangle\langle b|\otimes U_{ab}\\
&\qquad\qquad+
  |b\rangle\langle a|\otimes U_{ab}^{\dagger}
\Bigr).
\end{aligned}
```

Here $D$ is the graph degree matrix and $I_2$ is the identity on the internal state. The displayed expression is the unit-edge-weight case. The implementation also accepts positive real edge weights; in that case each edge term is multiplied by its weight and $D$ is replaced by the corresponding weighted-degree matrix. The reverse hopping block is the adjoint of the forward block, so the Hamiltonian is Hermitian.

The edge matrices do not commute when their Pauli axes differ. Ordered path products and face holonomy are therefore part of the model, not decorative notation.

The QPU source stores each link in canonical sorted-vertex orientation $(\min(a,b),\max(a,b))$. The reverse Hamiltonian block is the adjoint. This convention is tested and must not be silently replaced by a cell-oriented edge ordering from a different graph implementation.

## 3. Ideal low-energy subspace

For the ideal SU(2)-invariant Hamiltonian, the spin-1/2 antiunitary time-reversal operator is

```math
\begin{aligned}
T &= (I_{\mathrm{graph}}\otimes i\sigma_y)K,\\
THT^{-1} &= H,
\qquad
T^2=-I.
\end{aligned}
```

Here $K$ denotes complex conjugation. Since $T$ is antiunitary, commutes with $H$, and satisfies $T^2=-I$, the ideal spectrum is organized into Kramers pairs. The lowest two-dimensional pair is the **candidate logical space**. Local and global observables are projected into that space; the resulting $2\times2$ operators are checked for logical rank and conditioning.

This is an exact symmetry of the stated ideal rotating-frame model. It is not a statement that the full driven circuit has microscopic time-reversal invariance. Detuning, phase errors, non-SU(2) coupling, dissipation and control imperfections may break the symmetry.

## 4. SG2 — triangular gasket

At level 1, SG2 has three triangular cells, six graph sites, nine edges and three selected face links carrying X, Y and Z transports. Each site maps to two transmon modes, giving 12 data modes and 22 non-zero effective exchange matrix elements.

| Level | Sites | Edges | Cells / faces | Proposed modes |
|---:|---:|---:|---:|---:|
| 1 | 6 | 9 | 3 | 12 |
| 2 | 15 | 27 | 9 | 30 |
| 3 | 42 | 81 | 27 | 84 |
| 4 | 123 | 243 | 81 | 246 |
| 5 | 366 | 729 | 243 | 732 |

![SG2 level-1 transmon topology](assets/level1-transmon-topology.svg)

The selected Z edge is resonant under the current degree-only frequency assignment and requires a complex diagonal hopping phase. A single real static resonant coupler does not realize that link. The first-order nine-tone screen reports 73 primary and 653 conditional warnings; simultaneous operation is not cleared.

See [SG2 physical realization](../engineering/physical_prototype/docs/PHYSICAL_REALIZATION.md).

## 5. SG3 — tetrahedral gasket

At level 1, SG3 has four tetrahedral cells, ten graph sites, 24 edges and selected transports X, Y, Z, X. Its proposed dual-rail mapping has 20 data modes and 54 non-zero effective exchange matrix elements.

| Level | Sites | Edges | Cells | Proposed modes | Effective exchange elements |
|---:|---:|---:|---:|---:|---:|
| 1 | 10 | 24 | 4 | 20 | 54 |
| 2 | 34 | 96 | 16 | 68 | 214 |
| 3 | 130 | 384 | 64 | 260 | 854 |
| 4 | 514 | 1,536 | 256 | 1,028 | 3,414 |
| 5 | 2,050 | 6,144 | 1,024 | 4,100 | 13,654 |

![SG3 level-1 tetrahedral topology](../engineering/physical_prototype/design/sg3_level1_topology.svg)

In the degree-only level-1 frequency plan, selected Z and second X links are resonant and require complex amplitudes. The initial screen reports 2,156 primary and 16,580 total warnings. An exploratory 5,000-sample frame search reduces these to 135 and 3,452, but the minimum primary margin remains zero. No SG3 schedule is cleared.

See [SG3 architecture](../engineering/physical_prototype/docs/SG3_QPU_ARCHITECTURE.md) and [SG3 numerical results](../engineering/physical_prototype/results/sg3/SG3_QPU_RESULTS.md).

## 6. Matched-level geometry trade-off

![SG2 and SG3 leakage-gap comparison](../engineering/physical_prototype/design/sg2_sg3_gap_comparison.svg)

![SG2 and SG3 local projected-control comparison](../engineering/physical_prototype/design/sg2_sg3_local_control_comparison.svg)

![SG2 and SG3 proposed mode-count scaling](../engineering/physical_prototype/design/sg2_sg3_resource_scaling.svg)

SG3's ideal gap is larger at every matched level, but its ratio to SG2 falls from 1.494 at level 1 to 1.014 at level 5. Its best local-control coefficient falls from 0.614 of SG2's at level 1 to 0.127 at level 5. At level 5, SG3 maps to 4,100 proposed modes compared with 732 for SG2. Neither geometry dominates all metrics.

## 7. Two-cell static projection

| Quantity | SG2 pair | SG3 pair |
|---|---:|---:|
| Modes per cell | 12 | 20 |
| Modes in pair | 24 | 40 |
| Projected interaction coefficient / chi | 0.00783608327 | 0.00295507982 |
| Canonical ideal ZZ phase-π/4 time at chi/(2pi) = 10 MHz | 1.595 μs | 4.230 μs |

Historical helper values of 6.381 μs and 16.920 μs are four times the canonical phase-π/4 estimates and are retained only as a legacy comparison. Both are static ideal projections, not pulsed or measured gates.

![Static two-cell logical-subspace projection](../engineering/physical_prototype/design/sg2_sg3_two_cell_comparison.svg)

## 8. Numerical implementation and exact audits

SG2 uses the shared SG2/SG3 low-spectrum routine: dense Hermitian diagonalization through Hilbert dimension 512, then SciPy CSR/eigsh above that threshold. The graph, link assignments, Hamiltonian and device mapping are unchanged.

The optional Arithion v0.2.1 integration checks exact finite-SG2 graph ordering, degree sequence, integer Laplacian, rational SU(2) links, non-commutation and closed-face gauge covariance. Its exact rational gauge point is separate from the default theta=pi/2 coefficient sqrt(2)/2, which is checked by a 30-digit rational interval enclosure.

![SG2 dense-versus-shared solver benchmark](../engineering/physical_prototype/design/sg2_solver_benchmark.svg)

Detailed assumptions and benchmark values: [Arithion integration audit](../engineering/physical_prototype/docs/ARITHION_INTEGRATION_AUDIT.md).

## 9. Circuit scope and evidence boundary

Stage 11B is a three-mode A–coupler–B closed-system link-level circuit model. It is not a full driven 12-mode SG2 tile or 20-mode SG3 tile simulation. The first-order collision screen identifies resonance candidates; it is not a transition-probability or complete Floquet result.

The present evidence covers finite graph construction, ideal spectra, projected controls, static two-cell projections, exact finite-structure audits, a solver benchmark and first-order drive screens. It does not establish a fabricated device, measured coherence, measured gate fidelity, simultaneous multitone feasibility, open-system performance, fabrication readiness, fault tolerance or quantum advantage.

The staged acceptance criteria are in the [validation plan](VALIDATION_PLAN.md) and [engineering risk register](../engineering/physical_prototype/docs/RISK_REGISTER.md).
