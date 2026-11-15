"""Fast TRIM kernel (numba).

A line-by-line port of the transport loop of lunasrim 1.0.0
(third_party/LunaSRIM-main/lunasrim/trim.py, class TrimEngine), which is
itself a verified port of TRIM.exe (SRIM-2013).  Nothing here is new
physics: every formula and every constant is the one in that file; the
function each block was ported from is named in its comment.

Deliberate differences from the reference (listed in PROVENANCE.md):
  * all arithmetic is IEEE float64 (the reference emulates VB Single /
    Variant types and x87 extended precision);
  * the energy grid powers eg**k are tabulated instead of recomputed;
  * tallies are accumulated un-normalised (eV or counts per depth bin);
  * the lateral (depth x lateral) arrays are not accumulated;
  * optionally one random stream per ion (see rng.py) instead of one
    sequential stream, so that ions can be run on many cores.
Cascade types 1 (Kinchin-Pease), 2 (full cascades) and 3 (monolayer steps)
are ported.  Types 4-8 (TRIM.DAT driven) are not.
"""
import numpy as np
from numba import njit, prange

PI = 3.1415926            # TRIM's value of pi (trim_setup.PI)
M1 = 2147483563
M2 = 2147483399
STACK = 200000            # TrimEngine.STACK

# columns of the per-layer constant table LAY[layer, :]
L_DEPTH, L_L0, L_L0PI, L_N, L_EPSF, L_EMINF, L_AION, L_BOHR, L_STRLOW, L_C724, L_C728 = range(11)
# scalar tallies S[:]
(S_VAC, S_DISP, S_INTER, S_REPL, S_SPUT, S_NBACK, S_NTRANS, S_X, S_X2, S_AY, S_Y2,
 S_R, S_R2, S_X3, S_X4, S_NSTOP, S_EBACK, S_ETRANS, S_NCOLL, S_MAXK) = range(20)
NS = 20
# rows of the depth tallies T[row, bin]
T_IONIZ_ION, T_IONIZ_REC, T_PHON_ION, T_PHON_REC, T_NOVAC, T_FIRST = range(6)


@njit(cache=True, inline='always')
def rnd(rs):
    # rng.TrimRandom.random: L'Ecuyer combined generator.  Schrage's
    # factorisation in the reference is exactly (a * s) mod m.
    s1 = (40014 * rs[0]) % M1
    s2 = (40692 * rs[1]) % M2
    rs[0] = s1
    rs[1] = s2
    z = s1 - s2
    if z < 1:
        z += 2147483562
    return z / 2147483563.0


@njit(cache=True, inline='always')
def find_layer(x, LAY, nlay):
    for j in range(nlay):
        if x < LAY[j, L_DEPTH]:
            return j
    return nlay - 1


@njit(cache=True, inline='always')
def choose_atom(layer, FRAC, nel, rs):
    r = rnd(rs)
    i = 1
    while i <= nel:
        r = r - FRAC[layer, i]
        if r < 0:
            break
        i += 1
    if i > nel:
        i = nel
    return i


@njit(cache=True, inline='always')
def eloss(p, e, length, layer, STOP, EA, LAY, M1000, grid_g, grid_eg, rs):
    """TrimEngine.eloss -> (e, dE, straggling)"""
    if e < 0.001:
        e = 0.001
    k = int(np.floor(np.log(e) / grid_g)) + 1
    if k > 999:
        k = 999
    if k < 1:
        k = 1
    a = EA[k - 1]
    b = grid_eg * a
    s0 = STOP[p, layer, k - 1]
    s = s0 + ((STOP[p, layer, k] - s0) * (e - a)) / (b - a)
    de = length * s
    w = LAY[layer, L_STRLOW] * e
    bohr = LAY[layer, L_BOHR]
    if w > bohr:
        q = 1 - 1 / (1 + e / (M1000[p] * 931494)) ** 2
        w = bohr * ((1 / q - 0.5) / (1 / q - 1))
    r = rnd(rs)
    strag = ((r - 0.5) * w) * np.sqrt(length)
    if abs(strag) > de:
        if strag > 0:
            strag = de
        elif strag < 0:
            strag = -de
        else:
            strag = 0.0
    de = de + strag
    if de > e:
        de = e
    return e, de, strag


