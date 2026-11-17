"""Phase 5bk, step 1: the SIMS profiles (continuous lines) of Hobler, Simionescu, Palmetshofer, Tian, Stingeder,
J. Appl. Phys. 77, 3697 (1995), Figs. 3-7: boron 20 keV into (110) and (100) silicon wafers.

The PDF is a bitonal scan (2400 px across the page; lines about 3 px wide).  Each figure also holds the authors'
simulation histograms (full, dotted, dash-dotted), which lie on top of the SIMS line over most of its length.
Method: a line follower.  From a seed on a stretch where the SIMS line is free of other ink, the line is followed in
both directions in steps of 2 px: the next direction is the one (within +-28 deg of the present one) with the most ink
along the next 14 px, with a penalty on turning; the position is then re-centred across the line.  The steep risers and
flat treads of the histograms are crossed because they are not in the present direction; the risers (vertical dark runs of 26 px or more)
are taken out of the image the follower sees.  Every traced curve was checked
on an overlay at twice the scan size (validation/phase5bk/overlays).  Where a trace left the SIMS line the seed was moved
(seeds.json; once after the result: Fig. 4 at 1e15, recorded in VALIDATION.md); a seed may carry a box of data to keep.
Each point carries a flag: 1 if other ink lies within 4 px of the line (SIMS line and histogram cannot be told apart
to better than the local step of the histogram), else 0.
Axes: frame lines; depth 0.0 at the left frame line and 0.7 um at the right one (checked on the minor ticks of the
bottom frame); concentration from the major ticks of the left frame (decades), straight-line fit in log10.
Output: data/hobler1995/<fig>_<dose>.csv (depth_um, log10_conc_cm3, other_ink), overlays, log with the integral of
each curve against its nominal dose.
usage: python validation/phase5bk/digitise_hobler95.py
"""
import os, sys, json, hashlib
import numpy as np
import pypdfium2 as pdfium
from scipy import ndimage
from PIL import Image, ImageDraw
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
PDF = os.path.join(root, 'refs', 'uploaded_2026-11-16', 'Hobler1995_JAP77_3697_boron_channeling_stopping_damage.pdf')
OUT = os.path.join(root, 'data', 'hobler1995'); OV = os.path.join(here, 'overlays')
os.makedirs(OUT, exist_ok=True); os.makedirs(OV, exist_ok=True)
logf = open(os.path.join(here, 'digitise_hobler95.log'), 'w', newline='\n')
def log(s):
    print(s); logf.write(s + '\n')
log('PDF sha256 %s' % hashlib.sha256(open(PDF, 'rb').read()).hexdigest())
pdf = pdfium.PdfDocument(PDF); PAGES = {}
def page(n):
    if n not in PAGES:
        pg = pdf[n - 1]; W, H = pg.get_size(); PAGES[n] = np.asarray(pg.render(scale=2400.0 / W, grayscale=True).to_pil()) < 128
    return PAGES[n]

# figure: page, search window (x0, x1, y0, y1), decade of the lowest labelled tick
FIGS = {
 'fig3': dict(page=6, win=(330, 1100, 100, 800), low=16, title='[110], (110) wafer, tilt 0'),
 'fig4': dict(page=6, win=(1430, 2200, 100, 800), low=16, title='[100], (100) wafer, tilt 0'),
 'fig5': dict(page=6, win=(1430, 2200, 1900, 2750), low=16, title='(111) plane, (110) wafer, tilt 10'),
 'fig6': dict(page=7, win=(330, 1100, 100, 800), low=16, title='[211], (110) wafer, tilt 30'),
 'fig7': dict(page=7, win=(1430, 2200, 100, 800), low=17, title='[110], (110) wafer, tilt 0, 1e16'),
}
# seeds of the follower, in overlay pixels, with the box of data kept from each trace (seeds.json; see its note)
SEEDS = json.load(open(os.path.join(here, 'seeds.json')))


RISER = 26
DMIN = 0.012     # nothing is kept closer to the surface than this (the lines run into the frame there)


def runs(idx, gap=3):
    idx = np.asarray(idx)
    if len(idx) == 0: return []
    g = np.split(idx, np.where(np.diff(idx) > gap)[0] + 1); return [(int(q[0]), int(q[-1])) for q in g]


