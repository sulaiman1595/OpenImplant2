"""Phase 5m, step 1: curves of Cai, Snell, Beardmore, Groenbech-Jensen, arXiv physics/9901057 (phosphorus
into silicon), Figs. 1-4, 6, 7, read from the vector paths of the PDF.

In each plot (gnuplot output): thick paths (0.60) are the frame, the grid ticks and the logarithmic
minor ticks; thin paths (0.30) are the curves, drawn in the order of the legend.  The SIMS curve is the
LAST thin path of a plot; in Figs. 2 and 3 the first thin path is the SIMS curve at 3e13 cm^-2.
The SIMS data are themselves digitised by Cai et al. from Wilson, J. Appl. Phys. 60, 2797 (1986) and
Schreutelkamp et al., NIM B 55, 615 (1991): 11-16 points per curve in Figs. 2-4, 6, 7.
Axes: depth 0 at the left frame edge, the printed major-tick step per vertical tick path; concentration
from the groups of minor ticks (the top of each group is a decade; the highest is 1e18, as printed).
Check: the minor ticks must fall on log10(2..9) within a decade.
Output: data/cai1999p/figN_<curve>.csv, data/cai1999p/extract.json
usage: python validation/phase5m/extract_cai_p.py
"""
import ctypes, hashlib, json, os
import numpy as np
import pypdfium2 as pdfium, pypdfium2.raw as R
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
PDF = os.path.join(root, 'refs', 'Cai1999_phosphorus_arXiv_physics_9901057.pdf')
OUT = os.path.join(root, 'data', 'cai1999p'); os.makedirs(OUT, exist_ok=True)
logf = open(os.path.join(here, 'extract_cai_p.log'), 'w', newline='\n')
def log(s):
    print(s); logf.write(s + '\n')
# figure: (page index, y range of the frame on the page, depth step per major tick (A), condition, names of the thin paths in order)
FIGS = {'fig1': (5, (355, 505), 500.0, 'P 15 keV, <100>, tilt 0 / rotation 0, 1e13 cm^-2', ['bca', 'reed', 'sims']),
        'fig2': (5, (155, 305), 1000.0, 'P 50 keV, <100>, 0/0, 1e13 cm^-2 (sims) and 3e13 (sims3e13)', ['sims3e13', 'bca', 'reed', 'sims']),
        'fig3': (6, (517, 667), 2000.0, 'P 100 keV, <100>, 0/0, 1e13 cm^-2 (sims) and 3e13 (sims3e13)', ['sims3e13', 'bca', 'reed', 'sims']),
        'fig4': (7, (517, 667), 2000.0, 'P 200 keV, <100>, 0/0, 3e13 cm^-2', ['bca', 'reed', 'sims']),
        'fig6': (8, (517, 667), 1000.0, 'P 100 keV, <100>, tilt 10 / rotation 15, 1e13 cm^-2', ['bca', 'reed', 'sims']),
        'fig7': (8, (321, 471), 2000.0, 'P 200 keV, <100>, tilt 8 / rotation 18, 3e13 cm^-2', ['bca', 'reed', 'sims'])}
doc = pdfium.PdfDocument(PDF); sha = hashlib.sha256(open(PDF, 'rb').read()).hexdigest()


def paths(pg):
    """(stroke width, points, sub-paths) per path object; a sub-path starts at every move-to"""
    out = []
    for o in doc[pg].get_objects(max_depth=3):
        if o.type != 2:
            continue
        w = ctypes.c_float(); R.FPDFPageObj_GetStrokeWidth(o.raw, w); m = o.get_matrix(); pts = []; subs = []
        for i in range(R.FPDFPath_CountSegments(o.raw)):
            s = R.FPDFPath_GetPathSegment(o.raw, i); x = ctypes.c_float(); y = ctypes.c_float()
            R.FPDFPathSegment_GetPoint(s, x, y)
            if R.FPDFPathSegment_GetType(s) == R.FPDF_SEGMENT_MOVETO:
                subs.append([])
            subs[-1].append(m.on_point(x.value, y.value)); pts.append(m.on_point(x.value, y.value))
        out.append((round(w.value * abs(m.a), 2), np.array(pts), [np.array(q) for q in subs]))
    return out


