"""Phase 5aa: arsenic into amorphous silicon (Cai Fig. 7) with the amorphous engine, and arsenic 5 keV in the
crystal (Cai Fig. 8), as fixed in validation/phase5aa/METRIC.md.   usage: python validation/phase5aa/compare_p11.py
"""
import json, os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
import openimplant as oi
from openimplant import crystal as C
from openimplant.validation import cases
DATA = os.path.join(root, 'data', 'cai1999'); TOL = 0.10; NG = 20
logf = open(os.path.join(here, 'compare_p11.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()
def load(name):
    d = np.loadtxt(os.path.join(DATA, name + '.csv'), delimiter=',', skiprows=2); return d[np.argsort(d[:, 0], kind='stable')]
res = {}

# ---------------------------------------------------------------- Part 1: Fig. 7, amorphous
d = load('fig7_sims_180keV_amorphous'); zs = d[:, 0] * 1e4; ys = d[:, 1]; lin = 10 ** ys
def moments(z, w):
    n = np.trapezoid(w, z); rp = np.trapezoid(w * z, z) / n
    return rp, np.sqrt(np.trapezoid(w * (z - rp) ** 2, z) / n)
def first_crossing(z, y, L):
    idx = np.where(y >= L)[0]
    if len(idx) == 0 or idx[0] == 0:
        return np.nan
    i = idx[0]
    return z[i - 1] + (L - y[i - 1]) / (y[i] - y[i - 1]) * (z[i] - z[i - 1])
def quantities(z, y):
    """Rp, dRp on 0-3000 A, depth of the maximum, falling-side depths k = 1..6, rising-side depths k = 1, 2"""
    m = (z >= 0) & (z <= 3000); rp, dr = moments(z[m], 10 ** y[m]); ymax = y.max(); q = dict(Rp=rp, dRp=dr, peak=z[int(np.argmax(y))])
    for k in range(1, 7):
        if ymax - 0.5 * k >= 15.0:
            r = M.deepest_crossing(z, y, ymax - 0.5 * k); q['fall%d' % k] = np.nan if r is None else r[0]
    for k in (1, 2):
        q['rise%d' % k] = first_crossing(z, y, ymax - 0.5 * k)
    return q
qs = quantities(zs, ys)
log('=== Part 1: As 180 keV into amorphous Si (Cai Fig. 7), amorphous engine (SRIM-2013 physics), 200,000 ions, 50 A bins')
log('SIMS: maximum 10^%.2f; ' % ys.max() + ', '.join('%s %.0f' % (k, v) for k, v in qs.items()))
edges = np.arange(0.0, 4050.0, 50.0); zc = 0.5 * (edges[:-1] + edges[1:])
for row, layers in (('bare', ['Si']), ('16 A SiO2 on top', [('SiO2', 16.0), 'Si'])):
    ti = cases.trim_input('As', 180, layers, 1, 0, 8000)
    r = oi.simulate(ti, n_ions=200000); x = r.stopped_positions()[:, 0]; n = len(r.FIN); grp = np.arange(len(x)) % NG
    off = 16.0 if len(layers) == 2 else 0.0
    def qof(xx, nn):
        with np.errstate(divide='ignore'):
            y = np.log10(np.histogram(xx, edges)[0] * 1e13 / (nn * 50e-8))
        y[~np.isfinite(y)] = -30.0
        return quantities(zc, y), y.max()
    full, ymax = qof(x, n); jk = [qof(x[grp != g], n * (NG - 1) / NG)[0] for g in range(NG)]
    log('%s: %d of %d ions stopped; maximum 10^%.2f (for 1e13 cm^-2)' % (row, len(x), n, ymax))
    out = {}
    for k in full:
        v = np.array([j[k] for j in jk]); e = float(np.sqrt((NG - 1) / NG * np.nansum((v - np.nanmean(v)) ** 2)))
        rel = full[k] / qs[k] - 1; tol = max(TOL * qs[k], 50.0) if k.startswith('rise') else TOL * qs[k]
        ok = abs(full[k] - qs[k]) <= tol; out[k] = dict(sim=full[k], err=e, sims=qs[k], rel=rel, agrees=bool(ok))
        log('   %-6s SIMS %6.0f A | simulation %6.0f +- %-3.0f A (%+5.1f %%)%s' % (k, qs[k], full[k], e, 100 * rel, '  AGREES' if ok else ''))
    res['fig7|' + row] = out

# ---------------------------------------------------------------- Part 2: Fig. 8, As 5 keV in the crystal
BINW = 10.0; IONS = 102400
def levels_data(name):
    d = load(name); cmax = d[:, 1].max(); out = {}
    for k in range(1, 9):
        L = cmax - 0.5 * k
        if L < 16.0:
            break
        r = M.deepest_crossing(d[:, 0] * 1e4, d[:, 1], L)
        if r is not None:
            out[k] = r[0]
    return cmax, out
def levels_sim(x, depth, ks):
    edges = np.arange(0.0, depth + BINW, BINW); c = 0.5 * (edges[:-1] + edges[1:])
    with np.errstate(divide='ignore'):
        y = np.log10(np.histogram(x, edges)[0].astype(float))
    y[~np.isfinite(y)] = -30.0
    return {k: (np.nan if M.deepest_crossing(c, y, y.max() - 0.5 * k) is None else M.deepest_crossing(c, y, y.max() - 0.5 * k)[0]) for k in ks}
log('')
log('=== Part 2: As 5 keV, 1e12 cm^-2, damage off, %d ions, 10 A bins (Cai Fig. 8); depth (A) at C_max x 10^(-k/2)' % IONS)
cands = {'srim': {}}
for nme, kw in M.variants('As').items():
    if nme != 'srim':
        cands[nme] = kw
fit = {c: [] for c in cands}
for curve, name, tilt, twist in (('As 5 keV 0/0', 'fig8_sims_0_0', 0, 0), ('As 5 keV 10/22', 'fig8_sims_10_22', 10, 22)):
    cmax, dl = levels_data(name)
    for ox in (3.0, 16.0):
        log('%s, oxide %g A | SIMS maximum 10^%.2f | levels k = %s | SIMS depth (A): %s' % (curve, ox, cmax, sorted(dl), ' '.join('%.0f' % dl[k] for k in sorted(dl))))
        for c, kw in cands.items():
            if ox == 16.0 and c != 'srim':
                continue
            try:
                r = C.implant_si('As', 5, 1e12, tilt=tilt, twist=twist, n_ions=IONS, depth=2000, oxide=ox, damage=False, **kw)
            except Exception as ex:
                log('   %-10s refused: %s' % (c, str(ex)[:110]))
                if ox == 3.0:
                    fit[c].append(False)
                continue
            okm = r.FIN[:, 4] == 0; x = r.FIN[okm, 0]; grp = (np.arange(len(r.FIN)) % NG)[okm]
            full = levels_sim(x, 2000 + ox, sorted(dl)); jk = [levels_sim(x[grp != g], 2000 + ox, sorted(dl)) for g in range(NG)]
            cells = []; ok = True; rel = {}
            for k in sorted(dl):
                v = np.array([j[k] for j in jk]); e = float(np.sqrt((NG - 1) / NG * np.nansum((v - np.nanmean(v)) ** 2)))
                nb = int(np.count_nonzero(x >= full[k])) if np.isfinite(full[k]) else 0
                if nb < 20:
                    cells.append('(no tail)'); ok = False; rel[k] = None; continue
                rr = full[k] / dl[k] - 1; rel[k] = rr; ok = ok and abs(rr) <= TOL
                cells.append('%5.0f+-%-2.0f(%+5.1f%%)' % (full[k], e, 100 * rr))
            log('   %-10s ' % c + ' '.join(cells) + ('   FITS' if ok else ''))
            res['fig8|%s|ox%g|%s' % (curve, ox, c)] = dict(fits=ok, rel=rel)
            if ox == 3.0:
                fit[c].append(ok)
passed = [c for c in cands if len(fit[c]) == 2 and all(fit[c])]
log('Part 2, oxide 3 A, fits (0/0, 10/22): ' + '; '.join('%s %s' % (c, ' '.join('Y' if q else 'n' for q in fit[c])) for c in cands))
log('PART 2 RESULT: ' + (', '.join(passed) + ' pass(es)' if passed else 'no candidate passes'))
res['part2_passed'] = passed
json.dump(res, open(os.path.join(here, 'compare_p11.json'), 'w', newline='\n'), indent=1, default=float)
