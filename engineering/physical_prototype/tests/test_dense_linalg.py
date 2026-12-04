import numpy as np

from rft_qpu.dense_linalg import (
    basis_overlap,
    dense_matmul,
    project_operator,
    spectral_reconstruction,
    trace_product,
)


def test_dense_matmul_matches_explicit_index_sum():
    left = np.array([[1 + 2j, 3], [4, 5 - 1j]])
    right = np.array([[2, 1j], [3 - 2j, 4]])
    expected = np.zeros((2, 2), dtype=np.complex128)
    for i in range(2):
        for j in range(2):
            for k in range(2):
                expected[i, j] += left[i, k] * right[k, j]
    np.testing.assert_allclose(dense_matmul(left, right), expected, atol=1e-14)


def test_project_operator_matches_explicit_index_sum():
    rng = np.random.default_rng(20261204)
    basis = rng.normal(size=(5, 2)) + 1j * rng.normal(size=(5, 2))
    raw = rng.normal(size=(5, 5)) + 1j * rng.normal(size=(5, 5))
    operator = raw + raw.conj().T
    expected = np.zeros((2, 2), dtype=np.complex128)
    for a in range(2):
        for b in range(2):
            for i in range(5):
                for j in range(5):
                    expected[a, b] += (
                        basis[i, a].conjugate() * operator[i, j] * basis[j, b]
                    )
    np.testing.assert_allclose(
        project_operator(basis, operator), expected, atol=1e-13
    )


def test_basis_overlap_matches_explicit_index_sum():
    rng = np.random.default_rng(20261205)
    left = rng.normal(size=(6, 3)) + 1j * rng.normal(size=(6, 3))
    right = rng.normal(size=(6, 2)) + 1j * rng.normal(size=(6, 2))
    expected = np.zeros((3, 2), dtype=np.complex128)
    for a in range(3):
        for b in range(2):
            for i in range(6):
                expected[a, b] += left[i, a].conjugate() * right[i, b]
    np.testing.assert_allclose(
        basis_overlap(left, right), expected, atol=1e-13
    )


def test_spectral_reconstruction_matches_explicit_index_sum():
    rng = np.random.default_rng(20261206)
    vectors = rng.normal(size=(5, 5)) + 1j * rng.normal(size=(5, 5))
    diagonal = rng.normal(size=5) + 1j * rng.normal(size=5)
    expected = np.zeros((5, 5), dtype=np.complex128)
    for i in range(5):
        for j in range(5):
            for k in range(5):
                expected[i, j] += (
                    vectors[i, k] * diagonal[k] * vectors[j, k].conjugate()
                )
    np.testing.assert_allclose(
        spectral_reconstruction(vectors, diagonal), expected, atol=1e-13
    )


def test_trace_product_matches_explicit_index_sum():
    rng = np.random.default_rng(20261207)
    left = rng.normal(size=(4, 4)) + 1j * rng.normal(size=(4, 4))
    right = rng.normal(size=(4, 4)) + 1j * rng.normal(size=(4, 4))
    expected = sum(
        left[i, j] * right[j, i]
        for i in range(4)
        for j in range(4)
    )
    np.testing.assert_allclose(trace_product(left, right), expected, atol=1e-13)
