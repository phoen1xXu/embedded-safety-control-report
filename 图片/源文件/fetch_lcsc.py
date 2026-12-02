"""LCSC search / product asset fetcher (stdlib only)."""
import sys, re, os, urllib.request, urllib.parse

UA = {"User-Agent": "Mozilla/5.0", "Referer": "https://www.lcsc.com/"}


def get(url, binary=False):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        data = r.read()
    return data if binary else data.decode("utf-8", "ignore")


def search(kw):
    h = get("https://www.lcsc.com/search/" + urllib.parse.quote(kw))
    rows, seen = [], set()
    for m in re.finditer(r'href="https://www\.lcsc\.com/product-detail/(C\d+)\.html"[^>]*title="([^"]+)"', h):
        c, mpn = m.group(1), m.group(2)
        if c not in seen:
            seen.add(c)
            rows.append((c, mpn))
    return rows


def grab(code, outdir, prefix):
    os.makedirs(outdir, exist_ok=True)
    h = get(f"https://www.lcsc.com/product-detail/{code}.html")
    imgs = [u for u in set(re.findall(r'https://assets\.lcsc\.com/images/lcsc/900x900/[^"\' ]+_front[^"\' ]*\.jpg', h))
            if f"_{code}_front" in u]
    imgs.sort(key=lambda u: (not u.endswith("_front.jpg"), u))
    out = []
    if imgs:
        p = os.path.join(outdir, prefix + "_front.jpg")
        open(p, "wb").write(get(imgs[0], binary=True))
        out.append(p)
    ds = f"https://www.lcsc.com/datasheet/{code}.pdf"
    try:
        p = os.path.join(outdir, prefix + "_datasheet.pdf")
        open(p, "wb").write(get(ds, binary=True))
        out.append(p)
    except Exception as e:
        out.append("DATASHEET FAILED: %s" % e)
    return out


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "search":
        for c, m in search(sys.argv[2]):
            print(c, m)
    elif cmd == "grab":
        for p in grab(sys.argv[2], sys.argv[3], sys.argv[4]):
            print(p)
