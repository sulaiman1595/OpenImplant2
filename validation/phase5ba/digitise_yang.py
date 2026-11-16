"""Phase 5ba: Yang et al., Mat. Res. Soc. Symp. Proc. 235, 197 (1992), Fig. 1 (a, b, c): SIMS arsenic profiles at 15, 50 and
180 keV, 1e14 cm^-2: tilt 0 (dashed), tilt 2 (solid; rotations 0 / 22 / 45 deg drawn on top of each other: ONE band), tilt 10
(dotted; two branches: the deeper, sparse one is rotation 0, the shallower, dense one is rotations 22 and 45 together,
by the leader arrows of the figure).  Reads the depth at which each curve / band falls through 1e18, 10^17.5, 1e17,
10^16.5, 1e16.  The axes are calibrated from the tick marks found here (the scan is rotated by up to 0.9 deg: corrected).
The WINDOWS (first and last column of the curve or band on the level row) were read by eye on enlarged crops with the
level lines drawn in, supported by the dark-pixel runs on those rows, BEFORE any simulation; runs/overlay_fig1*.png
shows every reading on the figure for checking.  Half width = half the window (at least 4 px).
Where the window holds no dark pixel (a gap between dashes, or sparse dots) the window is that gap: kind 'gap'.
Fig. 1(b), tilt 0, 1e16: the last dash touches the tick mark of the right axis, so the window is a bracket from the end of
the last clear dash to that dash (half width 0.009 um).
The PDF is refs/uploaded_2026-11-16/Yang1992_MRS235_197_arsenic_tilt_rotation.pdf (supplied by the user; not in git).
usage: python validation/phase5ba/digitise_yang.py   -> data/yang1992/fig1_crossings.csv, digitise_yang.log
"""
import os
import numpy as np
import pypdfium2 as pdfium
from PIL import Image, ImageDraw
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
PDF = os.path.join(root, 'refs', 'uploaded_2026-11-16', 'Yang1992_MRS235_197_arsenic_tilt_rotation.pdf')
RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True)
PANEL = {'a': dict(kev=15, box=(1160, 680, 2800, 1920), dec=(19, 18, 17, 16), xt=(0.05, 0.10, 0.15, 0.20)),
         'b': dict(kev=50, box=(1160, 1920, 2800, 3160), dec=(19, 18, 17, 16), xt=(0.1, 0.2, 0.3, 0.4)),
         'c': dict(kev=180, box=(1160, 3160, 2800, 4400), dec=(18, 17, 16), xt=(0.25, 0.5, 0.75, 1.0))}
# curve names: t0 = tilt 0; t2 = tilt 2 (band of three rotations); t10r = tilt 10, rotations 22 and 45; t10r0 = tilt 10, rotation 0
WINDOWS = {
 'a': {'t2': {18: (411, 428), 17.5: (519, 535), 17: (657, 694), 16.5: (828, 852), 16: (1025, 1111)},
       't0': {18: 't2', 17.5: 't2', 17: (702, 726), 16.5: (918, 938), 16: (1178, 1194)},
       't10r': {18: (362, 368), 17.5: (405, 414), 17: (474, 485), 16.5: (573, 584), 16: (686, 697)},
       't10r0': {18: (381, 393), 17.5: (436, 442), 17: (518, 526), 16.5: (609, 617), 16: (739, 751)}},
 'b': {'t2': {18: (429, 442), 17.5: (532, 548), 17: (682, 709), 16.5: (895, 915), 16: (1109, 1157)},
       't0': {18: (460, 472), 17.5: (607, 626), 17: (848, 872), 16.5: (1164, 1187), 16: (1413, 1463)},
       't10r': {18: (376, 381), 17.5: (423, 429), 17: (498, 503), 16.5: (603, 612)},
       't10r0': {18: (396, 402), 17.5: (462, 468), 17: (562, 571), 16.5: (707, 718)}},
 'c': {'t2': {18: (430, 450), 17.5: (486, 512), 17: (566, 604), 16.5: (691, 726), 16: (900, 985)},
       't0': {18: (472, 480), 17.5: (562, 572), 17: (720, 740), 16.5: (1002, 1022), 16: (1318, 1342)},
       't10r': {18: (396, 404), 17.5: (430, 440), 17: (478, 486), 16.5: (548, 561), 16: (652, 672)},
       't10r0': {17.5: (467, 479), 17: (544, 551), 16.5: (666, 673)}}}
COL = {'t0': (220, 0, 0), 't2': (0, 150, 0), 't10r': (0, 0, 230), 't10r0': (200, 0, 200)}
logf = open(os.path.join(here, 'digitise_yang.log'), 'w', newline='\n')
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


