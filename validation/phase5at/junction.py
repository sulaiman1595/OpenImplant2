"""Phase 5at: junction depth (depth at 1e18 cm^-3), maximum concentration and retained fraction against tilt angle,
both engines against Tables 6-7 and 6-11 of Claudio's thesis (Surrey 2004), as fixed in validation/phase5at/METRIC.md.
usage: python validation/phase5at/junction.py
"""
import json, os, sys, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C, engine
from openimplant.validation import cases
RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True)
IONS = 102400; NG = 20; BIN = 25.0; DOSE = 5e14; TILTS = (0, 15, 30, 45, 60); LEVEL = 1e18
# measured: X_j (nm), peak concentration (cm^-3), retained dose (cm^-2)
MEAS = {'B a-Si': ((95, 94, 90, 84, 76), (1.03e20, 1.04e20, 1.04e20, 1.05e20, 1.1e20), (5.0e14, 5.0e14, 4.7e14, 4.5e14, 3.7e14)),
        'B c-Si': ((216, 177, 157, 122, 109), (5.1e19, 5.4e19, 6.8e19, 7.8e19, 1.0e20), (4.8e14, 4.6e14, 4.2e14, 4.1e14, 4.0e14)),
        'Sb a-Si': ((90, 86, 79, 70, 59), (1.66e20, 1.75e20, 1.75e20, 1.93e20, 2.12e20), (5.0e14, 5.0e14, 5.1e14, 4.9e14, 4.8e14))}
logf = open(os.path.join(here, 'junction.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def cached(tag, fn):
    f = os.path.join(RUNS, tag + '.npz')
    if not os.path.exists(f):
        t = time.time(); x = fn(); np.savez_compressed(f, x=x); print('   run %s: %.0f s' % (tag, time.time() - t), flush=True)
    return np.load(f)['x']


def amorphous(ion, kev, tilt):
    F = engine.simulate(cases.trim_input(ion, kev, ['Si'], 1, tilt, 6000.0), n_ions=IONS).FIN
    return np.where(F[:, 4] == 0, F[:, 0], np.nan)              # nan: not stopped in the target


def crystal(tilt, twist, oxide, kw):
    r = C.implant_si('B', 10, DOSE, tilt=float(tilt), twist=float(twist), n_ions=IONS, depth=6000, oxide=float(oxide), **kw)
    return np.where(r.FIN[:, 4] == 0, r.FIN[:, 0], np.nan)


def measures(xall):
    grp = np.arange(len(xall)) % NG; edges = np.arange(0.0, 6500.0 + BIN, BIN); c = 0.5 * (edges[:-1] + edges[1:])
    def one(sel, nn):
        x = xall[sel]; x = x[np.isfinite(x)]; h = np.histogram(x, edges)[0] * DOSE / (nn * BIN * 1e-8)
        with np.errstate(divide='ignore'):
            y = np.log10(h)
        y[~np.isfinite(y)] = -30.0; q = M.deepest_crossing(c, y, np.log10(LEVEL))
        return np.array([np.nan if q is None else q[0] / 10.0, np.convolve(h, np.ones(3) / 3, mode='same').max(), len(x) / nn])
    full = one(np.ones(len(xall), bool), len(xall)); jk = np.array([one(grp != g, len(xall) * (NG - 1) / NG) for g in range(NG)])
    return full, np.sqrt((NG - 1) / NG * np.nansum((jk - np.nanmean(jk, 0)) ** 2, 0))


res = {}
log('Phase 5at: junction depth X_j (depth at 1e18 cm^-3, nm), maximum concentration, retained fraction; nominal dose 5e14; %d ions' % IONS)
log(''); log('=== Part 1: amorphous engine against the pre-amorphised wafers')
for name, ion, kev in (('B a-Si', 'B', 10), ('Sb a-Si', 'Sb', 70)):
    xj, pk, ds = MEAS[name]
    for k, tilt in enumerate(TILTS):
        v, e = measures(cached('am_%s_t%d' % (ion, tilt), lambda: amorphous(ion, kev, tilt)))
        res['%s|%d' % (name, tilt)] = dict(xj=v[0], err=e[0], peak=v[1], retained=v[2])
        log('   %-8s tilt %2d | X_j %5.1f +- %.1f against %3d (%+5.1f %%)%s | maximum %.2e against %.2e (%+3.0f %%) | retained %.2f against %.2f'
            % (name, tilt, v[0], e[0], xj[k], 100 * (v[0] / xj[k] - 1), '  agrees' if abs(v[0] / xj[k] - 1) <= 0.10 else '        ', v[1], pk[k], 100 * (v[1] / pk[k] - 1), v[2], ds[k] / DOSE))
log(''); log('=== Part 2: crystal engine, B 10 keV into (100) Si, against the crystalline wafers')
xj, pk, ds = MEAS['B c-Si']; SET = {'default': {}, 'boron_imsil': dict(preset='boron_imsil')}; verdict = {}
for ox in (0.0, 15.0):
    for sname, kw in SET.items():
        log('   -- oxide %g A, %s' % (ox, sname))
        for k, tilt in enumerate(TILTS):
            cells = []; oks = []
            for tw in ((0.0,) if tilt == 0 else (0.0, 22.5, 45.0)):
                v, e = measures(cached('cr_%s_t%d_tw%g_ox%g' % (sname, tilt, tw, ox), lambda: crystal(tilt, tw, ox, kw)))
                res['B c-Si|%s|ox%g|%d|tw%g' % (sname, ox, tilt, tw)] = dict(xj=v[0], err=e[0], peak=v[1], retained=v[2])
                oks.append(abs(v[0] / xj[k] - 1) <= 0.10)
                cells.append('twist %4.1f: X_j %5.1f +- %.1f (%+5.1f %%), max %.1e, retained %.2f' % (tw, v[0], e[0], 100 * (v[0] / xj[k] - 1), v[1], v[2]))
            tag = '' if tilt == 0 else ('   FITS' if all(oks) else '   DEPENDS ON TWIST' if any(oks) else '')
            if tilt and sname == 'boron_imsil':
                verdict.setdefault(ox, []).append(all(oks))
            log('   tilt %2d (measured X_j %3d, max %.1e, retained %.2f) | ' % (tilt, xj[k], pk[k], ds[k] / DOSE) + ' | '.join(cells) + tag)
log(''); log('VERDICT (boron_imsil, tilt 15-60): ' + '; '.join('oxide %g A: %d of 4 tilts fit' % (ox, sum(v)) for ox, v in verdict.items()))
json.dump(res, open(os.path.join(here, 'junction.json'), 'w', newline='\n'), indent=1, default=float)
