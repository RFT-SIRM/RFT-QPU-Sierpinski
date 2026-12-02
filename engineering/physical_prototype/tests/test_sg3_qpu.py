import numpy as np

from rft_qpu.sg3 import (
    AXIS_NAMES,
    analyze_level,
    analyze_two_cell_interaction,
    audit_floquet_collisions,
    build_sg_simplex_graph,
    coupler_rows,
    edge_transports,
    expected_counts,
    graph_hamiltonian,
    su2_rotation,
    time_reversal_error,
    _dense_matmul,
)


def test_sg_simplex_closed_form_counts_through_level_four():
    for level in range(5):
        g = build_sg_simplex_graph(3, level)
        assert (g.n_vertices, g.n_edges, g.n_cells) == expected_counts(3, level)
    assert expected_counts(3, 1) == (10, 24, 4)
    assert expected_counts(3, 2) == (34, 96, 16)
    assert expected_counts(3, 3) == (130, 384, 64)
    assert expected_counts(3, 4) == (514, 1536, 256)


def test_sg3_level_one_geometry_and_cell_edge_assignment():
    g = build_sg_simplex_graph(3, 1)
    assert g.cells == (
        (0, 1, 2, 3),
        (1, 4, 5, 6),
        (2, 5, 7, 8),
        (3, 6, 8, 9),
    )
    assert [AXIS_NAMES[i % 3] for i in range(g.n_cells)] == ["X", "Y", "Z", "X"]
    xyz = g.cartesian_vertices()
    lengths = [np.linalg.norm(xyz[a] - xyz[b]) for a, b in g.edges]
    assert np.allclose(lengths, 0.5, atol=1e-12)
    assert sorted(g.degrees).count(3) == 4
    assert sorted(g.degrees).count(6) == 6


def test_existing_sg2_baseline_is_reproduced_before_accepting_sg3():
    r = analyze_level(2, 1, run_gauge_check=True)
    assert r["graph_sites"] == 6
    assert r["graph_edges"] == 9
    assert r["transmon_modes"] == 12
    assert r["effective_exchange_channels"] == 22
    assert abs(r["leakage_gap_over_J"] - 1.3937126930868375) < 2e-12
    assert abs(r["best_local_control"]["g_eff"] - 0.17704330851507563) < 2e-12
    assert r["best_local_control"]["vertex"] == 5
    assert r["global_control"]["rank"] == 3
    assert r["gauge_covariance_error_fro"] < 1e-10


def test_sg3_level_one_spectrum_kramers_pair_and_controls():
    r = analyze_level(3, 1, run_gauge_check=True)
    assert (r["graph_sites"], r["graph_edges"], r["elementary_cells"]) == (10, 24, 4)
    assert r["transmon_modes"] == 20
    assert r["effective_exchange_channels"] == 54
    assert abs(r["leakage_gap_over_J"] - 2.082550082144489) < 2e-12
    assert r["kramers_doublet_splitting_over_J"] < 1e-12
    assert r["global_control"]["rank"] == 3
    assert r["best_local_control"]["rank"] == 3
    assert r["best_local_control"]["vertex"] == 9
    assert abs(r["best_local_control"]["g_eff"] - 0.10872129179921448) < 2e-12
    assert r["time_reversal_error_fro"] < 1e-12
    assert r["gauge_covariance_error_fro"] < 1e-10
    assert r["max_low_eigenpair_residual"] < 1e-11


def test_sg3_active_link_matrices_are_su2_and_noncommuting():
    g = build_sg_simplex_graph(3, 1)
    links = edge_transports(g)
    active = [(u, ci, axis) for u, ci, axis in links.values() if ci is not None]
    assert len(active) == 4
    assert [AXIS_NAMES[a] for _, _, a in active] == ["X", "Y", "Z", "X"]
    for u, _, _ in active:
        assert np.allclose(_dense_matmul(u.conj().T, u), np.eye(2), atol=1e-14)
        assert abs(np.linalg.det(u) - 1) < 1e-14
    ux, uy, uz = (su2_rotation(i, np.pi / 2) for i in range(3))
    assert np.linalg.norm(_dense_matmul(ux, uy) - _dense_matmul(uy, ux)) > 1.4
    assert np.linalg.norm(_dense_matmul(uy, uz) - _dense_matmul(uz, uy)) > 1.4
    assert np.linalg.norm(_dense_matmul(uz, ux) - _dense_matmul(ux, uz)) > 1.4


