"""Phase 5ar: digitise the SIMS points of Bohmayr's Fig. 6.8 (img475.gif: BF2 40 keV, 5e13, 7 deg tilt, 63 deg twist,
10 nm oxide) with the digitiser of Phase 5ap.  Calibration read on the image: x 0 at the left frame line (89), 0.20 um
at the right one (651); y 1e19 at the tick at 81, 1e16 at the bottom frame line (506).
usage: python validation/phase5ar/digitise_bohmayr_bf2.py   (needs validation/phase5ap/runs/img/img475.gif)
"""
import os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..'); sys.path.insert(0, os.path.join(here, '..', 'phase5ap'))
import digitise as D
TITLE = 'BF2->Si, 40keV, 5e13 cm-2, 7 deg tilt, 63 deg twist, 10nm Oxid'
D.FIGS['BF2_40'] = ('img475', TITLE, ((89, 0.0), (651, 0.20)), ((81, 19), (506, 16)), (95, 340, 385, 455), 'o')
g, dark, frame, ymaj, xmaj = D.figure('BF2_40')
found, dropped = D.markers(dark, 'o', frame, D.FIGS['BF2_40'][4], 5.0, 0.93)
pts = found['o']; ((xa, xva), (xb, xvb)), ((ya, yva), (yb, yvb)) = D.FIGS['BF2_40'][2], D.FIGS['BF2_40'][3]
x = np.array([xva + (p[0] - xa) / (xb - xa) * (xvb - xva) for p in pts]); y = np.array([yva + (p[1] - ya) / (yb - ya) * (yvb - yva) for p in pts])
with open(os.path.join(root, 'data', 'bohmayr1995', 'BF2_40_sims.csv'), 'w', newline='\n') as fh:
    fh.write('# W. Bohmayr, dissertation TU Wien 1995, Fig. 6.8 (img475.gif): %s; SIMS (boron); marker centres, validation/phase5ar/digitise_bohmayr_bf2.py\n' % TITLE)
    fh.write('depth_um,log10_conc\n')
    for a, b in zip(x, y):
        fh.write('%.5f,%.4f\n' % (a, b))
msg = ('frame top %.1f bottom %.1f left %.1f right %.1f; y ticks at %s; x ticks at %s\n%d points, depth %.4f to %.4f um, maximum 10^%.2f, integral %.3g cm^-2 (stated 5e13)'
       % (frame + (' '.join('%.0f' % v for v in ymaj), ' '.join('%.0f' % v for v in xmaj), len(x), x.min(), x.max(), y.max(), np.trapezoid(10 ** y, x * 1e-4))))
print(msg); open(os.path.join(here, 'digitise_bohmayr_bf2.log'), 'w', newline='\n').write(msg + '\n')
from PIL import Image, ImageDraw
ov = Image.open(os.path.join(D.IMG, 'img475.gif')).convert('RGB'); ov = ov.resize((ov.width * 2, ov.height * 2)); dr = ImageDraw.Draw(ov)
for p in pts:
    dr.ellipse((2 * p[0] - 2, 2 * p[1] - 2, 2 * p[0] + 2, 2 * p[1] + 2), fill=(255, 0, 0))
ov.save(os.path.join(here, 'runs', 'overlay_BF2_40.png'))
