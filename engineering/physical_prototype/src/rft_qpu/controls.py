"""Logical-subspace projection and controllability metrics."""
from __future__ import annotations

import numpy as np

from .dense_linalg import trace_product

from .graph import SGGraph
from .su2 import PAULI


def local_spin_operator(n_vertices: int, vertex: int, axis: int) -> np.ndarray:
    if not 0 <= vertex < n_vertices:
        raise IndexError("vertex index out of range")
    operator = np.zeros((2 * n_vertices, 2 * n_vertices), dtype=np.complex128)
    block = slice(2 * vertex, 2 * vertex + 2)
    operator[block, block] = PAULI[axis]
    return operator


def global_spin_operator(n_vertices: int, axis: int) -> np.ndarray:
    return np.kron(np.eye(n_vertices), PAULI[axis])


def pauli_coefficient_matrix(projected: list[np.ndarray] | tuple[np.ndarray, ...]) -> np.ndarray:
    """Map physical x/y/z controls to logical Pauli coefficients.

    Row i contains Tr(P O_i P sigma_j)/2. Its singular values are invariant
    under a unitary change of basis inside the logical doublet.
    """
    result = np.zeros((len(projected), 3), dtype=float)
    for i, matrix in enumerate(projected):
        for j, sigma in enumerate(PAULI):
            result[i, j] = float(np.real(trace_product(matrix, sigma)) / 2.0)
    return result


def analyze_control_family(
    eigenvectors: np.ndarray,
    n_vertices: int,
    vertex: int | None = None,
) -> dict:
    Q = eigenvectors[:, :2]
    q_blocks = Q.reshape(n_vertices, 2, 2)

    if vertex is None:
        label = "global"
        projected = [
            np.einsum(
                "vsa,st,vtb->ab",
                q_blocks.conj(),
                sigma,
                q_blocks,
                optimize=False,
            )
            for sigma in PAULI
        ]
    else:
        if not 0 <= vertex < n_vertices:
            raise IndexError("vertex index out of range")
        label = f"local_vertex_{vertex}"
        qv = q_blocks[vertex]
        projected = [
            np.einsum(
                "sa,st,tb->ab",
                qv.conj(),
                sigma,
                qv,
                optimize=False,
            )
            for sigma in PAULI
        ]
    coefficients = pauli_coefficient_matrix(projected)
    singular_values = np.linalg.svd(coefficients, compute_uv=False)
    rank = int(np.linalg.matrix_rank(coefficients, tol=1e-10))
    condition = float(singular_values[0] / singular_values[-1]) if singular_values[-1] > 0 else float("inf")
    return {
        "family": label,
        "coefficient_matrix": coefficients,
        "singular_values": singular_values,
        "rank": rank,
        "condition_number": condition,
        "g_eff": float(singular_values[-1]),
        "projected_operators": projected,
    }


def kramers_site_weights(
    eigenvectors: np.ndarray,
    n_vertices: int,
    *,
    relative_tolerance: float = 1e-10,
) -> np.ndarray | None:
    """Return exact local-control singular values when the basis is a Kramers pair.

    For a local 2x2 block Q_v of an orthonormal Kramers pair,
    Q_v.conj().T @ Q_v = w_v I. Consequently Q_v is sqrt(w_v) times a
    unitary matrix and conjugation rotates the Pauli vector by an SO(3)
    matrix. The three singular values of the local control map are therefore
    all exactly w_v = ||Q_v||_F**2 / 2.

    The inexpensive Gram-matrix check is deliberate: for a generic two-column
    basis the identity need not hold. In that case return None so callers can
    use the general SVD path without changing their behaviour.
    """
    basis = np.asarray(eigenvectors)
    if basis.ndim != 2 or basis.shape[0] != 2 * n_vertices or basis.shape[1] < 2:
        raise ValueError("eigenvectors must contain at least two columns and two rows per vertex")

    blocks = basis[:, :2].reshape(n_vertices, 2, 2)
    gram = np.einsum("vsa,vsb->vab", blocks.conj(), blocks, optimize=False)
    weights = 0.5 * np.trace(gram, axis1=1, axis2=2).real
    residual = np.linalg.norm(
        gram - weights[:, None, None] * np.eye(2, dtype=np.complex128),
        axis=(1, 2),
    )
    relative_residual = residual / np.maximum(weights, np.finfo(float).tiny)
    if np.any(relative_residual > relative_tolerance):
        return None
    return weights


def best_local_control_site(graph: SGGraph, eigenvectors: np.ndarray) -> dict:
    weights = kramers_site_weights(eigenvectors, graph.n_vertices)
    if weights is not None:
        # The Kramers identity orders sites by their exact g_eff without
        # constructing or diagonalizing a 3x3 matrix at every vertex.
        vertex = int(np.argmax(weights))
        report = analyze_control_family(eigenvectors, graph.n_vertices, vertex)
        report["vertex"] = vertex
        report["coordinate"] = graph.vertices[vertex]
        return report

    # Preserve the general path for a non-Kramers or non-orthonormal basis.
    reports = []
    for vertex in range(graph.n_vertices):
        report = analyze_control_family(eigenvectors, graph.n_vertices, vertex)
        report["vertex"] = vertex
        report["coordinate"] = graph.vertices[vertex]
        reports.append(report)
    return max(reports, key=lambda item: item["g_eff"])
