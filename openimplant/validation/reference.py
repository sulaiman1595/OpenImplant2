"""Run the untouched reference engine (lunasrim.trim.TrimEngine) and collect
its tallies in the layout of openimplant.engine.Result, per unit of `unit`
ions, so that both engines can be compared with the same code.

The reference engine is driven through its own run_ion(); nothing in it is
modified.  Its file writer is not used: the tallies are read from the
engine's arrays at full precision.
"""
import time
import numpy as np

from lunasrim.trim import TrimEngine
from lunasrim.trimin import TrimInput

from ..engine import Target, Result
from ..kernels import trim_kernel as K


def _snapshot(eng, tg):
    """tallies of the reference engine -> (T[rows,100], S[NS], SP[2,nel+1]), cumulative"""
    tal = eng.tal
    nel = tg.nel
    n1 = nel + 1
    inv = float(eng.invbinw)
    T = np.zeros((tg.nrows, 100))

    def arr2(a, nrow):               # VBArray (1..nrow, 1..100), first index fastest
        return np.array(a.data, dtype=np.float64).reshape(100, nrow).T

    io = arr2(tal.d964, 2)
    ph = arr2(tal.d970, 2)
    T[K.T_IONIZ_ION] = io[0]
    T[K.T_IONIZ_REC] = io[1]
    T[K.T_PHON_ION] = ph[0]
    T[K.T_PHON_REC] = ph[1]
    T[K.T_NOVAC] = np.array(tal.d96c.data, dtype=np.float64)
    e2r = K.T_FIRST
    T[e2r:e2r + n1] = arr2(tal.d95c, n1)
    T[e2r + n1:e2r + 2 * n1] = arr2(tal.d9a0, n1)
    T[e2r + 2 * n1:e2r + 3 * n1] = arr2(tal.d98c, n1)
    T /= inv
    S = np.zeros(K.NS)
    S[K.S_VAC] = float(tal.g244) / inv
    S[K.S_DISP] = float(tal.g61c) / inv
    S[K.S_INTER] = float(tal.g1c4) / inv
    S[K.S_REPL] = float(tal.g1d8) / inv
    S[K.S_SPUT] = float(tal.g230)
    S[K.S_NBACK] = tal.n_back
    S[K.S_NTRANS] = tal.n_trans
    S[K.S_X] = tal.g280
    S[K.S_X2] = tal.g288
    S[K.S_X3] = tal.g290
    S[K.S_X4] = tal.g298
    S[K.S_AY] = tal.g2c0
    S[K.S_Y2] = tal.g2c8
    S[K.S_R] = tal.g2d0
    S[K.S_R2] = tal.g2d8
    SP = np.zeros((2, n1))
    SP[0] = np.array(tal.d994.data, dtype=np.float64)
    SP[1] = np.array(tal.d968.data, dtype=np.float64)
    return T, S, SP


def run_reference(ti, n_ions=None, unit=64, max_seconds=None):
    """-> Result with one 'chunk' per `unit` ions (the last unit may be short).
    If max_seconds is given the run stops at the first unit boundary after
    that time (the number of ions actually run is in Result.n_ions)."""
    if isinstance(ti, str):
        ti = TrimInput.read(ti)
    tg = Target(ti)
    eng = TrimEngine(ti)
    n = int(ti.number_ions if n_ions is None else n_ions)
    FIN = np.zeros((n, 5))
    Ts, Ss, SPs = [], [], []
    pT, pS, pSP = _snapshot(eng, tg)
    eb = et = 0.0
    code = {'S': 0, 'B': 1, 'T': 2}
    t0 = time.perf_counter()
    done = 0
    for i in range(n):
        st = eng.run_ion()
        f = code[eng.fate]
        FIN[i] = (float(st.x), float(st.y), float(st.z), float(st.e), f)
        if f == 1:
            eb += float(st.e)
        elif f == 2:
            et += float(st.e)
        done = i + 1
        if done % unit == 0 or done == n:
            T, S, SP = _snapshot(eng, tg)
            S[K.S_EBACK] = eb
            S[K.S_ETRANS] = et
            nu = unit if done % unit == 0 else done % unit
            dS = S - pS
            dS[K.S_NSTOP] = nu - dS[K.S_NBACK] - dS[K.S_NTRANS]
            Ts.append(T - pT)
            Ss.append(dS)
            SPs.append(SP - pSP)
            pT, pS, pSP = T, S, SP
            if max_seconds is not None and time.perf_counter() - t0 > max_seconds:
                break
    dt = time.perf_counter() - t0
    return Result(tg, done, unit, np.array(Ts), np.array(Ss), np.array(SPs), FIN[:done], dt, 1)


def save(res, path, **meta):
    np.savez_compressed(path, T=res.T, S=res.S, SP=res.SP, FIN=res.FIN, n_ions=res.n_ions,
                        chunk=res.chunk, seconds=res.seconds, threads=res.threads, **meta)


def load(path, ti):
    if isinstance(ti, str):
        ti = TrimInput.read(ti)
    d = np.load(path)
    return Result(Target(ti), int(d['n_ions']), int(d['chunk']), d['T'], d['S'], d['SP'], d['FIN'],
                  float(d['seconds']), int(d['threads']))
