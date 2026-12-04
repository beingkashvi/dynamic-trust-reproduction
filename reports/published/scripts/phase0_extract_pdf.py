import json
import sys
import pymupdf

path = sys.argv[1]
out_text = sys.argv[2]
out_png = sys.argv[3]
doc = pymupdf.open(path)
info = {"pages": doc.page_count, "metadata": doc.metadata, "labels": []}
for i in range(doc.page_count):
    page = doc[i]
    info["labels"].append(page.get_label())
    with open(out_text + "/page_" + str(i + 1).zfill(2) + ".txt", "w") as f:
        f.write(page.get_text())
    pix = page.get_pixmap(dpi=110)
    pix.save(out_png + "/page_" + str(i + 1).zfill(2) + ".png")
print(json.dumps(info, indent=1))
