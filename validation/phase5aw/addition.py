"""Phase 5aw, ADDITIONS after the result was seen:
(1) the on-axis curves with the 15 A oxide of the sensitivity row (the off-axis rows had it, the on-axis ones not);
(2) the absolute scale of the SIMS: height of the highest SIMS band in each panel against the simulated maxima;
(3) an overlay of the 36 crossings on the page image (runs/overlay_fig3.png, overlay_fig4.png) for inspection.
usage: python validation/phase5aw/addition.py
"""
import os, sys
import numpy as np
import pypdfium2 as pdfium
from PIL import Image, ImageDraw
from scipy import ndimage
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a')); sys.path.insert(0, here)
logf = open(os.path.join(here, 'addition.log'), 'w', newline=chr(10))
def log(s):
    print(s, flush=True); logf.write(s + chr(10))
import compare as M
from openimplant import crystal as C
import digitise_klein as D
IONS = 102400; DOSE = 1e13; LEVELS = (17.0, 16.5, 16.0)

log('(1) on axis with a 15 A oxide, preset boron_imsil: depth (nm) at 1e17, 10^16.5, 1e16 and deviation from SIMS')
SIMS0 = {15: (253.3, 280.3, 296.0), 35: (402.8, 432.9, 456.6)}
for kev in (15, 35):
    binw = 25.0 if kev == 15 else 50.0; edges = np.arange(0.0, 9000.0 + binw, binw); c = 0.5 * (edges[:-1] + edges[1:])
    for ox in (0.0, 15.0):
        r = C.implant_si('B', kev, DOSE, tilt=0.0, twist=0.0, n_ions=IONS, depth=5000 if kev == 15 else 8000, oxide=ox, preset='boron_imsil')
        x = r.FIN[r.FIN[:, 4] == 0, 0]
        with np.errstate(divide='ignore'):
            y = np.log10(np.histogram(x, edges)[0] * DOSE / (IONS * binw * 1e-8))
        y[~np.isfinite(y)] = -30.0; d = [M.deepest_crossing(c, y, L)[0] / 10.0 for L in LEVELS]
        log('   %d keV, oxide %2.0f A: %s | simulated maximum %.2e' % (kev, ox, ' | '.join('%.1f (%+.1f %%)' % (a, 100 * (a / b - 1)) for a, b in zip(d, SIMS0[kev])),
                                                                 np.convolve(10 ** y, np.ones(3) / 3, mode='same').max()))

g = np.asarray(pdfium.PdfDocument(D.PDF)[2].render(scale=400 / 72, grayscale=True).to_pil())
dark = g < 128
holes = ndimage.binary_fill_holes(dark) & ~dark; lab, n = ndimage.label(holes); size = ndimage.sum(holes, lab, np.arange(1, n + 1))
band = ndimage.binary_opening(dark | np.isin(lab, np.flatnonzero(size < 200) + 1), structure=np.ones((7, 7), bool))
log(''); log('(2) highest point of the SIMS bands in each panel (the 4 / 9 deg curves; depth window 20-150 nm) and the 0 deg plateau; simulated maxima for comparison')
dec = np.array([18.0, 17.0, 16.0, 15.0])
for name, p in D.PAN.items():
    cols = np.arange(int(p['left']) + 30, int(p['right']) - 30); best = None
    for cc in cols:
        dep = D.depth_of(p, cc, p['yl'][1])
        if not 20 <= dep <= 150:
            continue
        rr = np.flatnonzero(band[int(p['top']) + 5:int(p['yl'][3]), cc])
        if len(rr):
            row = int(p['top']) + 5 + rr[0] + 3.5                # centre of a 7 px band edge
            rl = np.interp(row, p['yl'], dec); best = max(best or 0.0, float(rl))
    log('   %s (%d keV, rotation %d): top of the SIMS bands at 10^%.2f = %.2e cm^-3' % (name, p['kev'], p['rot'], best, 10 ** best))
for kev in (15, 35):
    for tilt, tw in ((0, 0), (9, 30)):
        z = np.load(os.path.join(here, 'runs', 'B%d_t%d_r%d_boron_imsil.npz' % (kev, tilt, tw)))['x']; binw = 50.0
        h = np.histogram(z, np.arange(0, 9000, binw))[0] * DOSE / (IONS * binw * 1e-8)
        log('   simulated, preset, %d keV, tilt %d, rotation %d: maximum %.2e cm^-3' % (kev, tilt, tw, np.convolve(h, np.ones(3) / 3, mode='same').max()))

import csv
rgb = Image.fromarray(g).convert('RGB'); dr = ImageDraw.Draw(rgb)
for r in csv.DictReader(l for l in open(os.path.join(root, 'data', 'klein1990', 'crossings.csv')) if not l.startswith('#')):
    p = D.PAN[r['figure']]; L = float(r['log10_conc']); ks = sorted(p['xt'])
    # invert depth_of at the level row: iterate once
    col = p['left'] + 100.0
    for _ in range(3):
        row = float(D.row_of(p, L, col)); cols_ = np.array([p['xt'][k] for k in ks]) + D.KX * (row - p['xrow']); a, b = np.polyfit(ks, cols_, 1); col = a * float(r['depth_nm']) + b
    colr = {'0': (255, 0, 0), '4': (0, 160, 0), '9': (0, 0, 255)}[r['tilt_deg']]
    dr.ellipse((col - 7, row - 7, col + 7, row + 7), outline=colr, width=3)
rgb.crop((600, 400, 1650, 1850)).save(os.path.join(here, 'runs', 'overlay_fig3.png')); rgb.crop((1900, 400, 2950, 1850)).save(os.path.join(here, 'runs', 'overlay_fig4.png'))
log(''); log('(3) overlays written: runs/overlay_fig3.png, runs/overlay_fig4.png (red 0 deg, green 4 deg, blue 9 deg)')
