"""Phase 5f, step 1: SIMS curves of Cai et al., arXiv physics/9901056, Figs. 1-3 (boron, 1e13 cm^-2,
15 / 35 / 80 keV; <100> 0/0, <110> 0/0, <100> 7/30), read from the vector paths of page 9.

In the PDF each plot has: one frame rectangle (stroke width 7.88 before the page matrix), thick
curves (5.25: "the thick lines are SIMS data"), thin curves (0.88: simulations of the paper, not
used) and tick paths.  Axis values at the frame edges are the printed tick labels (given below).
Check of the mapping: the minor ticks of the logarithmic axis (the thin path with the most points)
must fall on 2..9 x 10^k; the largest deviation is reported in decades.
Curves are assigned to energies by their depth extent (deepest = 80 keV), as the labels show.
Point error written to the CSV: half the stroke width of the thick line, in data units.
Output: data/cai1999/figN_sims_EkeV.csv (depth_um, log10 conc, errors) and figN.json.
usage: python validation/phase5f/extract_cai.py
"""
import ctypes, hashlib, json, os
import numpy as np
import pypdfium2 as pdfium, pypdfium2.raw as R
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
PDF = os.path.join(root, 'refs', 'Phenomenological electronic stopping power model.pdf')
OUT = os.path.join(root, 'data', 'cai1999'); os.makedirs(OUT, exist_ok=True)
# figure -> (depth at left / right frame edge in 1e3 A, log10 conc at bottom / top, condition)
FIGS = {'fig1': (0.0, 7.5, 15.0, 18.0, 'B 1e13 cm^-2, <100>, tilt/rotation 0/0'),
        'fig2': (0.0, 10.0, 15.0, 18.0, 'B 1e13 cm^-2, <110>, tilt/rotation 0/0'),
        'fig3': (0.0, 6.0, 15.0, 19.0, 'B 1e13 cm^-2, <100>, tilt 7, rotation 30')}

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
frames = sorted([p for p in paths if p[0] == 7.88], key=lambda p: -p[1][:, 1].max())      # top of the page first
sha = hashlib.sha256(open(PDF, 'rb').read()).hexdigest()
for (name, (x0, x1, y0, y1, cond)), fr in zip(FIGS.items(), frames):
    L, Rr, B, T = fr[1][:, 0].min(), fr[1][:, 0].max(), fr[1][:, 1].min(), fr[1][:, 1].max()
    inside = [p for p in paths if p[0] != 7.88 and p[1][:, 0].min() >= L - 1 and p[1][:, 0].max() <= Rr + 1
              and p[1][:, 1].min() >= B - 1 and p[1][:, 1].max() <= T + 1]
    to_x = lambda px: x0 + (px - L) / (Rr - L) * (x1 - x0)
    to_y = lambda py: y0 + (py - B) / (T - B) * (y1 - y0)
    # check: minor ticks of the log axis
    ticks = max([p for p in inside if p[0] == 0.88], key=lambda p: len(p[1]))[1]
    yt = np.unique(np.round(to_y(ticks[:, 1]), 4)); yt = yt[(yt > y0 + 1e-3) & (yt < y1 - 1e-3)]
    pred = np.array([k + np.log10(mm) for k in range(int(y0), int(y1)) for mm in range(1, 10)])
    dev = max(abs(pred - v).min() for v in yt)
    thick = sorted([p for p in inside if p[0] == 5.25], key=lambda p: p[1][:, 0].max())
    assert len(thick) == 3
    half = 0.5 * 5.25 * thick[0][2]                      # half stroke width in page points
    ex = half / (Rr - L) * (x1 - x0) * 0.1               # um
    ey = half / (T - B) * (y1 - y0)
    meta = dict(figure=name, condition=cond, source='arXiv physics/9901056 page 9', pdf_sha256=sha,
                frame_pt=[float(L), float(Rr), float(B), float(T)], axis=[x0, x1, y0, y1],
                log_tick_check_decades=float(dev), n_log_ticks=int(len(yt)), point_error=dict(depth_um=ex, log10=ey), curves={})
    for kev, p in zip((15, 35, 80), thick):
        d = to_x(p[1][:, 0]) * 0.1; c = to_y(p[1][:, 1])        # 1e3 A -> um
        f = os.path.join(OUT, '%s_sims_%dkeV.csv' % (name, kev))
        with open(f, 'w', newline='\n') as fh:
            fh.write('# Cai et al. arXiv physics/9901056 %s, SIMS, B %d keV (%s); vector path, validation/phase5f/extract_cai.py\n' % (name, kev, cond))
            fh.write('depth_um,log10_conc,err_depth_um,err_log10\n')
            for a, b in zip(d, c):
                fh.write('%.6f,%.5f,%.6f,%.5f\n' % (a, b, ex, ey))
        meta['curves']['%dkeV' % kev] = dict(points=int(len(d)), max_log10=float(c.max()), depth_range_um=[float(d.min()), float(d.max())])
    json.dump(meta, open(os.path.join(OUT, name + '.json'), 'w', newline='\n'), indent=1)
    print('%s: log-axis tick check %.4f decades over %d ticks | half line width = %.4f um, %.4f decades | ' % (name, dev, len(yt), ex, ey)
          + ', '.join('%s: %d points, peak 10^%.2f, to %.3f um' % (k, v['points'], v['max_log10'], v['depth_range_um'][1]) for k, v in meta['curves'].items()))
