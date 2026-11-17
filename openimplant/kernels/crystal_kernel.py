"""Crystal kernel (Phase 3a): ions in a single-crystal diamond lattice.

What is taken from where (details and open points in PROVENANCE.md):
  * collision partners searched on the lattice sites ahead of the ion within
    a maximum impact parameter; those whose planes lie within 0.10 a of the
    nearest one are treated together; the free flight path is the largest of
    them; partners are displaced by a Gaussian in the plane perpendicular to
    the motion (thermal vibration):  Hoessinger, diss. TU Wien, sect. 4.4.1.2
  * the further thresholds listed there (minimum free flight path 0.05 a,
    minimum distance 0.15 a, 30 degree rule) are available (lmin, dmin,
    cos_min_scat) but NOT used by default: as extracted from the page they
    make this implementation miss most close collisions (Gate 3).  Default:
    every atom ahead counts and the partners of the previous collision are
    excluded, which meets every atom once (Gate 3: 1.004 +- 0.003).
  * scattering treated asymptotically (positions unchanged, momenta
    changed), simultaneous collisions as separate binary collisions whose
    momentum transfers are added, energy conservation by scaling:
        Hoessinger sect. 4.4.2; Hobler et al., SISDEP 4 (1991)
  * the binary collision itself (universal potential, MAGIC formula) and
    the electronic stopping table with straggling: TRIM, as in Phase 1
  * optional local / non-local electronic stopping (Hobler model as given
    in Wittmann, diss. TU Wien, eqs. 3.16-3.23): UNVERIFIED, off by default.
No damage accumulation: every ion sees the perfect crystal.

Frame: cubic crystal axes, Angstrom.  The surface is the plane x = 0, the
crystal fills 0 <= x <= thickness, +x points into the wafer.
"""
import numpy as np
from numba import njit, prange

from .trim_kernel import rnd, eloss, magic, M1, M2
from . import kadm as KD

# scalar tallies
(C_NSTOP, C_NBACK, C_NTRANS, C_X, C_X2, C_ENUC, C_EELEC_NL, C_EELEC_LOC, C_ERESID, C_EEXIT,
 C_NCOLL, C_NSTEP, C_NSIMUL, C_NOPARTNER, C_VAC, C_MAXSTEP, C_PATH, C_NCLOSE,
 C_PHON, C_NVACF, C_NINTF, C_NREPL, C_NRECOUT, C_QOVF, C_NRECOIL) = range(25)
C_KADM = 25           # then the KD.NK counters of the damage model, then 3 final counts
C_KFIN_I, C_KFIN_V, C_KDEFPART = C_KADM + KD.NK, C_KADM + KD.NK + 1, C_KADM + KD.NK + 2
C_NADDI = C_KADM + KD.NK + 3          # Phase 5u: added random interstitials met
NCS = C_KADM + KD.NK + 4
QCAP = 65536       # recoils waiting to be followed, per ion
MAXC = 512         # candidate partners per step
NPV = 16           # Phase 6a: partners of the last step kept in a split state (an ion with more is split a step later)


# ---------------------------------------------------------------------------
# Local electron-density stopping (emode 2), Phase 5g.  Sources: Klein, Park, Tasch, IEDM 1990,
# eqs. 1-6; Cai et al., arXiv physics/9901056, eqs. 3, 5-12, 14-16 (charge state, G(r_s)).
# Atomic units inside; EDEN = [n, dr_A, background_e_A3, correction (0 Cai G, 1 Klein F),
# charge (0 mean r_s0, 1 local r_s, 2 SRIM-normalised), bracket (0 squared, 1 linear),
# r_s0_bohr (charge 2: the cell average of ed_shape), Z1, M1_amu, table...]
# with the table = electron density (e/A^3) at r = dr, 2 dr, ..., n dr inside the muffin-tin sphere.
ED_HDR = 9
BOHR = 0.529177211
E_PER_V2 = 24801.6          # eV per amu per (Bohr velocity)^2: m_u c^2 / (2 x 137.036^2)
HA_PER_BOHR_TO_EV_PER_A = 27.211386 / BOHR


@njit(cache=True)
def srim_stop(e, STOP, EA, grid_g, grid_eg):
    """SRIM stopping of the ion in the crystal layer (eV/A) at energy e (eV): the table lookup of
    trim_kernel.eloss without straggling (emode 3, local part)"""
    if e < 0.001:
        e = 0.001
    k = int(np.floor(np.log(e) / grid_g)) + 1
    if k > 999:
        k = 999
    if k < 1:
        k = 1
    a = EA[k - 1]
    b = grid_eg * a
    s0 = STOP[0, 0, k - 1]
    return s0 + ((STOP[0, 0, k] - s0) * (e - a)) / (b - a)


@njit(cache=True)
def ed_density(fx, fy, fz, a_lat, BASIS, EDEN):
    """electron density (e/A^3) at the fractional cell position (fx, fy, fz): muffin-tin table of the
    lattice atom whose sphere contains the point (the spheres touch, so at most one), else background"""
    n = int(EDEN[0]); dr = EDEN[1]; rmt = n * dr
    for b in range(8):
        ux = fx - BASIS[b, 0] / a_lat
        uy = fy - BASIS[b, 1] / a_lat
        uz = fz - BASIS[b, 2] / a_lat
        ux -= np.round(ux); uy -= np.round(uy); uz -= np.round(uz)
        d = a_lat * np.sqrt(ux * ux + uy * uy + uz * uz)
        if d < rmt:
            t = d / dr - 1.0
            if t <= 0.0:
                return EDEN[ED_HDR]
            i = int(t)
            if i >= n - 1:
                return EDEN[ED_HDR + n - 1]
            w = t - i
            return (1.0 - w) * EDEN[ED_HDR + i] + w * EDEN[ED_HDR + i + 1]
    return EDEN[2]


