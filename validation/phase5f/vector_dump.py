"""Phase 5f helper: list the vector paths of one page of a PDF (stroke width, colour, number of
points, bounding box in page points) and render the page.  usage: vector_dump.py PDF PAGE OUT.png"""
import sys, ctypes
import pypdfium2 as pdfium, pypdfium2.raw as R
pdf = pdfium.PdfDocument(sys.argv[1]); page = pdf[int(sys.argv[2]) - 1]
print('page size', page.get_size())
def points(o):
    n = R.FPDFPath_CountSegments(o.raw); out = []
    m = o.get_matrix()
    for i in range(n):
        s = R.FPDFPath_GetPathSegment(o.raw, i); x = ctypes.c_float(); y = ctypes.c_float()
        R.FPDFPathSegment_GetPoint(s, x, y); t = R.FPDFPathSegment_GetType(s)
        X, Y = m.on_point(x.value, y.value)
        out.append((X, Y, t))
    return out
for k, o in enumerate(page.get_objects(max_depth=3)):
    if o.type != 2:
        continue
    w = ctypes.c_float(); R.FPDFPageObj_GetStrokeWidth(o.raw, w)
    p = points(o); xs = [q[0] for q in p]; ys = [q[1] for q in p]
    print('%3d  w %.2f  n %4d  x %.1f..%.1f  y %.1f..%.1f' % (k, w.value, len(p), min(xs), max(xs), min(ys), max(ys)))
page.render(scale=3).to_pil().save(sys.argv[3])
