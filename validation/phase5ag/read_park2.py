"""Phase 5ag, step 1: Park et al., IEDM 1991, Figs. 6, 7, 8 (page 4 of the PDF): depth at which SIMS curves cross
fixed concentrations on their falling side, read as in Phase 5af (validation/phase5af/read_park.py: axes from the
printed tick marks; image rows within +-2 px of the level; columns with at least 2 dark pixels grouped).
These figures carry label arrows that cross the curves, so a crossing is not taken by its order: each curve has
a GUESS (um) at each level, picked on the enlarged figure, and the group nearest to it (within 0.012 um) is
taken; the overlays overlay_fig6/7/8.png mark every accepted crossing and are to be inspected.
 Fig. 6: B 35 keV, 1e14: bare silicon (dotted) at 0/0 and 7/30; through 40 nm oxide (solid) at 0/0 and 7/30.  The
         two solid curves are "almost identical" and print as ONE thick line: one reading for both.  It is the
         SHALLOWEST curve; at 3e16 the noisy line crosses twice (both recorded).  The bare 7/30 curve (dotted)
         crosses 1e17 where a label arrow crosses it too: of the two groups there (0.364, 0.372 um) the one on
         the dotted line is taken; uncertainty 0.008 um.  (A first version of this file had these assignments
         wrong; corrected on the overlay before any comparison.)
 Fig. 7: B 80 keV, the same four cases: the curves of Figs. 2 and 3 again; read as a CHECK of Phase 5af (the
         40 nm 0/0 curve at 1e17 is crossed by an arrow and is not read);
 Fig. 8: B 35 keV: through 40 nm oxide (solid) and into preamorphised silicon (dotted).
Output: data/park1991/fig6_fig7_fig8_levels.csv, overlays, log.   usage: python validation/phase5ag/read_park2.py
"""
import os, hashlib
import numpy as np
import pypdfium2 as pdfium
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
PDF = os.path.join(root, 'refs', 'IEEE', 'Paradoxical_boron_profile_broadening_caused_by_implantation_through_a_screen_oxide_layer.pdf')
OUT = os.path.join(root, 'data', 'park1991')
logf = open(os.path.join(here, 'read_park2.log'), 'w', newline='\n')
def log(s):
    print(s); logf.write(s + '\n')
img = [o for o in pdfium.PdfDocument(PDF)[3].get_objects(max_depth=3) if o.type == 3][0].get_bitmap().to_pil().convert('L')
W, H = img.size
# figure: crop box, (x tick px, um), {decade: y px}, energy, curves: name -> {level: guess um}
CAL = {
 'fig6': ((int(W * 0.19), int(H * 0.085), int(W * 0.48), int(H * 0.245)), ((260.0, 366.5, 477.0, 581.5, 689.5), (0.1, 0.2, 0.3, 0.4, 0.5)),
          {19: 146.0, 18: 246.0, 17: 346.0, 16: 446.0}, 35,
          {'40 nm (both angles, merged line)': {1e17: 0.341, 3e16: 0.385}, '40 nm (second crossing of the noisy line)': {3e16: 0.395},
           'bare 7/30': {1e17: 0.372, 3e16: 0.413}, 'bare 0/0': {1e17: 0.476, 3e16: 0.495}}),
 'fig7': ((int(W * 0.19), int(H * 0.335), int(W * 0.48), int(H * 0.495)), ((283.0, 412.5, 541.0), (0.2, 0.4, 0.6)),
          {19: 130.5, 18: 231.0, 17: 330.0, 16: 430.0}, 80,
          {'bare 7/30': {3e17: 0.427, 1e17: 0.487}, '40 nm 7/30': {3e17: 0.491, 1e17: 0.567}, '40 nm 0/0': {3e17: 0.544},
           'bare 0/0': {3e17: 0.694, 1e17: 0.724}}),
 'fig8': ((int(W * 0.56), int(H * 0.085), int(W * 0.85), int(H * 0.245)), ((262.0, 367.5, 477.0, 582.0), (0.1, 0.2, 0.3, 0.4)),
          {19: 138.0, 18: 238.0, 17: 338.0, 16: 437.0}, 35,
          {'preamorphised': {1e18: 0.215, 1e17: 0.267}, '40 nm': {1e18: 0.259, 1e17: 0.363, 3e16: 0.415}})}
rows = []
for name, (box, (xt, xv), yt, kev, curves) in CAL.items():
    A = np.asarray(img.crop(box)) < 128
    kx, cx = np.polyfit(xt, xv, 1); ky, cy = np.polyfit(list(yt.values()), list(yt.keys()), 1)
    log('%s (B %d keV): depth axis residual %.4f um (%.1f px per um); concentration axis residual %.3f decades'
        % (name, kev, max(abs(kx * np.array(xt) + cx - np.array(xv))), 1 / kx, max(abs(ky * v + cy - k) for k, v in yt.items())))
    rgb = np.stack([np.where(A, 90, 255)] * 3, -1).astype(np.uint8)
    for cname, lev in curves.items():
        for L, guess in lev.items():
            y = (np.log10(L) - cy) / ky; band = A[int(round(y)) - 2:int(round(y)) + 3, :]
            xs = np.where(band.sum(0) >= 2)[0]; g = np.split(xs, np.where(np.diff(xs) > 2)[0] + 1)
            q = min(g, key=lambda q_: abs(kx * q_.mean() + cx - guess)); d = kx * q.mean() + cx
            if abs(d - guess) > 0.012:
                log('   %-14s %.0e: NO crossing within 0.012 um of the guess %.3f (nearest %.3f)' % (cname, L, guess, d)); continue
            rows.append((name, kev, cname, L, d, 0.5 * len(q) * kx))
            rgb[int(round(y)) - 14:int(round(y)) - 4, int(round(q.mean()))] = (255, 0, 0); rgb[int(round(y)) + 5:int(round(y)) + 15, int(round(q.mean()))] = (255, 0, 0)
            log('   %-14s %.0e: %.4f um (guess %.3f; group of %d px)' % (cname, L, d, guess, len(q)))
    Image.fromarray(rgb).save(os.path.join(here, 'overlay_%s.png' % name))
sha = hashlib.sha256(open(PDF, 'rb').read()).hexdigest()
with open(os.path.join(OUT, 'fig6_fig7_fig8_levels.csv'), 'w', newline='\n') as fh:
    fh.write('# Park et al., IEDM 1991, Figs. 6, 7, 8: boron, 1e14 cm^-2, (100) Si; depth (um, from the top surface, oxide included) where the SIMS curve crosses\n')
    fh.write('# the level on its falling side; validation/phase5ag/read_park2.py; pdf sha256 %s\n' % sha)
    fh.write('figure,energy_keV,curve,level_cm3,depth_um,half_width_um\n')
    for r in rows:
        fh.write('%s,%d,%s,%.0e,%.4f,%.4f\n' % r)