@njit(cache=True)
def ed_stopping(e_ev, dens, EDEN):
    """electronic stopping (eV/A) of the ion at energy e_ev in an electron gas of density dens (e/A^3)"""
    z1 = EDEN[7]; m1 = EDEN[8]
    v = np.sqrt(e_ev / (E_PER_V2 * m1))
    alpha = 0.5210617                                        # (4 / (9 pi))^(1/3)
    rs = (3.0 / (4.0 * np.pi * dens * BOHR ** 3)) ** (1.0 / 3.0)        # one-electron radius, bohr
    rq = rs if EDEN[4] == 1.0 else EDEN[6]                   # r_s used for the charge state
    vf = 1.0 / (alpha * rq)
    if v >= vf:
        vr = v * (1.0 + vf * vf / (5.0 * v * v))
    else:
        vr = 0.75 * vf * (1.0 + 2.0 * v * v / (3.0 * vf * vf) - v ** 4 / (15.0 * vf ** 4))
    yr = vr / z1 ** (2.0 / 3.0)
    q = 1.0 - np.exp(-0.95 * (yr - 0.07))
    if q < 0.0:
        q = 0.0
    lam = 2.0 * 0.24005 * (1.0 - q) ** (2.0 / 3.0) / (z1 ** (1.0 / 3.0) * (1.0 - (1.0 - q) / 7.0))
    gam = q + 0.5 * (1.0 - q) * np.log(1.0 + (4.0 * lam / rq) ** 2)
    zeff2 = z1 * z1 * (gam if EDEN[5] == 1.0 else gam * gam)
    sr = 2.0 * v / (3.0 * np.pi) * (np.log(1.0 + np.pi / (alpha * rs)) - 1.0 / (1.0 + alpha * rs / np.pi))
    if EDEN[3] == 1.0:
        corr = 2.0 - 0.25 * (rs - 2.8) ** 2                  # Klein eq. 6
        if corr < 0.0:
            corr = 0.0
    else:
        r = rs if rs < 6.0 else 6.0                          # Cai eq. 15, given for r_s < 6
        corr = 1.0 + 0.717 * r - 0.125 * r * r - 0.0124 * r ** 3 + 0.00212 * r ** 4
    return zeff2 * sr * corr * HA_PER_BOHR_TO_EV_PER_A


@njit(cache=True)
def ed_shape(dens, EDEN):
    """density dependence of the proton stopping per unit velocity (atomic units): Ritchie x correction"""
    alpha = 0.5210617
    rs = (3.0 / (4.0 * np.pi * dens * BOHR ** 3)) ** (1.0 / 3.0)
    sr = 2.0 / (3.0 * np.pi) * (np.log(1.0 + np.pi / (alpha * rs)) - 1.0 / (1.0 + alpha * rs / np.pi))
    if EDEN[3] == 1.0:
        corr = 2.0 - 0.25 * (rs - 2.8) ** 2
        if corr < 0.0:
            corr = 0.0
    else:
        r = rs if rs < 6.0 else 6.0
        corr = 1.0 + 0.717 * r - 0.125 * r * r - 0.0124 * r ** 3 + 0.00212 * r ** 4
    return sr * corr


@njit(cache=True)
def ed_path_factor(px, py, pz, dx, dy, dz, l, a_lat, BASIS, thickness, EDEN, rot, ROT):
    """charge mode 'srim': mean over the flight of the local proton-stopping shape divided by its
    average over the unit cell (EDEN[6]); 1 for a path that samples the cell uniformly.  Outside the
    crystal the factor is 1 (the default treatment)."""
    ns = int(l / 0.1) + 1
    h = l / ns
    acc = 0.0
    for k in range(ns):
        s = (k + 0.5) * h
        x = px + s * dx
        if x < 0.0 or x > thickness:
            acc += EDEN[6]
            continue
        fx = x / a_lat; fy = (py + s * dy) / a_lat; fz = (pz + s * dz) / a_lat
        if rot == 1:            # other wafer orientation (Phase 5bh): cubic coordinates of the point
            wy = py + s * dy; wz = pz + s * dz
            fx = (ROT[0, 0] * x + ROT[0, 1] * wy + ROT[0, 2] * wz) / a_lat
            fy = (ROT[1, 0] * x + ROT[1, 1] * wy + ROT[1, 2] * wz) / a_lat
            fz = (ROT[2, 0] * x + ROT[2, 1] * wy + ROT[2, 2] * wz) / a_lat
        acc += ed_shape(ed_density(fx - np.floor(fx), fy - np.floor(fy), fz - np.floor(fz), a_lat, BASIS, EDEN), EDEN)
    return acc / (ns * EDEN[6])


@njit(cache=True)
def ed_loss(e, px, py, pz, dx, dy, dz, l, a_lat, BASIS, thickness, EDEN, rot, ROT):
    """energy lost (eV) along the straight flight of length l (A) from (px, py, pz): midpoint rule in
    steps of at most 0.1 A, the energy lowered step by step; no loss outside the crystal"""
    ns = int(l / 0.1) + 1
    h = l / ns
    e0 = e
    for k in range(ns):
        s = (k + 0.5) * h
        x = px + s * dx
        if x < 0.0 or x > thickness:
            continue
        y = py + s * dy
        z = pz + s * dz
        fx = x / a_lat; fy = y / a_lat; fz = z / a_lat
        if rot == 1:
            fx = (ROT[0, 0] * x + ROT[0, 1] * y + ROT[0, 2] * z) / a_lat
            fy = (ROT[1, 0] * x + ROT[1, 1] * y + ROT[1, 2] * z) / a_lat
            fz = (ROT[2, 0] * x + ROT[2, 1] * y + ROT[2, 2] * z) / a_lat
        dens = ed_density(fx - np.floor(fx), fy - np.floor(fy), fz - np.floor(fz), a_lat, BASIS, EDEN)
        e -= ed_stopping(e, dens, EDEN) * h
        if e <= 0.0:
            return e0
    return e0 - e


