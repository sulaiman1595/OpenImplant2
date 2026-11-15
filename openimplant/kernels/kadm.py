"""Kinetic accumulative damage model: defect store, diffusion and reactions.

After S. Tian et al., IEEE Trans. Electron Devices 45 (1998) 1226, sect. II:
  * only single vacancies and single interstitials move; hopping frequency
    nu = nu0 exp(-Em / kT), nu0 = 1e13 /s, Em = 0.45 eV (V), 0.55 eV (I)   eq. (1)
  * jump distance d = sqrt(3)/4 a, D = d^2 nu / 6                           eq. (2)
  * time between cascades in one implant window
    dt = 1 / (6.25e18 x flux[A/cm^2] x window area[cm^2])                   eq. (3)
  * reaction radius r = n^(1/3) r0, r0 = 0.4 a; two defects react when
    their distance is below the sum of their radii
  * I + V^n -> V^(n-1), V + I^n -> I^(n-1) (a remaining single is mobile
    again), I + V -> 0; I^n + I^m -> I^(n+m), V^n + V^m -> V^(n+m)
  * the surface is a sink for mobile defects
  * a cell whose point defect concentration reaches 10 % of the atom
    density is amorphous; the rules above no longer apply inside it
  * "amorphous pocket" probability Pa
Lateral periodic boundary conditions of the implant window (sect. III).

Not in the paper, chosen here (see PROVENANCE.md):
  * hops go in a random direction (the paper: lattice sites for V,
    tetrahedral-hexagonal path for I); same d, hence the same D
  * how Pa acts: when a mobile defect meets a defect of the opposite type
    it is, with probability Pa, immobilised there instead of recombining
  * amorphisation cells are cubes of edge 2 a (64 atoms)
  * a mobile defect entering an amorphous cell stays there
  * defects that walk out of the simulated depth are removed
  * dopant-defect complexes (reaction 3 of the paper) are not included
Option amorphous_is_si (Phase 5b, OFF by default): Tian sect. II-E, third dechanneling rule: 'if an
  amorphous region is encountered, the projectile is assumed to travel in amorphous silicon until it
  is out of this region'.  With the option, interstitials lying in an amorphous cell are not offered
  to the ions as extra collision partners (the randomised lattice atoms of the cell are the amorphous
  silicon).  Without it (as first coded) they are, and since nothing recombines in an amorphous cell
  their number grows with dose beyond the atom density (validation/phase5b).
"""
import numpy as np
from numba import njit

from .trim_kernel import rnd

T_, N_, FZ_, NX_, PV_, MP_ = range(6)
(G_GC, G_NX, G_NY, G_NZ, G_EA, G_NAX, G_NAY, G_NAZ, G_W, G_D, G_R0, G_PA, G_NUV, G_NUI,
 G_DHOP, G_THR, G_AMSI) = range(17)
(K_REC, K_CLU, K_SURF, K_BULK, K_POCKET, K_HOPS, K_TRUNC, K_RMAX, K_FULL, K_AMFROZEN, K_NADD) = range(11)
NK = 11
C_HI, C_NFREE, C_NMV, C_NMI = range(4)


@njit(cache=True)
def k_cell(x, y, z, G):
    gc = G[G_GC]
    ix = int(x / gc)
    nx = int(G[G_NX])
    if ix < 0:
        ix = 0
    if ix > nx - 1:
        ix = nx - 1
    iy = int(np.floor(y / gc)) % int(G[G_NY])
    iz = int(np.floor(z / gc)) % int(G[G_NZ])
    return (ix * int(G[G_NY]) + iy) * int(G[G_NZ]) + iz


@njit(cache=True)
def k_acell(x, y, z, G):
    ea = G[G_EA]
    ix = int(x / ea)
    nx = int(G[G_NAX])
    if ix < 0:
        ix = 0
    if ix > nx - 1:
        ix = nx - 1
    iy = int(np.floor(y / ea)) % int(G[G_NAY])
    iz = int(np.floor(z / ea)) % int(G[G_NAZ])
    return (ix * int(G[G_NAY]) + iy) * int(G[G_NAZ]) + iz


