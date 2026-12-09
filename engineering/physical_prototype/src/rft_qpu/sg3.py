"""3D Sierpinski-tetrahedron SU(2) QPU analysis core.

The recursion and cell ordering follow RFT-SIRM/Evgeny-Theorem's
sg_simplex_graph_with_cells(d, level).  One selected edge per elementary
simplex carries an SU(2) transport in the existing QPU's canonical sorted-
vertex-index orientation; all other graph edges carry identity transport.
Axes cycle X,Y,Z by elementary-cell index.  This preserves the SG2 QPU
convention rather than the distinct cell-oriented theorem-trace convention.

This module is an independent, reproducible research implementation. It
intentionally does not claim that the resulting circuit is fabricated or
hardware-qualified.
"""
from __future__ import annotations

from dataclasses import dataclass
from collections import Counter
import math

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import eigsh

from .controls import kramers_site_weights

I2 = np.eye(2, dtype=np.complex128)
SIGMA_X = np.array([[0, 1], [1, 0]], dtype=np.complex128)
SIGMA_Y = np.array([[0, -1j], [1j, 0]], dtype=np.complex128)
SIGMA_Z = np.array([[1, 0], [0, -1]], dtype=np.complex128)
PAULI = (SIGMA_X, SIGMA_Y, SIGMA_Z)
AXIS_NAMES = ("X", "Y", "Z")


def _dense_matmul(left: np.ndarray, right: np.ndarray) -> np.ndarray:
    """Dense matrix product without dispatching to vendor BLAS.

    NumPy wheels on some Apple-Silicon/Accelerate combinations have emitted
    spurious floating-point warnings, and in some cases incorrect results,
    from ``ndarray @ ndarray``.  The small/medium products in this module are
    intentionally evaluated by NumPy's einsum core instead.
    """
    return np.einsum("ik,kj->ij", left, right, optimize=False)


def _dense_matvec(matrix: np.ndarray, vector: np.ndarray) -> np.ndarray:
    """Dense matrix-vector product through einsum rather than BLAS matmul."""
    return np.einsum("ij,j->i", matrix, vector, optimize=False)


def _matvec(matrix, vector: np.ndarray) -> np.ndarray:
    """Matrix-vector product supporting CSR and dense matrices."""
    if hasattr(matrix, "tocsr"):
        return np.asarray(matrix.dot(vector)).reshape(-1)
    return _dense_matvec(matrix, vector)


def _trace_product(left: np.ndarray, right: np.ndarray) -> complex:
    """Trace(left @ right), avoiding a vendor-BLAS matrix product."""
    return np.einsum("ij,ji->", left, right, optimize=False)


@dataclass(frozen=True)
class SGSimplexGraph:
    dimension: int
    level: int
    vertices: tuple[tuple[int, ...], ...]
    edges: tuple[tuple[int, int], ...]
    cells: tuple[tuple[int, ...], ...]

    @property
    def n_vertices(self) -> int:
        return len(self.vertices)

    @property
    def n_edges(self) -> int:
        return len(self.edges)

    @property
    def n_cells(self) -> int:
        return len(self.cells)

    @property
    def degrees(self) -> tuple[int, ...]:
        degree = [0] * self.n_vertices
        for a, b in self.edges:
            degree[a] += 1
            degree[b] += 1
        return tuple(degree)

    def cartesian_vertices(self) -> np.ndarray:
        """Embed the regular d-simplex with unit edge length in R^d."""
        d = self.dimension
        if d == 1:
            simplex = np.array([[0.0], [1.0]])
        elif d == 2:
            simplex = np.array([[0.0, 0.0], [1.0, 0.0], [0.5, math.sqrt(3) / 2]])
        elif d == 3:
            simplex = np.array([
                [0.0, 0.0, 0.0],
                [1.0, 0.0, 0.0],
                [0.5, math.sqrt(3) / 2, 0.0],
                [0.5, math.sqrt(3) / 6, math.sqrt(2 / 3)],
            ])
        else:
            # Canonical regular simplex: centered vertices are an orthogonal
            # projection of the standard basis of R^(d+1) onto 1^perp.
            eye_d1 = np.eye(d + 1)
            centered = eye_d1 - np.ones((d + 1, d + 1)) / (d + 1)
            vals, vecs = np.linalg.eigh(centered)
            basis = vecs[:, np.argsort(vals)[-d:]]
            simplex = _dense_matmul(centered, basis)
            simplex *= math.sqrt(2) / np.linalg.norm(simplex[0] - simplex[1])
        bary = np.asarray(self.vertices, dtype=float) / float(2 ** self.level)
        # Avoid vendor-BLAS matmul for this tiny, bounded barycentric embedding.
        # On some macOS NumPy/Accelerate builds, matmul can emit spurious
        # floating-point status warnings even though every coordinate is finite.
        return np.sum(bary[:, :, None] * simplex[None, :, :], axis=1)