def follow(G, p, th, box, step=2.0, L=14, lam=0.25, maxn=3000):
    xl, xr, yt, yb = box; pts = []; ds = np.arange(-28, 29, 2.0); s = np.arange(2, L + 1)
    for _ in range(maxn):
        best = None
        for d in ds:
            a = np.radians(th + d); xs = p[0] + s * np.cos(a); ys = p[1] + s * np.sin(a)
            sc = ndimage.map_coordinates(G, [ys, xs], order=1, mode='constant').mean() - lam * (d / 28.0) ** 2
            if best is None or sc > best[0]: best = (sc, d)
        sc, d = best
        if sc + lam * (d / 28.0) ** 2 < 0.30: break
        th = th + 0.6 * d; a = np.radians(th); p = (p[0] + step * np.cos(a), p[1] + step * np.sin(a))
        # re-centre across the line
        n = (-np.sin(a), np.cos(a)); o = np.arange(-2, 2.01, 0.5)
        v = ndimage.map_coordinates(G, [p[1] + o * n[1], p[0] + o * n[0]], order=1, mode='constant')
        if v.max() > 0.2:
            oo = float((o * v ** 4).sum() / (v ** 4).sum()); p = (p[0] + oo * n[0], p[1] + oo * n[1])
        if not (xl + 3 < p[0] < xr - 3 and yt + 3 < p[1] < yb - 3): break
        pts.append(p)
    return pts