@njit(cache=True)
def k_link(i, c, DI, HEAD):
    h = HEAD[c]
    DI[i, NX_] = h
    DI[i, PV_] = -1
    if h >= 0:
        DI[h, PV_] = i
    HEAD[c] = i


@njit(cache=True)
def k_unlink(i, c, DI, HEAD):
    p = DI[i, PV_]
    n = DI[i, NX_]
    if p >= 0:
        DI[p, NX_] = n
    else:
        HEAD[c] = n
    if n >= 0:
        DI[n, PV_] = p


@njit(cache=True)
def k_set_mobile(i, DI, L, CNT):
    if DI[i, MP_] >= 0:
        return
    if DI[i, T_] == -1:
        L[1, CNT[C_NMV]] = i
        DI[i, MP_] = CNT[C_NMV]
        CNT[C_NMV] += 1
    else:
        L[2, CNT[C_NMI]] = i
        DI[i, MP_] = CNT[C_NMI]
        CNT[C_NMI] += 1


@njit(cache=True)
def k_unset_mobile(i, DI, L, CNT):
    pos = DI[i, MP_]
    if pos < 0:
        return
    if DI[i, T_] == -1:
        last = L[1, CNT[C_NMV] - 1]
        L[1, pos] = last
        DI[last, MP_] = pos
        CNT[C_NMV] -= 1
    else:
        last = L[2, CNT[C_NMI] - 1]
        L[2, pos] = last
        DI[last, MP_] = pos
        CNT[C_NMI] -= 1
    DI[i, MP_] = -1


@njit(cache=True)
def k_add(t, n, x, y, z, DP, DI, L, CNT, HEAD, ACNT, AM, KS, G):
    """new defect (t = +1 interstitial, -1 vacancy) of size n -> index or -1"""
    if CNT[C_NFREE] > 0:
        CNT[C_NFREE] -= 1
        i = L[0, CNT[C_NFREE]]
    elif CNT[C_HI] < DP.shape[0]:
        i = CNT[C_HI]
        CNT[C_HI] += 1
    else:
        KS[K_FULL] += 1
        return -1
    w = G[G_W]
    y = y - np.floor(y / w) * w
    z = z - np.floor(z / w) * w
    DP[i, 0] = x
    DP[i, 1] = y
    DP[i, 2] = z
    DI[i, T_] = t
    DI[i, N_] = n
    DI[i, FZ_] = 0
    DI[i, MP_] = -1
    k_link(i, k_cell(x, y, z, G), DI, HEAD)
    ac = k_acell(x, y, z, G)
    ACNT[ac] += n
    KS[K_NADD] += 1
    if AM[ac] == 1:
        DI[i, FZ_] = 1
        KS[K_AMFROZEN] += 1
    elif n == 1:
        k_set_mobile(i, DI, L, CNT)
    return i


@njit(cache=True)
def k_remove(i, DP, DI, L, CNT, HEAD, ACNT, G):
    k_unset_mobile(i, DI, L, CNT)
    k_unlink(i, k_cell(DP[i, 0], DP[i, 1], DP[i, 2], G), DI, HEAD)
    ACNT[k_acell(DP[i, 0], DP[i, 1], DP[i, 2], G)] -= DI[i, N_]
    DI[i, T_] = 0
    L[0, CNT[C_NFREE]] = i
    CNT[C_NFREE] += 1


