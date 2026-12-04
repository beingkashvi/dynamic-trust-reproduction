import sys
import pymupdf

path = sys.argv[1]
page_no = int(sys.argv[2])
x0 = float(sys.argv[3])
y0 = float(sys.argv[4])
x1 = float(sys.argv[5])
y1 = float(sys.argv[6])
out = sys.argv[7]
doc = pymupdf.open(path)
page = doc[page_no - 1]
r = page.rect
clip = pymupdf.Rect(r.width * x0, r.height * y0, r.width * x1, r.height * y1)
pix = page.get_pixmap(dpi=300, clip=clip)
pix.save(out)
print(r, clip)