@njit(cache=True)
def run_crystal_ions(n, rs, jump1, jump2, DIR, E0A, PD, dmode, PV, ga, gb, e0, e_stop, a_lat, BASIS, thickness,
                     lmin, lmax, pmax, dmin, dl_sim, cos_min_scat, sigma_vib, max_steps,
                     STOP, EA, LAY, M1000, grid_g, grid_eg, PEPS, PA, PM, PKIN,
                     emode, kse, a_scr, y_nl, q_nl, e_unit, f_var, ndens, EDEN,
                     c724, c728, ed, binw, fer, e_disp, kadm, KG, kcap, r_c, dt_ion, maxhops, rot, ROT, T, S, FIN,
                     x_split, restart, RI, RP, SO, SP, pl_on, PL):
    reach = np.sqrt(lmax * lmax + pmax * pmax)
    pmax2 = pmax * pmax
    dmin2 = dmin * dmin
    x_start = -0.5 * a_lat
    cl = np.zeros(MAXC)
    cs = np.zeros((MAXC, 3))
    cid = np.zeros((MAXC, 4), np.int64)
    prev = np.zeros((MAXC, 4), np.int64)
    acc = np.zeros(MAXC, np.int64)
    nq_cap = QCAP if fer == 1 else 1
    qe = np.zeros(nq_cap)
    qp = np.zeros((nq_cap, 3))
    qd = np.zeros((nq_cap, 3))
    qid = np.zeros((nq_cap, 4), np.int64)
    # ---- kinetic damage model: one call = one implant window (kadm.py)
    kc = kcap if kadm == 1 else 1
    DP = np.zeros((kc, 3))
    DI = np.zeros((kc, 6), np.int64)
    KL = np.zeros((3, kc), np.int64)
    KCNT = np.zeros(4, np.int64)
    HEAD = np.full(int(KG[KD.G_NX]) * int(KG[KD.G_NY]) * int(KG[KD.G_NZ]) if kadm == 1 else 1, -1, np.int64)
    nac = int(KG[KD.G_NAX]) * int(KG[KD.G_NAY]) * int(KG[KD.G_NAZ]) if kadm == 1 else 1
    ACNT = np.zeros(nac, np.int64)
    AM = np.zeros(nac, np.int64)
    KS = np.zeros(KD.NK)
    KS[KD.K_RMAX] = KG[KD.G_R0]
    nvb = nq_cap if kadm == 1 else 1
    NV = np.zeros((nvb, 3))
    NVOK = np.zeros(nvb, np.int64)
    NI = np.zeros((nvb, 3))
    wk = KG[KD.G_W]
    gck = KG[KD.G_GC]
    r0k = KG[KD.G_R0]
    amsi = kadm == 1 and KG[KD.G_AMSI] == 1.0
    start = np.zeros(2, np.int64)
    start[0] = rs[0]
    start[1] = rs[1]
    tail_nl = (1.0 + pmax / a_scr) * np.exp(-pmax / a_scr) if (emode == 1 or emode == 3) else 0.0
    for ion in range(n):
        rs[0] = start[0]
        rs[1] = start[1]
        start[0] = (start[0] * jump1) % M1
        start[1] = (start[1] * jump2) % M2
        e = E0A[ion]
        if e <= 0.0:
            FIN[ion, 4] = 9          # did not enter the crystal (decided by the caller)
            continue
        px = x_start
        lat0 = wk if kadm == 1 else a_lat     # ion enters anywhere in the implant window
        if rot == 1:
            lat0 = 1024.0 * a_lat             # the surface cell of a rotated lattice is not a_lat x a_lat: a wide window instead
        if restart == 0:
            py = lat0 * rnd(rs)
            pz = lat0 * rnd(rs)
            y0 = py
            z0 = pz
        else:
            # Phase 6a (OFF by default): a copy of a split ion goes on from the recorded state (Yang et al. 1995)
            px = RI[ion, 0]
            py = RI[ion, 1]
            pz = RI[ion, 2]
            y0 = py - RI[ion, 3]
            z0 = pz - RI[ion, 4]
        dx = DIR[ion, 0]
        dy = DIR[ion, 1]
        dz = DIR[ion, 2]
        nprev = 0
        small_angle = False
        if restart == 1:
            nprev = RP[ion, 0]
            small_angle = RP[ion, 1] == 1
            for k in range(nprev):
                prev[k, 0] = RP[ion, 2 + 4 * k]
                prev[k, 1] = RP[ion, 3 + 4 * k]
                prev[k, 2] = RP[ion, 4 + 4 * k]
                prev[k, 3] = RP[ion, 5 + 4 * k]
        spc = 0                 # 0 = the ion, 1 = a silicon recoil
        nq = 0
        nnv = 0
        nni = 0
        while True:             # the ion first, then its recoils (last in, first out)
            status = 0
            steps = 0
            replaced = False
            while True:
                steps += 1
                if steps > max_steps:
                    status = 3
                    S[C_MAXSTEP] += 1
                    break
                # ---------------- candidate lattice sites (Hoessinger 4.4.1.2)
                nc = 0
                qx = px; qy = py; qz = pz
                if rot == 1:    # other wafer orientation (Phase 5bh): the ion's position in cubic lattice coordinates, q = ROT p
                    qx = ROT[0, 0] * px + ROT[0, 1] * py + ROT[0, 2] * pz
                    qy = ROT[1, 0] * px + ROT[1, 1] * py + ROT[1, 2] * pz
                    qz = ROT[2, 0] * px + ROT[2, 1] * py + ROT[2, 2] * pz
                ix0 = int(np.floor((qx - reach) / a_lat))
                ix1 = int(np.floor((qx + reach) / a_lat))
                iy0 = int(np.floor((qy - reach) / a_lat))
                iy1 = int(np.floor((qy + reach) / a_lat))
                iz0 = int(np.floor((qz - reach) / a_lat))
                iz1 = int(np.floor((qz + reach) / a_lat))
                if ix0 < 0 and rot == 0:
                    ix0 = 0
                for ix in range(ix0, ix1 + 1):
                    for iy in range(iy0, iy1 + 1):
                        for iz in range(iz0, iz1 + 1):
                            for b in range(8):
                                sx = ix * a_lat + BASIS[b, 0]
                                if rot == 0:
                                    if sx > thickness:
                                        continue
                                    sy = iy * a_lat + BASIS[b, 1]
                                    sz = iz * a_lat + BASIS[b, 2]
                                else:           # site in cubic coordinates -> wafer frame, p = ROT^T q; the crystal fills 0 <= x <= thickness
                                    cy = iy * a_lat + BASIS[b, 1]
                                    cz = iz * a_lat + BASIS[b, 2]
                                    cx = sx
                                    sx = ROT[0, 0] * cx + ROT[1, 0] * cy + ROT[2, 0] * cz
                                    if sx < -1e-9 or sx > thickness:
                                        continue
                                    sy = ROT[0, 1] * cx + ROT[1, 1] * cy + ROT[2, 1] * cz
                                    sz = ROT[0, 2] * cx + ROT[1, 2] * cy + ROT[2, 2] * cz
                                rx = sx - px
                                ry = sy - py
                                rz = sz - pz
                                l = rx * dx + ry * dy + rz * dz
                                if l < lmin or l > lmax:
                                    continue
                                d2 = rx * rx + ry * ry + rz * rz
                                if d2 - l * l > pmax2:
                                    continue
                                if d2 < dmin2:
                                    continue
                                if small_angle:
                                    skip = False
                                    for k in range(nprev):
                                        if prev[k, 0] == ix and prev[k, 1] == iy and prev[k, 2] == iz and prev[k, 3] == b:
                                            skip = True
                                            break
                                    if skip:
                                        continue
                                if nc < MAXC:
                                    cl[nc] = l
                                    cs[nc, 0] = sx
                                    cs[nc, 1] = sy
                                    cs[nc, 2] = sz
                                    cid[nc, 0] = ix
                                    cid[nc, 1] = iy
                                    cid[nc, 2] = iz
                                    cid[nc, 3] = b
                                    nc += 1
                # ---------------- accepted partners and free flight path
                na = 0
                if nc == 0:
                    S[C_NOPARTNER] += 1
                    l_used = lmax
                else:
                    l1 = cl[0]
                    for k in range(1, nc):
                        if cl[k] < l1:
                            l1 = cl[k]
                    llong = l1
                    for k in range(nc):
                        if cl[k] <= l1 + dl_sim and cl[k] > llong:
                            llong = cl[k]
                    l_used = llong
                    for k in range(nc):
                        if cl[k] <= llong + lmin:
                            acc[na] = k
                            na += 1
                            if cl[k] > l_used:
                                l_used = cl[k]
                if kadm == 1 and KCNT[KD.C_HI] > 0 and px + l_used * dx > 0.0:
                    # ---------------- interstitial atoms left by earlier cascades (Tian et al., sect. II-E)
                    wy = py - np.floor(py / wk) * wk
                    wz = pz - np.floor(pz / wk) * wk
                    rsr = pmax + KS[KD.K_RMAX] * (r_c / r0k)
                    ext = 0.5 * l_used + rsr
                    cxm = px + 0.5 * l_used * dx
                    cym = wy + 0.5 * l_used * dy
                    czm = wz + 0.5 * l_used * dz
                    nxk = int(KG[KD.G_NX])
                    nyk = int(KG[KD.G_NY])
                    nzk = int(KG[KD.G_NZ])
                    jx0 = int(np.floor((cxm - ext) / gck))
                    jx1 = int(np.floor((cxm + ext) / gck))
                    jy0 = int(np.floor((cym - ext) / gck))
                    jy1 = int(np.floor((cym + ext) / gck))
                    jz0 = int(np.floor((czm - ext) / gck))
                    jz1 = int(np.floor((czm + ext) / gck))
                    if jx0 < 0:
                        jx0 = 0
                    if jx1 > nxk - 1:
                        jx1 = nxk - 1
                    if jy1 - jy0 + 1 > nyk:
                        jy0 = 0
                        jy1 = nyk - 1
                    if jz1 - jz0 + 1 > nzk:
                        jz0 = 0
                        jz1 = nzk - 1
                    for jx in range(jx0, jx1 + 1):
                        for jy in range(jy0, jy1 + 1):
                            for jz in range(jz0, jz1 + 1):
                                j = HEAD[(jx * nyk + (jy % nyk)) * nzk + (jz % nzk)]
                                while j >= 0:
                                    if DI[j, KD.T_] == 1 and not (amsi and AM[KD.k_acell(DP[j, 0], DP[j, 1], DP[j, 2], KG)] == 1):
                                        rx = DP[j, 0] - px
                                        ry = DP[j, 1] - wy
                                        rz = DP[j, 2] - wz
                                        ry -= wk * np.round(ry / wk)
                                        rz -= wk * np.round(rz / wk)
                                        nd = DI[j, KD.N_]
                                        if nd == 1:
                                            # a single interstitial: one extra atom at its place
                                            l = rx * dx + ry * dy + rz * dz
                                            if l > 1e-9 and l <= l_used and (rx * rx + ry * ry + rz * rz) - l * l <= pmax2:
                                                skip = False
                                                for k in range(nprev):
                                                    if prev[k, 3] == -1 and prev[k, 0] == -(j + 1) and prev[k, 1] == 0:
                                                        skip = True
                                                        break
                                                if (not skip) and nc < MAXC and na < MAXC:
                                                    cl[nc] = l
                                                    cs[nc, 0] = px + rx
                                                    cs[nc, 1] = py + ry
                                                    cs[nc, 2] = pz + rz
                                                    cid[nc, 0] = -(j + 1)
                                                    cid[nc, 1] = 0
                                                    cid[nc, 2] = 0
                                                    cid[nc, 3] = -1
                                                    acc[na] = nc
                                                    na += 1
                                                    nc += 1
                                        else:
                                            # a cluster of nd interstitials: its atoms are placed at
                                            # random in a sphere of radius nd^(1/3) r_c (eq. 4)
                                            rcl = r_c * nd ** (1.0 / 3.0)
                                            lc = rx * dx + ry * dy + rz * dz
                                            if lc > -rcl and lc < l_used + rcl and (rx * rx + ry * ry + rz * rz) - lc * lc < (pmax + rcl) ** 2:
                                                npt = nd if nd < 256 else 256
                                                for ipt in range(npt):
                                                    rr = rcl * rnd(rs) ** (1.0 / 3.0)
                                                    czp = 2.0 * rnd(rs) - 1.0
                                                    php = 6.283185307179586 * rnd(rs)
                                                    snp = np.sqrt(1.0 - czp * czp)
                                                    tx = rx + rr * czp
                                                    ty = ry + rr * snp * np.cos(php)
                                                    tz = rz + rr * snp * np.sin(php)
                                                    l = tx * dx + ty * dy + tz * dz
                                                    if l > 1e-9 and l <= l_used and (tx * tx + ty * ty + tz * tz) - l * l <= pmax2:
                                                        if nc < MAXC and na < MAXC:
                                                            cl[nc] = l
                                                            cs[nc, 0] = px + tx
                                                            cs[nc, 1] = py + ty
                                                            cs[nc, 2] = pz + tz
                                                            cid[nc, 0] = -(j + 1)
                                                            cid[nc, 1] = 1
                                                            cid[nc, 2] = 0
                                                            cid[nc, 3] = -1
                                                            acc[na] = nc
                                                            na += 1
                                                            nc += 1
                                    j = DI[j, KD.NX_]
                # ---------------- non-local electronic loss over the free flight path
                if emode == 0 or spc == 1:
                    e, de, strag = eloss(spc, e, l_used, 0, STOP, EA, LAY, M1000, grid_g, grid_eg, rs)
                elif emode == 2 and EDEN[4] == 2.0:
                    # SRIM stopping (table, straggling) over the flight, weighted by the local electron density
                    gfac = ed_path_factor(px, py, pz, dx, dy, dz, l_used, a_lat, BASIS, thickness, EDEN, rot, ROT)
                    e, de, strag = eloss(spc, e, l_used * gfac, 0, STOP, EA, LAY, M1000, grid_g, grid_eg, rs)
                elif emode == 2:
                    de = ed_loss(e, px, py, pz, dx, dy, dz, l_used, a_lat, BASIS, thickness, EDEN, rot, ROT)
                    if de > e:
                        de = e
                elif emode == 3:
                    # Hobler's partition (Hobler and Murthy 2000, eq. 3) of the SRIM stopping: the non-local
                    # share of the SRIM loss (table, straggling as in the default) over the free flight
                    x_nl = y_nl * (e / e_unit) ** q_nl
                    if x_nl > 1.0:
                        x_nl = 1.0
                    e, de, strag = eloss(spc, e, l_used * (x_nl + (1.0 - x_nl) * tail_nl), 0, STOP, EA, LAY, M1000,
                                         grid_g, grid_eg, rs)
                else:
                    x_nl = y_nl * (e / e_unit) ** q_nl
                    if x_nl > 1.0:
                        x_nl = 1.0
                    if f_var != 0.0:
                        # screening length that depends on the non-local fraction (Hobler and Poetzl,
                        # IEDM 1991, eq. 4: f = f1 + (f2 - f1) x_nl; a_scr holds a for f1, f_var = f2 / f1 - 1)
                        a_e = a_scr * (1.0 + f_var * x_nl)
                        de = ndens * kse * np.sqrt(e) * l_used * (x_nl + (1.0 - x_nl) * (1.0 + pmax / a_e) * np.exp(-pmax / a_e))
                    else:
                        de = ndens * kse * np.sqrt(e) * l_used * (x_nl + (1.0 - x_nl) * tail_nl)
                    if de > e:
                        de = e
                xb = px
                if xb < 0:
                    xb = 0.0
                ib = int(xb / binw)
                if ib > 99:
                    ib = 99
                T[0, ib] += de
                S[C_EELEC_NL] += de
                if pl_on == 1 and spc == 0:
                    PL[ib] += l_used     # Phase 9a (only with the switch on): path length of the ion per depth slab,
                    #                      the whole free-flight step counted in the slab it starts in
                e -= de
                ox = px
                oy = py
                oz = pz
                px += l_used * dx
                py += l_used * dy
                pz += l_used * dz
                S[C_NSTEP] += 1
                if ox >= 0:
                    S[C_PATH] += l_used
                if px < x_start and dx < 0:
                    status = 1
                    break
                if px > thickness:
                    status = 2
                    break
                if dmode == 1 and PD[ib] > 0.0:
                    # Phase 5u (OFF by default): the stored defects act as ADDED atoms at random positions
                    # ("interstitials are located at random positions in the lattice", Herzog et al.,
                    # ESSDERC 95): over this free flight the cylinder of radius pmax holds on average
                    # N_I pi pmax^2 l interstitials (PD = N_I in A^-3 here); their number is Poisson
                    # distributed, each is placed uniformly in the cylinder and becomes one more
                    # collision partner of this step (a choice of this code: how IMSIL selects them is
                    # not stated)
                    mean_i = PD[ib] * 3.141592653589793 * pmax2 * l_used
                    ui = rnd(rs)
                    pk = np.exp(-mean_i)
                    ck = pk
                    n_add = 0
                    while ui > ck and n_add < 64:
                        n_add += 1
                        pk *= mean_i / n_add
                        ck += pk
                    if n_add > 0:
                        if abs(dx) < 0.9:
                            b1x = 0.0
                            b1y = -dz
                            b1z = dy
                        else:
                            b1x = dz
                            b1y = 0.0
                            b1z = -dx
                        bn = np.sqrt(b1x * b1x + b1y * b1y + b1z * b1z)
                        b1x /= bn
                        b1y /= bn
                        b1z /= bn
                        b2x = dy * b1z - dz * b1y
                        b2y = dz * b1x - dx * b1z
                        b2z = dx * b1y - dy * b1x
                        for iadd in range(n_add):
                            li = l_used * rnd(rs)
                            pr = pmax * np.sqrt(rnd(rs))
                            pha = 6.283185307179586 * rnd(rs)
                            xi = ox + li * dx + pr * (np.cos(pha) * b1x + np.sin(pha) * b2x)
                            if xi < 0.0:
                                continue                  # above the surface: no atom there
                            if nc < MAXC and na < MAXC:
                                cl[nc] = li
                                cs[nc, 0] = xi
                                cs[nc, 1] = oy + li * dy + pr * (np.cos(pha) * b1y + np.sin(pha) * b2y)
                                cs[nc, 2] = oz + li * dz + pr * (np.cos(pha) * b1z + np.sin(pha) * b2z)
                                cid[nc, 0] = 0
                                cid[nc, 1] = 0
                                cid[nc, 2] = 0
                                cid[nc, 3] = -2
                                acc[na] = nc
                                na += 1
                                nc += 1
                                S[C_NADDI] += 1
                if na == 0:
                    small_angle = False
                    nprev = 0
                    if e <= e_stop:
                        break
                    if spc == 0 and px >= x_split:
                        status = 5          # Phase 6a: the ion is ended here and started again as copies by the caller
                        break
                    continue
                # ---------------- two unit vectors perpendicular to the motion
                if abs(dx) < 0.9:
                    ux = 0.0
                    uy = -dz
                    uz = dy
                else:
                    ux = dz
                    uy = 0.0
                    uz = -dx
                un = np.sqrt(ux * ux + uy * uy + uz * uz)
                ux /= un
                uy /= un
                uz /= un
                wx = dy * uz - dz * uy
                wy = dz * ux - dx * uz
                wz = dx * uy - dy * ux
                # ---------------- binary collisions, momentum transfers added
                se = np.sqrt(e)
                mx = se * dx
                my = se * dy
                mz = se * dz
                tsum = 0.0
                eloc = 0.0
                pdv = PD[ib] if dmode == 0 else 0.0
                pvv = PV[ib] if dmode == 1 else 0.0
                nskip = 0
                ndisp = 0
                ia_last = 0
                iv_last = -1
                nq0 = nq
                phon_step = 0.0
                for j in range(na):
                    k = acc[j]
                    if pvv > 0.0 and cid[k, 3] >= 0 and rnd(rs) < pvv:
                        # Phase 5u, vacancy_sites='remove': this lattice site is vacant with
                        # probability N_V / N_Si (no collision; the site counts as visited)
                        prev[j, 0] = cid[k, 0]
                        prev[j, 1] = cid[k, 1]
                        prev[j, 2] = cid[k, 2]
                        prev[j, 3] = cid[k, 3]
                        nskip += 1
                        continue
                    lattice_site = True
                    defect_atom = cid[k, 3] < 0
                    in_amorphous = False
                    if kadm == 1 and not defect_atom:
                        in_amorphous = AM[KD.k_acell(cs[k, 0], cs[k, 1], cs[k, 2], KG)] == 1
                    if defect_atom:
                        S[C_KDEFPART] += 1
                        rx = cs[k, 0] - ox
                        ry = cs[k, 1] - oy
                        rz = cs[k, 2] - oz
                        l = rx * dx + ry * dy + rz * dz
                        qx = rx - l * dx
                        qy = ry - l * dy
                        qz = rz - l * dz
                        p = np.sqrt(qx * qx + qy * qy + qz * qz)
                    elif in_amorphous or (pdv > 0.0 and rnd(rs) < pdv):
                        lattice_site = False
                        # damaged crystal: this partner is placed at random
                        # (Hoessinger eq. 3.174; Hoessinger & Selberherr 1999 eq. 2)
                        p = pmax * np.sqrt(rnd(rs))
                        ph = 6.283185307179586 * rnd(rs)
                        qx = p * (np.cos(ph) * ux + np.sin(ph) * wx)
                        qy = p * (np.cos(ph) * uy + np.sin(ph) * wy)
                        qz = p * (np.cos(ph) * uz + np.sin(ph) * wz)
                    else:
                        g = np.sqrt(-2.0 * np.log(rnd(rs)))
                        ph = 6.283185307179586 * rnd(rs)
                        g1 = sigma_vib * g * np.cos(ph)
                        g2 = sigma_vib * g * np.sin(ph)
                        rx = cs[k, 0] + g1 * ux + g2 * wx - ox
                        ry = cs[k, 1] + g1 * uy + g2 * wy - oy
                        rz = cs[k, 2] + g1 * uz + g2 * wz - oz
                        l = rx * dx + ry * dy + rz * dz
                        qx = rx - l * dx
                        qy = ry - l * dy
                        qz = rz - l * dz
                        p = np.sqrt(qx * qx + qy * qy + qz * qz)
                    if p < 1e-9:
                        p = 1e-9
                    if p < 0.5 and ox >= 0:
                        S[C_NCLOSE] += 1          # diagnostic: collisions closer than 0.5 A
                    psi, phi, rth, rphi, tt = magic(spc, 1, e, p, PEPS, PA, PM, PKIN, rs)
                    sa = np.sqrt(e - tt) if e > tt else 0.0
                    cp = np.cos(psi)
                    sps = np.sin(psi)
                    # deflection away from the atom: direction -q/p
                    tmx = sa * (cp * dx - sps * qx / p) - se * dx
                    tmy = sa * (cp * dy - sps * qy / p) - se * dy
                    tmz = sa * (cp * dz - sps * qz / p) - se * dz
                    mx += tmx
                    my += tmy
                    mz += tmz
                    tsum += tt
                    if fer == 1 and defect_atom:
                        phon_step += tt       # a struck interstitial stays where it is (simplification)
                    elif fer == 1:
                        # follow each recoil: a lattice atom receiving more than the
                        # displacement energy leaves a vacancy and is followed
                        if tt > e_disp:
                            if lattice_site:
                                ax = ox + rx
                            else:
                                ax = ox + cl[k] * dx + qx
                            ia = int(ax / binw) if ax > 0 else 0
                            if ia > 99:
                                ia = 99
                            tn = np.sqrt(tmx * tmx + tmy * tmy + tmz * tmz)
                            if nq < nq_cap and tn > 0:
                                T[3, ia] += 1
                                S[C_NVACF] += 1
                                S[C_NRECOIL] += 1
                                ndisp += 1
                                ia_last = ia
                                if kadm == 1 and nnv < nvb:
                                    if lattice_site:
                                        NV[nnv, 0] = cs[k, 0]
                                        NV[nnv, 1] = cs[k, 1]
                                        NV[nnv, 2] = cs[k, 2]
                                    else:
                                        NV[nnv, 0] = ox + cl[k] * dx + qx
                                        NV[nnv, 1] = oy + cl[k] * dy + qy
                                        NV[nnv, 2] = oz + cl[k] * dz + qz
                                    NVOK[nnv] = 1
                                    iv_last = nnv
                                    nnv += 1
                                qe[nq] = tt
                                if lattice_site:
                                    qp[nq, 0] = ox + rx
                                    qp[nq, 1] = oy + ry
                                    qp[nq, 2] = oz + rz
                                else:
                                    qp[nq, 0] = ox + cl[k] * dx + qx
                                    qp[nq, 1] = oy + cl[k] * dy + qy
                                    qp[nq, 2] = oz + cl[k] * dz + qz
                                qd[nq, 0] = -tmx / tn
                                qd[nq, 1] = -tmy / tn
                                qd[nq, 2] = -tmz / tn
                                qid[nq, 0] = cid[k, 0]
                                qid[nq, 1] = cid[k, 1]
                                qid[nq, 2] = cid[k, 2]
                                qid[nq, 3] = cid[k, 3]
                                nq += 1
                            else:
                                S[C_QOVF] += 1
                                phon_step += tt
                        else:
                            phon_step += tt
                    if emode == 1 and spc == 0:
                        x_nl = y_nl * (e / e_unit) ** q_nl
                        if x_nl > 1.0:
                            x_nl = 1.0
                        if f_var != 0.0:
                            a_e = a_scr * (1.0 + f_var * x_nl)
                            eloc += (1.0 - x_nl) * kse * se / (6.283185307179586 * a_e * a_e) * np.exp(-p / a_e)
                        else:
                            eloc += (1.0 - x_nl) * kse * se / (6.283185307179586 * a_scr * a_scr) * np.exp(-p / a_scr)
                    elif emode == 3 and spc == 0:
                        x_nl = y_nl * (e / e_unit) ** q_nl
                        if x_nl < 1.0:
                            eloc += ((1.0 - x_nl) * srim_stop(e, STOP, EA, grid_g, grid_eg) / ndens
                                     / (6.283185307179586 * a_scr * a_scr) * np.exp(-p / a_scr))
                    # damage estimate of this recoil: TRIM's modified Kinchin-Pease (as Phase 1)
                    if tt > 0 and spc == 0:
                        eps = c724 * tt
                        nu = tt / (1 + c728 * ((eps + ga * eps ** 0.75) + gb * eps ** (1.0 / 6.0)))
                        if nu >= 2.5 * ed:
                            T[2, ib] += (0.8 * nu) / (2 * ed)
                            S[C_VAC] += (0.8 * nu) / (2 * ed)
                        elif nu >= ed:
                            T[2, ib] += 1
                            S[C_VAC] += 1
                    prev[j, 0] = cid[k, 0]
                    prev[j, 1] = cid[k, 1]
                    prev[j, 2] = cid[k, 2]
                    prev[j, 3] = cid[k, 3]
                nprev = na
                S[C_NCOLL] += na - nskip
                if na - nskip > 1:
                    S[C_NSIMUL] += 1
                mn = np.sqrt(mx * mx + my * my + mz * mz)
                if tsum > e:
                    # the binary collisions together ask for more than the projectile has:
                    # all transfers of this step are scaled down (energy conservation)
                    fsc = e / tsum
                    for iq in range(nq0, nq):
                        qe[iq] *= fsc
                    phon_step *= fsc
                    tsum = e
                S[C_PHON] += phon_step
                e_new = e - tsum
                if eloc > e_new:
                    eloc = e_new
                e_new -= eloc
                if spc == 0:
                    T[1, ib] += tsum
                    S[C_ENUC] += tsum
                T[0, ib] += eloc
                S[C_EELEC_LOC] += eloc
                if mn > 0:
                    ndx = mx / mn
                    ndy = my / mn
                    ndz = mz / mn
                    small_angle = (ndx * dx + ndy * dy + ndz * dz) > cos_min_scat
                    dx = ndx
                    dy = ndy
                    dz = ndz
                e = e_new
                if e <= e_stop:
                    if spc == 1 and ndisp > 0:
                        # replacement (TRIM's rule, lunasrim on_recoil_stop): a silicon recoil
                        # that stops where it has just displaced an atom takes that site
                        replaced = True
                        S[C_NREPL] += 1
                        S[C_NVACF] -= 1
                        T[3, ia_last] -= 1
                        T[5, ia_last] += 1
                        if kadm == 1 and iv_last >= 0:
                            NVOK[iv_last] = 0
                    break
                if spc == 0 and px >= x_split and nprev <= NPV:
                    status = 5              # Phase 6a: split at the end of a collision step
                    break
            if spc == 1:
                if status == 1 or status == 2:
                    S[C_NRECOUT] += 1
                    S[C_EEXIT] += e
                else:
                    S[C_ERESID] += e
                    if not replaced:
                        S[C_NINTF] += 1
                        ii = int(px / binw) if px > 0 else 0
                        if ii > 99:
                            ii = 99
                        T[4, ii] += 1
                        if kadm == 1 and nni < nvb:
                            NI[nni, 0] = px
                            NI[nni, 1] = py
                            NI[nni, 2] = pz
                            nni += 1
            elif status == 0:
                S[C_NSTOP] += 1
                S[C_X] += px
                S[C_X2] += px * px
                S[C_ERESID] += e
            elif status == 1:
                S[C_NBACK] += 1
                S[C_EEXIT] += e
            elif status == 2:
                S[C_NTRANS] += 1
                S[C_EEXIT] += e
            else:
                S[C_ERESID] += e
            if spc == 0:
                FIN[ion, 0] = px
                FIN[ion, 1] = py - y0
                FIN[ion, 2] = pz - z0
                FIN[ion, 3] = e
                FIN[ion, 4] = status
                if status == 5:
                    SO[ion, 0] = py
                    SO[ion, 1] = pz
                    SO[ion, 2] = dx
                    SO[ion, 3] = dy
                    SO[ion, 4] = dz
                    SP[ion, 0] = nprev
                    SP[ion, 1] = 1 if small_angle else 0
                    for k in range(nprev):
                        SP[ion, 2 + 4 * k] = prev[k, 0]
                        SP[ion, 3 + 4 * k] = prev[k, 1]
                        SP[ion, 4 + 4 * k] = prev[k, 2]
                        SP[ion, 5 + 4 * k] = prev[k, 3]
            if nq == 0:
                break
            nq -= 1
            spc = 1
            e = qe[nq]
            px = qp[nq, 0]
            py = qp[nq, 1]
            pz = qp[nq, 2]
            dx = qd[nq, 0]
            dy = qd[nq, 1]
            dz = qd[nq, 2]
            prev[0, 0] = qid[nq, 0]      # a recoil does not collide with its own lattice site
            prev[0, 1] = qid[nq, 1]
            prev[0, 2] = qid[nq, 2]
            prev[0, 3] = qid[nq, 3]
            nprev = 1
            small_angle = True
        if kadm == 1:
            # ---------------- the new defects join the window, then diffusion and reactions
            for iv in range(nnv):
                if NVOK[iv] == 1 and NV[iv, 0] >= 0.0 and NV[iv, 0] <= thickness:
                    jn = KD.k_add(-1, 1, NV[iv, 0], NV[iv, 1], NV[iv, 2], DP, DI, KL, KCNT, HEAD, ACNT, AM, KS, KG)
                    if jn >= 0 and DI[jn, KD.FZ_] == 0:
                        KD.k_react(jn, DP, DI, KL, KCNT, HEAD, ACNT, AM, KS, KG, rs)
            for iv in range(nni):
                if NI[iv, 0] >= 0.0 and NI[iv, 0] <= thickness:
                    jn = KD.k_add(1, 1, NI[iv, 0], NI[iv, 1], NI[iv, 2], DP, DI, KL, KCNT, HEAD, ACNT, AM, KS, KG)
                    if jn >= 0 and DI[jn, KD.FZ_] == 0:
                        KD.k_react(jn, DP, DI, KL, KCNT, HEAD, ACNT, AM, KS, KG, rs)
            KD.k_diffuse(dt_ion, maxhops, DP, DI, KL, KCNT, HEAD, ACNT, AM, KS, KG, rs)
            KD.k_amorphize(DP, DI, KL, KCNT, ACNT, AM, KS, KG)
    if kadm == 1:
        # ---------------- final state of the window
        for i in range(KCNT[KD.C_HI]):
            if DI[i, KD.T_] != 0:
                ii = int(DP[i, 0] / binw)
                if ii > 99:
                    ii = 99
                if DI[i, KD.T_] == 1:
                    T[6, ii] += DI[i, KD.N_]
                    S[C_KFIN_I] += DI[i, KD.N_]
                else:
                    T[7, ii] += DI[i, KD.N_]
                    S[C_KFIN_V] += DI[i, KD.N_]
        nay = int(KG[KD.G_NAY]) * int(KG[KD.G_NAZ])
        for ii in range(100):
            ia = int(((ii + 0.5) * binw) / KG[KD.G_EA])
            if ia > int(KG[KD.G_NAX]) - 1:
                ia = int(KG[KD.G_NAX]) - 1
            cnt = 0
            for c in range(nay):
                cnt += AM[ia * nay + c]
            T[8, ii] += cnt / nay
        for i in range(KD.NK):
            S[C_KADM + i] += KS[i]


