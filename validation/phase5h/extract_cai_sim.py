"""Phase 5h: the simulated curves of Cai et al. arXiv physics/9901056 Figs. 1-3 (thin lines, stroke 0.88,
the three that do not span the whole frame; UT-MARLOWE with the paper's stopping model, r_s0 = 1.109 A),
read from the vector paths with the same frame mapping as validation/phase5f/extract_cai.py.
Then the depth at C_max x 10^(-k/2) (Phase 5f metric, deepest crossing) for these curves, the SIMS curves
(data/cai1999) and the Phase 5g runs (validation/phase5g/runs, if present).
Output: data/cai1999/figN_sim_EkeV.csv, validation/phase5h/cai_sim_levels.log
usage: python validation/phase5h/extract_cai_sim.py
"""
import ctypes, json, os, sys
import numpy as np
import pypdfium2 as pdfium, pypdfium2.raw as R
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
PDF = os.path.join(root, 'refs', 'Phenomenological electronic stopping power model.pdf')
OUT = os.path.join(root, 'data', 'cai1999')
FIGS = {'fig1': (0.0, 7.5, 15.0, 18.0, 'B 1e13 cm^-2, <100>, tilt/rotation 0/0'),
        'fig2': (0.0, 10.0, 15.0, 18.0, 'B 1e13 cm^-2, <110>, tilt/rotation 0/0'),
        'fig3': (0.0, 6.0, 15.0, 19.0, 'B 1e13 cm^-2, <100>, tilt 7, rotation 30')}
FLOOR = 16.0
DEPTH = {15: 12000, 35: 20000, 80: 34000}
CANDS = ['srim'] + ['%s_%s_%s' % (c, q, b) for c in 'GF' for q in ('mean', 'local') for b in ('squ', 'lin')] + ['G_srimnorm', 'F_srimnorm']
RES = {}
logf = open(os.path.join(here, 'cai_sim_levels.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n')

page = pdfium.PdfDocument(PDF)[8]
paths = []
for o in page.get_objects(max_depth=3):
    if o.type != 2:
        continue
    w = ctypes.c_float(); R.FPDFPageObj_GetStrokeWidth(o.raw, w); m = o.get_matrix(); pts = []
    for i in range(R.FPDFPath_CountSegments(o.raw)):
        s = R.FPDFPath_GetPathSegment(o.raw, i); x = ctypes.c_float(); y = ctypes.c_float()
        R.FPDFPathSegment_GetPoint(s, x, y); pts.append(m.on_point(x.value, y.value))
    paths.append((round(w.value, 2), np.array(pts), abs(m.a)))
frames = sorted([p for p in paths if p[0] == 7.88], key=lambda p: -p[1][:, 1].max())


def levels(depth_A, logc):
    o = np.argsort(depth_A, kind='stable'); d = depth_A[o]; c = logc[o]; cmax = c.max(); out = {}
    for k in range(1, 9):
        L = cmax - 0.5 * k
        if L < FLOOR:
            break
        r = M.deepest_crossing(d, c, L)
        if r is not None:
            out[k] = r[0]
    return out


for (name, (x0, x1, y0, y1, cond)), fr in zip(FIGS.items(), frames):
    L, Rr, B, T = fr[1][:, 0].min(), fr[1][:, 0].max(), fr[1][:, 1].min(), fr[1][:, 1].max()
    inside = [p for p in paths if p[0] == 0.88 and p[1][:, 0].min() >= L - 1 and p[1][:, 0].max() <= Rr + 1
              and p[1][:, 1].min() >= B - 1 and p[1][:, 1].max() <= T + 1]
    span = lambda p: p[1][:, 1].min() <= B + 0.5 and p[1][:, 1].max() >= T - 0.5      # tick paths run from bottom to top
    sim = sorted([p for p in inside if not span(p)], key=lambda p: p[1][:, 0].max())
    assert len(sim) == 3, (name, len(sim))
    to_x = lambda px: x0 + (px - L) / (Rr - L) * (x1 - x0)
    to_y = lambda py: y0 + (py - B) / (T - B) * (y1 - y0)
    half = 0.5 * 0.88 * sim[0][2]; ex = half / (Rr - L) * (x1 - x0) * 0.1; ey = half / (T - B) * (y1 - y0)
    for kev, p in zip((15, 35, 80), sim):
        d = to_x(p[1][:, 0]) * 0.1; c = to_y(p[1][:, 1])
        with open(os.path.join(OUT, '%s_sim_%dkeV.csv' % (name, kev)), 'w', newline='\n') as fh:
            fh.write('# Cai et al. arXiv physics/9901056 %s, SIMULATION of the paper (thin line), B %d keV (%s); vector path, validation/phase5h/extract_cai_sim.py\n' % (name, kev, cond))
            fh.write('depth_um,log10_conc,err_depth_um,err_log10\n')
            for a, b in zip(d, c):
                fh.write('%.6f,%.5f,%.6f,%.5f\n' % (a, b, ex, ey))
        sims = np.loadtxt(os.path.join(OUT, '%s_sims_%dkeV.csv' % (name, kev)), delimiter=',', skiprows=2)
        ls = levels(sims[:, 0] * 1e4, sims[:, 1]); lc = levels(d * 1e4, c)
        log('%s B %d keV (%s): %d points, peak 10^%.2f; point error %.1f A' % (name, kev, cond, len(d), c.max(), ex * 1e4))
        log('   level k            ' + ' '.join('%7d' % k for k in sorted(ls)))
        log('   SIMS depth (A)     ' + ' '.join('%7.0f' % ls[k] for k in sorted(ls)))
        log('   Cai sim depth (A)  ' + ' '.join('%7.0f' % lc[k] if k in lc else '      -' for k in sorted(ls)))
        log('   Cai sim vs SIMS    ' + ' '.join('%+6.1f%%' % (100 * (lc[k] / ls[k] - 1)) if k in lc else '      -' for k in sorted(ls)))
        for cand in CANDS:
            f = os.path.join(root, 'validation', 'phase5g', 'runs', '%s_%d_%s.npz' % (name, kev, cand))
            if not os.path.exists(f):
                continue
            z = np.load(f); r = M.sim_levels_err(z['x'], z['grp'], DEPTH[kev], sorted(ls))
            RES.setdefault(cand, {}).setdefault(name, []).extend([r[k][0] / lc[k] - 1 for k in sorted(ls) if k in lc and np.isfinite(r[k][0])])
            log('   ours %-12s vs Cai sim ' % cand + ' '.join('%+6.1f%%' % (100 * (r[k][0] / lc[k] - 1)) if (k in lc and np.isfinite(r[k][0])) else '      -' for k in sorted(ls)))
log('')
log('summary: our Phase 5g runs against the simulated curves of Cai et al. (mean / worst depth difference over all levels)')
for cand, v in RES.items():
    log('   %-12s ' % cand + '  '.join('%s mean %+6.1f %% worst %+6.1f %%' % (f, 100 * np.mean(q), 100 * q[int(np.argmax(np.abs(q)))]) for f, q in ((f, np.array(v[f])) for f in sorted(v))))
