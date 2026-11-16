"""Phase 5aj: the figures of Posselt et al., "Multiple implantations into Si", Annual Report IIM 2005 (FZR-448), pp. 29-32
(refs/HZDR-Publications-1013.pdf, page indices 30 and 31) are vector drawings.  This module reads every path of a page:
its points in page coordinates (object matrix applied), stroke width and bounding box.
usage: python validation/phase5aj/paths.py      (prints a summary of the paths of both pages)
"""
import ctypes, os
import pypdfium2 as pdfium, pypdfium2.raw as R
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
PDF = os.path.join(root, 'refs', 'HZDR-Publications-1013.pdf')


def page_paths(index):
    """list of dicts: pts [(x, y, type, close)], width, bbox (x0, y0, x1, y1)"""
    page = pdfium.PdfDocument(PDF)[index]; out = []
    for o in page.get_objects(max_depth=5):
        if o.type != 2:
            continue
        m = R.FS_MATRIX(); R.FPDFPageObj_GetMatrix(o.raw, ctypes.byref(m)); pts = []
        for k in range(R.FPDFPath_CountSegments(o.raw)):
            s = R.FPDFPath_GetPathSegment(o.raw, k); x = ctypes.c_float(); y = ctypes.c_float()
            R.FPDFPathSegment_GetPoint(s, ctypes.byref(x), ctypes.byref(y))
            pts.append((m.a * x.value + m.c * y.value + m.e, m.b * x.value + m.d * y.value + m.f, R.FPDFPathSegment_GetType(s), bool(R.FPDFPathSegment_GetClose(s))))
        w = ctypes.c_float(); R.FPDFPageObj_GetStrokeWidth(o.raw, ctypes.byref(w))
        if pts:
            xs = [q[0] for q in pts]; ys = [q[1] for q in pts]
            out.append(dict(pts=pts, width=w.value * abs(m.a), bbox=(min(xs), min(ys), max(xs), max(ys))))
    return out


if __name__ == '__main__':
    for index in (30, 31):
        print('page index', index)
        for k, q in enumerate(page_paths(index)):
            b = q['bbox']; print('  %2d: %3d points, width %.2f, x %.1f-%.1f, y %.1f-%.1f, types %s' % (k, len(q['pts']), q['width'], b[0], b[2], b[1], b[3], sorted(set(t[2] for t in q['pts']))))
