"""Before/after SG2 spectral benchmark and pinned Arithion audit.

Run from engineering/physical_prototype:
    python scripts/benchmark_arithion_qpu_integration.py --output /tmp/qpu.json

The baseline reproduces the pre-integration SG2 path (dense full eigensolve).
The optimized path calls the shared SG2/SG3 solver and therefore uses CSR/eigsh
when the Hilbert dimension exceeds the common 512 threshold. Timings are
machine-specific software measurements, not device-performance claims.
"""
from __future__ import annotations

import argparse
import json
import platform
import statistics
import sys
import time
from pathlib import Path

import numpy as np
import scipy

from rft_qpu.analysis import analyze_level
from rft_qpu.arithion_bridge import run_arithion_sg2_audit
from rft_qpu.controls import analyze_control_family, best_local_control_site
from rft_qpu.graph import build_sg_graph
from rft_qpu.hamiltonian import graph_hamiltonian


def _baseline_dense(level: int) -> dict:
    graph = build_sg_graph(level)
    hamiltonian = graph_hamiltonian(graph)
    values, vectors = np.linalg.eigh(hamiltonian)
    if len(values) < 4:
        raise ValueError("at least two Kramers pairs are required")

    global_control = analyze_control_family(vectors, graph.n_vertices)
    local_control = best_local_control_site(graph, vectors)
    return {
        "lowest_eigenvalues": [float(value) for value in values[:8]],
        "leakage_gap_over_J": float(values[2] - values[1]),
        "ground_doublet_splitting_over_J": float(values[1] - values[0]),
        "best_local_control_g_eff": float(local_control["g_eff"]),
        "best_local_control_vertex": int(local_control["vertex"]),
        "global_control_g_eff": float(global_control["g_eff"]),
        "matrix_dimension": int(hamiltonian.shape[0]),
        "matrix_nnz": int(np.count_nonzero(hamiltonian)),
        "matrix_density": float(np.count_nonzero(hamiltonian) / hamiltonian.size),
        "matrix_storage_bytes": int(hamiltonian.nbytes),
        "solver": "numpy.linalg.eigh (pre-integration SG2 baseline)",
    }


def _measure(function, repeats: int) -> tuple[dict, float, float]:
    function()  # warm-up is excluded from the samples
    samples = []
    result = None
    for _ in range(repeats):
        start = time.perf_counter()
        result = function()
        samples.append(time.perf_counter() - start)
    median = statistics.median(samples)
    mad = statistics.median(abs(value - median) for value in samples)
    assert result is not None
    return result, median, mad


def _run_level(level: int, repeats: int) -> dict:
    baseline, baseline_median, baseline_mad = _measure(
        lambda: _baseline_dense(level), repeats
    )
    optimized, optimized_median, optimized_mad = _measure(
        lambda: analyze_level(level), repeats
    )

    old_values = np.asarray(baseline["lowest_eigenvalues"], dtype=float)
    new_values = np.asarray(optimized["lowest_eigenvalues"], dtype=float)
    max_eigenvalue_error = float(np.max(np.abs(old_values - new_values)))
    gap_error = abs(
        baseline["leakage_gap_over_J"] - optimized["leakage_gap_over_J"]
    )
    control_error = abs(
        baseline["best_local_control_g_eff"]
        - optimized["best_local_control"]["g_eff"]
    )
    same_vertex = (
        baseline["best_local_control_vertex"]
        == optimized["best_local_control"]["vertex"]
    )
    if max_eigenvalue_error > 2e-8 or gap_error > 2e-8 or control_error > 2e-8 or not same_vertex:
        raise ArithmeticError(
            f"SG2 level {level} changed under backend replacement: "
            f"eigenvalue_error={max_eigenvalue_error:.3e}, "
            f"gap_error={gap_error:.3e}, control_error={control_error:.3e}, "
            f"same_vertex={same_vertex}"
        )

    return {
        "level": level,
        "modes": optimized["n_modes"],
        "baseline": {
            **baseline,
            "median_seconds": baseline_median,
            "mad_seconds": baseline_mad,
        },
        "optimized": {
            "solver": optimized["eigensolver"],
            "matrix_format": optimized["hamiltonian_format"],
            "leakage_gap_over_J": optimized["leakage_gap_over_J"],
            "ground_doublet_splitting_over_J": optimized["ground_doublet_splitting_over_J"],
            "best_local_control_g_eff": optimized["best_local_control"]["g_eff"],
            "best_local_control_vertex": optimized["best_local_control"]["vertex"],
            "matrix_dimension": optimized["hamiltonian_dimension"],
            "matrix_nnz": optimized["hamiltonian_nnz"],
            "matrix_density": optimized["hamiltonian_density"],
            "matrix_storage_bytes": optimized["hamiltonian_storage_bytes"],
            "dense_equivalent_storage_bytes": optimized["dense_hamiltonian_storage_bytes"],
            "max_low_eigenpair_residual": optimized["max_low_eigenpair_residual"],
            "low_eigenvector_orthogonality_error_fro": optimized["low_eigenvector_orthogonality_error_fro"],
            "median_seconds": optimized_median,
            "mad_seconds": optimized_mad,
        },
        "equivalence": {
            "max_first_eight_eigenvalue_abs_error": max_eigenvalue_error,
            "leakage_gap_abs_error": gap_error,
            "best_local_control_abs_error": control_error,
            "best_local_control_vertex_equal": same_vertex,
            "accepted": True,
        },
        "observed_speedup": baseline_median / optimized_median,
        "matrix_storage_reduction_factor": (
            baseline["matrix_storage_bytes"] / optimized["hamiltonian_storage_bytes"]
        ),
    }


