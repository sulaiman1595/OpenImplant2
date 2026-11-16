"""Phase 5af, step 1: Park, Klein, Tasch, Simonton, Lux, IEDM 1991, Figs. 2 and 3 (boron 80 keV, 1e14 cm^-2, into
(100) Si bare and through 10 / 20 / 40 nm of thermal oxide; Fig. 2: tilt 0 / rotation 0, Fig. 3: tilt 7 /
rotation 30): depth at which each SIMS curve crosses fixed concentrations on its falling side.

The scan (page 2, 2928 x 3762 px) is cropped to each figure.  Axes from the printed tick marks (depth 0.2, 0.4,
0.6 um on the bottom frame; decades on the right frame; positions found from dark-pixel profiles, listed below;
the log prints the residuals of the linear fits).  At a level the image rows within +-2 px are scanned between
0.33 and 0.95 um: columns with at least 2 dark pixels are grouped (gap > 2 px = a new group); each group is one
curve crossing, its centre the depth.  The four curves are drawn in different line styles (solid, dotted, dashed,
dash-dotted); at 3e17 and 1e17 cm^-3 they give four separate crossings in both figures (at 1e18 and, in Fig. 2,
at 3e16 some coincide: not used).  Assignment: the solid line (bare silicon) is the outermost crossing in Fig. 2
and the innermost in Fig. 3; the three oxide curves follow in the order of thickness, as their line styles show
on the enlarged figure and as the paper states in words (thicker oxide: shallower at 0/0, deeper at 7/30).
Depth is from the top surface, oxide included, as plotted.
Output: data/park1991/fig2_fig3_levels.csv, overlay_fig2.png / overlay_fig3.png (red ticks above and below each
crossing), log.   usage: python validation/phase5af/read_park.py
"""
import os, hashlib
import numpy as np
import pypdfium2 as pdfium
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
PDF = os.path.join(root, 'refs', 'IEEE', 'Paradoxical_boron_profile_broadening_caused_by_implantation_through_a_screen_oxide_layer.pdf')
OUT = os.path.join(root, 'data', 'park1991'); os.makedirs(OUT, exist_ok=True)
logf = open(os.path.join(here, 'read_park.log'), 'w', newline='\n')
def log(s):
    print(s); logf.write(s + '\n')
img = [o for o in pdfium.PdfDocument(PDF)[1].get_objects(max_depth=3) if o.type == 3][0].get_bitmap().to_pil().convert('L')
W, H = img.size
# figure: crop box, x of the 0.2 / 0.4 / 0.6 um ticks, y of the decade ticks, order of the curves at a level (innermost first)
CAL = {'fig2': ((int(W * 0.56), int(H * 0.10), int(W * 0.84), int(H * 0.27)), (237.5, 367.5, 496.5), {19: 146.5, 18: 245.0, 17: 344.0, 16: 443.0},
                (0.0, 0.0), (40, 20, 10, 0)),
       'fig3': ((int(W * 0.56), int(H * 0.35), int(W * 0.84), int(H * 0.52)), (242.0, 369.5, 496.5), {19: 135.0, 18: 235.0, 17: 334.0, 16: 434.0},
                (7.0, 30.0), (0, 10, 20, 40))}
LEVELS = (3e17, 1e17)
rows = []
for name, (box, xt, yt, (tilt, rot), order) in CAL.items():
    A = np.asarray(img.crop(box)) < 128
    rgb = np.stack([np.where(A, 90, 255)] * 3, -1).astype(np.uint8)
    kx, cx = np.polyfit(xt, [0.2, 0.4, 0.6], 1); ky, cy = np.polyfit(list(yt.values()), list(yt.keys()), 1)
    log('%s (B 80 keV, 1e14, tilt %g / rotation %g): depth axis residual %.4f um (%.1f px per um); concentration axis residual %.3f decades (%.1f px per decade)'
        % (name, tilt, rot, max(abs(kx * np.array(xt) + cx - np.array([0.2, 0.4, 0.6]))), 1 / kx, max(abs(ky * v + cy - k) for k, v in yt.items()), -1 / ky))
    for L in LEVELS:
        y = (np.log10(L) - cy) / ky; band = A[int(round(y)) - 2:int(round(y)) + 3, :]
        xs = np.where(band.sum(0) >= 2)[0]; xs = xs[(kx * xs + cx > 0.33) & (kx * xs + cx < 0.95)]
        g = np.split(xs, np.where(np.diff(xs) > 2)[0] + 1)
        assert len(g) == 4, (name, L, len(g))
        log('   %.0e cm^-3 (row %.0f): ' % (L, y) + '; '.join('%2d nm oxide: %.4f um (group of %d px)' % (ox, kx * q.mean() + cx, len(q)) for ox, q in zip(order, g)))
        for ox, q in zip(order, g):
            rgb[int(round(y)) - 14:int(round(y)) - 4, int(round(q.mean()))] = (255, 0, 0)       # tick above each crossing
            rgb[int(round(y)) + 5:int(round(y)) + 15, int(round(q.mean()))] = (255, 0, 0)
            rows.append((name, tilt, rot, ox, L, kx * q.mean() + cx, 0.5 * len(q) * kx))
    Image.fromarray(rgb).save(os.path.join(here, 'overlay_%s.png' % name))
sha = hashlib.sha256(open(PDF, 'rb').read()).hexdigest()
with open(os.path.join(OUT, 'fig2_fig3_levels.csv'), 'w', newline='\n') as fh:
    fh.write('# Park et al., IEDM 1991, Figs. 2, 3: B 80 keV, 1e14 cm^-2 into (100) Si; depth (um, from the top surface, oxide included) where the SIMS curve\n')
    fh.write('# crosses the level on its falling side; validation/phase5af/read_park.py; pdf sha256 %s; half_width_um = half the width of the line crossing\n' % sha)
    fh.write('figure,tilt_deg,rotation_deg,oxide_nm,level_cm3,depth_um,half_width_um\n')
    for r in rows:
        fh.write('%s,%g,%g,%d,%.0e,%.4f,%.4f\n' % r)
