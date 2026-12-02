"""Render a PDF page to PNG and trim white margins."""
import sys, os
import pymupdf
from PIL import Image, ImageChops


def render(pdf, page_no, out, dpi=300, trim=True):
    doc = pymupdf.open(pdf)
    page = doc[page_no - 1]
    pix = page.get_pixmap(dpi=dpi)
    tmp = out + ".raw.png"
    pix.save(tmp)
    if trim:
        im = Image.open(tmp).convert("RGB")
        bg = Image.new("RGB", im.size, (255, 255, 255))
        diff = ImageChops.difference(im, bg)
        bbox = diff.getbbox()
        if bbox:
            pad = 12
            bbox = (max(0, bbox[0] - pad), max(0, bbox[1] - pad),
                    min(im.width, bbox[2] + pad), min(im.height, bbox[3] + pad))
            im = im.crop(bbox)
        im.save(out, optimize=True)
        os.remove(tmp)
    else:
        os.replace(tmp, out)
    return out


if __name__ == "__main__":
    pdf, pg, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    dpi = int(sys.argv[4]) if len(sys.argv) > 4 else 300
    print(render(pdf, pg, out, dpi))
