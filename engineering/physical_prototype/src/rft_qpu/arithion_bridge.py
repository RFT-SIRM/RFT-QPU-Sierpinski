"""Optional exact structural audit against the pinned Arithion M5 libraries.

This module is deliberately imported only by the audit/tests. Arithion is an
optional development dependency and does not enter the QPU runtime path.
"""
from __future__ import annotations

from fractions import Fraction
from math import isqrt

from .graph import SGGraph

ARITHION_RELEASE_COMMIT = "57f6454d4caecd32f795beae703561c881d8bdf8"


def _engine_types():
    try:
        from arithion.domains.gaussian import GaussianRational
        from arithion.gauge import GaugeConnection, SU2Element
        from arithion.geometry import FiniteGraph
        from arithion.numerics import RationalInterval
    except ImportError as exc:
        raise RuntimeError(
            "Install the physical-prototype engine-audit extra to use Arithion checks."
        ) from exc
    return FiniteGraph, GaussianRational, SU2Element, GaugeConnection, RationalInterval


def _vertex_labels(graph: SGGraph) -> tuple[str, ...]:
    return tuple(f"v{index:04d}" for index in range(graph.n_vertices))


def to_arithion_graph(graph: SGGraph):
    """Convert the indexed QPU graph without changing vertex or edge identity."""
    FiniteGraph, _, _, _, _ = _engine_types()
    labels = _vertex_labels(graph)
    edges = tuple((labels[left], labels[right]) for left, right in graph.edges)
    return FiniteGraph(labels, edges)


def audit_graph_with_arithion(graph: SGGraph) -> dict:
    """Check order, degrees, and the exact integer D-A Laplacian."""
    engine_graph = to_arithion_graph(graph)
    labels = _vertex_labels(graph)
    rank = {label: index for index, label in enumerate(labels)}
    engine_edges = tuple(
        (rank[left], rank[right]) for left, right in engine_graph.edges
    )
    expected_edges = tuple(sorted(tuple(sorted(edge)) for edge in graph.edges))
    if engine_edges != expected_edges:
        raise ArithmeticError("Arithion changed the canonical SG2 edge ordering")

    degrees = tuple(engine_graph.degree(label) for label in labels)
    if degrees != graph.degrees:
        raise ArithmeticError("Arithion and QPU degree sequences disagree")

    laplacian = engine_graph.laplacian()
    size = len(labels)
    row_sums = tuple(sum(laplacian.data[i]) for i in range(size))
    if any(value != 0 for value in row_sums):
        raise ArithmeticError("exact graph Laplacian does not annihilate constants")
    if any(
        laplacian.data[i][j] != laplacian.data[j][i]
        for i in range(size) for j in range(size)
    ):
        raise ArithmeticError("exact graph Laplacian is not symmetric")
    trace = sum(laplacian.data[i][i] for i in range(size))
    if trace != 2 * len(engine_graph.edges):
        raise ArithmeticError("exact graph Laplacian trace does not equal 2|E|")

    return {
        "engine_release_commit": ARITHION_RELEASE_COMMIT,
        "vertices": len(engine_graph.vertices),
        "edges": len(engine_graph.edges),
        "faces": graph.n_faces,
        "degree_sequence_matches": True,
        "canonical_edge_order_matches": True,
        "laplacian_symmetric": True,
        "laplacian_row_sums_zero": True,
        "laplacian_trace": trace,
    }


def exact_pythagorean_su2_rotations():
    """Return exact X/Y/Z links with cos(theta/2)=3/5, sin(theta/2)=4/5.

    This rational test point is intentionally distinct from the QPU default
    theta=pi/2, whose coefficients contain sqrt(2)/2 and are not in Q(i).
    """
    _, GaussianRational, SU2Element, _, _ = _engine_types()
    c = Fraction(3, 5)
    s = Fraction(4, 5)
    return {
        "X": SU2Element.from_parameters(GaussianRational(c), GaussianRational(0, -s)),
        "Y": SU2Element.from_parameters(GaussianRational(c), GaussianRational(-s)),
        "Z": SU2Element.from_parameters(GaussianRational(c, -s), GaussianRational(0)),
    }