@njit(cache=True, inline='always')
def magic(p, i, e, pimp, PEPS, PA, PM, PKIN, rs):
    """TrimEngine.magic -> (psi, phi, recoil_theta, recoil_phi, T)"""
    eps = e * PEPS[p, i]
    b = pimp / PA[p, i]
    if eps > 10:
        s2 = 1 / (1 + (1 + b * (1 + b)) * ((2 * eps) * b) ** 2)
        cost = 2 * (1 - s2) - 1
    else:
        r = b
        r1 = np.log(abs(b * eps) + 1e-08) * -2.7
        if r1 > b:
            r1 = np.log(abs(r1 * eps) + 1e-08) * -2.7
            if r1 > b:
                r = r1
        it = 1
        v = 0.0
        v1 = 1.0
        while True:
            if not (it < 15):
                break
            if r > 200:
                r = 200.0
            ex1 = 0.18175 * np.exp(r * -3.1998)
            ex2 = 0.50986 * np.exp(r * -0.94229)
            ex3 = 0.28022 * np.exp(r * -0.4029)
            ex4 = 0.02817 * np.exp(r * -0.20162)
            v = (((ex1 + ex2) + ex3) + ex4) / r
            v1 = -((((v + 3.1998 * ex1) + 0.94229 * ex2) + 0.4029 * ex3) + 0.20162 * ex4) / r
            fr = ((b * b) / r + (v * r) / eps) - r
            fr1 = ((-b * b) / (r * r) + (v + v1 * r) / eps) - 1
            q = fr / fr1
            r = r - q
            it = it + 1
            if it >= 15:
                break
            if abs(q / r) < 0.0003:
                break
        roc = (-2 * (eps - v)) / v1
        sqe = np.sqrt(eps)
        cc = (0.011615 + sqe) / (0.0071222 + sqe)
        aa = ((2 * eps) * (1 + 0.99229 / sqe)) * b ** cc
        ff = (np.sqrt(1 + aa ** 2) - aa) * ((9.3066 + eps) / (14.813 + eps))
        delta = (ff * ((r - b) * aa)) / (1 + ff)
        c = ((b + delta) + roc) / (r + roc)
        c2 = c ** 2
        s2 = 1 - c2
        cost = 2 * c2 - 1
    if cost > 1:
        cost = 1.0
    sint = np.sqrt(1 - cost * cost)
    den = cost + PM[p, i]
    if den == 0:
        psi = PI / 2
    else:
        psi = np.arctan(sint / den)
    if psi < 0:
        psi = psi + PI
    if cost == 1:
        rth = PI / 2
    else:
        rth = np.arctan(sint / (1 - cost))
    phi = (2 * PI) * rnd(rs)
    rphi = phi - PI
    tt = (PKIN[p, i] * s2) * e
    return psi, phi, rth, rphi, tt


@njit(cache=True, inline='always')
def new_direction(psi, phi, cx, cy, cz, sine):
    """TrimEngine.new_direction -> (cx, cy, cz, sine)"""
    cpsi = np.cos(psi)
    spsi = np.sin(psi)
    cphi = np.cos(phi)
    sphi = np.sin(phi)
    if sine == 0 or abs(cx) == 1:
        t1 = cpsi * cx
        t2 = -spsi * cphi
        t3 = -spsi * sphi
    else:
        q = spsi / sine
        t1 = cpsi * cx + (spsi * cphi) * sine
        t2 = cpsi * cy - q * (((cy * cx) * cphi) - cz * sphi)
        t3 = cpsi * cz - q * (((cz * cx) * cphi) + cy * sphi)
    nrm = np.sqrt((t1 ** 2 + t2 ** 2) + t3 ** 2)
    c1 = t1 / nrm
    return c1, t2 / nrm, t3 / nrm, np.sqrt(abs(1 - c1 * c1))


@njit(cache=True, inline='always')
def bin_of(x, xmin, binw):
    """TrimEngine.bin_of, 0-based (TRIM bin 1..100 -> 0..99)"""
    b = np.floor((x - xmin) / binw) + 1
    if b < 1:
        b = 1.0
    elif b > 100:
        b = 100.0
    return int(b) - 1


