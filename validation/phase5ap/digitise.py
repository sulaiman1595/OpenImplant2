"""Phase 5ap: digitise the SIMS points of the comparison figures in W. Bohmayr's dissertation (TU Wien 1995, chapter 6;
https://www.iue.tuwien.ac.at/phd/bohmayr/, GIF images saved to validation/phase5ap/runs/img, not in git).
Axes: frame lines from row / column sums, major ticks found on the left and bottom axes and matched to the printed
labels (given per figure below, read on the images).  Markers: open circles, found with a ring-shaped matched filter
(the circles overlap, so blobs cannot be used); legend area excluded.
usage: python validation/phase5ap/digitise.py     (writes data/bohmayr1995/*.csv, digitise.log, overlays in runs/)
"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage, signal
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
IMG = os.path.join(here, 'runs', 'img'); OUT = os.path.join(root, 'data', 'bohmayr1995'); os.makedirs(OUT, exist_ok=True)
logf = open(os.path.join(here, 'digitise.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n')

# name: (image, title as printed, x calibration ((pixel, um), (pixel, um)), y calibration ((pixel, log10 C), (pixel, log10 C)),
#        legend box to exclude in pixels (x0, x1, y0, y1), marker shapes).  Calibration pixels: frame lines and major ticks as
#        found by ticks() below (printed in the log), matched to the printed axis labels read on the images.
FIGS = {'B40': ('img469', 'B->Si, 40keV, 5e13 cm-2, 7 deg tilt, 180 deg twist, 10nm Oxid', ((89, 0.0), (651, 0.45)), ((38, 19), (506, 15)), (95, 340, 375, 455), 'o'),
        'B280': ('img472', 'B->Si, 280keV, 5e13 cm-2, 7 deg tilt, 63 deg twist, 10nm Oxid', ((91, 0.0), (662, 1.4)), ((39, 19), (515, 14)), (95, 340, 375, 455), 'o'),
        'P50': ('img479', 'P->Si, 50keV, 3e14 cm-2, 7 deg tilt, 180 deg twist, 10nm Oxid', ((89, 0.0), (651, 0.45)), ((38, 20), (506, 16)), (220, 450, 60, 130), 'o'),
        'As50': ('img482', 'As->Si, 50keV, 1e14 cm-2, 7 deg tilt, 180 deg twist, 10nm Oxid', ((92, 0.0), (633, 0.14)), ((40, 20), (522, 17)), (235, 470, 55, 130), 'o'),
        'As30': ('img507', 'As->Si, 30keV, 1e14 cm-2, 30 deg tilt, 180 deg twist, 10nm Oxid', ((92, 0.0), (603, 0.08)), ((130, 20), (389, 18)), (250, 500, 50, 130), 'o'),
        'B5': ('img486', 'B->Si, 5keV, 5e13 cm-2, 7 deg tilt, 22 deg twist, 0nm Oxid', ((92, 0.0), (616, 0.10)), ((124, 19), (484, 16)), (95, 420, 405, 505), 'os'),
        'B10': ('img489', 'B->Si, 10keV, 5e13 cm-2, 7 deg tilt, 22 deg twist, 0nm Oxid', ((92, 0.0), (637, 0.16)), ((84, 19), (376, 17)), (340, 668, 60, 150), 'os')}


def runs1d(mask):
    idx = np.flatnonzero(np.diff(np.concatenate(([0], mask.astype(np.int8), [0]))))
    return list(zip(idx[::2], idx[1::2]))


def ticks(dark, axis, pos, lo, hi, inward):
    """tick lengths along an axis: for every row (axis='y') or column ('x') between lo and hi the dark run length
    starting at the frame line and going inward"""
    L = np.zeros(hi - lo, int)
    for k, i in enumerate(range(lo, hi)):
        line = dark[i, pos:pos + 40] if axis == 'y' else dark[pos - 40:pos + 1, i][::-1]
        if not inward:
            line = line[::-1]
        n = 0
        while n < len(line) and line[n]:
            n += 1
        L[k] = n
    return L


def centres(L, lo, minlen):
    out = []
    for a, b in runs1d(L >= minlen):
        out.append(lo + 0.5 * (a + b - 1))
    return out


def figure(name):
    img = FIGS[name][0]
    g = np.asarray(Image.open(os.path.join(IMG, img + '.gif')).convert('L')).astype(float)
    dark = g < 110
    rs = dark.sum(1); cs = dark.sum(0)
    rows = [0.5 * (a + b - 1) for a, b in runs1d(rs > 0.55 * rs.max())]; cols = [0.5 * (a + b - 1) for a, b in runs1d(cs > 0.55 * cs.max())]
    top, bot, left, right = rows[0], rows[-1], cols[0], cols[-1]
    ti, bi, li, ri = int(round(top)), int(round(bot)), int(round(left)), int(round(right))
    Ly = ticks(dark, 'y', li, ti + 2, bi - 1, True); Lx = ticks(dark, 'x', bi, li + 2, ri - 1, True)
    return g, dark, (top, bot, left, right), centres(Ly, ti + 2, 7), centres(Lx, li + 2, 7)


def kernel(shape, r, w=0.5):
    n = int(r + 3); yy, xx = np.mgrid[-n:n + 1, -n:n + 1]
    d = np.hypot(yy, xx) if shape == 'o' else np.maximum(np.abs(yy), np.abs(xx))
    k = (np.abs(d - r) <= w).astype(float)
    return k / k.sum()


def markers(dark, shapes, frame, leg, r, thr):
    """marker centres per shape.  The outlines are one pixel wide.  Detection: thin ring and square kernels on the mask
    grown by one pixel, touching hits merged (score-weighted centroid).  Circle or square (only in figures that have
    both): the exact outline scores on the mask as it is, each maximised over the 3 x 3 pixels around the hit; the
    larger wins if it leads by 0.1, otherwise the hit is dropped."""
    top, bot, left, right = frame
    dk = ndimage.binary_dilation(dark).astype(float); d0 = dark.astype(float)
    sc = np.maximum(signal.fftconvolve(dk, kernel('o', r), mode='same'), signal.fftconvolve(dk, kernel('s', r), mode='same'))
    ex = {q: ndimage.maximum_filter(signal.fftconvolve(d0, kernel(q, r), mode='same'), size=3) for q in 'os'}
    lab, n = ndimage.label(sc >= thr, structure=np.ones((3, 3)))
    out = {'o': [], 's': []}; dropped = 0
    for k in range(1, n + 1):
        ys, xs = np.nonzero(lab == k); w = sc[ys, xs] ** 8; x = float((w * xs).sum() / w.sum()); y = float((w * ys).sum() / w.sum())
        if not (left - 2 <= x <= right + 2 and top + 3 <= y <= bot - 3) or (leg[0] <= x <= leg[1] and leg[2] <= y <= leg[3]):
            continue
        if len(shapes) == 1:
            out[shapes].append((x, y)); continue
        xi, yi = int(round(x)), int(round(y)); a, b = ex['o'][yi, xi], ex['s'][yi, xi]
        if a >= b + 0.1:
            out['o'].append((x, y))
        elif b >= a + 0.1:
            out['s'].append((x, y))
        else:
            dropped += 1
    return {k: sorted(v) for k, v in out.items() if k in shapes}, dropped


if __name__ == '__main__':
    for name in FIGS:
        img, title, ((xa, xva), (xb, xvb)), ((ya, yva), (yb, yvb)), leg, shapes = FIGS[name]
        g, dark, frame, ymaj, xmaj = figure(name)
        log(''); log('=== %s: %s' % (name, title))
        log('   frame top %.1f bottom %.1f left %.1f right %.1f; ticks of 7 px or more: y at %s; x at %s'
            % (frame + (' '.join('%.0f' % v for v in ymaj), ' '.join('%.0f' % v for v in xmaj))))
        ov = Image.open(os.path.join(IMG, img + '.gif')).convert('RGB'); ov = ov.resize((ov.width * 2, ov.height * 2)); dr = ImageDraw.Draw(ov)
        found, dropped = markers(dark, shapes, frame, leg, 5.0, 0.93)
        log('   hits dropped (shape undecided): %d' % dropped)
        if 's' in shapes:
            log('   squares (the second SIMS curve, primary beam at 40 deg): %d hits recognised, NOT written (the exact-outline test loses most of them)' % len(found['s']))
        for shape in 'o':
            pts = found[shape]
            x = np.array([xva + (p[0] - xa) / (xb - xa) * (xvb - xva) for p in pts]); y = np.array([yva + (p[1] - ya) / (yb - ya) * (yvb - yva) for p in pts])
            tag = {'o': 'circles', 's': 'squares'}[shape]
            fn = '%s_sims.csv' % name
            with open(os.path.join(OUT, fn), 'w', newline='\n') as fh:
                fh.write('# W. Bohmayr, dissertation TU Wien 1995, chapter 6, %s.gif: %s; SIMS (%s); marker centres found by validation/phase5ap/digitise.py\n' % (img, title, tag))
                fh.write('depth_um,log10_conc\n')
                for a, b in zip(x, y):
                    fh.write('%.5f,%.4f\n' % (a, b))
            dose = np.trapezoid(10 ** y, x * 1e-4) if len(x) > 1 else 0.0
            log('   %s: %d points, depth %.4f to %.4f um, maximum 10^%.2f, integral %.3g cm^-2 -> %s' % (tag, len(x), x.min(), x.max(), y.max(), dose, fn))
            for p in pts:
                c = (255, 0, 0) if shape == 'o' else (0, 0, 255); dr.ellipse((2 * p[0] - 2, 2 * p[1] - 2, 2 * p[0] + 2, 2 * p[1] + 2), fill=c)
        ov.save(os.path.join(here, 'runs', 'overlay_%s.png' % name))
