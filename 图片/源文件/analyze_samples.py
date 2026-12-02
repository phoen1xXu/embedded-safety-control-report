"""Figure caption inventory with title on the following line."""
import sys, re, os
import pymupdf

NUM = re.compile(r'^(图|表)\s*([0-9]{1,2})\s*[-—–－.．]\s*([0-9]{1,3})\s*(.*)$')


def clean(s):
    return re.sub(r'\s+', ' ', s).strip()


def inventory(pdf):
    doc = pymupdf.open(pdf)
    print("=" * 78)
    print(os.path.basename(pdf), "| pages:", len(doc))
    rows = []
    for pno in range(len(doc)):
        lines = [l.strip() for l in doc[pno].get_text("text").splitlines()]
        for i, l in enumerate(lines):
            m = NUM.match(l)
            if not m:
                continue
            title = m.group(4).strip()
            if not title and i + 1 < len(lines):
                nxt = lines[i + 1].strip()
                if nxt and not NUM.match(nxt):
                    title = nxt
            rows.append((pno + 1, m.group(1), int(m.group(2)), int(m.group(3)), clean(title)))
    for r in rows:
        print("  p%-3d %s%-2d-%-3d %s" % r)
    figs = [r for r in rows if r[1] == "图"]
    print("-- 图 %d 张, 表 %d 个" % (len(figs), len(rows) - len(figs)))
    return rows


if __name__ == "__main__":
    for f in sys.argv[1:]:
        inventory(f)