@njit(cache=True)
def flight_path(x, e, cx, lay, cnt, casc, e0, xmin, xmax, binw, LAY, nlay, rs):
    """TrimEngine.flight_path with _layer_boundary and _surface -> (length, cnt518)"""
    l0 = LAY[lay, L_L0]
    if x < l0 and e == e0:
        return l0, 2
    if casc == 8 or casc == 3:
        return l0, cnt
    n = LAY[lay, L_N]
    eps = LAY[lay, L_EPSF] * e
    eeg = np.sqrt(LAY[lay, L_EMINF] * eps)
    pmax = LAY[lay, L_AION] / ((eeg + np.sqrt(eeg)) + 0.125 * eeg ** 0.1)
    fl_len = 1 / (((PI * pmax) * pmax) * n)
    fl_xnext = x + fl_len * cx
    if find_layer(fl_xnext, LAY, nlay) != lay:
        # _layer_boundary
        if cx >= 0:
            d = LAY[lay, L_DEPTH] - x
        else:
            if lay == 0:
                d = x
            else:
                d = x - LAY[lay - 1, L_DEPTH]
        if d < l0:
            d = l0
        while True:
            if not (abs(cx * fl_len) > d):
                break
            fl_len = fl_len * rnd(rs)
            fl_xnext = abs(cx * fl_len)
            if binw > 3 * l0:
                if fl_xnext < binw and x > 10 * l0:
                    m = abs(cx)
                    if m < 0.01:
                        m = 0.01
                    q = d / m
                    fl_len = q if q < binw else binw
                    break
            else:
                if fl_xnext < l0:
                    fl_len = l0
                    break
        cnt = 2
    surf = 0
    if fl_xnext < xmin or fl_xnext > xmax:
        surf += 1
    if x < pmax and cx < 0:
        surf += 1
    for _ in range(surf):
        # _surface
        if cx >= 0:
            d = xmax - x
            if d < 0:
                d = LAY[lay, L_DEPTH] - x
        else:
            d = x - xmin
        while True:
            if not (abs(cx * fl_len) > d):
                break
            fl_len = fl_len * rnd(rs)
            if casc == 1 or casc == 4 or casc == 6:
                if abs(cx * fl_len) < binw:
                    fl_len = abs(binw / cx)
                    break
            else:
                if abs(cx * fl_len) < l0:
                    fl_len = l0
                    break
        if cx > 0:
            if cx * fl_len > d:
                fl_len = (d + LAY[lay, L_N]) / cx      # as in TRIM (sic)
        cnt = 2
    length = fl_len
    if casc == 2:
        length = length * rnd(rs)
        return (length if length > l0 else l0), cnt
    if cnt < 1:
        return length, cnt
    length = length * rnd(rs)
    cnt -= 1
    return (length if length > l0 else l0), cnt