def expected_counts(d: int, m: int) -> tuple[int, int, int]:
    if d < 1 or m < 0:
        raise ValueError("dimension must be positive and level non-negative")
    r = d + 1
    return ((r ** (m + 1) + r) // 2, (r * d // 2) * r**m, r**m)


def build_sg_simplex_graph(d: int, level: int) -> SGSimplexGraph:
    """Build SG_d(level), preserving the reference first-occurrence order."""
    if d < 1:
        raise ValueError("dimension d must be at least 1")
    if level < 0:
        raise ValueError("level must be non-negative")
    corners = [tuple(1 if k == i else 0 for k in range(d + 1)) for i in range(d + 1)]
    vertices = list(corners)
    edges = {(i, j) for i in range(d + 1) for j in range(i + 1, d + 1)}
    cells = [tuple(range(d + 1))]
    for step in range(1, level + 1):
        half = 2 ** (step - 1)
        new_vertices: list[tuple[int, ...]] = []
        index: dict[tuple[int, ...], int] = {}
        maps: list[dict[int, int]] = []
        for corner in range(d + 1):
            local_map: dict[int, int] = {}
            for old_i, q in enumerate(vertices):
                p = tuple(q[k] + (half if k == corner else 0) for k in range(d + 1))
                if p not in index:
                    index[p] = len(new_vertices)
                    new_vertices.append(p)
                local_map[old_i] = index[p]
            maps.append(local_map)
        new_edges: set[tuple[int, int]] = set()
        new_cells: list[tuple[int, ...]] = []
        for local_map in maps:
            for a, b in edges:
                new_edges.add(tuple(sorted((local_map[a], local_map[b]))))
            for cell in cells:
                new_cells.append(tuple(local_map[v] for v in cell))
        vertices, edges, cells = new_vertices, new_edges, new_cells
    graph = SGSimplexGraph(
        dimension=d,
        level=level,
        vertices=tuple(vertices),
        edges=tuple(sorted(edges)),
        cells=tuple(cells),
    )
    actual = (graph.n_vertices, graph.n_edges, graph.n_cells)
    expected = expected_counts(d, level)
    if actual != expected:
        raise ArithmeticError(f"SG count mismatch: got {actual}, expected {expected}")
    if len(set(tuple(sorted((c[0], c[1]))) for c in graph.cells)) != graph.n_cells:
        raise ArithmeticError("designated simplex edges are not unique")
    if not {tuple(sorted((c[0], c[1]))) for c in graph.cells} <= set(graph.edges):
        raise ArithmeticError("designated simplex edge is absent from graph")
    return graph


def su2_rotation(axis: int, theta: float) -> np.ndarray:
    if axis not in (0, 1, 2):
        raise ValueError("axis index must be 0, 1, or 2")
    return math.cos(theta / 2) * I2 - 1j * math.sin(theta / 2) * PAULI[axis]


def edge_transports(graph: SGSimplexGraph, theta: float = math.pi / 2) -> dict[tuple[int, int], tuple[np.ndarray, int | None, int]]:
    """Map the QPU's canonical index-oriented links onto sorted graph edges.

    The existing SG2 QPU stores each designated flux edge as the sorted pair
    (min(v0,v1), max(v0,v1)) and attaches U_axis to that canonical index order.
    It does not adjoint U when the local simplex-cell order is reversed.  The
    SG3 port deliberately preserves that QPU convention.  This is distinct
    from the cell-oriented transport convention used by some theorem-level
    SG_d trace modules; do not silently interchange the two.
    """
    assigned = {}
    for cell_index, cell in enumerate(graph.cells):
        edge = tuple(sorted((cell[0], cell[1])))
        axis = cell_index % 3
        if edge in assigned:
            raise ArithmeticError(f"duplicate transported edge {edge}")
        assigned[edge] = (su2_rotation(axis, theta), cell_index, axis)
    result = {}
    for edge in graph.edges:
        if edge in assigned:
            result[edge] = assigned[edge]
        else:
            result[edge] = (I2.copy(), None, -1)
    return result


def graph_hamiltonian(graph: SGSimplexGraph, theta: float = math.pi / 2, sparse: bool = False):
    """H = D⊗I₂ - sum_(a,b) |a><b|⊗U_ab + h.c."""
    n = graph.n_vertices
    degree = np.asarray(graph.degrees, dtype=float)
    links = edge_transports(graph, theta)
    if sparse:
        rows, cols, data = [], [], []
        for v, dv in enumerate(degree):
            for s in range(2):
                rows.append(2*v+s); cols.append(2*v+s); data.append(dv)
        for (a, b), (U, _, _) in links.items():
            for i in range(2):
                for j in range(2):
                    if abs(U[i, j]) > 0:
                        rows.extend((2*a+i, 2*b+j))
                        cols.extend((2*b+j, 2*a+i))
                        data.extend((-U[i, j], -np.conj(U[i, j])))
        H = coo_matrix((np.asarray(data, dtype=np.complex128), (rows, cols)), shape=(2*n, 2*n)).tocsr()
        H.sum_duplicates()
        return H
    H = np.zeros((2*n, 2*n), dtype=np.complex128)
    for v, dv in enumerate(degree):
        H[2*v:2*v+2, 2*v:2*v+2] += dv * I2
    for (a, b), (U, _, _) in links.items():
        H[2*a:2*a+2, 2*b:2*b+2] -= U
        H[2*b:2*b+2, 2*a:2*a+2] -= U.conj().T
    return H


def _time_reverse_vector(vector: np.ndarray) -> np.ndarray:
    """Apply T = (I_sites tensor i sigma_y) K to one spinor vector."""
    partner = np.empty_like(vector)
    partner[0::2] = vector[1::2].conj()
    partner[1::2] = -vector[0::2].conj()
    return partner


def _orthonormalize_kramers_pairs(H, values: np.ndarray, vectors: np.ndarray,
                                  *, pair_tolerance: float = 1e-7):
    """Build orthonormal Kramers pairs from complex-ARPACK Ritz vectors.

    SciPy's ``eigsh`` uses the general complex ``eigs`` path for a complex
    Hermitian matrix.  Within an exactly degenerate Kramers eigenspace that
    path can return individually normalized but non-orthogonal vectors.  The
    overlap does not invalidate the eigenvalues, but it does invalidate the
    projected-control calculation unless the eigenspace basis is repaired.

    For every adjacent doublet, retain its first Ritz vector, remove previous
    doublets, and construct its exact time-reversal partner.  Kramers' theorem
    gives <v,Tv>=0; explicit projection and normalization remove roundoff.
    The pair eigenvalue is the mean of the two Rayleigh quotients.
    """
    count = min(len(values), vectors.shape[1])
    if count % 2:
        count -= 1
    if count < 2:
        raise ArithmeticError("at least one complete Kramers pair is required")

    refined_values = np.empty(count, dtype=float)
    refined_vectors = np.empty((vectors.shape[0], count), dtype=np.complex128)
    previous = np.empty((vectors.shape[0], 0), dtype=np.complex128)

    for start in range(0, count, 2):
        pair_gap = abs(float(values[start + 1] - values[start]))
        scale = max(1.0, abs(float(values[start])), abs(float(values[start + 1])))
        if pair_gap > pair_tolerance * scale:
            raise ArithmeticError(
                f"sparse spectrum did not return an adjacent Kramers pair at columns "
                f"{start}:{start + 2}; split={pair_gap:.3e}"
            )

        v = np.asarray(vectors[:, start], dtype=np.complex128).copy()
        if previous.shape[1]:
            v -= _dense_matvec(previous, _dense_matvec(previous.conj().T, v))
        norm_v = float(np.linalg.norm(v))
        if not math.isfinite(norm_v) or norm_v < 1e-12:
            raise ArithmeticError(f"could not normalize Kramers representative at column {start}")
        v /= norm_v

        partner = _time_reverse_vector(v)
        if previous.shape[1]:
            partner -= _dense_matvec(previous, _dense_matvec(previous.conj().T, partner))
        partner -= v * np.vdot(v, partner)
        norm_partner = float(np.linalg.norm(partner))
        if not math.isfinite(norm_partner) or norm_partner < 1e-12:
            raise ArithmeticError(f"could not construct Kramers partner at column {start + 1}")
        partner /= norm_partner

        pair = np.column_stack((v, partner))
        hv = _matvec(H, v)
        hp = _matvec(H, partner)
        lambda_v = float(np.real(np.vdot(v, hv)))
        lambda_partner = float(np.real(np.vdot(partner, hp)))
        refined_vectors[:, start:start + 2] = pair
        # Keep the two separately computed Rayleigh quotients.  Time-reversal
        # symmetry should make them equal to roundoff, but reporting both is a
        # genuine numerical check rather than forcing the split to zero.
        refined_values[start] = lambda_v
        refined_values[start + 1] = lambda_partner
        previous = np.column_stack((previous, pair))

    return refined_values, refined_vectors


def lowest_spectrum(graph: SGSimplexGraph, theta: float = math.pi/2, k: int = 8):
    dim = 2 * graph.n_vertices
    if dim <= 512:
        H = graph_hamiltonian(graph, theta, sparse=False)
        vals, vecs = np.linalg.eigh(H)
        return vals[:min(k, dim)], vecs[:, :min(k, dim)], H
    Hs = graph_hamiltonian(graph, theta, sparse=True)
    # Fixed non-symmetric start vector makes the sparse eigenspace extraction
    # reproducible across runs while avoiding accidental simplex symmetries.
    rng = np.random.default_rng(20261202)
    v0 = rng.standard_normal(dim) + 1j * rng.standard_normal(dim)
    v0 = v0 / np.linalg.norm(v0)
    vals, vecs = eigsh(Hs, k=min(k, dim-2), which="SA", tol=1e-12, maxiter=200000, v0=v0)
    order = np.argsort(vals)
    vals, vecs = vals[order], vecs[:, order]
    vals, vecs = _orthonormalize_kramers_pairs(Hs, vals, vecs)
    return vals, vecs, Hs


def projected_coefficients(Q: np.ndarray, n_vertices: int, vertex: int | None = None):
    """Return 3x3 physical-to-logical Pauli coefficients without dense operators."""
    coeff = np.zeros((3, 3), dtype=float)
    if vertex is not None:
        qv = Q[2*vertex:2*vertex+2, :]
        projected_ops = [_dense_matmul(_dense_matmul(qv.conj().T, sigma), qv) for sigma in PAULI]
    else:
        qblocks = Q.reshape(n_vertices, 2, Q.shape[1])
        projected_ops = [sum((_dense_matmul(_dense_matmul(qv.conj().T, sigma), qv) for qv in qblocks), start=np.zeros((2, 2), dtype=np.complex128)) for sigma in PAULI]
    for i, projected in enumerate(projected_ops):
        for j, logical_sigma in enumerate(PAULI):
            coeff[i, j] = float(np.real(_trace_product(projected, logical_sigma)) / 2.0)
    return coeff


def analyze_controls(graph: SGSimplexGraph, eigenvectors: np.ndarray):
    Q = eigenvectors[:, :2]
    global_coeff = projected_coefficients(Q, graph.n_vertices, None)
    global_sv = np.linalg.svd(global_coeff, compute_uv=False)

    weights = kramers_site_weights(Q, graph.n_vertices)
    if weights is not None:
        # Every site's three local singular values equal its Kramers weight.
        # Only the winning site's coefficient matrix needs a full SVD.
        best_vertex = int(np.argmax(weights))
        coeff = projected_coefficients(Q, graph.n_vertices, best_vertex)
        sv = np.linalg.svd(coeff, compute_uv=False)
        best = {
            "vertex": best_vertex,
            "singular_values": sv.tolist(),
            "rank": int(np.linalg.matrix_rank(coeff, tol=1e-10)),
            "g_eff": float(sv[-1]),
            "coefficient_matrix": coeff.tolist(),
        }
        local_singular_values = np.repeat(weights[:, None], 3, axis=1)
    else:
        # General fallback for a basis that does not satisfy the local
        # Kramers Gram identity.
        best = None
        local_singular_values = []
        for v in range(graph.n_vertices):
            coeff = projected_coefficients(Q, graph.n_vertices, v)
            sv = np.linalg.svd(coeff, compute_uv=False)
            local_singular_values.append(sv)
            candidate = {
                "vertex": v,
                "singular_values": sv.tolist(),
                "rank": int(np.linalg.matrix_rank(coeff, tol=1e-10)),
                "g_eff": float(sv[-1]),
                "coefficient_matrix": coeff.tolist(),
            }
            if best is None or candidate["g_eff"] > best["g_eff"]:
                best = candidate
        local_singular_values = np.asarray(local_singular_values)

    return {
        "global": {"coefficient_matrix": global_coeff.tolist(), "singular_values": global_sv.tolist(), "rank": int(np.linalg.matrix_rank(global_coeff, tol=1e-10)), "condition_number": float(global_sv[0]/global_sv[-1]) if global_sv[-1] else float("inf"), "g_eff": float(global_sv[-1])},
        "best_local": best,
        "local_singular_values": np.asarray(local_singular_values).tolist(),
    }


def time_reversal_error(H, n_vertices: int) -> float:
    """Frobenius residual of T H T^-1-H, preserving sparse matrices when possible."""
    if hasattr(H, "tocsr"):
        from scipy.sparse import csr_matrix, eye as sparse_eye, kron as sparse_kron
        J = sparse_kron(sparse_eye(n_vertices, format="csr"), csr_matrix(1j * SIGMA_Y), format="csr")
        delta = J.dot(H.conjugate()).dot(J.conjugate().T) - H
        return float(np.linalg.norm(delta.data))
    j2 = 1j * SIGMA_Y
    h4 = H.reshape(n_vertices, 2, n_vertices, 2)
    transformed = np.einsum(
        "sa,vawb,bt->vswt", j2, h4.conj(), j2.conj().T, optimize=False
    ).reshape(H.shape)
    return float(np.linalg.norm(transformed - H, ord="fro"))


def random_su2(rng: np.random.Generator) -> np.ndarray:
    q = rng.normal(size=4)
    q /= np.linalg.norm(q)
    a, b, c, d = q
    return np.array([[a+1j*b, c+1j*d], [-c+1j*d, a-1j*b]], dtype=np.complex128)


def gauge_covariance_error(graph: SGSimplexGraph, theta: float, seed: int = 20261202) -> float:
    rng = np.random.default_rng(seed)
    gauges = [random_su2(rng) for _ in range(graph.n_vertices)]
    links = edge_transports(graph, theta)
    H = graph_hamiltonian(graph, theta, sparse=False)
    Hg = np.zeros_like(H)
    n = graph.n_vertices
    degrees = graph.degrees
    for v, dv in enumerate(degrees):
        Hg[2*v:2*v+2, 2*v:2*v+2] += dv * I2
    for (a, b), (U, _, _) in links.items():
        U2 = _dense_matmul(_dense_matmul(gauges[a], U), gauges[b].conj().T)
        Hg[2*a:2*a+2, 2*b:2*b+2] -= U2
        Hg[2*b:2*b+2, 2*a:2*a+2] -= U2.conj().T
    G = np.zeros_like(H)
    for v, gv in enumerate(gauges):
        G[2*v:2*v+2, 2*v:2*v+2] = gv
    h4 = H.reshape(n, 2, n, 2)
    gauge_array = np.asarray(gauges, dtype=np.complex128)
    transformed = np.einsum(
        "vsa,vawb,wbt->vswt", gauge_array, h4,
        gauge_array.conj().transpose(0, 2, 1), optimize=False
    ).reshape(H.shape)
    return float(np.linalg.norm(Hg - transformed, ord="fro"))


def coupler_rows(graph: SGSimplexGraph, theta: float = math.pi/2, J_over_2pi_MHz: float = 10.0, frame_offsets_MHz: tuple[float, ...] | None = None):
    rows = []
    degree = graph.degrees
    if frame_offsets_MHz is not None and len(frame_offsets_MHz) != graph.n_vertices:
        raise ValueError("frame_offsets_MHz must have one value per graph vertex")
    links = edge_transports(graph, theta)
    for edge_index, (a, b) in enumerate(graph.edges):
        U, cell_index, axis = links[(a, b)]
        onsite_detuning = (degree[a] - degree[b]) * J_over_2pi_MHz
        frame_detuning = onsite_detuning if frame_offsets_MHz is None else frame_offsets_MHz[a] - frame_offsets_MHz[b]
        for spin_a in range(2):
            for spin_b in range(2):
                element = U[spin_a, spin_b]
                if abs(element) < 1e-12:
                    continue
                rows.append({
                    "edge_id": f"e{edge_index:04d}", "vertex_a": a, "vertex_b": b,
                    "mode_a": f"q{a:04d}_{'up' if spin_a == 0 else 'dn'}",
                    "mode_b": f"q{b:04d}_{'up' if spin_b == 0 else 'dn'}",
                    "cell_index": -1 if cell_index is None else cell_index,
                    "axis": "identity" if axis < 0 else AXIS_NAMES[axis],
                    "U_real": float(element.real), "U_imag": float(element.imag),
                    "coupling_amplitude_MHz": float(abs(element) * J_over_2pi_MHz),
                    "coupling_phase_deg": float(np.angle(-element, deg=True)),
                    "frame_detuning_MHz_signed": float(frame_detuning),
                    "target_onsite_detuning_MHz_signed": float(onsite_detuning),
                    "pump_frequency_MHz": float(abs(frame_detuning)),
                    "J_over_2pi_MHz": float(J_over_2pi_MHz),
                })
    return rows


def audit_floquet_collisions(rows: list[dict], *, alpha_up_MHz: float=-250.0, alpha_down_MHz: float=-245.0, warning_window_MHz: float=10.0, harmonics: tuple[int,...]=(1,2,3), include_intermodulation: bool=True):
    """Same first-order N=1/N=2 qutrit sideband screen as the 2D package."""
    from collections import Counter
    if not rows:
        raise ValueError("coupler rows must not be empty")
    edges = {}
    for row in rows:
        e = edges.setdefault(str(row["edge_id"]), {"id":str(row["edge_id"]), "frame":float(row["frame_detuning_MHz_signed"]), "onsite":float(row["target_onsite_detuning_MHz_signed"]), "pump":float(row["pump_frequency_MHz"]), "channels":[]})
        e["channels"].append(row)
    tones=[]
    ordered=list(edges.values())
    for e in ordered:
        for n in harmonics:
            tones.append({"source":e["id"],"kind":"fundamental" if n==1 else f"harmonic_{n}","frequency":n*e["pump"]})
    if include_intermodulation:
        for i,x in enumerate(ordered):
            for y in ordered[i+1:]:
                for kind,f in (("difference_product",abs(x["pump"]-y["pump"])),("sum_product",x["pump"]+y["pump"])):
                    if f>1e-12: tones.append({"source":x["id"]+"+"+y["id"],"kind":kind,"frequency":f})
    hits=[]; min_primary=math.inf; min_all=math.inf; checks_primary=0; checks_all=0
    for tone in tones:
        primary=tone["kind"]=="fundamental"
        f=tone["frequency"]
        for victim in ordered:
            sidebands=(abs(victim["frame"]+f),abs(victim["frame"]-f))
            for ch in victim["channels"]:
                ma,mb=str(ch["mode_a"]),str(ch["mode_b"])
                aa=alpha_up_MHz if ma.endswith("_up") else alpha_down_MHz
                ab=alpha_up_MHz if mb.endswith("_up") else alpha_down_MHz
                transitions=(("N1_exchange",abs(victim["onsite"])),("N2_11_to_20",abs(victim["onsite"]+aa)),("N2_11_to_02",abs(victim["onsite"]-ab)),("N2_20_to_02",abs(2*victim["onsite"]+aa-ab)))
                for si,sb in enumerate(sidebands):
                    for label,ef in transitions:
                        if primary and tone["source"]==victim["id"] and sb<=1e-9:
                            if label=="N1_exchange" or (label=="N2_20_to_02" and ef<=1e-9):
                                continue
                        margin=abs(sb-ef); checks_all+=1; min_all=min(min_all,margin)
                        if primary:
                            checks_primary+=1; min_primary=min(min_primary,margin)
                        if margin<=warning_window_MHz:
                            hits.append({"source":tone["source"],"component":tone["kind"],"victim_edge":victim["id"],"victim_mode_a":ma,"victim_mode_b":mb,"rotating_sideband_MHz":sb,"sideband_sign":"+" if si==0 else "-","transition":label,"transition_frequency_MHz":ef,"collision_margin_MHz":margin})
    hits.sort(key=lambda x:(x["collision_margin_MHz"],x["source"],x["victim_edge"]))
    primary_hits=[h for h in hits if h["component"]=="fundamental"]
    return {"model":"first-order multi-tone Floquet resonance screen", "is_full_floquet_solution":False, "is_transition_probability":False,
            "input":{"edge_count":len(edges),"effective_channel_count":len(rows),"primary_pump_count":len({e["pump"] for e in ordered}),"warning_window_MHz":warning_window_MHz,"alpha_up_MHz":alpha_up_MHz,"alpha_down_MHz":alpha_down_MHz,"harmonics_included":list(harmonics),"pairwise_intermodulation_included":include_intermodulation},
            "summary":{"primary_component_minimum_margin_MHz":None if math.isinf(min_primary) else min_primary,"all_component_minimum_margin_MHz":None if math.isinf(min_all) else min_all,"primary_component_warning_count":len(primary_hits),"all_component_warning_count":len(hits),"warnings_by_component":dict(Counter(x["component"] for x in hits)),"checks_primary":checks_primary,"checks_all":checks_all},
            "worst_primary_collisions":primary_hits[:100],"worst_all_collisions":hits[:100],
            "interpretation":"Possible resonance only if the source tone reaches the victim path. No measured transfer functions or transition probabilities are represented."}


def analyze_level(d: int, level: int, theta: float = math.pi/2, J_over_2pi_MHz: float = 10.0, run_gauge_check: bool = False):
    graph = build_sg_simplex_graph(d, level)
    vals, vecs, H = lowest_spectrum(graph, theta, k=8)
    controls = analyze_controls(graph, vecs)
    spectrum = [float(x) for x in vals]
    if hasattr(H, "toarray"):
        H_res = H
    else:
        H_res = H
    if hasattr(H_res, "tocsr"):
        H_vecs = np.column_stack([H_res.dot(vecs[:, j]) for j in range(vecs.shape[1])])
    else:
        H_vecs = _dense_matmul(H_res, vecs)
    residuals = H_vecs - vecs * vals[np.newaxis, :]
    max_residual = float(np.max(np.linalg.norm(residuals, axis=0)))
    if hasattr(H, "tocsr"):
        hermitian_delta = H - H.conj().T
        hermitian_error = float(np.linalg.norm(hermitian_delta.data))
    else:
        hermitian_error = float(np.linalg.norm(H-H.conj().T, ord="fro"))
    transports = edge_transports(graph, theta)
    active_matrices = [U for U, cell_index, axis in transports.values() if cell_index is not None]
    unitary_error = max(float(np.linalg.norm(_dense_matmul(U.conj().T, U) - I2, ord="fro")) for U in active_matrices)
    determinant_error = max(float(abs(np.linalg.det(U)-1.0)) for U in active_matrices)
    commutators = {}
    unique_axis_matrices = [su2_rotation(i, theta) for i in range(3)]
    for i,j in ((0,1),(1,2),(2,0)):
        commutators[f"{AXIS_NAMES[i]}_{AXIS_NAMES[j]}"] = float(np.linalg.norm(_dense_matmul(unique_axis_matrices[i], unique_axis_matrices[j]) - _dense_matmul(unique_axis_matrices[j], unique_axis_matrices[i]), ord="fro"))
    low_basis_gram = _dense_matmul(vecs.conj().T, vecs)
    orthogonality_error = float(np.linalg.norm(
        low_basis_gram - np.eye(low_basis_gram.shape[0]), ord="fro"
    ))
    result = {
        "dimension": d, "level": level, "theta_rad": theta,
        "graph_sites": graph.n_vertices, "graph_edges": graph.n_edges, "elementary_cells": graph.n_cells,
        "hilbert_dimension": 2*graph.n_vertices, "transmon_modes": 2*graph.n_vertices,
        "degree_min": min(graph.degrees), "degree_max": max(graph.degrees),
        "degree_histogram": {str(k):v for k,v in sorted(Counter(graph.degrees).items())},
        "lowest_eigenvalues_over_J": spectrum,
        "kramers_doublet_splitting_over_J": float(abs(vals[1]-vals[0])),
        "leakage_gap_over_J": float(vals[2]-vals[1]),
        "time_reversal_error_fro": time_reversal_error(H, graph.n_vertices),
        "max_low_eigenpair_residual": max_residual,
        "low_eigenvector_orthogonality_error_fro": orthogonality_error,
        "hermiticity_error_fro": hermitian_error,
        "active_link_unitarity_error_max": unitary_error,
        "active_link_determinant_error_max": determinant_error,
        "axis_commutator_frobenius_norms": commutators,
        "global_control": controls["global"],
        "best_local_control": controls["best_local"],
        "best_local_control_coordinate": graph.cartesian_vertices()[controls["best_local"]["vertex"]].tolist(),
        "effective_exchange_channels": len(coupler_rows(graph, theta, J_over_2pi_MHz)),
        "coupler_edge_count": graph.n_edges,
        "x_transport_cells": sum(i%3==0 for i in range(graph.n_cells)),
        "y_transport_cells": sum(i%3==1 for i in range(graph.n_cells)),
        "z_transport_cells": sum(i%3==2 for i in range(graph.n_cells)),
        "gauge_covariance_error_fro": gauge_covariance_error(graph, theta) if run_gauge_check else None,
        "time_reversal_invariant_expected": True,
        "interpretation": "Ideal finite-graph model; no circuit disorder, dissipation or calibrated hardware parameters are included.",
    }
    result["illustrative_gap_MHz"] = result["leakage_gap_over_J"] * J_over_2pi_MHz
    return result


def scaling_table(d: int, max_level: int, theta: float = math.pi/2, J_over_2pi_MHz: float = 10.0):
    rows=[]
    for m in range(max_level+1):
        g=build_sg_simplex_graph(d,m)
        rows.append({"dimension":d,"level":m,"graph_sites":g.n_vertices,"graph_edges":g.n_edges,"cells":g.n_cells,"transmon_modes":2*g.n_vertices,"effective_exchange_channels":len(coupler_rows(g,theta,J_over_2pi_MHz))})
    return rows


def analyze_two_cell_interaction(d: int = 3, level: int = 1, anchor_vertex: int | None = None,
                                 chi_over_J_values: tuple[float, ...] = (0.01, 0.05, 0.10),
                                 chi_over_2pi_MHz: float = 10.0) -> dict:
    """Project the differential-density interaction between two SG_d cells.

    H_AB/hbar = chi * S_z(A,v) * S_z(B,v), S_z=(n_up-n_down)/2.
    The interaction is calculated in the product of the two lowest doublets.
    """
    graph = build_sg_simplex_graph(d, level)
    one_cell_dim = 2 * graph.n_vertices
    product_dim = one_cell_dim * one_cell_dim
    if product_dim > 1200:
        raise ValueError(f"dense two-cell projection is limited to product dimension <= 1200; got {product_dim}")
    vals, vecs, H = lowest_spectrum(graph, k=8)
    if anchor_vertex is None:
        anchor_vertex = analyze_controls(graph, vecs)["best_local"]["vertex"]
    if not 0 <= anchor_vertex < graph.n_vertices:
        raise ValueError("anchor vertex outside graph")
    Q = vecs[:, :2]
    Sz = np.zeros_like(H, dtype=np.complex128)
    Sz[2*anchor_vertex:2*anchor_vertex+2, 2*anchor_vertex:2*anchor_vertex+2] = SIGMA_Z / 2
    projected = _dense_matmul(_dense_matmul(Q.conj().T, Sz), Q)
    vector = np.array([float(np.real(_trace_product(projected, sigma))/2) for sigma in PAULI])
    scale = float(np.linalg.norm(vector)**2)
    basis = np.kron(Q, Q)
    projected_interaction = _dense_matmul(_dense_matmul(basis.conj().T, np.kron(Sz, Sz)), basis)
    projected_spectrum = np.linalg.eigvalsh(projected_interaction)
    identity = np.eye(H.shape[0], dtype=np.complex128)
    scenarios=[]
    for chi_over_J in chi_over_J_values:
        interaction = chi_over_J * np.kron(Sz, Sz)
        full = np.kron(H, identity) + np.kron(identity, H) + interaction
        eig = np.linalg.eigvalsh(full)
        basis_projector = _dense_matmul(basis, basis.conj().T)
        outside = np.eye(full.shape[0]) - basis_projector
        off_matrix = _dense_matmul(_dense_matmul(outside, interaction), basis)
        off = float(np.linalg.norm(off_matrix, ord=2))
        scenarios.append({"chi_over_J":float(chi_over_J),"lowest_four_eigenvalues_over_J":[float(x) for x in eig[:4]],
                          "gap_after_logical_quartet_over_J":float(eig[4]-eig[3]),"off_subspace_coupling_norm_over_J":off})
    # H_eff / hbar = 2*pi*f*scale * (n_A.sigma_A) (n_B.sigma_B).
    # A canonical controlled-phase gate is locally equivalent at ZZ angle pi/4.
    # Therefore t = (pi/4)/(2*pi*f*scale) = 1/(8*f*scale).
    gate_time_us = 1e6/(8.0*chi_over_2pi_MHz*1e6*scale)
    # Preserve the time produced by the historical SG2 helper for auditability.
    # Its expression is four times the pi/4 controlled-phase time.
    legacy_gate_time_us = 1e6/(2.0*chi_over_2pi_MHz*1e6*scale)
    xyz = graph.cartesian_vertices()[anchor_vertex].tolist()
    return {"dimension":d,"level":level,"n_transmons_per_cell":2*graph.n_vertices,
            "n_transmons_two_cell":4*graph.n_vertices,"anchor_vertex":anchor_vertex,
            "anchor_barycentric_numerators":list(graph.vertices[anchor_vertex]),"anchor_cartesian_coordinate":xyz,
            "projected_Sz_matrix":[[[float(z.real),float(z.imag)] for z in row] for row in projected],
            "logical_Ising_axis":vector.tolist(),"local_projected_Oz_g_eff":float(2*np.linalg.norm(vector)),
            "effective_interaction_coefficient_over_chi":scale,
            "projected_interaction_eigenvalues_at_chi_over_J_1":[float(x) for x in projected_spectrum],
            "chi_over_2pi_MHz_assumption":chi_over_2pi_MHz,
            "ideal_maximally_entangling_time_us":gate_time_us,
            "gate_time_definition":"Canonical ZZ controlled-phase angle pi/4 for H_eff/hbar = 2*pi*(chi/2pi)*scale*ZZ.",
            "legacy_repository_formula_time_us":legacy_gate_time_us,
            "legacy_formula_note":"The historical SG2 helper reports 1/(2*f*scale), four times the canonical pi/4 ZZ time 1/(8*f*scale). The legacy value is retained only for comparison.",
            "chi_sweep":scenarios,
            "interpretation":"Static ideal projection in the product logical-doublet space; not a pulsed or measured entangling gate."}
