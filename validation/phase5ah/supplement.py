"""Phase 5ah, ADDITIONS made after the pre-set comparison was seen (validation/phase5ah/compare_bef.log):
1. data only: the integral of each digitised SIMS curve against the stated dose (is the dose per wafer area?);
2. the damage dose of the emulation corrected: the damage profile of implant_si is per unit area of the (100)
   surface, so the dose given to it must be dose x cos(tilt in this code) / cos(wafer tilt), like the oxide;
   the concentrations are still normalised with the stated dose;
3. overlays of the simulated profiles on the SIMS curves (overlays/sim_panel_*.png).
usage: python validation/phase5ah/supplement.py
"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C
RUNS = os.path.join(here, 'runs'); DATA = os.path.join(root, 'data', 'herzog1995'); N_SI = 8.0 / C.A_SI ** 3 * 1e24
IONS = 102400; DEPTH = 9000; BIN = 100.0; NG = 20
R2 = 1 / np.sqrt(2.0); YS = np.array([0, R2, -R2]); ZS = np.array([0, R2, R2]); N110 = np.array([1, 1, 0]) * R2
def unit(v):
    v = np.array(v, float); return v / np.linalg.norm(v)
PAN = {'b': (1.2e13, 38.0, (1e18, 3e17, 1e17), unit([1, -1, 0])), 'e': (1.5e13, 10.0, (1e18, 3e17, 1e17), unit([1, -1, 2])),
       'f': (1.3e13, 30.0, (3e17, 1e17, 3e16), unit([1, -1, 2]))}
P1 = dict(stopping='hobler', hobler_table='imsil')
MODELS = {'P1 REF': dict(P1), 'P1 W': dict(P1, rho_dechannel=2 * N_SI)}
logf = open(os.path.join(here, 'supplement.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def load(panel):
    d = np.loadtxt(os.path.join(DATA, '%s_sims_lowdose.csv' % panel), delimiter=',', skiprows=2); return d[np.argsort(d[:, 0], kind='stable')]


def hist(x, dose, n):
    edges = np.arange(0.0, 12000.0, BIN); c = 0.5 * (edges[:-1] + edges[1:])
    with np.errstate(divide='ignore'):
        y = np.log10(np.histogram(x, edges)[0] * dose / (n * BIN * 1e-8))
    y[~np.isfinite(y)] = -30.0
    return c, y


def depths(x, grp, dose, levels):
    def one(xx, nn):
        c, y = hist(xx, dose, nn)
        return [(np.nan if M.deepest_crossing(c, y, np.log10(L)) is None else M.deepest_crossing(c, y, np.log10(L))[0]) for L in levels]
    full = np.array(one(x, IONS)); jk = np.array([one(x[grp != g], IONS * (NG - 1) / NG) for g in range(NG)])
    return full, np.sqrt((NG - 1) / NG * np.nansum((jk - np.nanmean(jk, 0)) ** 2, 0)), [int(np.count_nonzero(x >= q)) if np.isfinite(q) else 0 for q in full]


log('Phase 5ah supplement (additions after the pre-set comparison)')
log('')
log('=== 1. data only: integral of the digitised SIMS curve (trapezium, over the digitised depth range) / stated dose')
for pn, dose, th in (('a', 1.3e13, 7.0), ('b', 1.2e13, 38.0), ('e', 1.5e13, 10.0), ('f', 1.3e13, 30.0)):
    d = load(pn); x = d[:, 0] * 1e-4; y = 10.0 ** d[:, 1]; I = float(np.sum(0.5 * (y[1:] + y[:-1]) * np.diff(x)))
    log('   panel %s: digitised from %.3f to %.3f um; integral %.3g cm^-2 = %.2f x dose; cos(tilt) = %.2f' % (pn, d[0, 0], d[-1, 0], I, I / dose, np.cos(np.radians(th))))

log('')
log('=== 2. damage dose corrected for the emulation (dose to implant_si = dose x cos(tilt code) / cos(wafer tilt)); nominal directions')
keep = {}
for ox in (0.0, 10.0):
    log('--- oxide %g A' % ox)
    for pn, (dose, th, levels, dirv) in PAN.items():
        dv = np.cos(np.radians(th)) * N110 + np.sin(np.radians(th)) * dirv
        tilt = float(np.degrees(np.arccos(dv[0]))); twist = float(np.degrees(np.arctan2(dv @ ZS, dv @ YS))); fac = np.cos(np.radians(tilt)) / np.cos(np.radians(th))
        s = load(pn); sd = [M.deepest_crossing(s[:, 0] * 1e4, s[:, 1], np.log10(L))[0] for L in levels]
        log('panel %s: factor %.3f | levels %s | SIMS %s A' % (pn, fac, ' '.join('%.0e' % L for L in levels), ' '.join('%.0f' % q for q in sd)))
        for m in MODELS:
            f = os.path.join(RUNS, '%s_nominal__%s__ox%g__dosecorr.npz' % (pn, m.replace(' ', '_'), ox))
            if os.path.exists(f):
                z = np.load(f); x, grp = z['d'], z['grp']
            else:
                r = C.implant_si('P', 25, dose * fac, tilt=tilt, twist=twist, n_ions=IONS, depth=DEPTH, oxide=ox * fac, **MODELS[m])
                ok = r.FIN[:, 4] == 0; F = r.FIN[ok]; x = F[:, 0] * R2 + (F[:, 1] * R2 + F[:, 2] * R2) * R2; grp = (np.arange(len(r.FIN)) % NG)[ok]
                np.savez_compressed(f, d=x, grp=grp)
            d, e, nb = depths(x, grp, dose, levels); rel = d / np.array(sd) - 1; keep[(pn, m, ox)] = x
            log('   %-8s ' % m + ' | '.join('%.0f +- %.0f (%+.1f +- %.1f %%; %d)' % (a, b, 100 * r, 100 * b / q, n) for a, b, r, q, n in zip(d, e, rel, sd, nb))
                + ('   within 10 % at every level' if np.all(np.abs(rel) <= 0.10) else ''))

log('')
log('=== 3. overlays written: overlays/sim_panel_b.png, sim_panel_e.png, sim_panel_f.png')
COL = {'P1 REF': (31, 119, 180), 'P1 W': (255, 127, 14), 'P1 no damage': (44, 160, 44), 'srim no damage': (214, 39, 40)}
W, H, X1, Y0, Y1 = 620, 420, 6000.0, 15.5, 19.0
for pn, (dose, th, levels, dirv) in PAN.items():
    im = Image.new('RGB', (2 * W, H + 40), 'white'); dr = ImageDraw.Draw(im)
    for k, ox in enumerate((0.0, 10.0)):
        px = lambda x: k * W + 40 + x / X1 * (W - 60); py = lambda y: 20 + (Y1 - y) / (Y1 - Y0) * (H - 40)
        dr.rectangle([px(0), py(Y1), px(X1), py(Y0)], outline='black')
        for L in levels:
            dr.line([px(0), py(np.log10(L)), px(X1), py(np.log10(L))], fill=(190, 190, 190))
        for xt in range(0, 6001, 1000):
            dr.line([px(xt), py(Y0), px(xt), py(Y0) - 5], fill='black'); dr.text((px(xt) - 10, py(Y0) + 3), str(xt), fill='black')
        for yt in (16, 17, 18, 19):
            dr.text((px(0) - 30, py(yt) - 5), '1e%d' % yt, fill='black')
        curves = [(m, keep[(pn, m, ox)]) for m in MODELS] + [(m, np.load(os.path.join(RUNS, '%s_nominal__%s__ox%g.npz' % (pn, m.replace(' ', '_'), ox)))['d']) for m in ('P1 no damage', 'srim no damage')]
        for j, (m, x) in enumerate(curves):
            c, y = hist(x, dose, IONS); pts = [(px(a), py(max(b, Y0))) for a, b in zip(c, y) if a <= X1]
            dr.line(pts, fill=COL[m], width=2); dr.text((px(3500), py(Y1) + 8 + 12 * j), m + (' (dose corrected)' if m in MODELS else ''), fill=COL[m])
        s = load(pn)
        for a, b in zip(s[:, 0] * 1e4, s[:, 1]):
            if a <= X1 and Y0 <= b <= Y1:
                dr.ellipse([px(a) - 1.5, py(b) - 1.5, px(a) + 1.5, py(b) + 1.5], fill='black')
        dr.text((px(300), py(Y1) + 4), 'panel %s, oxide %g A; black: SIMS; depth normal to (110) in A' % (pn, ox), fill='black')
    im.save(os.path.join(here, 'overlays', 'sim_panel_%s.png' % pn))