@njit(cache=True, parallel=True)
def run_crystal_chunks(nchunk, chunk, n_total, seeds, jump1, jump2, DIR, E0A, PD, dmode, PV, ga, gb, e0, e_stop, a_lat, BASIS, thickness,
                       lmin, lmax, pmax, dmin, dl_sim, cos_min_scat, sigma_vib, max_steps,
                       STOP, EA, LAY, M1000, grid_g, grid_eg, PEPS, PA, PM, PKIN,
                       emode, kse, a_scr, y_nl, q_nl, e_unit, f_var, ndens, EDEN,
                       c724, c728, ed, binw, fer, e_disp, kadm, KG, kcap, r_c, dt_ion, maxhops, rot, ROT, T, S, FIN,
                     x_split, restart, RI, RP, SO, SP, pl_on, PL):
    for c in prange(nchunk):
        i0 = c * chunk
        n = min(chunk, n_total - i0)
        rs = seeds[c].copy()
        run_crystal_ions(n, rs, jump1, jump2, DIR[i0:i0 + n], E0A[i0:i0 + n], PD, dmode, PV, ga, gb, e0, e_stop, a_lat, BASIS, thickness,
                         lmin, lmax, pmax, dmin, dl_sim, cos_min_scat, sigma_vib, max_steps,
                         STOP, EA, LAY, M1000, grid_g, grid_eg, PEPS, PA, PM, PKIN,
                         emode, kse, a_scr, y_nl, q_nl, e_unit, f_var, ndens, EDEN,
                         c724, c728, ed, binw, fer, e_disp, kadm, KG, kcap, r_c, dt_ion, maxhops, rot, ROT, T[c], S[c], FIN[i0:i0 + n],
                         x_split, restart, RI[i0:i0 + n], RP[i0:i0 + n], SO[i0:i0 + n], SP[i0:i0 + n], pl_on, PL[c])
