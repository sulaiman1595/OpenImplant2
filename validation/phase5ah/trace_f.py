"""Phase 5ah: panel f (lowest dose) traced with the seeded line follower of Phase 5r (same code; frame threshold 0.40).
Original description follows.

Phase 5r, step 1: digitise the SIMS curves of the two HIGHER doses of Herzog, Simionescu, Hobler et al.,
ESSDERC 95, Fig. 1, panels a (7 deg) and c ([100]) (P 25 keV into Si; scan embedded in the PDF page 4).
The lowest-dose curves are those of Phase 5n (data/herzog1995/<panel>_sims_lowdose.csv), not redone.

Frame, axes and the staircase mask are found exactly as in validation/phase5n/digitise_herzog.py (same
constants; the code is repeated here because that script runs on import).  New here:
 - a curve is followed from a SEED (a pixel picked on the SIMS line on the overlay, listed in
   seeds.json) to the left and to the right: per column the dark run outside the staircase mask whose
   centre is nearest to the position predicted from the last accepted points (straight line through
   the last NFIT points) is accepted if it is within TOL0 + TOL1 x gap px (at most TOLMAX) of the
   prediction; runs longer than RUNMAX px (the line merged with something else) are skipped;
 - the legend text of each panel is cut out (rectangle in seeds.json);
 - where the line coincides with the simulation staircase or with the other SIMS curve it is masked or
   ambiguous: such columns stay empty (nothing invented); the first / last columns in seeds.json end a
   curve where the two SIMS curves can no longer be told apart or the line runs into the noise.
 - panel c only: beyond about 0.15 um the SIMS lines of the two higher doses run inside each other (two
   zigzag lines within about 0.1 decade; the paper's two staircases coincide there as well).  They are
   NOT separated: per column the mean position of all dark pixels outside the staircase mask within
   +-BAND px of a guide polyline (seeds.json, picked on the overlay) is written to
   c_sims_merged_tail.csv, to be used for BOTH doses through a straight-line fit of log C against
   depth (fit and scatter are logged);
Outputs: data/herzog1995/<panel>_sims_<mid|high>dose.csv, overlays in validation/phase5ah/overlays, log.
usage: python validation/phase5ah/trace_f.py
"""
import os, json, hashlib
import numpy as np
import pypdfium2 as pdfium
from scipy import ndimage
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
PDF = os.path.join(root, 'refs', 'IEEE', 'Monte_Carlo_Simulation_of_Channeled_Phosphorus_Implantations_in_Silicon.pdf')
OUT = os.path.join(root, 'data', 'herzog1995'); OV = os.path.join(here, 'overlays')
os.makedirs(OV, exist_ok=True)
logf = open(os.path.join(here, 'trace_f.log'), 'w', newline='\n')
def log(s):
    print(s); logf.write(s + '\n')
PANELS = json.load(open(os.path.join(here, 'seeds.json')))
HRUN, VRUN, VWID, BOTTOM = 30, 30, 9, 32
NFIT, TOL0, TOL1, TOLMAX, RUNMAX = 12, 5.0, 0.6, 22.0, 14
BAND = 25
page = pdfium.PdfDocument(PDF)[3]
img = [o for o in page.get_objects(max_depth=3) if o.type == 3][0].get_bitmap().to_pil().convert('L')
A = np.asarray(img) < 128
sha = hashlib.sha256(open(PDF, 'rb').read()).hexdigest()


def frame(seed, half=560):
    sx, sy = seed
    win = A[sy - half:sy + half, sx - half:sx + half]
    out = []
    for axis, c0 in ((0, sx), (1, sy)):
        prof = ndimage.uniform_filter1d(win.sum(axis).astype(float), 9) / (2 * half)
        mid = half
        lo = max(i for i in range(mid) if prof[i] > 0.40)
        while prof[lo] > 0.20:
            lo += 1
        hi = min(i for i in range(mid, 2 * half) if prof[i] > 0.40)
        while prof[hi] > 0.20:
            hi -= 1
        out += [c0 - half + lo, c0 - half + hi]
    return out[0], out[1], out[2], out[3]


