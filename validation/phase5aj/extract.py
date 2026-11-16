"""Phase 5aj: read the SIMS curves (and the paper's Crystal-TRIM histograms) of the SINGLE implants in Posselt, Maeder,
Lebedev, Groetzschel, "Multiple implantations into Si", Annual Report IIM 2005 (FZR-448) pp. 29-32, from the vector
drawing in refs/HZDR-Publications-1013.pdf (no digitising: the path points are the plotted points).
  Fig. 1(a): B 35 keV along [001], 5.6e15 (thick line) and 2.3e13 cm^-2 (thin line)
  Fig. 1(c): As 50 keV along [001], 1.2e13, 1.2e12, 8.1e10 cm^-2 (no pre-implant)
  Fig. 2(a): As 50 keV along [001], 1.3e14, 7.6e13, 1.1e13 cm^-2 (first step of sequence 2)
Axes: the frame path of each panel carries the tick marks; x = 0 ... 500 nm between the outer x ticks, one decade
between the long y ticks.  A curve is assigned to its fluence by its height (the profiles do not cross near the maximum).
Outputs: data/posselt2005/<fig>_<ion>_<fluence>_sims.csv and ..._ctrim.csv (depth_nm, conc_cm3), extract.log,
overlay_<fig>.png (the points drawn on the rendered page, for inspection).
usage: python validation/phase5aj/extract.py
"""
import os
import numpy as np
import pypdfium2 as pdfium
from PIL import Image, ImageDraw
import paths
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
OUT = os.path.join(root, 'data', 'posselt2005'); os.makedirs(OUT, exist_ok=True)
logf = open(os.path.join(here, 'extract.log'), 'w', newline='\n')
def log(s):
    print(s); logf.write(s + '\n')
# figure: (page index, frame path, log10 of the bottom of the y axis, decades, ion, {fluence: (SIMS path, histogram path)})
FIGS = {'fig1a': (30, 2, 16, 5, 'B35', {'5.6e15': (3, 5), '2.3e13': (4, 6)}),
        'fig1c': (30, 14, 14, 5, 'As50', {'1.2e13': (19, 18), '1.2e12': (15, 20), '8.1e10': (16, 17)}),
        'fig2a': (31, 2, 16, 4, 'As50', {'1.3e14': (3, 6), '7.6e13': (4, 7), '1.1e13': (8, 5)})}
SCALE = 4.0
for fig, (pidx, kframe, ylo, ndec, ion, curves) in FIGS.items():
    P = paths.page_paths(pidx); fr = P[kframe]; x0, y0, x1, y1 = fr['bbox']
    # long y ticks (length > 1.2 pt) give the decades; check that they are equidistant
    ty = sorted(set(round(a[1], 2) for a, b in zip(fr['pts'][:-1], fr['pts'][1:]) if a[2] == 2 and b[2] == 0 and abs(a[1] - b[1]) < 0.01 and 1.2 < abs(b[0] - a[0]) < 3))
    assert len(ty) == ndec + 1, (fig, ty)
    dec = np.diff(ty); assert np.ptp(dec) < 0.15, (fig, dec)
    kx = 500.0 / (x1 - x0); ky = ndec / (ty[-1] - ty[0])
    log('%s (page index %d): frame x %.2f-%.2f pt = 0-500 nm, y %.2f-%.2f pt = 1e%d-1e%d; decade ticks equidistant within %.2f pt' % (fig, pidx, x0, x1, ty[0], ty[-1], ylo, ylo + ndec, np.ptp(dec)))
    page = pdfium.PdfDocument(paths.PDF)[pidx]; H = page.get_height(); im = page.render(scale=SCALE).to_pil().convert('RGB')
    box = (int((x0 - 25) * SCALE), int((H - y1 - 10) * SCALE), int((x1 + 10) * SCALE), int((H - y0 + 10) * SCALE)); dr = ImageDraw.Draw(im)
    # order check: the SIMS paths sorted by maximum must have the order of the fluences
    order = sorted(curves, key=lambda f: -float(f)); hmax = [max(q[1] for q in P[curves[f][0]]['pts']) for f in order]
    assert hmax == sorted(hmax, reverse=True), (fig, hmax)
    for f in order:
        for kind, k, col in (('sims', curves[f][0], (255, 0, 0)), ('ctrim', curves[f][1], (0, 160, 0))):
            pts = np.array([(q[0], q[1]) for q in P[k]['pts']]); d = (pts[:, 0] - x0) * kx; c = ylo + (pts[:, 1] - ty[0]) * ky
            with open(os.path.join(OUT, '%s_%s_%s_%s.csv' % (fig, ion, f, kind)), 'w', newline='\n') as fh:
                fh.write('# Posselt et al., Annual Report IIM 2005 (FZR-448) p. %d, %s, %s along [001], %s cm^-2: %s; vector path %d of the page, validation/phase5aj/extract.py\n'
                         % (pidx, fig, ion, f, 'SIMS' if kind == 'sims' else "the paper's Crystal-TRIM histogram", k))
                fh.write('depth_nm,log10_conc\n')
                for a, b in zip(d, c):
                    fh.write('%.3f,%.4f\n' % (a, b))
            if kind == 'sims':
                lin = 10.0 ** c; I = float(np.sum(0.5 * (lin[1:] + lin[:-1]) * np.diff(d * 1e-7)))
                log('   %s %s cm^-2 SIMS: %d points, %.1f-%.1f nm, maximum 10^%.2f at %.0f nm, last point 10^%.2f; integral %.3g cm^-2 = %.2f x fluence'
                    % (ion, f, len(d), d[0], d[-1], c.max(), d[int(np.argmax(c))], c[-1], I, I / float(f)))
                for a, b in pts:
                    dr.ellipse([a * SCALE - 2, (H - b) * SCALE - 2, a * SCALE + 2, (H - b) * SCALE + 2], outline=col)
    im.crop(box).save(os.path.join(here, 'overlay_%s.png' % fig))
