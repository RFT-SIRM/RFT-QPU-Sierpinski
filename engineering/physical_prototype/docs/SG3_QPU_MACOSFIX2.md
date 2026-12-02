# SG3-QPU macOS numerical portability correction — package 2

This package is a refreshed delivery of the additive SG3-QPU extension for the
RFT-QPU-Sierpinski repository. It is based on `main` commit
`8817ee68769a8bfd56ec5af2be20d928a5cb30bf`.

## Exact correction scope

The SG3 numerical core uses no dense `ndarray @ ndarray` or `ndarray @ vector`
operations in its computation path. Dense contractions are routed through
`numpy.einsum` (`_dense_matmul`, `_dense_matvec`); sparse Hamiltonian-vector
products use CSR `.dot`; Cartesian embedding uses bounded elementwise
broadcasting; and the two-cell projected interaction uses `_dense_matmul`.

The Kramers-pair repair constructs the second state using the antiunitary
spin-1/2 time-reversal operator, orthogonalizes later pairs against previous
pairs, and computes separate Rayleigh quotients. This prevents the complex
ARPACK Ritz basis from supplying a non-orthogonal basis to projected controls.

## Validation performed for this package

Command:

```bash
PYTHONPATH=engineering/physical_prototype/src python -m pytest -q -W error::RuntimeWarning engineering/physical_prototype/tests/test_sg3_qpu.py
```

Result in the package build environment: **16 passed**. The build environment
used NumPy 2.3.5 and SciPy 1.17.0. The recipient's Mac must run the same command
locally; this package does not claim that every Apple Accelerate/BLAS build has
been independently tested.

This is a numerical-model portability correction. It does not change the SG3
mathematical graph, edge-orientation convention, Hamiltonian, hardware mapping,
or Stage 11B source files.