def test_sg3_graph_hamiltonian_is_hermitian():
    H = graph_hamiltonian(build_sg_simplex_graph(3, 1))
    assert H.shape == (20, 20)
    assert np.allclose(H, H.conj().T, atol=1e-13)


def test_sg3_exchange_channel_and_collision_screen_counts():
    g3 = build_sg_simplex_graph(3, 1)
    rows3 = coupler_rows(g3)
    assert len(rows3) == 54
    axes = {a: sum(r["axis"] == a for r in rows3) for a in ("identity", "X", "Y", "Z")}
    assert axes == {"identity": 40, "X": 8, "Y": 4, "Z": 2}
    audit3 = audit_floquet_collisions(rows3)
    assert audit3["summary"]["primary_component_warning_count"] == 2156
    assert audit3["summary"]["all_component_warning_count"] == 16580

    # Cross-check the ported first-order audit against the current SG2 v0.4-rc1 baseline.
    g2 = build_sg_simplex_graph(2, 1)
    rows2 = coupler_rows(g2, frame_offsets_MHz=(0.0, 350.0, 270.0, 465.0, 515.0, 655.0))
    audit2 = audit_floquet_collisions(rows2)
    assert len(rows2) == 22
    assert audit2["summary"]["primary_component_warning_count"] == 73
    assert audit2["summary"]["all_component_warning_count"] == 653


def test_sg3_two_cell_projection_matches_expected_static_result():
    r = analyze_two_cell_interaction(3, 1)
    assert r["n_transmons_per_cell"] == 20
    assert r["n_transmons_two_cell"] == 40
    assert r["anchor_vertex"] == 9
    assert abs(r["effective_interaction_coefficient_over_chi"] - 0.0029550798226224855) < 2e-12
    assert abs(r["ideal_maximally_entangling_time_us"] - 4.23000417934798) < 2e-9
    assert abs(r["legacy_repository_formula_time_us"] - 16.920016717391917) < 2e-9
    eig = r["projected_interaction_eigenvalues_at_chi_over_J_1"]
    assert eig[0] < 0 < eig[-1]
    assert r["chi_sweep"][-1]["gap_after_logical_quartet_over_J"] > 2.0


def test_sg2_two_cell_result_is_reproduced():
    r = analyze_two_cell_interaction(2, 1)
    assert r["n_transmons_two_cell"] == 24
    assert abs(r["effective_interaction_coefficient_over_chi"] - 0.007836083272491063) < 2e-12
    assert abs(r["ideal_maximally_entangling_time_us"] - 1.5951846815974806) < 2e-9
    assert abs(r["legacy_repository_formula_time_us"] - 6.3807387263899225) < 2e-9


def test_two_cell_dense_projection_refuses_unbounded_dense_product_matrix():
    import pytest
    with pytest.raises(ValueError, match="product dimension <= 1200"):
        analyze_two_cell_interaction(3, 2)


def test_canonical_zz_time_produces_maximal_entanglement_and_legacy_time_does_not():
    import math

    r = analyze_two_cell_interaction(3, 1)
    scale = r["effective_interaction_coefficient_over_chi"]
    f_hz = r["chi_over_2pi_MHz_assumption"] * 1e6

    def concurrence_at(time_us):
        phase = 2 * math.pi * f_hz * scale * time_us * 1e-6
        # Exp(-i phase Z tensor Z)|++>; concurrence = |sin(2 phase)|.
        return abs(math.sin(2 * phase))

    assert abs(concurrence_at(r["ideal_maximally_entangling_time_us"]) - 1.0) < 1e-12
    assert concurrence_at(r["legacy_repository_formula_time_us"]) < 1e-12