def _write_svg(path: Path, results: list[dict]) -> None:
    width = 1000
    row_height = 136
    height = 130 + row_height * len(results)
    max_time = max(
        max(row["baseline"]["median_seconds"], row["optimized"]["median_seconds"])
        for row in results
    )
    max_bytes = max(
        max(row["baseline"]["matrix_storage_bytes"], row["optimized"]["matrix_storage_bytes"])
        for row in results
    )
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<text x="28" y="36" font-size="23" font-family="Arial" font-weight="700">SG2 before / after: spectral solver and storage</text>',
        '<text x="28" y="65" font-size="13" font-family="Arial" fill="#555">Dense full-spectrum baseline vs shared CSR/eigsh path; QPU model software only</text>',
        '<rect x="28" y="82" width="13" height="13" fill="#466b9f"/><text x="48" y="94" font-size="12" font-family="Arial">Before: dense eigh</text>',
        '<rect x="205" y="82" width="13" height="13" fill="#d08a3c"/><text x="225" y="94" font-size="12" font-family="Arial">After: shared solver</text>',
    ]
    for i, row in enumerate(results):
        y = 120 + i * row_height
        parts.append(f'<text x="28" y="{y + 14}" font-size="16" font-family="Arial" font-weight="700">Level {row["level"]} · {row["modes"]} modes</text>')
        for j, (key, title, maximum) in enumerate((
            ("median_seconds", "Runtime (s)", max_time),
            ("matrix_storage_bytes", "Matrix storage (bytes)", max_bytes),
        )):
            base = row["baseline"][key]
            after = row["optimized"][key]
            top = y + 30 + j * 46
            parts.append(f'<text x="28" y="{top + 13}" font-size="11" font-family="Arial" fill="#555">{title}</text>')
            x0 = 210
            scale = 650 / maximum if maximum else 1
            parts.append(f'<rect x="{x0}" y="{top}" width="{base * scale:.2f}" height="14" rx="3" fill="#466b9f"/>')
            parts.append(f'<rect x="{x0}" y="{top + 18}" width="{after * scale:.2f}" height="14" rx="3" fill="#d08a3c"/>')
            label_x = min(x0 + max(base, after) * scale + 8, 875)
            parts.append(f'<text x="{label_x:.2f}" y="{top + 12}" font-size="11" font-family="Arial" fill="#333">{base:.4g}</text>')
            parts.append(f'<text x="{label_x:.2f}" y="{top + 30}" font-size="11" font-family="Arial" fill="#333">{after:.4g}</text>')
        parts.append(f'<text x="900" y="{y + 14}" font-size="12" font-family="Arial" fill="#333">speedup {row["observed_speedup"]:.2f}x</text>')
        parts.append(f'<line x1="28" y1="{y + 122}" x2="970" y2="{y + 122}" stroke="#dddddd"/>')
    parts.append('</svg>')
    path.write_text("\n".join(parts) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--levels", nargs="+", type=int, default=[4, 5])
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument("--output", type=Path, default=Path("results/arithion_qpu_integration_benchmark.json"))
    args = parser.parse_args()
    if args.repeats < 1:
        parser.error("--repeats must be positive")
    if not args.levels or any(level < 0 or level > 5 for level in args.levels):
        parser.error("--levels must be a non-empty list of levels from 0 through 5")

    structural_graph = build_sg_graph(max(1, min(args.levels)))
    engine_audit = run_arithion_sg2_audit(structural_graph, interval_digits=30)
    results = [_run_level(level, args.repeats) for level in args.levels]
    report = {
        "schema": "rft-qpu-arithion-integration-benchmark-v1",
        "scope": "finite SG2 ideal graph Hamiltonian; not a hardware benchmark",
        "environment": {
            "python": sys.version.split()[0],
            "numpy": np.__version__,
            "scipy": scipy.__version__,
            "platform": platform.platform(),
            "machine": platform.machine(),
        },
        "arithion": {
            "release": "v0.2.1",
            "commit": engine_audit["graph"]["engine_release_commit"],
            "audit": engine_audit,
        },
        "benchmark": {
            "repeats": args.repeats,
            "timing_statistic": "median and median absolute deviation; one warm-up excluded",
            "levels": results,
        },
        "interpretation": (
            "The exact Arithion checks validate finite graph/gauge structure. "
            "The numerical timing change comes from routing SG2 through the existing "
            "shared SciPy CSR/eigsh implementation above dimension 512. "
            "No physical-device performance or gate-fidelity claim is implied."
        ),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    svg_path = args.output.with_suffix(".svg")
    _write_svg(svg_path, results)
    print(json.dumps({
        "report": str(args.output),
        "figure": str(svg_path),
        "levels": [
            {
                "level": row["level"],
                "modes": row["modes"],
                "before_seconds": row["baseline"]["median_seconds"],
                "after_seconds": row["optimized"]["median_seconds"],
                "speedup": row["observed_speedup"],
                "matrix_storage_reduction": row["matrix_storage_reduction_factor"],
                "max_eigenvalue_error": row["equivalence"]["max_first_eight_eigenvalue_abs_error"],
                "accepted": row["equivalence"]["accepted"],
            }
            for row in results
        ],
    }, indent=2))


if __name__ == "__main__":
    main()
