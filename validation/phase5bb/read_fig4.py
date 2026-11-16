"""Phase 5bb: Gupta et al., Mat. Res. Soc. Symp. Proc. 235, 203 (1992), Fig. 4: contours of constant boron concentration
(x 1e15 cm^-3) at a fixed depth in tilt / rotation space, BF2 at 1e13 cm^-2: (a) 35 keV at 1500 A, (b) 65 keV at 2000 A.
Read: the tilt angle at which each labelled contour meets the rotation-0 axis and the 45-degree line.
The READINGS below (tilt in degrees) were taken by eye on the enlarged figure, supported by dark-pixel scans along rows
just above the axis and along parallels of the 45-degree line (extrapolated to the line), BEFORE any simulation of this
phase; uncertainty about 0.2 deg (0.3 where a contour meets a dashed grid arc).  This script calibrates the tilt scale
from the dashed arcs (2, 4, 6, 8, 10 deg), draws every reading on the figure (runs/overlay_fig4a/b.png) for checking and
writes data/gupta1992/fig4_contours.csv.  Contours that do not reach a line inside the figure are left out.
The PDF is refs/uploaded_2026-11-16/Gupta1992_MRS235_203_BF2_tilt_rotation.pdf (supplied by the user; not in git).
usage: python validation/phase5bb/read_fig4.py
"""
import os
import numpy as np
import pypdfium2 as pdfium
from PIL import Image, ImageDraw
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
PDF = os.path.join(root, 'refs', 'uploaded_2026-11-16', 'Gupta1992_MRS235_203_BF2_tilt_rotation.pdf')
RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True)
# box on page 208 (PDF page 6) at 600 dpi; origin (column of tilt 0, row of the rotation-0 axis); px per degree along rotation 0 and along 45 deg
PANEL = {'a': dict(kev=35, depth=1500, box=(700, 3700, 1920, 4500), origin=(104.5, 723.0), px0=85.6, px45=84.3),
         'b': dict(kev=65, depth=2000, box=(1960, 3700, 3200, 4500), origin=(44.5, 726.0), px0=86.0, px45=84.4)}
# (rotation, contour value in 1e15 cm^-3): (tilt in degrees, uncertainty)
READINGS = {'a': {(0, 100): (2.33, 0.2), (0, 50): (4.35, 0.2), (0, 20): (7.53, 0.2), (0, 10): (9.8, 0.2),
                  (45, 100): (1.85, 0.2), (45, 50): (3.82, 0.2), (45, 20): (5.9, 0.3), (45, 10): (7.84, 0.3), (45, 5): (8.81, 0.2)},
            'b': {(0, 100): (2.26, 0.2), (0, 60): (4.30, 0.2), (0, 25): (7.85, 0.2),
                  (45, 100): (2.0, 0.3), (45, 60): (4.0, 0.3), (45, 25): (5.25, 0.3), (45, 15): (5.95, 0.3), (45, 10): (8.3, 0.2)}}
# (first reading of panel b mistook the contours 15 and 10 on the 45-degree line for 25 and 15; corrected by following each
#  contour from its label on an enlarged crop, before any simulation)
ONAXIS = {'a': 140, 'b': 200}          # the label at tilt 0
page = pdfium.PdfDocument(PDF)[5].render(scale=600 / 72, grayscale=True).to_pil(); out = []
logf = open(os.path.join(here, 'read_fig4.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n')
for p, P in PANEL.items():
    rgb = page.crop(P['box']).convert('RGB'); dr = ImageDraw.Draw(rgb); ox, oy = P['origin']
    log('Fig. 4(%s): BF2 %d keV, 1e13, boron concentration at %d A; label at tilt 0: %d x 1e15' % (p, P['kev'], P['depth'], ONAXIS[p]))
    out.append((P['kev'], P['depth'], 0, ONAXIS[p], 0.0, 0.0))
    for (rot, val), (tilt, unc) in READINGS[p].items():
        s = tilt * (P['px0'] if rot == 0 else P['px45']); a = np.radians(rot); x, y = ox + s * np.cos(a), oy - s * np.sin(a)
        dr.ellipse((x - 9, y - 9, x + 9, y + 9), outline=(230, 0, 0), width=3)
        out.append((P['kev'], P['depth'], rot, val, tilt, unc)); log('   rotation %2d: contour %3d x 1e15 at tilt %.2f +- %.1f deg' % (rot, val, tilt, unc))
    rgb.save(os.path.join(RUNS, 'overlay_fig4%s.png' % p))
os.makedirs(os.path.join(root, 'data', 'gupta1992'), exist_ok=True)
with open(os.path.join(root, 'data', 'gupta1992', 'fig4_contours.csv'), 'w', newline='\n') as f:
    f.write('# Gupta et al., MRS Symp. Proc. 235, 203 (1992), Fig. 4: BF2 1e13 cm^-2; tilt (deg) at which the contour of boron concentration conc_1e15 (x 1e15 cm^-3, at depth_A) meets the line of the given rotation; tilt 0 = the label at the origin. validation/phase5bb/read_fig4.py\n')
    f.write('bf2_kev,depth_A,rotation_deg,conc_1e15,tilt_deg,tilt_unc_deg\n')
    for o in out:
        f.write('%d,%d,%d,%d,%.2f,%.1f\n' % o)
log('written data/gupta1992/fig4_contours.csv (%d rows), runs/overlay_fig4a.png, overlay_fig4b.png' % len(out))
