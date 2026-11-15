"""Phase 1 tests (pytest).  The reference is the untouched lunasrim engine."""
import glob
import os

import numpy as np
import pytest

import openimplant as oi
from openimplant import rng
from openimplant.kernels import trim_kernel as K
from openimplant.validation.reference import run_reference
from lunasrim.rng import TrimRandom
from lunasrim.trimin import TrimInput

ROOT = os.path.join(os.path.dirname(__file__), '..', '..')
REF_INPUTS = sorted(glob.glob(os.path.join(ROOT, 'third_party', 'LunaSRIM-main', 'tests', 'reference',
                                           '*', 'TRIM.IN')))


def test_rng_same_sequence_as_reference():
    r = TrimRandom(0, 0)
    rs = np.array(rng.default_seeds(0, 0), np.int64)
    for _ in range(20000):
        assert K.rnd(rs) == r.random()


def test_rng_jump_equals_stepping():
    s1, s2 = rng.default_seeds(0, 0)
    rs = np.array([s1, s2], np.int64)
    n = 12345
    for _ in range(n):
        K.rnd(rs)
    assert (int(rs[0]), int(rs[1])) == ((s1 * pow(rng.A1, n, rng.M1)) % rng.M1,
                                         (s2 * pow(rng.A2, n, rng.M2)) % rng.M2)


@pytest.mark.parametrize('path', REF_INPUTS, ids=[os.path.basename(os.path.dirname(p)) for p in REF_INPUTS])
def test_sequential_mode_reproduces_reference(path):
    """same random numbers -> same ions, one by one"""
    ti = TrimInput.read(path)
    ti.file_exyz = 0          # EXYZ output (which draws random numbers in TRIM) is not ported
    n = min(int(ti.number_ions), 40)
    ref = run_reference(ti, n)
    r = oi.simulate(ti, n_ions=n, sequential=True)
    assert np.array_equal(ref.FIN[:, 4], r.FIN[:, 4])
    scale = 1 + np.abs(ref.FIN[:, :3]).max(axis=1)
    assert (np.abs(ref.FIN[:, :3] - r.FIN[:, :3]).max(axis=1) < 1e-3 * scale).all()
    Sr, Sf = ref.S.sum(0), r.S.sum(0)
    for k in (K.S_NBACK, K.S_NTRANS):
        assert Sr[k] == Sf[k]
    for k in (K.S_VAC, K.S_DISP, K.S_REPL, K.S_SPUT):
        assert abs(Sr[k] - Sf[k]) <= 0.02 * max(abs(Sr[k]), 50)


def test_parallel_result_independent_of_threads():
    import numba
    ti = TrimInput.read(os.path.join(ROOT, 'third_party', 'LunaSRIM-main', 'tests', 'reference',
                                     'ArSiFC', 'TRIM.IN'))
    a = oi.simulate(ti, n_ions=300, threads=1, chunk=32)
    b = oi.simulate(ti, n_ions=300, threads=numba.config.NUMBA_NUM_THREADS, chunk=32)
    assert np.array_equal(a.T, b.T) and np.array_equal(a.S, b.S) and np.array_equal(a.FIN, b.FIN)


def test_first_ion_of_parallel_mode_is_trims_first_ion():
    ti = TrimInput.read(os.path.join(ROOT, 'third_party', 'LunaSRIM-main', 'tests', 'reference',
                                     'ArSi', 'TRIM.IN'))
    a = oi.simulate(ti, n_ions=1, sequential=True)
    b = oi.simulate(ti, n_ions=64, chunk=64)
    assert np.array_equal(a.FIN[0], b.FIN[0])


def test_types_4_to_8_refused():
    ti = TrimInput.read(REF_INPUTS[0])
    ti.cascade = 5
    with pytest.raises(NotImplementedError):
        oi.simulate(ti, n_ions=1)