res = {}
for name, F in FIGS.items():
    A = page(F['page']); x0, x1, y0, y1 = F['win']; R = A[y0:y1, x0:x1]
    rs = runs(np.where(R.sum(1) > 0.40 * 615)[0], 6); cs = runs(np.where(R.sum(0) > 0.40 * 615)[0], 6)
    # the frame: the pair of rows / columns about 620 px apart
    fr = [(a, b) for a in rs for b in rs if 600 < b[0] - a[0] < 640]; fc = [(a, b) for a in cs for b in cs if 600 < b[0] - a[0] < 640]
    assert len(fr) >= 1 and len(fc) >= 1, (name, rs, cs)
    (ta, ba), (la, ra) = fr[0], fc[0]
    yt, yb, xl, xr = y0 + np.mean(ta), y0 + np.mean(ba), x0 + np.mean(la), x0 + np.mean(ra)
    # minor ticks on the bottom frame (rows just above it)
    band = A[int(yb) - 9:int(yb) - 4, int(xl) + 3:int(xr) - 2].sum(0) >= 4; tk = [np.mean(r) + int(xl) + 3 for r in runs(np.where(band)[0], 1)]
    # major ticks: on the RIGHT frame (free of curves), length of the dark run to the left of the frame line;
    # the decade ticks are the long ones; kept only if evenly spaced
    xi = int(round(xr)) - 3; rr = np.arange(int(yt) + 4, int(yb) - 3)
    ln = np.array([int(np.argmin(A[r, xi - 60:xi][::-1])) if not A[r, xi - 60:xi].all() else 60 for r in rr])
    cand = [(np.mean(r) + int(yt) + 4, ln[r].max()) for r in [np.arange(q[0], q[1] + 1) for q in runs(np.where(ln >= 4)[0], 1)]]
    top = sorted(cand, key=lambda q: -q[1])[:5 if F['low'] == 16 else 5]; maj = sorted(q[0] for q in top if q[1] >= 0.8 * top[0][1])
    sp = np.diff(maj); assert len(maj) >= 4 and sp.max() - sp.min() < 9, (name, maj, sorted(cand, key=lambda q: -q[1])[:8])
    # the lowest labelled decade sits about 65 px above the bottom frame line in all five figures
    dec = F['low'] + np.round((yb - 65 - np.array(maj)) / 123.5).astype(int); b, a = np.polyfit(np.array(maj) - yt, dec, 1); a = a - b * yt
    log('%s (%s): frame x %.1f-%.1f, y %.1f-%.1f px; %d bottom ticks (spacing %.2f px = %.4f um); major ticks at %s -> decades %s; %.1f px per decade, worst tick residual %.3f decades'
        % (name, F['title'], xl, xr, yt, yb, len(tk), np.median(np.diff(tk)) if len(tk) > 1 else 0, (np.median(np.diff(tk)) if len(tk) > 1 else 0) * 0.7 / (xr - xl),
           ['%.0f' % m for m in maj], [int(v) for v in dec], -1 / b, np.abs(a + b * np.array(maj) - dec).max()))
    fx = lambda px: (px - xl) * 0.7 / (xr - xl); fy = lambda py: a + b * py
    ix = lambda um: xl + um * (xr - xl) / 0.7; iy = lambda lc: (lc - a) / b
    # the image the follower sees: the vertical risers of the histograms taken out.  A riser is a dark run of at least
    # RISER px in one column; a 3 px line steeper than 83 deg from the horizontal would be needed to make such a run
    B = A.copy(); lab, n = ndimage.label(A, structure=np.array([[0, 1, 0], [0, 1, 0], [0, 1, 0]]))
    sl = ndimage.find_objects(lab)
    for k, s in enumerate(sl):
        if s[0].stop - s[0].start >= RISER and xl + 4 < s[1].start < xr - 4: B[s][lab[s] == k + 1] = False
    G = ndimage.gaussian_filter(B.astype(float), 1.0); G = G / 0.9
    # ink density in a 9 x 9 window
    D9 = ndimage.uniform_filter(A.astype(float), 9)
    ov = Image.fromarray((~A[int(yt) - 15:int(yb) + 15, int(xl) - 15:int(xr) + 15]).astype(np.uint8) * 255).convert('RGB')
    ov = ov.resize((ov.size[0] * 2, ov.size[1] * 2), Image.NEAREST); dr = ImageDraw.Draw(ov)
    cols = {'1e13': (255, 0, 0), '1e14': (0, 160, 0), '1e15': (0, 0, 255), '1e16': (255, 0, 0)}
    for dose, seeds in SEEDS[name].items():
        D, C, I = [], [], []
        for sd in seeds:
            sx, sy, th = sd['ov'][0] / 2.0 + int(xl) - 15, sd['ov'][1] / 2.0 + int(yt) - 15, sd['ov'][2]
            # snap the seed to the nearest ink within 8 px
            yy, xx = np.mgrid[-8:9, -8:9]; W = A[int(sy) - 8:int(sy) + 9, int(sx) - 8:int(sx) + 9]
            assert W.any(), (name, dose, sd)
            j = np.argmin(np.where(W, xx ** 2 + yy ** 2, 999)); sx, sy = int(sx) + xx.flat[j], int(sy) + yy.flat[j]
            box = (xl, xr, yt, yb)
            fw = follow(G, (sx, sy), th, box); bw = follow(G, (sx, sy), th + 180, box)
            P = np.array(bw[::-1] + [(sx, sy)] + fw); d = fx(P[:, 0]); c = fy(P[:, 1])
            ink = (D9[np.round(P[:, 1]).astype(int), np.round(P[:, 0]).astype(int)] > 0.50).astype(int)
            b0 = sd.get('clip', [0, 1, 0, 30]); keep = (d >= max(b0[0], DMIN)) & (d <= b0[1]) & (c >= b0[2]) & (c <= b0[3])
            for (px, py), k, f in zip(P, keep, ink):
                X, Y = 2 * (px - (int(xl) - 15)), 2 * (py - (int(yt) - 15)); col = cols[dose] if k else (150, 150, 150)
                dr.ellipse((X - 1.5, Y - 1.5, X + 1.5, Y + 1.5), fill=col if not f else tuple(int(0.5 * v + 110) for v in col))
            dr.ellipse((2 * (sx - int(xl) + 15) - 5, 2 * (sy - int(yt) + 15) - 5, 2 * (sx - int(xl) + 15) + 5, 2 * (sy - int(yt) + 15) + 5), outline=(255, 140, 0), width=2)
            D.append(d[keep]); C.append(c[keep]); I.append(ink[keep])
        d, c, ink = np.concatenate(D), np.concatenate(C), np.concatenate(I)
        # one value per 0.002 um of depth (median over the traces), for the integral and the file
        q = np.round(d / 0.002).astype(int); u = np.unique(q)
        d, c, ink = u * 0.002, np.array([np.median(c[q == v]) for v in u]), np.array([int(ink[q == v].max()) for v in u])
        spread = max(float(np.ptp(np.concatenate(C)[q == v])) for v in u if (np.diff(np.sort(np.concatenate(D)[q == v])) < 0.0015).all() or True) if False else 0.0
        gaps = np.diff(d); biggest = float(gaps.max()) if len(gaps) else 0.0
        dd, cc = d, c; integ = float(np.trapezoid(10.0 ** cc, dd * 1e-4))
        np.savetxt(os.path.join(OUT, '%s_%s.csv' % (name, dose)), np.c_[d, c, ink], fmt=['%.5f', '%.4f', '%d'], delimiter=',',
                   header='Hobler et al., J. Appl. Phys. 77, 3697 (1995), %s (%s), boron 20 keV, dose %s cm^-2: SIMS line, digitised by validation/phase5bk/digitise_hobler95.py\ndepth_um,log10_conc_cm3,other_ink_within_4px' % (name, F['title'], dose))
        res['%s_%s' % (name, dose)] = dict(n=int(len(d)), depth=(float(d.min()), float(d.max())), logc=(float(c.min()), float(c.max())), integral=integ, other_ink=float(ink.mean()), biggest_gap_um=biggest)
        log('  %s: %d points, depth %.3f-%.3f um, log10 C %.2f-%.2f (max at %.3f um); integral %.3g cm^-2 = %.2f of nominal; %.0f %% of points with other ink near; largest gap %.3f um'
            % (dose, len(d), d.min(), d.max(), c.min(), c.max(), d[np.argmax(c)], integ, integ / float(dose), 100 * ink.mean(), biggest))
    ov.save(os.path.join(OV, name + '.png'))
json.dump(res, open(os.path.join(here, 'digitise_hobler95.json'), 'w'), indent=1)
