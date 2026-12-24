import pytest

pytest.importorskip("arithion")

from rft_qpu.arithion_bridge import (
    ARITHION_RELEASE_COMMIT,
    audit_exact_connection_with_arithion,
    audit_graph_with_arithion,
    enclose_pi_over_two_link_with_arithion,
)
from rft_qpu.graph import build_sg_graph
from rft_qpu.sg3 import build_sg_simplex_graph


@pytest.mark.parametrize("level", range(6))
def test_arithion_graph_audit_preserves_sg2_structure(level):
    graph = build_sg_graph(level)
    simplex = build_sg_simplex_graph(2, level)

    assert set(graph.edges) == set(simplex.edges)
    assert graph.degrees == simplex.degrees
    if level == 0:
        # The SG2 API intentionally has no designated face list at level zero.
        assert graph.faces == ()
    else:
        assert graph.faces == simplex.cells

    audit = audit_graph_with_arithion(graph)
    assert audit["engine_release_commit"] == ARITHION_RELEASE_COMMIT
    assert audit["vertices"] == graph.n_vertices
    assert audit["edges"] == graph.n_edges
    assert audit["degree_sequence_matches"]
    assert audit["canonical_edge_order_matches"]
    assert audit["laplacian_symmetric"]
    assert audit["laplacian_row_sums_zero"]
    assert audit["laplacian_trace"] == 2 * graph.n_edges


def test_arithion_exact_su2_connection_checks_noncommutation_and_gauge_covariance():
    audit = audit_exact_connection_with_arithion(build_sg_graph(1))

    assert audit["exact_xy_noncommutation"]
    assert audit["closed_face_path_gauge_covariance"]
    assert audit["connection_edges"] == 9
    assert audit["active_noncommuting_links"] == 3
    assert audit["rational_half_angle_cos"] == "3/5"
    assert audit["rational_half_angle_sin"] == "4/5"
    assert audit["not_the_default_pi_over_two_link"]


def test_arithion_interval_encloses_default_pi_over_two_link_without_float_coercion():
    audit = enclose_pi_over_two_link_with_arithion(digits=30)

    assert audit["quantity"] == "sqrt(2)/2"
    assert audit["digits"] == 30
    assert audit["squared_two_component_norm_contains_one"]
    assert not audit["exact_q_i_representation_claimed"]
