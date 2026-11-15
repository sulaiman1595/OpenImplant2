"""Phase 5j: read the ion screening-length correction factors of the SRIM textbook, Fig. 3-25 (PDF page
124, scan), for the lightest ions.  Calibration from the scan itself: value axis from the tick marks
on the right frame (every 0.25) and the tick labels 0.5 / 1.0 / 1.5; atomic-number axis from the
x tick marks (every 10).  Check: nitrogen must give the 1.04 printed in Fig. 3-24.
usage: python validation/phase5j/read_fig325.py
"""
import os
import numpy as np, pypdfium2 as pdfium
from scipy import ndimage
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
PDF = os.path.join(root, 'refs', 'SRIM-The Stopping and Range of Ions in Matter (James F. Ziegler etc.).pdf')
out = open(os.path.join(here, 'read_fig325.log'), 'w', newline='\n')
def log(s):
    print(s); out.write(s + '\n')
im = np.asarray(pdfium.PdfDocument(PDF)[123].render(scale=4).to_pil().convert('L')).astype(float)
dark = im < 110
# right-frame ticks (value axis) and bottom ticks (Z axis), in the plot box found in the exploration
yt = [y for y in range(331, 747) if dark[y, 1318:1326].sum() >= 4]
yt = [np.mean(g) for g in np.split(np.array(yt), np.where(np.diff(yt) > 2)[0] + 1)]
xt = [x for x in range(336, 1400) if dark[740:747, x].sum() >= 6 and not dark[700:710, x].any()]
xt = [np.mean(g) for g in np.split(np.array(xt), np.where(np.diff(xt) > 2)[0] + 1)]
log('value-axis ticks (y px): ' + ', '.join('%.1f' % y for y in yt))
log('Z-axis ticks (x px): ' + ', '.join('%.1f' % x for x in xt))
dy = float(np.median(np.diff(yt))); y0 = 746.0    # frame bottom = 0; one tick (542) is not drawn, hence the median
val = lambda y: (y0 - y) / (4 * dy)
dx = np.mean(np.diff(xt)); zof = lambda x: 10 + (x - xt[0]) / dx * 10     # first x tick = Z 10
log('scale: 1.0 = %.1f px (tick spacing %.2f px = 0.25); Z step = %.2f px' % (4 * dy, dy, dx / 10))
lab, n = ndimage.label(dark[332:745, 350:1325])
cs = ndimage.center_of_mass(dark[332:745, 350:1325], lab, range(1, n + 1)); sz = ndimage.sum(dark[332:745, 350:1325], lab, range(1, n + 1))
dots = sorted((c[1] + 350, c[0] + 332) for c, s in zip(cs, sz) if 12 <= s <= 80 and c[0] + 332 < 700)
log('Z (read)  factor')
for x, y in dots[:12]:
    log('%5.2f     %.3f' % (zof(x), val(y)))