page = pdfium.PdfDocument(PDF)[3].render(scale=600 / 72, grayscale=True).to_pil(); out = []
for p, P in PANEL.items():
    g = np.asarray(page.crop(P['box'])); dark = g < 128
    rs = dark.sum(1); rows = groups(np.flatnonzero(rs > 0.45 * rs.max())); cols = groups(np.flatnonzero(dark.sum(0) > 450))
    top, bot, left, right = rows[0], rows[-1], cols[0], cols[-1]; il, ir, it, ib = int(left) + 5, int(right) - 5, int(top) + 5, int(bot) - 5
    yl = np.array(groups([r for r in range(it, ib) if runlen(dark[r, il:]) >= 28])[:len(P['dec'])]); yr = np.array(groups([r for r in range(it, ib) if 28 <= runlen(dark[r, ir::-1]) < 60])[:len(P['dec'])])
    xb = groups([c for c in range(il, ir) if 28 <= runlen(dark[ib::-1, c]) < 60])[:4]; dec = np.array(P['dec'], float); step = float(np.mean(np.diff(yl)))
    skew = float(np.mean(yr - yl[:len(yr)])) / (ir - il); XA, XB = np.polyfit(P['xt'], xb, 1)
    log(''); log('=== Fig. 1(%s), %d keV: frame rows %.1f / %.1f, columns %.1f / %.1f' % (p, P['kev'], top, bot, left, right))
    log('   left ticks (1e%d ...): %s; right ticks: %s; %.1f px per decade; rotation %.2f deg' % (P['dec'][0], yl.tolist(), yr.tolist(), step, np.degrees(skew)))
    log('   bottom ticks %s um: %s; %.1f px per um, zero at column %.1f (frame edge %.1f: %.4f um apart); residuals %s px'
        % (P['xt'], xb, XA, XB, left, (left - XB) / XA, np.round(np.polyval([XA, XB], P['xt']) - np.array(xb), 1)))
    def row_of(L, col):
        return float(np.interp(-L, -dec, yl)) + skew * (col - il)          # between the ticks of the left axis
    def depth_of(col, row):
        return (col + skew * (row - bot) - XB) / XA
    rgb = Image.fromarray(g).convert('RGB'); dr = ImageDraw.Draw(rgb)
    for name, W in WINDOWS[p].items():
        for L, w in W.items():
            merged = isinstance(w, str); c0, c1 = WINDOWS[p][w][L] if merged else w
            cen = 0.5 * (c0 + c1); r = row_of(L, cen); d = depth_of(cen, r); hw = max(0.5 * (c1 - c0), 4.0) / XA
            seen = bool(dark[int(r) - 3:int(r) + 4, c0:c1 + 1].any())
            out.append((P['kev'], name, L, d, hw, int(merged), 'seen' if seen else 'gap')); log('   %-6s 10^%.1f: %.4f +- %.4f um%s%s' % (name, L, d, hw, '  (under the tilt 2 band: same reading)' if merged else '', '' if seen else '  (gap between dashes / dots)'))
            dr.line((c0, r, c1, r), fill=COL[name], width=3)
            if not merged:
                dr.ellipse((cen - 10, r - 10, cen + 10, r + 10), outline=COL[name], width=2)
    rgb.save(os.path.join(RUNS, 'overlay_fig1%s.png' % p))
    rgb.crop((int(left), int(top) + 200, int(left) + 720, int(bot))).resize((1440, 2 * (int(bot) - int(top) - 200)), Image.LANCZOS).save(os.path.join(RUNS, 'zoom_1%s_left.png' % p))
    rgb.crop((int(left) + 560, int(top) + 300, int(right), int(bot))).resize((2 * (int(right) - int(left) - 560), 2 * (int(bot) - int(top) - 300)), Image.LANCZOS).save(os.path.join(RUNS, 'zoom_1%s_right.png' % p))
os.makedirs(os.path.join(root, 'data', 'yang1992'), exist_ok=True)
with open(os.path.join(root, 'data', 'yang1992', 'fig1_crossings.csv'), 'w', newline='\n') as f:
    f.write('# Yang et al., MRS Symp. Proc. 235, 197 (1992), Fig. 1: arsenic 1e14 cm^-2, SIMS; depth (um) at which a curve falls through the level. curve: t0 = tilt 0; t2 = tilt 2 (band of rotations 0 / 22 / 45); t10r = tilt 10, rotations 22 and 45 (one band); t10r0 = tilt 10, rotation 0. merged_with_t2 = the tilt 0 curve lies under the tilt 2 band there. validation/phase5ba/digitise_yang.py\n')
    f.write('kev,curve,log10_conc,depth_um,half_width_um,merged_with_t2,kind\n')
    for o in out:
        f.write('%d,%s,%.1f,%.4f,%.4f,%d,%s\n' % o)
log(''); log('written data/yang1992/fig1_crossings.csv (%d readings), runs/overlay_fig1a/b/c.png, runs/zoom_1*_left/right.png' % len(out))