def follow(runs_by_col, seed, x_from, x_to, step):
    """follow the line from the seed in direction step; returns [(x, y)]"""
    sx, sy = seed
    acc = []
    for x in range(sx, sx + 15 * step, step):        # snap the seed to the nearest run within 30 px
        rr = runs_by_col.get(x, [])
        if rr:
            y = min(rr, key=lambda t: abs(t - sy))
            if abs(y - sy) < 30:
                acc.append((x, y)); break
    if not acc:
        raise RuntimeError('seed %r: no line found' % (seed,))
    x = acc[-1][0] + step
    while (x <= x_to) if step > 0 else (x >= x_from):
        rr = runs_by_col.get(x, [])
        if rr:
            last = acc[-NFIT:]
            if len(last) >= 4 and abs(last[-1][0] - last[0][0]) >= 3:
                k = float(np.clip(np.polyfit([p[0] for p in last], [p[1] for p in last], 1)[0], -4.0, 4.0))
                pred = last[-1][1] + k * (x - last[-1][0])
            else:
                pred = last[-1][1]
            gap = abs(x - acc[-1][0])
            y = min(rr, key=lambda t: abs(t - pred))
            if abs(y - pred) <= min(TOL0 + TOL1 * gap, TOLMAX):
                acc.append((x, y))
        x += step
    return acc


