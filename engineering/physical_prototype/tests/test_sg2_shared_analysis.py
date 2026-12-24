import numpy as np
import pytest

from rft_qpu.analysis import analyze_level
from rft_qpu.controls import analyze_control_family, best_local_control_site
from rft_qpu.graph import build_sg_graph
from rft_qpu.hamiltonian import graph_hamiltonian
from rft_qpu.sg3 import build_sg_simplex_graph


@pytest.mark.parametrize("level", range(6))
def test_sg2_and_dimension_two_simplex_graphs_have_matching_qpu_structure(level):
    graph = build_sg_graph(level)
    simplex = build_sg_simplex_graph(2, level)

    assert graph.n_vertices == simplex.n_vertices
    assert set(graph.edges) == set(simplex.edges)
    assert graph.degrees == simplex.degrees
    if level == 0:
        assert graph.faces == ()
    else:
        assert graph.faces == simplex.cells
        assert graph.flux_edges == tuple(
            tuple(sorted((cell[0], cell[1]))) for cell in simplex.cells
        )


def _legacy_dense_analysis(level):
    graph = build_sg_graph(level)
    hamiltonian = graph_hamiltonian(graph)
    values, vectors = np.linalg.eigh(hamiltonian)
    global_control = analyze_control_family(vectors, graph.n_vertices)
    local_control = best_local_control_site(graph, vectors)
    return values[:8], global_control, local_control


@pytest.mark.parametrize("level", (0, 1))
def test_shared_sg2_analysis_preserves_the_previous_dense_results(level):
    old_values, old_global, old_local = _legacy_dense_analysis(level)
    new = analyze_level(level)

    np.testing.assert_allclose(
        new["lowest_eigenvalues"], old_values, rtol=0, atol=2e-12
    )
    assert abs(new["leakage_gap_over_J"] - (old_values[2] - old_values[1])) < 2e-12
    assert abs(new["global_control"]["g_eff"] - old_global["g_eff"]) < 2e-12
    assert abs(new["best_local_control"]["g_eff"] - old_local["g_eff"]) < 2e-12
    assert new["best_local_control"]["vertex"] == old_local["vertex"]


def test_sg2_level_five_uses_sparse_solver_and_preserves_reference_observables():
    result = analyze_level(5)

    assert result["n_vertices"] == 366
    assert result["n_modes"] == 732
    assert result["hamiltonian_format"] == "csr"
    assert result["eigensolver"] == "scipy.sparse.linalg.eigsh"
    assert result["hamiltonian_nnz"] < result["hamiltonian_dimension"] ** 2
    assert result["hamiltonian_storage_bytes"] < result["dense_hamiltonian_storage_bytes"]
    assert abs(result["leakage_gap_over_J"] - 0.002986) < 2e-6
    assert abs(result["best_local_control"]["g_eff"] - 0.015085) < 2e-6
    assert result["max_low_eigenpair_residual"] < 1e-10
    assert result["low_eigenvector_orthogonality_error_fro"] < 1e-10
    assert result["time_reversal_error_fro"] < 1e-10