@njit(cache=True)
def tally_ion_path(x, xold, de, tt, atom, kp, xmin, xmax, binw, ED, nel, T):
    """TrimEngine.tally_ion_path + binfrac.  Returns x (binfrac may move it)."""
    if (xold < xmin and x < xmin) or (xold > xmax and x > xmax):
        return x
    # ---- binfrac(st, x1=xold)
    x1 = xold
    x2 = x
    w = 1.0
    f1 = 0.0
    f2 = 0.0
    fm = 0.0
    b1 = bin_of(x1, xmin, binw) + 1
    b2 = bin_of(x2, xmin, binw) + 1
    step = 1 if x2 >= x1 else -1
    done = False
    if x1 > xmin and x1 < xmax and x2 > xmin and x2 < xmax and b1 == b2:
        f1 = w
        done = True
    if not done:
        if x1 == x2:
            x2 = x1 + 0.01
            x = x2
        ln = abs(x2 - x1)
        a = x1
        b = x2
        if x1 < xmin:
            w = w - (xmin - x1) / ln
            a = xmin
        if x1 > xmax:
            w = w - (x1 - xmax) / ln
            a = xmax
        if x2 < xmin:
            w = w - (xmin - x2) / ln
            b = xmin
        if x2 > xmax:
            w = w - (x2 - xmax) / ln
            b = xmax
        ln = abs(b - a)
        if ln == 0:
            ln = 1.0
        l40 = 0.0
        l50 = 0.0
        if step == 1:
            l40 = (xmin + binw * b1) - a
            l50 = b - (xmin + binw * (b2 - 1))
        if step == -1:
            l40 = (a - xmin) - binw * (b1 - 1)
            l50 = (xmin + binw * b2) - b
        if b1 == b2:
            l50 = abs(b - a)
            l40 = 0.0
        f1 = (w * l40) / ln
        f2 = (w * l50) / ln
        d = abs(b1 - b2)
        if d > 1:
            fm = ((w - f2) - f1) / (d - 1)
    # ---- tally
    i1 = b1 - 1
    i2 = b2 - 1
    T[T_IONIZ_ION, i1] += de * f1
    T[T_IONIZ_ION, i2] += de * f2
    i = b1 + step
    while (step > 0 and i < b2) or (step < 0 and i > b2):
        T[T_IONIZ_ION, i - 1] += de * fm
        i += step
    if tt >= ED[atom]:
        a40 = T_FIRST + (1 if kp == 1 else atom)
        T[T_FIRST, i1] += tt * f1
        T[T_FIRST, i2] += tt * f2
        T[a40, i1] += tt * f1
        T[a40, i2] += tt * f2
        i = b1 + step
        while (step > 0 and i < b2) or (step < 0 and i > b2):
            T[T_FIRST, i - 1] += tt * fm
            T[a40, i - 1] += tt * fm
            i += step
    else:
        T[T_PHON_ION, i1] += tt * f1
        T[T_PHON_ION, i2] += tt * f2
        i = b1 + step
        while (step > 0 and i < b2) or (step < 0 and i > b2):
            T[T_PHON_ION, i - 1] += tt * fm
            i += step
    return x