meta = dict(source='Herzog et al., ESSDERC 95, Fig. 1', pdf_sha256=sha, panels={})
for name, pd in PANELS.items():
    L, Rr, T, B = frame(tuple(pd['frame_seed']))
    P = A[T:B + 1, L:Rr + 1].copy(); h, w = P.shape
    def ticks(count, need, maxw=14):
        idx = [i for i in range(8, len(count) - 8) if count[i] >= need]
        if not idx:
            return []
        g = np.split(np.array(idx), np.where(np.diff(idx) > 2)[0] + 1)
        return [(float(q.mean()), int(count[q].max())) for q in g if len(q) <= maxw]
    bt = ticks(P[h - 30:h, :].sum(0), 3)
    major = [t[0] for t in bt if t[1] >= 12 and t[0] < 0.75 * w]
    bt = [t for t in bt if t[0] < 0.75 * w]
    s_min = float(np.median(np.diff([t[0] for t in bt])))
    use = []
    for x, _ in bt:
        i = int(round((x - major[0]) / s_min)) + 5
        if abs((x - major[0]) / s_min - (i - 5)) < 0.12 and x < 0.75 * w:
            use.append((x, 0.02 * i))
    kx, cx = np.polyfit([u[0] for u in use], [u[1] for u in use], 1)
    rx = max(abs(kx * u[0] + cx - u[1]) for u in use)
    rt = [t[0] for t in ticks(P[:, w - 30:].sum(1), 12) if t[0] < 0.85 * h]
    assert abs(rt[0] - h / 5.0) < 20, (name, rt)
    s_dec = rt[1] - rt[0]
    assert abs(s_dec - h / 5.0) < 12, (name, rt)
    usey = []
    for j in range(4):
        y = min(rt, key=lambda t: abs(t - (rt[0] + j * s_dec)))
        if abs(y - (rt[0] + j * s_dec)) < 0.03 * s_dec:
            usey.append((y, 20 - j))
    ky, cy = np.polyfit([u[0] for u in usey], [u[1] for u in usey], 1)
    ry = max(abs(ky * u[0] + cy - u[1]) for u in usey)
    log('panel %s axes: %d depth ticks, max residual %.4f um; %d decade ticks, max residual %.4f decades'
        % (name, len(use), rx, len(usey), ry))
    hor = ndimage.binary_opening(P, structure=np.ones((1, HRUN), bool))
    ver = ndimage.binary_opening(P, structure=np.ones((VRUN, 1), bool))
    lab, nl = ndimage.label(ver)
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        if sl[1].stop - sl[1].start > VWID:
            ver[sl][lab[sl] == i] = False
    stair = ndimage.binary_dilation(hor | ver, iterations=2)
    cand = P & ~stair
    x0, x1, y0, y1 = pd['legend']
    cand[y0:y1, x0:x1] = False
    cand = ndimage.binary_opening(cand, structure=np.ones((2, 2), bool))
    runs_by_col = {}
    for x in range(8, w - 5):
        ys = np.where(cand[:, x])[0]
        ys = ys[(ys > 5) & (ys < h - BOTTOM)]
        if len(ys) == 0:
            continue
        rr = np.split(ys, np.where(np.diff(ys) > 1)[0] + 1)
        rr = [float(r.mean()) for r in rr if 2 <= len(r) <= RUNMAX]
        if rr:
            runs_by_col[x] = rr
    rgb = np.stack([np.where(P, 150, 255)] * 3, -1).astype(np.uint8)
    rgb[stair & P] = (120, 150, 255)
    meta['panels'][name] = dict(condition=pd['condition'], curves={})
    for cname, cv in pd['curves'].items():
        pts = {}
        for seed in cv['seeds']:
            for step in (1, -1):
                for x, y in follow(runs_by_col, tuple(seed), cv['first'], cv['last'], step):
                    if cv['first'] <= x <= cv['last']:
                        pts[x] = y
        if 'guide' in cv:
            # keep only points within GUIDE_TOL px of a guide polyline picked on the overlay (the follower can step
            # onto the next curve where two lines touch)
            gd = np.array(cv['guide'], float)
            pts = {x: y for x, y in pts.items() if abs(y - np.interp(x, gd[:, 0], gd[:, 1])) <= 25}
        xs = sorted(pts)
        col = (255, 0, 0) if cname == 'high' else (0, 160, 0)
        with open(os.path.join(OUT, '%s_sims_%sdose.csv' % (name, cname)), 'w', newline='\n') as fh:
            fh.write('# Herzog et al., ESSDERC 95, Fig. 1%s, SIMS, dose %s cm^-2 (%s); digitised from the scan, validation/phase5ah/trace_f.py\n'
                     % (name, cv['dose'], pd['condition']))
            fh.write('depth_um,log10_conc\n')
            for x in xs:
                fh.write('%.5f,%.4f\n' % (kx * x + cx, ky * pts[x] + cy))
                rgb[int(pts[x]) - 1:int(pts[x]) + 2, x] = col
        v = np.array([ky * pts[x] + cy for x in xs]); d = np.array([kx * x + cx for x in xs])
        log('panel %s %s dose %s: %d points (%.0f %% of the columns %d-%d); 10^%.2f at %.4f um ... 10^%.2f at %.4f um'
            % (name, cname, cv['dose'], len(xs), 100.0 * len(xs) / (cv['last'] - cv['first'] + 1), cv['first'], cv['last'],
               v[0], d[0], v[-1], d[-1]))
        meta['panels'][name]['curves'][cname] = dict(dose=cv['dose'], points=len(xs), seeds=cv['seeds'], first=cv['first'], last=cv['last'])
    if 'merged' in pd:
        g = np.array(pd['merged']['guide'], float)
        rows = []
        for x in range(int(g[0, 0]), int(g[-1, 0]) + 1):
            yg = np.interp(x, g[:, 0], g[:, 1])
            ys = np.where(cand[:, x])[0]
            ys = ys[np.abs(ys - yg) <= BAND]
            if len(ys) >= 2:
                rows.append((x, float(ys.mean())))
                rgb[int(ys.mean()) - 1:int(ys.mean()) + 2, x] = (230, 0, 230)
        rows = np.array(rows)
        dm = kx * rows[:, 0] + cx; vm = ky * rows[:, 1] + cy
        k1, c1 = np.polyfit(dm, vm, 1)
        sc = float(np.sqrt(np.mean((vm - (k1 * dm + c1)) ** 2)))
        with open(os.path.join(OUT, '%s_sims_merged_tail.csv' % name), 'w', newline='\n') as fh:
            fh.write('# Herzog et al., ESSDERC 95, Fig. 1%s, SIMS, common tail of the doses %s cm^-2 (not separable); band around a guide line, validation/phase5ah/trace_f.py\n'
                     % (name, pd['merged']['doses']))
            fh.write('depth_um,log10_conc\n')
            for d_, v_ in zip(dm, vm):
                fh.write('%.5f,%.4f\n' % (d_, v_))
        log('panel %s merged tail (%s): %d columns, %.4f-%.4f um; straight line log10 C = %.3f %+.3f x depth(um), rms scatter %.3f decades; '
            '1e18 at %.4f um, 3e17 at %.4f um' % (name, pd['merged']['doses'], len(rows), dm[0], dm[-1], c1, k1, sc, (18 - c1) / k1, (np.log10(3e17) - c1) / k1))
        meta['panels'][name]['merged'] = dict(doses=pd['merged']['doses'], guide=pd['merged']['guide'], columns=int(len(rows)), fit_intercept=float(c1), fit_slope_per_um=float(k1), rms_scatter_decades=sc)
    Image.fromarray(rgb).save(os.path.join(OV, 'panel_%s_traced.png' % name))
    meta['panels'][name].update(px_per_um=1.0 / kx, px_per_decade=-1.0 / ky, depth_tick_residual_um=float(rx), log_tick_residual_decades=float(ry))
json.dump(meta, open(os.path.join(OUT, 'digitise_f.json'), 'w', newline='\n'), indent=1)
