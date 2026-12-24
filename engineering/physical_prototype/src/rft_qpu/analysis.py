"""Spectral, projected-control and device-scale analysis.

SG2 and SG3 share the same simplex graph and low-spectrum implementation.
The sparse path is selected by the common solver at the documented dimension
threshold; the SG2 graph/order remains the public source of device labels.
"""
from __future__ import annotations

from dataclasses import replace

import numpy as np

from .graph import build_sg_graph
from .sg3 import (
    analyze_controls,
    build_sg_simplex_graph,
    lowest_spectrum,
    time_reversal_error,
)


def _check_sg2_backend_compatibility(graph, spectral_graph) -> None:
    """Reject any mismatch before changing the SG2 numerical backend."""
    if graph.n_vertices != spectral_graph.n_vertices:
        raise ArithmeticError("SG2 vertex count differs from the shared simplex graph")
    if set(graph.edges) != set(spectral_graph.edges):
        raise ArithmeticError("SG2 edge set differs from the shared simplex graph")
    if graph.degrees != spectral_graph.degrees:
        raise ArithmeticError("SG2 degree sequence differs from the shared simplex graph")
    if graph.level > 0 and tuple(graph.faces) != tuple(spectral_graph.cells):
        raise ArithmeticError("SG2 face order differs from the shared simplex-cell order")
    if graph.level > 0:
        expected_flux = tuple(
            tuple(sorted((cell[0], cell[1]))) for cell in spectral_graph.cells
        )
        if graph.flux_edges != expected_flux:
            raise ArithmeticError("SG2 flux-edge assignment differs from the shared backend")


def analyze_level(level: int, theta: float = np.pi / 2) -> dict:
    graph = build_sg_graph(level)
    spectral_graph = build_sg_simplex_graph(2, level)
    # SG2 deliberately has no designated flux face at level zero. The generic
    # simplex builder stores its initial parent triangle as a cell, so remove
    # that non-elementary cell before applying the existing SG2 convention.
    if level == 0:
        spectral_graph = replace(spectral_graph, cells=())
    _check_sg2_backend_compatibility(graph, spectral_graph)

    eigenvalues, eigenvectors, hamiltonian = lowest_spectrum(
        spectral_graph, theta=theta, k=8
    )
    if len(eigenvalues) < 4:
        raise ValueError("at least two Kramers pairs are required")

    controls = analyze_controls(spectral_graph, eigenvectors)
    global_controls = controls["global"]
    local_controls = dict(controls["best_local"])
    local_singular_values = np.asarray(local_controls["singular_values"], dtype=float)
    local_controls["condition_number"] = (
        float(local_singular_values[0] / local_singular_values[-1])
        if local_singular_values[-1] > 0 else float("inf")
    )
    local_controls["coordinate"] = list(graph.vertices[local_controls["vertex"]])

    q_blocks = eigenvectors[:, :2].reshape(graph.n_vertices, 2, 2)
    weights = (
        np.einsum("vsa,vsa->v", q_blocks.conj(), q_blocks, optimize=False).real / 2.0
    )

    if hasattr(hamiltonian, "tocsr"):
        applied = hamiltonian.dot(eigenvectors)
        matrix_nnz = int(hamiltonian.nnz)
        matrix_storage_bytes = int(
            hamiltonian.data.nbytes
            + hamiltonian.indices.nbytes
            + hamiltonian.indptr.nbytes
        )
        solver = "scipy.sparse.linalg.eigsh"
        matrix_format = "csr"
    else:
        applied = np.einsum(
            "ij,jk->ik", hamiltonian, eigenvectors, optimize=False
        )
        matrix_nnz = int(np.count_nonzero(hamiltonian))
        matrix_storage_bytes = int(hamiltonian.nbytes)
        solver = "numpy.linalg.eigh"
        matrix_format = "dense"

    residuals = applied - eigenvectors * eigenvalues[np.newaxis, :]
    max_residual = float(np.max(np.linalg.norm(residuals, axis=0)))
    gram = np.einsum(
        "ia,ib->ab", eigenvectors.conj(), eigenvectors, optimize=False
    )
    orthogonality_error = float(
        np.linalg.norm(gram - np.eye(gram.shape[0]), ord="fro")
    )
    dimension = int(hamiltonian.shape[0])
    dense_storage_bytes = int(dimension * dimension * np.dtype(np.complex128).itemsize)

    return {
        "level": level,
        "theta_rad": float(theta),
        "n_vertices": graph.n_vertices,
        "n_edges": graph.n_edges,
        "n_faces": graph.n_faces,
        "n_modes": 2 * graph.n_vertices,
        "degrees": list(graph.degrees),
        "lowest_eigenvalues": [float(value) for value in eigenvalues[:8]],
        "ground_doublet_splitting_over_J": float(eigenvalues[1] - eigenvalues[0]),
        "leakage_gap_over_J": float(eigenvalues[2] - eigenvalues[1]),
        "time_reversal_error_fro": time_reversal_error(
            hamiltonian, graph.n_vertices
        ),
        "global_control": {
            "coefficient_matrix": global_controls["coefficient_matrix"],
            "singular_values": global_controls["singular_values"],
            "rank": global_controls["rank"],
            "condition_number": global_controls["condition_number"],
            "g_eff": global_controls["g_eff"],
        },
        "best_local_control": {
            "vertex": local_controls["vertex"],
            "coordinate": local_controls["coordinate"],
            "coefficient_matrix": local_controls["coefficient_matrix"],
            "singular_values": local_controls["singular_values"],
            "rank": local_controls["rank"],
            "condition_number": local_controls["condition_number"],
            "g_eff": local_controls["g_eff"],
        },
        "logical_ground_doublet_vertex_weights": [float(value) for value in weights],
        "eigensolver": solver,
        "hamiltonian_format": matrix_format,
        "hamiltonian_dimension": dimension,
        "hamiltonian_nnz": matrix_nnz,
        "hamiltonian_density": float(matrix_nnz / (dimension * dimension)),
        "hamiltonian_storage_bytes": matrix_storage_bytes,
        "dense_hamiltonian_storage_bytes": dense_storage_bytes,
        "max_low_eigenpair_residual": max_residual,
        "low_eigenvector_orthogonality_error_fro": orthogonality_error,
    }