def audit_exact_connection_with_arithion(graph: SGGraph) -> dict:
    """Check exact SU(2) links, non-commutation, and path gauge covariance."""
    if graph.n_faces == 0:
        raise ValueError("an exact non-Abelian connection audit requires level >= 1")

    _, _, SU2Element, GaugeConnection, _ = _engine_types()
    labels = _vertex_labels(graph)
    engine_graph = to_arithion_graph(graph)
    rotations = exact_pythagorean_su2_rotations()
    identity = SU2Element.identity()

    assigned: dict[tuple[int, int], str] = {}
    for face_index, face in enumerate(graph.faces):
        edge = tuple(sorted((face[0], face[1])))
        if edge in assigned:
            raise ArithmeticError("QPU face-to-flux-edge assignment is not injective")
        assigned[edge] = ("X", "Y", "Z")[face_index % 3]

    links = {}
    for left, right in graph.edges:
        axis = assigned.get((left, right))
        links[(labels[left], labels[right])] = (
            identity if axis is None else rotations[axis]
        )
    connection = GaugeConnection(engine_graph, links)

    if rotations["X"] @ rotations["Y"] == rotations["Y"] @ rotations["X"]:
        raise ArithmeticError("exact X and Y transports unexpectedly commute")

    gauges = {
        label: rotations[("X", "Y", "Z")[index % 3]] for index, label in enumerate(labels)
    }
    first_face = graph.faces[0]
    path = tuple(labels[index] for index in first_face) + (labels[first_face[0]],)
    if not connection.holonomy_is_gauge_covariant(path, gauges):
        raise ArithmeticError("exact path holonomy failed gauge covariance")

    return {
        "engine_release_commit": ARITHION_RELEASE_COMMIT,
        "connection_edges": len(connection.links),
        "active_noncommuting_links": graph.n_faces,
        "exact_xy_noncommutation": True,
        "closed_face_path_gauge_covariance": True,
        "rational_half_angle_cos": "3/5",
        "rational_half_angle_sin": "4/5",
        "not_the_default_pi_over_two_link": True,
    }


def enclose_pi_over_two_link_with_arithion(digits: int = 24) -> dict:
    """Enclose sqrt(2)/2 exactly; no float is passed into Arithion."""
    _, _, _, _, RationalInterval = _engine_types()
    if isinstance(digits, bool) or not isinstance(digits, int) or not 1 <= digits <= 100:
        raise ValueError("digits must be an integer between 1 and 100")

    scale = 10**digits
    floor_root = isqrt(2 * scale * scale)
    if not (
        floor_root * floor_root <= 2 * scale * scale
        < (floor_root + 1) * (floor_root + 1)
    ):
        raise ArithmeticError("integer square-root enclosure check failed")

    enclosure = RationalInterval(
        Fraction(floor_root, 2 * scale),
        Fraction(floor_root + 1, 2 * scale),
    )
    squared_norm = enclosure * enclosure + enclosure * enclosure
    if not squared_norm.contains(Fraction(1)):
        raise ArithmeticError("rational interval does not enclose the pi/2 SU(2) norm")

    return {
        "engine_release_commit": ARITHION_RELEASE_COMMIT,
        "quantity": "sqrt(2)/2",
        "digits": digits,
        "lower": f"{enclosure.lower.numerator}/{enclosure.lower.denominator}",
        "upper": f"{enclosure.upper.numerator}/{enclosure.upper.denominator}",
        "width": f"{enclosure.width.numerator}/{enclosure.width.denominator}",
        "squared_two_component_norm_contains_one": True,
        "exact_q_i_representation_claimed": False,
    }


def run_arithion_sg2_audit(graph: SGGraph, *, interval_digits: int = 24) -> dict:
    """Run the exact graph, rational-connection, and irrational-link audits."""
    return {
        "graph": audit_graph_with_arithion(graph),
        "exact_rational_connection": audit_exact_connection_with_arithion(graph),
        "pi_over_two_interval": enclose_pi_over_two_link_with_arithion(interval_digits),
    }
