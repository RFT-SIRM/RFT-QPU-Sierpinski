"""Dense contractions that avoid vendor BLAS matrix multiplication."""
from __future__ import annotations

import numpy as np


def dense_matmul(left: np.ndarray, right: np.ndarray) -> np.ndarray:
    """Return the two-dimensional matrix product using NumPy einsum."""
    return np.einsum("ik,kj->ij", left, right, optimize=False)


def project_operator(basis: np.ndarray, operator: np.ndarray) -> np.ndarray:
    """Return basis.conj().T @ operator @ basis."""
    return np.einsum(
        "ia,ij,jb->ab", basis.conj(), operator, basis, optimize=False
    )


def basis_overlap(left: np.ndarray, right: np.ndarray) -> np.ndarray:
    """Return left.conj().T @ right."""
    return np.einsum(
        "ia,ib->ab", left.conj(), right, optimize=False
    )


def spectral_reconstruction(
    eigenvectors: np.ndarray, diagonal: np.ndarray
) -> np.ndarray:
    """Return V @ diag(diagonal) @ V.conj().T."""
    return np.einsum(
        "ik,k,jk->ij",
        eigenvectors,
        diagonal,
        eigenvectors.conj(),
        optimize=False,
    )


def trace_product(left: np.ndarray, right: np.ndarray) -> complex:
    """Return trace(left @ right)."""
    return np.einsum("ij,ji->", left, right, optimize=False)