@njit(cache=True)
def k_react(i, DP, DI, L, CNT, HEAD, ACNT, AM, KS, G, rs):
    """reactions of the mobile single defect i with its surroundings.
    Returns True if i still exists."""
    w = G[G_W]
    gc = G[G_GC]
    r0 = G[G_R0]
    nx = int(G[G_NX])
    ny = int(G[G_NY])
    nz = int(G[G_NZ])
    x = DP[i, 0]
    y = DP[i, 1]
    z = DP[i, 2]
    ncr = int((r0 + KS[K_RMAX]) / gc) + 1
    ix0 = int(x / gc)
    iy0 = int(np.floor(y / gc))
    iz0 = int(np.floor(z / gc))
    best = -1
    bestd = 1e300
    nyr = ncr if 2 * ncr + 1 <= ny else (ny - 1) // 2
    nzr = ncr if 2 * ncr + 1 <= nz else (nz - 1) // 2
    for ixc in range(ix0 - ncr, ix0 + ncr + 1):
        if ixc < 0 or ixc > nx - 1:
            continue
        for iyc in range(iy0 - nyr, iy0 + nyr + 1 + (1 if (nyr < ncr and ny % 2 == 0) else 0)):
            iym = iyc % ny
            for izc in range(iz0 - nzr, iz0 + nzr + 1 + (1 if (nzr < ncr and nz % 2 == 0) else 0)):
                j = HEAD[(ixc * ny + iym) * nz + (izc % nz)]
                while j >= 0:
                    if j != i and DI[j, FZ_] == 0:
                        rr = r0 + r0 * DI[j, N_] ** (1.0 / 3.0)
                        ex = DP[j, 0] - x
                        ey = DP[j, 1] - y
                        ez = DP[j, 2] - z
                        ey -= w * np.round(ey / w)
                        ez -= w * np.round(ez / w)
                        d2 = ex * ex + ey * ey + ez * ez
                        if d2 < rr * rr and d2 < bestd:
                            bestd = d2
                            best = j
                    j = DI[j, NX_]
    if best < 0:
        return True
    nj = DI[best, N_]
    if DI[best, T_] != DI[i, T_]:
        if G[G_PA] > 0.0 and rnd(rs) < G[G_PA]:
            # amorphous pocket: stays as damage instead of recombining
            k_unset_mobile(i, DI, L, CNT)
            DI[i, FZ_] = 1
            KS[K_POCKET] += 1
            return True
        KS[K_REC] += 1
        k_remove(i, DP, DI, L, CNT, HEAD, ACNT, G)
        if nj == 1:
            k_remove(best, DP, DI, L, CNT, HEAD, ACNT, G)
        else:
            DI[best, N_] = nj - 1
            ACNT[k_acell(DP[best, 0], DP[best, 1], DP[best, 2], G)] -= 1
            if nj - 1 == 1:
                k_set_mobile(best, DI, L, CNT)      # the remaining single is mobile again
        return False
    # same type: clustering
    KS[K_CLU] += 1
    k_unset_mobile(best, DI, L, CNT)
    oc = k_cell(DP[best, 0], DP[best, 1], DP[best, 2], G)
    ACNT[k_acell(DP[best, 0], DP[best, 1], DP[best, 2], G)] -= nj
    ex = x - DP[best, 0]
    ey = y - DP[best, 1]
    ez = z - DP[best, 2]
    ey -= w * np.round(ey / w)
    ez -= w * np.round(ez / w)
    bx = DP[best, 0] + ex / (nj + 1)
    by = DP[best, 1] + ey / (nj + 1)
    bz = DP[best, 2] + ez / (nj + 1)
    by = by - np.floor(by / w) * w
    bz = bz - np.floor(bz / w) * w
    k_remove(i, DP, DI, L, CNT, HEAD, ACNT, G)
    DP[best, 0] = bx
    DP[best, 1] = by
    DP[best, 2] = bz
    DI[best, N_] = nj + 1
    nc = k_cell(bx, by, bz, G)
    if nc != oc:
        k_unlink(best, oc, DI, HEAD)
        k_link(best, nc, DI, HEAD)
    ac = k_acell(bx, by, bz, G)
    ACNT[ac] += nj + 1
    if AM[ac] == 1:
        DI[best, FZ_] = 1
    r = r0 * (nj + 1) ** (1.0 / 3.0)
    if r > KS[K_RMAX]:
        KS[K_RMAX] = r
    return False


