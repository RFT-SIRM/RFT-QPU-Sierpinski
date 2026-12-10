"""Reproduce sparse-spectrum and Kramers-control performance comparisons.

Run from the repository root:
    python engineering/physical_prototype/scripts/benchmark_sg3_spectral_compression.py

The dense solver is the previous baseline. Timings are diagnostic and depend on
CPU, BLAS, SciPy version and thread configuration; numerical checks are exact
model cross-checks, not hardware-performance claims.
"""
from __future__ import annotations

import platform
import statistics
import sys
import timeit

import numpy as np
import scipy

from rft_qpu.controls import kramers_site_weights
from rft_qpu.sg3 import (
    analyze_controls,
    build_sg_simplex_graph,
    graph_hamiltonian,
    lowest_spectrum,
    projected_coefficients,
)


def median_mad(function, repeats: int = 5):
    function()  # warm-up
    samples = [timeit.timeit(function, number=1) for _ in range(repeats)]
    median = statistics.median(samples)
    mad = statistics.median(abs(value - median) for value in samples)
    return median, mad


def dense_lowest(graph):
    hamiltonian = graph_hamiltonian(graph, sparse=False)
    values, vectors = np.linalg.eigh(hamiltonian)
    return values[:8], vectors[:, :8]


def sparse_lowest(graph):
    values, vectors, _ = lowest_spectrum(graph, k=8)
    return values, vectors


def direct_local_scan(graph, vectors):
    best = None
    for vertex in range(graph.n_vertices):
        coefficients = projected_coefficients(vectors[:, :2], graph.n_vertices, vertex)
        singular_values = np.linalg.svd(coefficients, compute_uv=False)
        if best is None or singular_values[-1] > best[0]:
            best = (float(singular_values[-1]), vertex)
    return best


def reduced_local_scan(graph, vectors):
    weights = kramers_site_weights(vectors[:, :2], graph.n_vertices)
    if weights is None:
        raise RuntimeError("benchmark basis did not satisfy the Kramers site-weight identity")
    vertex = int(np.argmax(weights))
    coefficients = projected_coefficients(vectors[:, :2], graph.n_vertices, vertex)
    singular_values = np.linalg.svd(coefficients, compute_uv=False)
    return float(singular_values[-1]), vertex


def main():
    print(f"Python: {sys.version.split()[0]}")
    print(f"NumPy: {np.__version__}")
    print(f"SciPy: {scipy.__version__}")
    print(f"Platform: {platform.platform()}")
    print(f"CPU: {platform.processor() or platform.machine()}")
    print()
    print("level modes dense_s sparse_s speedup sparse_gap_over_J max_abs_residual")
    for level in (3, 4):
        graph = build_sg_simplex_graph(3, level)
        dense_time, _ = median_mad(lambda: dense_lowest(graph), repeats=5)
        sparse_time, sparse_result = median_mad(lambda: sparse_lowest(graph), repeats=5)
        values, vectors = sparse_lowest(graph)
        hamiltonian = graph_hamiltonian(graph, sparse=True)
        residual = hamiltonian @ vectors - vectors * values[np.newaxis, :]
        max_residual = float(np.max(np.linalg.norm(residual, axis=0)))
        print(
            f"{level:5d} {2 * graph.n_vertices:5d} "
            f"{dense_time:9.4f} {sparse_time:9.4f} "
            f"{dense_time / sparse_time:7.2f}x "
            f"{values[2] - values[1]:.12g} {max_residual:.3e}"
        )

        if level == 4:
            direct_time, direct_result = median_mad(
                lambda: direct_local_scan(graph, vectors), repeats=7
            )
            reduced_time, reduced_result = median_mad(
                lambda: reduced_local_scan(graph, vectors), repeats=7
            )
            if direct_result[1] != reduced_result[1] or abs(
                direct_result[0] - reduced_result[0]
            ) > 1e-10:
                raise ArithmeticError("reduced Kramers scan changed the best local control")
            print(
                "  local-control scan: "
                f"direct={direct_time:.6f}s, reduced={reduced_time:.6f}s, "
                f"speedup={direct_time / reduced_time:.1f}x, "
                f"best_vertex={reduced_result[1]}, g_eff={reduced_result[0]:.12g}"
            )


if __name__ == "__main__":
    main()