@njit(cache=True)
def full_cascade(sx, sy, sz, scx, scy, scz, ssine, slayer, atom, tt, rth, rphi,
                 casc, ef, xmin, xmax, binw, nel, nlay,
                 LAY, FRAC, ED, LATT, SURF, ZOF, M1000, STOP, EA, grid_g, grid_eg,
                 PEPS, PA, PM, PKIN, rs, T, S, SP,
                 rtyp, rlay, rcx, rcy, rcz, rsin, re, rx, ry, rz):
    """TrimEngine.full_cascade with its tally hooks (on_first_vacancy,
    on_recoil_surface, on_recoil_move, on_recoil_stop, replacement,
    on_recoil_replace, on_vacancy).  re[1] is *not* reset when the ion
    transfer is below Ed: TRIM starts the cascade with the stale value."""
    E2R = T_FIRST
    VAC = T_FIRST + (nel + 1)
    RNG = T_FIRST + 2 * (nel + 1)
    l00 = LAY[0, L_L0]
    depth_end = LAY[nlay - 1, L_DEPTH]
    rtyp[1] = atom
    rlay[1] = slayer
    c1, c2, c3, c4 = new_direction(rth, rphi, scx, scy, scz, ssine)
    rcx[1] = c1
    rcy[1] = c2
    rcz[1] = c3
    rsin[1] = c4
    rx[1] = sx
    ry[1] = sy
    rz[1] = sz
    displaced = 0
    flag60c = 0
    if tt > ED[atom]:
        displaced = 1
        # on_first_vacancy
        S[S_VAC] += 1
        S[S_DISP] += 1
        if sx > xmin and sx < xmax:
            b = bin_of(sx, xmin, binw)
            T[VAC, b] += 1
            T[VAC + atom, b] += 1
            T[E2R, b] -= LATT[atom]
        v = tt - LATT[atom]
        re[1] = v if not (v < 0) else 0.0
    k = 1
    state = 0                    # 0 LOOP, 1 STOP, 2 NEXT
    maxk = 1
    while True:
        if state == 0:
            rt = rtyp[k]
            rl = rlay[k]
            lr = LAY[rl, L_L0]
            rx[k] = rx[k] + lr * rcx[k]
            ry[k] = ry[k] + lr * rcy[k]
            rz[k] = rz[k] + lr * rcz[k]
            if rx[k] > depth_end:
                state = 2
                continue
            if rx[k] < 0:
                eperp = rcx[k] ** 2 * re[k]
                # on_recoil_surface (energy histogram d9b8 not kept)
                if not (eperp < SURF[rt]):
                    S[S_VAC] += flag60c
                    S[S_DISP] += flag60c
                    S[S_SPUT] += 1
                    SP[0, rt] += 1
                    SP[1, rt] += re[k] - SURF[rt]
                if eperp < SURF[rt]:
                    rcx[k] = -rcx[k]
                    rx[k] = 1e-4
                else:
                    re[k] = 0.0
                    state = 2
                    continue
            rl = find_layer(rx[k], LAY, nlay)
            e, de, strag = eloss(rt, re[k], lr, rl, STOP, EA, LAY, M1000, grid_g, grid_eg, rs)
            if e != re[k]:
                re[k] = e
            if de > re[k]:
                de = re[k]
            # on_recoil_move
            T[T_IONIZ_REC, bin_of(rx[k], xmin, binw)] += de
            if re[k] < ef:
                state = 1
                continue
            atom = choose_atom(rl, FRAC, nel, rs)
            pimp = np.sqrt(rnd(rs)) * LAY[rl, L_L0PI]
            zr = ZOF[rt]
            if zr < 21 and rx[k] < 2 * l00:
                if zr < 14:
                    pimp = pimp * rnd(rs)
                else:
                    b0 = np.sqrt(rnd(rs)) * LAY[rl, L_L0PI]
                    a0 = np.sqrt(rnd(rs)) * b0
                    pimp = a0 + ((b0 - a0) * (zr - 13)) / 7
            psi, phi, rth, rphi, tt = magic(rt, atom, re[k], pimp, PEPS, PA, PM, PKIN, rs)
            S[S_NCOLL] += 1
            k1 = k + 1
            re[k1] = re[k] - tt
            re[k1] = re[k1] - de
            if not (re[k1] > 0):
                re[k1] = 0.0
            rx[k1] = rx[k]
            ry[k1] = ry[k]
            rz[k1] = rz[k]
            rlay[k1] = rl
            rtyp[k1] = rt
            c1, c2, c3, c4 = new_direction(psi, phi, rcx[k], rcy[k], rcz[k], rsin[k])
            rcx[k1] = c1
            rcy[k1] = c2
            rcz[k1] = c3
            rsin[k1] = c4
            rtyp[k] = atom
            re[k] = tt
            rlay[k] = rl
            c1, c2, c3, c4 = new_direction(rth, rphi, rcx[k], rcy[k], rcz[k], 0.0)
            rcx[k] = c1
            rcy[k] = c2
            rcz[k] = c3
            rsin[k] = c4
            k = k1
            if k > STACK - 1:
                k = STACK - 1
            if k > maxk:
                maxk = k
            if re[k] >= ef:
                state = 0
            else:
                state = 1
        elif state == 1:
            # on_recoil_stop
            rt = rtyp[k]
            x = rx[k]
            b = bin_of(x, xmin, binw)
            inside = x > xmin and x < xmax
            if inside:
                T[T_PHON_REC, b] += re[k]
            if displaced == 0:
                displaced = 1
            elif flag60c > 0:
                flag60c = 0
            else:
                if k != 1:
                    at = rtyp[k - 1]
                    if re[k - 1] > ED[at] and at == rt:
                        # replacement
                        S[S_VAC] -= 1
                        S[S_REPL] += 1
                        if inside:
                            T[VAC + at, b] -= 1
                            T[T_NOVAC, b] += 1
                            T[T_PHON_REC, b] += LATT[at]
                S[S_INTER] += 1
                if inside:
                    T[RNG + rt, b] += 1
            state = 2
        else:
            k -= 1
            if k <= 0:
                break
            flag60c = 0
            rt = rtyp[k]
            r = rnd(rs)
            if re[k] < ED[rt] and rx[k] > (l00 * r) * 9:
                # on_recoil_replace: stays at its site, energy to phonons
                if re[k] > 0 and not (rx[k] < xmin or rx[k] > xmax):
                    T[T_PHON_REC, bin_of(rx[k], xmin, binw)] += re[k]
                state = 2
                continue
            if re[k] >= ED[rt]:
                # on_vacancy
                S[S_VAC] += 1
                S[S_DISP] += 1
                if rx[k] > xmin and rx[k] < xmax:
                    T[VAC + rt, bin_of(rx[k], xmin, binw)] += 1
                if rx[k] > 2 * l00:
                    re[k] = re[k] - LATT[rt]
            else:
                flag60c = 1
            state = 0 if re[k] > ef else 1
    if maxk > S[S_MAXK]:
        S[S_MAXK] = maxk


