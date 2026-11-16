"""Phase 5ai: axis calibration of Herzog 1995 Fig. 1 panels a and c (frame and tick code of validation/phase5r/
digitise_herzog_doses.py, unchanged), written to calib.json: depth_um = kx * x + cx, log10 C = ky * y + cy, with x, y in
pixels of the panel frame (the pixels of validation/phase5n/overlays/panel_<a|c>.png).
usage: python validation/phase5ai/calib.py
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
logf = open(os.path.join(here, 'calib.log'), 'w', newline='\n')
def log(s):
    print(s); logf.write(s + '\n')
PANELS = json.load(open(os.path.join(here, '..', 'phase5r', 'seeds.json')))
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
    meta['panels'][name] = dict(kx=float(kx), cx=float(cx), ky=float(ky), cy=float(cy), width=int(w), height=int(h))
json.dump(meta, open(os.path.join(here, 'calib.json'), 'w', newline=chr(10)), indent=1)
