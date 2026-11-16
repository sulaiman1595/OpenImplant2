"""Phase 5bd: Klein, Park, Tasch, Nucl. Instr. Meth. B 59/60, 60 (1991), Fig. 3(a): SIMS profiles of boron 15 keV, tilt 0 /
rotation 0, at 1e13, 5e14, 2e15, 8e15 cm^-2, all NORMALISED by the authors to a dose of 5e14 ("for plotting").
The SIMS curves are chains of open diamonds; each diamond encloses a small white hole, so the hole centres are the data
points (the simulated curves of the paper are plain lines and have none).  Read: for each level (normalised
concentration 10^18.5, 1e18, 10^17.5) the depths at which the chains pass it, from the hole centres just above and below
the level row; the four chains are told apart by their order in depth (8e15 shallowest ... 1e13 deepest), which the
figure's labels give.  Axes from the tick marks found here.  Overlay: runs/overlay_fig3a.png.
The PDF is refs/uploaded_2026-11-16/Klein1991_NIMB59_60_cumulative_damage.pdf (supplied by the user; not in git).
usage: python validation/phase5bd/digitise_klein91.py  -> data/klein1991/fig3a_crossings.csv, digitise_klein91.log
"""
import os
import numpy as np
import pypdfium2 as pdfium
from PIL import Image, ImageDraw
from scipy import ndimage
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
PDF = os.path.join(root, 'refs', 'uploaded_2026-11-16', 'Klein1991_NIMB59_60_cumulative_damage.pdf')
RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True)
BOX = (560, 4120, 2240, 5400); LEVELS = (18.5, 18.0, 17.5); DOSES = ('8e15', '2e15', '5e14', '1e13'); XMIN_NM = 120.0     # tail only: beyond 120 nm
logf = open(os.path.join(here, 'digitise_klein91.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n')


def groups(idx):
    out = []
    for i in idx:
        if out and i - out[-1][-1] <= 1:
            out[-1].append(i)
        else:
            out.append([i])
    return [0.5 * (g[0] + g[-1]) for g in out]


def runlen(v):
    n = 0
    for q in v:
        if not q:
            break
        n += 1
    return n


g = np.asarray(pdfium.PdfDocument(PDF)[2].render(scale=600 / 72, grayscale=True).to_pil().crop(BOX)); dark = g < 128
rs = dark.sum(1); cs = dark.sum(0); rows = groups(np.flatnonzero(rs > 0.6 * rs.max())); cols = groups(np.flatnonzero(cs > 0.6 * cs.max()))
top, bot, left, right = rows[0], rows[-1], cols[0], cols[-1]; il, ir, it, ib = int(left) + 6, int(right) - 6, int(top) + 6, int(bot) - 6
log('frame: rows %.1f / %.1f, columns %.1f / %.1f' % (top, bot, left, right))
yl = groups([r for r in range(it, ib) if runlen(dark[r, il:]) >= 30]); yr = groups([r for r in range(it, ib) if runlen(dark[r, ir::-1]) >= 30])
xb = groups([c for c in range(il, ir) if 30 <= runlen(dark[ib::-1, c]) < 80])
log('major ticks: left %s, right %s, bottom %s' % (yl, yr, xb))
# y axis: frame top = 1e20, frame bottom = 1e17, major ticks at 1e19 and 1e18;  x axis: ticks at 50 ... 250 nm
yl = [min(yl, key=lambda q: abs(q - w)) for w in yr[:2]]                 # the left ticks that have a partner on the right axis (diamonds near the axis give false ones)
YR = np.array([top, yl[0], yl[1], bot]); DEC = np.array([20.0, 19.0, 18.0, 17.0]); SK = (np.mean(yr[:2]) - np.mean(yl[:2])) / (ir - il)
XA, XB = np.polyfit([50.0, 100.0, 150.0, 200.0, 250.0], xb[:5], 1)
log('rows of 1e20 ... 1e17: %s; rotation %.2f deg; %.3f px per nm, zero at column %.1f (frame %.1f); tick residuals %s' % (YR.tolist(), np.degrees(SK), XA, XB, left, np.round(np.polyval([XA, XB], [50, 100, 150, 200, 250]) - np.array(xb[:5]), 1)))
lev = lambda r, c: float(np.interp(r - SK * (c - il), YR, DEC)); dep = lambda c, r: (c + SK * (r - bot) - XB) / XA
holes = ndimage.binary_fill_holes(dark) & ~dark; lab, n = ndimage.label(holes); size = ndimage.sum(holes, lab, np.arange(1, n + 1))
cen = np.array(ndimage.center_of_mass(holes, lab, np.flatnonzero((size >= 12) & (size <= 220)) + 1))          # (row, col) of the diamonds
P = np.array([(dep(c, r), lev(r, c), c, r) for r, c in cen]); P = P[(P[:, 0] > XMIN_NM) & (P[:, 1] > 17.02) & (P[:, 1] < 19.6)]
log('%d diamonds found beyond %.0f nm' % (len(P), XMIN_NM))
rgb = Image.fromarray(g).convert('RGB'); dr = ImageDraw.Draw(rgb)
for d, L, c, r in P:
    dr.point((c, r), fill=(255, 0, 0)); dr.ellipse((c - 2, r - 2, c + 2, r + 2), outline=(255, 0, 0))
COL = {'8e15': (220, 0, 0), '2e15': (230, 140, 0), '5e14': (0, 150, 0), '1e13': (0, 0, 230)}; out = []
log(''); log('crossings: level, then per chain (in order of depth) the depth in nm and the half distance between the two diamonds used')
for L in LEVELS:
    # link diamonds into crossings: pairs (above, below) close to the level and to each other
    up = P[(P[:, 1] >= L) & (P[:, 1] < L + 0.12)]; dn = P[(P[:, 1] < L) & (P[:, 1] > L - 0.12)]; cr = []
    for a in up:
        k = np.flatnonzero((np.abs(dn[:, 0] - a[0]) < 6.0) & (dn[:, 0] >= a[0] - 0.5))
        if len(k):
            b = dn[k[np.argmin(np.hypot(dn[k, 2] - a[2], dn[k, 3] - a[3]))]]
            if np.hypot(b[2] - a[2], b[3] - a[3]) < 40:
                f = (a[1] - L) / (a[1] - b[1]); cr.append((a[0] + f * (b[0] - a[0]), 0.5 * abs(b[0] - a[0]), a[2] + f * (b[2] - a[2]), a[3] + f * (b[3] - a[3])))
    cr = sorted(cr); merged = []
    for q in cr:                                              # several pairs can describe one crossing: merge within 3 nm
        if merged and q[0] - merged[-1][-1][0] < 3.0:
            merged[-1].append(q)
        else:
            merged.append([q])
    cr = [tuple(np.mean(np.array(m), 0)) for m in merged]
    log('   10^%.1f: %s' % (L, ' | '.join('%.1f +- %.1f' % (q[0], max(q[1], 1.0)) for q in cr)))
    if len(cr) == len(DOSES):
        for dose, q in zip(DOSES, cr):
            out.append((dose, L, q[0], max(q[1], 1.0))); dr.ellipse((q[2] - 12, q[3] - 12, q[2] + 12, q[3] + 12), outline=COL[dose], width=3)
    else:
        log('      (%d crossings, not 4: level not used automatically)' % len(cr))
# Levels where the automatic reading does not find all four chains (diamonds under a label circle or a line have no closed
# hole).  There the chains found are assigned by their depth, and the missing ones are read BY EYE on the overlay (column
# of the chain on the level row), marked 'eye'.  Left out: 1e13 at 10^17.5 (the chain reaches the frame; 6e15 absolute is
# below the SIMS floor of about 1e16).
AUTO = {18.5: {'8e15': 152.2, '2e15': 183.6, '1e13': 267.4}, 17.5: {'8e15': 231.3, '2e15': 254.4}}
EYE = {(18.5, '5e14'): (1262.0, 3.0), (17.5, '5e14'): (1471.0, 2.0)}                 # column in the crop, uncertainty in nm
for L, d in AUTO.items():
    for dose, v in d.items():
        out.append((dose, L, v, 1.5)); r = float(np.interp(L, DEC[::-1], YR[::-1])); c = v * XA + XB; dr.ellipse((c - 12, r - 12, c + 12, r + 12), outline=COL[dose], width=3)
for (L, dose), (c, u) in EYE.items():
    r = float(np.interp(L, DEC[::-1], YR[::-1])) + SK * (c - il); out.append((dose, L, dep(c, r), u)); dr.rectangle((c - 12, r - 12, c + 12, r + 12), outline=COL[dose], width=3)
    log('   by eye: %s at 10^%.1f: %.1f +- %.1f nm' % (dose, L, dep(c, r), u))
rgb.save(os.path.join(RUNS, 'overlay_fig3a.png'))
os.makedirs(os.path.join(root, 'data', 'klein1991'), exist_ok=True)
with open(os.path.join(root, 'data', 'klein1991', 'fig3a_crossings.csv'), 'w', newline='\n') as f:
    f.write('# Klein, Park, Tasch, NIM B 59/60, 60 (1991), Fig. 3(a): boron 15 keV, tilt 0 / rotation 0, SIMS; depth (nm) at which the profile NORMALISED to 5e14 cm^-2 (concentration x 5e14 / dose) falls through the level. validation/phase5bd/digitise_klein91.py\n')
    f.write('dose,log10_conc_normalised,depth_nm,half_width_nm\n')
    for o in out:
        f.write('%s,%.1f,%.1f,%.1f\n' % o)
log(''); log('written data/klein1991/fig3a_crossings.csv (%d crossings), runs/overlay_fig3a.png' % len(out))
