"""Phase 6b: reading of Hobler and Poetzl, IEDM 1991, Figs. 2, 3, 4, 6 (page 3 of the PDF): how far the OUTERMOST
contour (label 1 = log10(concentration [cm^-3] / dose [cm^-2])) reaches under the mask, in nm, against the 100 nm
scale bar of each panel.  Only this one number per panel is read; the inner contours overlap and are not read.
The page is rendered at 317 dpi; per panel: the surface line (longest horizontal line at the top), the mask edge
(the vertical line that stands above the surface), the scale bar (horizontal line of about 100 nm near the bottom
left) and the right-most dark pixel of the contour region (below the axis label, right of the mask edge).
Reading error: about 2 pixels of 210 per 100 nm = 1 nm; the contours themselves are noisy (steps of 10-20 nm).
needs refs/IEEE/Simulation_of_two-dimensional_implantation_profiles_...pdf (not in git).
usage: python validation/phase6b/read_hp91.py   -> validation/phase6b/hp91_reach.json, hp91_panels.png"""
import json, os, sys
import numpy as np
import pypdfium2 as pdfium
from PIL import Image, ImageDraw
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
PDF = os.path.join(root, 'refs', 'IEEE', 'Simulation_of_two-dimensional_implantation_profiles_with_a_large_concentration_range_in_crystalline_silicon_using_an_advanced_Monte_Carlo_method.pdf')
SC = 4.4
# panel boxes (left, top, right, bottom) in pixels of the rendered page, found by eye; the detection inside is automatic
BOX = {'fig2': (400, 290, 1280, 935), 'fig3': (1405, 290, 2285, 935), 'fig4': (400, 1070, 1280, 1715), 'fig6': (396, 1850, 1276, 2495)}

def runs(v):
    """(start, length) of the longest run of True in a boolean vector"""
    best = (0, 0); s = None
    for i, q in enumerate(list(v) + [False]):
        if q and s is None:
            s = i
        elif not q and s is not None:
            if i - s > best[1]:
                best = (s, i - s)
            s = None
    return best

def read(img, name, box):
    d = np.asarray(img.crop(box).convert('L')) < 128
    h, w = d.shape
    # surface: first row (from the top) with a dark run longer than 60 % of the width
    band = lambda i: runs(d[i:i + 4].any(axis=0))[1]                 # the scanned lines are slightly slanted: 4-row bands
    ys = next(i for i in range(h) if band(i) > 0.6 * w)
    # mask edge: column that is dark on at least 70 % of the rows from 70 px to 10 px above the surface
    col = d[ys - 70:ys - 10].mean(axis=0)
    xe = int(np.mean(np.nonzero(col >= 0.7)[0]))
    # scale bar: 15-80 px above the bottom of the frame, left half: the row with the longest run between 190 and 240 px
    yf = max(i for i in range(h - 4) if band(i) > 0.9 * w) + 2          # bottom line of the frame
    xr = int(np.nonzero(d[yf - 4:min(h, yf + 5)].any(axis=0))[0].max())      # right end of the frame (the line is slightly slanted)
    bar = max(((runs(d[i, :w // 2])[1], i) for i in range(yf - 80, yf - 15) if 190 <= runs(d[i, :w // 2])[1] <= 240))
    yb = bar[1]; bs, bl = runs(d[yb, :w // 2])
    # contours: rows from 120 px below the surface (below the axis label) to the row above the scale-bar label block
    reg = d[ys + 120:yb - 90, xe + 12:xr - 8]
    cols = np.nonzero(reg.any(axis=0))[0]
    xm = xe + 12 + int(cols.max()); ym = ys + 120 + int(np.nonzero(reg[:, cols.max()])[0].mean())
    nm = 100.0 * (xm - xe) / (bl - 1)
    # the same contour far from the edge (the 1-D profile): lowest dark row, median over columns 100-300 px from the left of the frame
    xl = int(np.nonzero(d[yf - 4:min(h, yf + 5)].any(axis=0))[0].min())
    fl = d[ys + 20:yb - 90, xl + 100:xl + 300]
    yflat = ys + 20 + float(np.median([np.nonzero(fl[:, c])[0].max() for c in range(fl.shape[1]) if fl[:, c].any()]))
    return dict(surface_y=int(ys), edge_x=int(xe), bar=(int(bs), int(yb), int(bl)), tip=(int(xm), int(ym)),
                px_per_100nm=int(bl - 1), reach_nm=round(float(nm), 1), tip_depth_nm=round(100.0 * (ym - ys) / (bl - 1), 1),
                flat_depth_nm=round(100.0 * (yflat - ys) / (bl - 1), 1))

if __name__ == '__main__':
    page = pdfium.PdfDocument(PDF)[2].render(scale=SC).to_pil()
    out = {}; sheet = Image.new('RGB', (2 * 880, 2 * 645), 'white')
    for i, (name, box) in enumerate(BOX.items()):
        r = read(page, name, box); out[name] = r
        c = page.crop(box).convert('RGB'); dr = ImageDraw.Draw(c)
        dr.line([(r['edge_x'], 0), (r['edge_x'], c.size[1])], fill=(255, 0, 0)); dr.line([(0, r['surface_y']), (c.size[0], r['surface_y'])], fill=(0, 160, 0))
        dr.line([(r['tip'][0], 0), (r['tip'][0], c.size[1])], fill=(0, 0, 255))
        dr.line([(r['bar'][0], r['bar'][1] + 6), (r['bar'][0] + r['bar'][2], r['bar'][1] + 6)], fill=(255, 0, 255), width=3)
        sheet.paste(c, ((i % 2) * 880, (i // 2) * 645))
        print('%s: outermost contour reaches %.1f nm under the mask (at a depth of %.0f nm); far from the edge it lies at a depth of %.0f nm; %d px per 100 nm' % (name, r['reach_nm'], r['tip_depth_nm'], r['flat_depth_nm'], r['px_per_100nm']))
    json.dump(out, open(os.path.join(here, 'hp91_reach.json'), 'w', newline='\n'), indent=1)
    sheet.save(os.path.join(here, 'hp91_panels.png'))