@njit(cache=True)
def run_ions(n, seq, rs, jump1, jump2, DIR, casc, e0, xmin, xmax, binw, nel, nlay,
             LAY, FRAC, ED, LATT, SURF, ZOF, M1000, STOP, EA, grid_g, grid_eg,
             PEPS, PA, PM, PKIN, T, S, SP, FIN):
    """TrimEngine._run_ion for n ions.  rs = RNG state of the first ion.
    seq = 1: one sequential stream (as TRIM); seq = 0: the stream of ion i+1
    starts 'jump' draws after the start of the stream of ion i."""
    ef = 1.0
    kp = 1 if (casc == 1 or casc == 4 or casc == 6) else (2 if casc == 3 else 0)
    E2R = T_FIRST
    VAC = T_FIRST + (nel + 1)
    RNG = T_FIRST + 2 * (nel + 1)
    ns = STACK + 2 if kp != 1 else 4
    rtyp = np.zeros(ns, np.int64)
    rlay = np.zeros(ns, np.int64)
    rcx = np.zeros(ns)
    rcy = np.zeros(ns)
    rcz = np.zeros(ns)
    rsin = np.zeros(ns)
    re = np.zeros(ns)
    rx = np.zeros(ns)
    ry = np.zeros(ns)
    rz = np.zeros(ns)
    saved = np.zeros(2, np.int64)
    start = np.zeros(2, np.int64)
    start[0] = rs[0]
    start[1] = rs[1]
    depth_end = LAY[nlay - 1, L_DEPTH]
    l00 = LAY[0, L_L0]
    for ion in range(n):
        if seq == 0:
            rs[0] = start[0]
            rs[1] = start[1]
            start[0] = (start[0] * jump1) % M1
            start[1] = (start[1] * jump2) % M2
        e = e0
        # beam direction of this ion: DIR = (cx, cy, cz, sine).  TRIM itself has
        # (cos a, sin a, 0, sin a); tilt/twist/divergence only change this row.
        cx = DIR[ion, 0]
        cy = DIR[ion, 1]
        cz = DIR[ion, 2]
        sine = DIR[ion, 3]
        x = 0.0
        cnt = 0
        y = (l00 * cy) * rnd(rs)
        z = (l00 * cz) * rnd(rs)
        status = 0
        while True:
            lay = find_layer(x, LAY, nlay)
            length, cnt = flight_path(x, e, cx, lay, cnt, casc, e0, xmin, xmax, binw, LAY, nlay, rs)
            e, de, strag = eloss(0, e, length, lay, STOP, EA, LAY, M1000, grid_g, grid_eg, rs)
            e = e - de
            if e > e0:
                e = e0
            if e < ef:
                e = ef
            xold = x
            x = x + length * cx
            y = y + length * cy
            z = z + length * cz
            lay = find_layer(x, LAY, nlay)
            if x < 0:
                status = 1
                S[S_NBACK] += 1
                S[S_EBACK] += e
                break
            if x > depth_end:
                status = 2
                S[S_NTRANS] += 1
                S[S_ETRANS] += e
                break
            atom = choose_atom(lay, FRAC, nel, rs)
            pimp = np.sqrt(rnd(rs) / ((PI * length) * LAY[lay, L_N]))
            psi, phi, rth, rphi, tt = magic(0, atom, e, pimp, PEPS, PA, PM, PKIN, rs)
            S[S_NCOLL] += 1
            cx, cy, cz, sine = new_direction(psi, phi, cx, cy, cz, sine)
            e = e - tt
            x = tally_ion_path(x, xold, de, tt, atom, kp, xmin, xmax, binw, ED, nel, T)
            if not (x < xmin or x > xmax):
                # ---- TrimEngine.recoil
                if tt < ef:
                    # on_phonon
                    T[T_PHON_REC, bin_of(x, xmin, binw)] += tt
                elif kp == 1:
                    # on_kinchin_pease
                    b = bin_of(x, xmin, binw)
                    eps = LAY[lay, L_C724] * tt
                    nu = tt / (1 + LAY[lay, L_C728] * ((eps + 0.4 * eps ** 0.75) + 3.4 * eps ** (1.0 / 6.0)))
                    T[T_IONIZ_REC, b] += tt - nu
                    ed = ED[atom]
                    latt = LATT[atom]
                    if nu < ed:
                        T[T_PHON_REC, b] += nu
                    elif nu < 2.5 * ed:
                        S[S_VAC] += 1
                        T[VAC, b] += 1
                        T[E2R, b] -= latt
                        T[T_PHON_REC, b] += nu - latt
                    elif nu > 0:
                        nv = (0.8 * nu) / (2 * ed)
                        S[S_VAC] += nv
                        T[VAC, b] += 1
                        T[E2R, b] -= latt
                        T[VAC + 1, b] += nv - 1
                        T[T_PHON_REC, b] += nu - nv * latt
                else:
                    saved[0] = rs[0]
                    saved[1] = rs[1]
                    full_cascade(x, y, z, cx, cy, cz, sine, lay, atom, tt, rth, rphi,
                                 casc, ef, xmin, xmax, binw, nel, nlay,
                                 LAY, FRAC, ED, LATT, SURF, ZOF, M1000, STOP, EA, grid_g, grid_eg,
                                 PEPS, PA, PM, PKIN, rs, T, S, SP,
                                 rtyp, rlay, rcx, rcy, rcz, rsin, re, rx, ry, rz)
                    if casc < 4:
                        rs[0] = saved[0]
                        rs[1] = saved[1]
            if not (e > ef):
                # on_ion_stop
                status = 0
                S[S_NSTOP] += 1
                S[S_X] += x
                S[S_X2] += x ** 2
                S[S_X3] += x ** 3
                S[S_X4] += x ** 4
                ay = abs(y)
                S[S_AY] += ay
                S[S_Y2] += ay ** 2
                r = np.sqrt(y * y + z * z)
                S[S_R] += r
                S[S_R2] += r ** 2
                if x > xmin and x < xmax:
                    b = bin_of(x, xmin, binw)
                    T[T_PHON_ION, b] += e
                    T[RNG, b] += 1
                break
        FIN[ion, 0] = x
        FIN[ion, 1] = y
        FIN[ion, 2] = z
        FIN[ion, 3] = e
        FIN[ion, 4] = status
        FIN[ion, 5] = cx           # direction of travel at the end (used to hand ions to the crystal engine)
        FIN[ion, 6] = cy
        FIN[ion, 7] = cz


@njit(cache=True, parallel=True)
def run_chunks(nchunk, chunk, n_total, seeds, jump1, jump2, DIR, casc, e0, xmin, xmax, binw,
               nel, nlay, LAY, FRAC, ED, LATT, SURF, ZOF, M1000, STOP, EA, grid_g, grid_eg,
               PEPS, PA, PM, PKIN, T, S, SP, FIN):
    """Independent chunks of ions (chunk c starts with seeds[c]); the result
    of a chunk does not depend on which thread runs it."""
    for c in prange(nchunk):
        i0 = c * chunk
        n = min(chunk, n_total - i0)
        rs = seeds[c].copy()
        run_ions(n, 0, rs, jump1, jump2, DIR[i0:i0 + n], casc, e0, xmin, xmax, binw, nel, nlay,
                 LAY, FRAC, ED, LATT, SURF, ZOF, M1000, STOP, EA, grid_g, grid_eg,
                 PEPS, PA, PM, PKIN, T[c], S[c], SP[c], FIN[i0:i0 + n])