def curve_only(subs):
    """drop the legend sample (a 2-point horizontal sub-path) and join the rest in drawing order"""
    keep = [q for q in subs if not (len(q) == 2 and abs(q[0, 1] - q[1, 1]) < 0.01)]
    return np.vstack(keep), len(subs) - len(keep)


meta = dict(source='arXiv physics/9901057', pdf_sha256=sha, figures={})
for name, (pg, (ylo, yhi), step, cond, order) in FIGS.items():
    P = [p for p in paths(pg) if p[1][:, 1].min() >= ylo and p[1][:, 1].max() <= yhi]
    thick = [p[1] for p in P if p[0] == 0.6]; thin = [curve_only(p[2]) for p in P if p[0] == 0.3]
    assert len(thin) == len(order), (name, len(thin))
    L = min(p[:, 0].min() for p in thick); B = min(p[:, 1].min() for p in thick); T = max(p[:, 1].max() for p in thick)
    # vertical major-tick paths: 4 points at one x, spanning the frame; excluding the frame edges
    xt = sorted(set(round(float(p[0, 0]), 2) for p in thick if len(p) == 4 and np.ptp(p[:, 0]) < 0.01 and p[0, 0] > L + 1))
    dx = float(np.mean(np.diff([L] + xt)))
    # minor-tick groups of the logarithmic axis: paths much wider than high, not spanning the frame height
    groups = sorted([p for p in thick if np.ptp(p[:, 0]) > 100 and np.ptp(p[:, 1]) < 40 and len(p) >= 8], key=lambda p: p[:, 1].max())
    tops = [float(g[:, 1].max()) for g in groups]
    dec = float(np.mean(np.diff(tops))) if len(tops) > 1 else 34.9
    ytop = tops[-1]                                        # = 1e18
    to_x = lambda px: (px - L) / dx * step
    to_y = lambda py: 18.0 + (py - ytop) / dec
    # check: minor ticks at log10(2..9)
    ty = np.unique(np.round(np.concatenate([g[:, 1] for g in groups]), 2)); frac = (to_y(ty) % 1.0)
    pred = np.log10(np.arange(1, 10)); dev = max(min(abs(f - pred).min(), abs(f - 1.0)) for f in frac)
    fm = dict(condition=cond, frame_left=float(L), tick_px=dx, depth_step_A=step, decade_px=dec, y_1e18=ytop,
              log_tick_check_decades=float(dev), curves={})
    for cname, (p, nkey) in zip(order, thin):
        assert nkey == 1, (name, cname, nkey)               # exactly one legend sample per curve
        d = to_x(p[:, 0]); c = to_y(p[:, 1])
        with open(os.path.join(OUT, '%s_%s.csv' % (name, cname)), 'w', newline='\n') as fh:
            fh.write('# Cai et al. arXiv physics/9901057 %s, %s (%s); vector path, validation/phase5m/extract_cai_p.py\n' % (name, cname, cond))
            fh.write('depth_A,log10_conc\n')
            for a, b in zip(d, c):
                fh.write('%.2f,%.5f\n' % (a, b))
        fm['curves'][cname] = dict(points=int(len(d)), peak_log10=float(c.max()), peak_depth_A=float(d[c.argmax()]), last_depth_A=float(d.max()))
    meta['figures'][name] = fm
    log('%s (%s): tick %.2f px = %g A, decade %.2f px, log-tick check %.4f decades' % (name, cond, dx, step, dec, dev))
    for cname, v in fm['curves'].items():
        log('   %-9s %3d points, peak 10^%.2f at %5.0f A, to %5.0f A' % (cname, v['points'], v['peak_log10'], v['peak_depth_A'], v['last_depth_A']))
json.dump(meta, open(os.path.join(OUT, 'extract.json'), 'w', newline='\n'), indent=1)