@njit(cache=True)
def k_diffuse(dt, maxhops, DP, DI, L, CNT, HEAD, ACNT, AM, KS, G, rs):
    """random walk of all mobile defects for the time dt (event by event)"""
    w = G[G_W]
    dh = G[G_DHOP]
    nuv = G[G_NUV]
    nui = G[G_NUI]
    t = 0.0
    hops = 0
    while True:
        nv = CNT[C_NMV]
        ni = CNT[C_NMI]
        rate = nv * nuv + ni * nui
        if rate <= 0:
            break
        t += -np.log(rnd(rs)) / rate
        if t > dt:
            break
        if hops >= maxhops:
            KS[K_TRUNC] += 1
            break
        hops += 1
        if rnd(rs) * rate < nv * nuv:
            i = L[1, int(rnd(rs) * nv)]
        else:
            i = L[2, int(rnd(rs) * ni)]
        cz = 2.0 * rnd(rs) - 1.0
        ph = 6.283185307179586 * rnd(rs)
        sn = np.sqrt(1.0 - cz * cz)
        x = DP[i, 0] + dh * cz
        if x < 0.0:
            KS[K_SURF] += 1
            k_remove(i, DP, DI, L, CNT, HEAD, ACNT, G)
            continue
        if x > G[G_D]:
            KS[K_BULK] += 1
            k_remove(i, DP, DI, L, CNT, HEAD, ACNT, G)
            continue
        y = DP[i, 1] + dh * sn * np.cos(ph)
        z = DP[i, 2] + dh * sn * np.sin(ph)
        y = y - np.floor(y / w) * w
        z = z - np.floor(z / w) * w
        oc = k_cell(DP[i, 0], DP[i, 1], DP[i, 2], G)
        oa = k_acell(DP[i, 0], DP[i, 1], DP[i, 2], G)
        DP[i, 0] = x
        DP[i, 1] = y
        DP[i, 2] = z
        nc = k_cell(x, y, z, G)
        if nc != oc:
            k_unlink(i, oc, DI, HEAD)
            k_link(i, nc, DI, HEAD)
        na = k_acell(x, y, z, G)
        if na != oa:
            ACNT[oa] -= 1
            ACNT[na] += 1
        if AM[na] == 1:
            k_unset_mobile(i, DI, L, CNT)
            DI[i, FZ_] = 1
            KS[K_AMFROZEN] += 1
            continue
        k_react(i, DP, DI, L, CNT, HEAD, ACNT, AM, KS, G, rs)
    KS[K_HOPS] += hops


@njit(cache=True)
def k_amorphize(DP, DI, L, CNT, ACNT, AM, KS, G):
    thr = G[G_THR]
    changed = False
    for c in range(ACNT.shape[0]):
        if AM[c] == 0 and ACNT[c] >= thr:
            AM[c] = 1
            changed = True
    if changed:
        for i in range(CNT[C_HI]):
            if DI[i, T_] != 0 and DI[i, FZ_] == 0 and AM[k_acell(DP[i, 0], DP[i, 1], DP[i, 2], G)] == 1:
                k_unset_mobile(i, DI, L, CNT)
                DI[i, FZ_] = 1


def new_state(cap, G):
    ncell = int(G[G_NX]) * int(G[G_NY]) * int(G[G_NZ])
    nac = int(G[G_NAX]) * int(G[G_NAY]) * int(G[G_NAZ])
    KS = np.zeros(NK)
    KS[K_RMAX] = G[G_R0]
    return (np.zeros((cap, 3)), np.zeros((cap, 6), np.int64), np.zeros((3, cap), np.int64),
            np.zeros(4, np.int64), np.full(ncell, -1, np.int64), np.zeros(nac, np.int64),
            np.zeros(nac, np.int64), KS)


def geometry(a, depth, window_cells=10, r0=0.4, pa=0.0, temperature=300.0, em_v=0.45, em_i=0.55,
             amorph_cell=2.0, amorph_fraction=0.10, amorphous_is_si=False):
    kt = 8.617333262e-5 * temperature
    G = np.zeros(17)
    G[G_GC] = a
    G[G_NX] = int(np.ceil(depth / a))
    G[G_NY] = G[G_NZ] = window_cells
    G[G_EA] = amorph_cell * a
    G[G_NAX] = int(np.ceil(depth / (amorph_cell * a)))
    G[G_NAY] = G[G_NAZ] = int(round(window_cells / amorph_cell))
    G[G_W] = window_cells * a
    G[G_D] = depth
    G[G_R0] = r0 * a
    G[G_PA] = pa
    G[G_NUV] = 1e13 * np.exp(-em_v / kt)
    G[G_NUI] = 1e13 * np.exp(-em_i / kt)
    G[G_DHOP] = np.sqrt(3.0) / 4.0 * a
    G[G_THR] = amorph_fraction * 8.0 * amorph_cell ** 3
    G[G_AMSI] = 1.0 if amorphous_is_si else 0.0
    return G