def test_sparse_hamiltonian_matches_dense_and_preserves_time_reversal():
    g = build_sg_simplex_graph(3, 1)
    dense = graph_hamiltonian(g, sparse=False)
    sparse = graph_hamiltonian(g, sparse=True)
    assert np.allclose(sparse.toarray(), dense, atol=1e-13)
    assert time_reversal_error(sparse, g.n_vertices) < 1e-12


def test_sg2_deeper_levels_use_the_existing_qpu_index_orientation_regression():
    # Rounded reference values from the current QPU architecture/scale tables.
    refs = {
        1: (1.3937126930868375, 0.17704330851507563),
        2: (0.397335, 0.079709),
        3: (0.088608, 0.034749),
        4: (0.015864, 0.017990),
        5: (0.002986, 0.015085),
    }
    for level, (gap_ref, control_ref) in refs.items():
        r = analyze_level(2, level)
        tolerance = 2e-12 if level == 1 else 2e-6
        assert abs(r["leakage_gap_over_J"] - gap_ref) < tolerance
        assert abs(r["best_local_control"]["g_eff"] - control_ref) < tolerance


def test_qpu_index_orientation_does_not_adjoint_reversed_cell_tuple():
    graph = build_sg_simplex_graph(3, 2)
    reversed_cells = [(i, c) for i, c in enumerate(graph.cells) if c[0] > c[1]]
    assert reversed_cells
    cell_index, cell = reversed_cells[0]
    edge = tuple(sorted(cell[:2]))
    stored, stored_cell_index, axis = edge_transports(graph)[edge]
    assert stored_cell_index == cell_index
    assert axis == cell_index % 3
    assert np.allclose(stored, su2_rotation(axis, np.pi / 2), atol=1e-14)


def test_kramers_pair_reconstruction_removes_nonorthogonal_complex_arnoldi_basis():
    from rft_qpu.sg3 import _orthonormalize_kramers_pairs, _time_reverse_vector, _dense_matmul

    graph = build_sg_simplex_graph(3, 1)
    H = graph_hamiltonian(graph, sparse=False)
    vals, vecs = np.linalg.eigh(H)
    v = vecs[:, 0]
    tv = _time_reverse_vector(v)
    mixed = (v + (0.015 + 0.007j) * tv) / np.linalg.norm(v + (0.015 + 0.007j) * tv)
    raw = np.column_stack((mixed, tv))
    repaired_vals, repaired = _orthonormalize_kramers_pairs(H, vals[:2], raw)
    assert abs(np.vdot(repaired[:, 0], repaired[:, 1])) < 1e-13
    assert np.linalg.norm(_dense_matmul(repaired.conj().T, repaired) - np.eye(2)) < 1e-13
    H_repaired = np.column_stack([H.dot(repaired[:, j]) for j in range(repaired.shape[1])])
    assert np.max(np.linalg.norm(H_repaired - repaired * repaired_vals, axis=0)) < 1e-12
    assert abs(repaired_vals[1] - repaired_vals[0]) < 1e-12


def test_sg3_levels_one_through_five_spectral_regression():
    refs = {
        1: (2.082550082144489, 0.10872129179921448),
        2: (0.5210315907607547, 0.036536034199579404),
        3: (0.10047338997541522, 0.011665702433385801),
        4: (0.016785072334502993, 0.004222905047914734),
        5: (0.0030276185002836575, 0.001909190123914),
    }
    for level, (gap_ref, control_ref) in refs.items():
        r = analyze_level(3, level)
        assert abs(r["leakage_gap_over_J"] - gap_ref) < 2e-10
        assert abs(r["best_local_control"]["g_eff"] - control_ref) < 2e-9
        assert r["global_control"]["rank"] == 3
        assert r["best_local_control"]["rank"] == 3
        assert r["max_low_eigenpair_residual"] < 1e-10
        assert r["low_eigenvector_orthogonality_error_fro"] < 1e-10
