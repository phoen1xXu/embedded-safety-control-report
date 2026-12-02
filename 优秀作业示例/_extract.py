# -*- coding: utf-8 -*-
"""结构测绘：页数/版面/字体直方图/标题树/图表清单"""
import sys, os, re, collections, json
import fitz

base = os.path.dirname(os.path.abspath(__file__))
name = sys.argv[1] if len(sys.argv) > 1 else "嵌入式设计报告——任维哲，熊霁昀，齐国航.pdf"
path = os.path.join(base, name)
doc = fitz.open(path)

print("=" * 72)
print("FILE:", name)
print("PAGES:", len(doc))
r = doc[0].rect
print("PAGE_SIZE_PT: %.1f x %.1f  (%.1f x %.1f mm)" % (r.width, r.height, r.width/72*25.4, r.height/72*25.4))

# ---- 字体直方图（按字符数加权）----
sizes = collections.Counter()
fonts = collections.Counter()
per_page = []
for i, page in enumerate(doc):
    d = page.get_text("dict")
    pn = 0
    for b in d["blocks"]:
        for l in b.get("lines", []):
            for s in l["spans"]:
                t = s["text"].strip()
                if not t:
                    continue
                pn += len(t)
                k = round(s["size"], 1)
                sizes[k] += len(t)
                fonts[(s["font"], k)] += len(t)
    per_page.append(pn)

print("\n---- FONT SIZE HISTOGRAM (chars) ----")
tot = sum(sizes.values()) or 1
for sz, n in sizes.most_common(12):
    print("  %5.1f pt : %7d  (%.1f%%)" % (sz, n, 100*n/tot))

print("\n---- FONT FACE x SIZE (top 12) ----")
for (f, sz), n in fonts.most_common(12):
    print("  %-38s %5.1f pt : %7d" % (f[:38], sz, n))

# ---- 逐页字符数 ----
print("\n---- CHARS PER PAGE ----")
for i, n in enumerate(per_page, 1):
    print("  p%-3d %5d %s" % (i, n, "#" * min(60, n // 40)))

# ---- 标题候选：字号大于正文或粗体 ----
body_sz = sizes.most_common(1)[0][0]
print("\n---- HEADING CANDIDATES (size > %.1f or Bold) ----" % body_sz)
seen = []
for i, page in enumerate(doc):
    d = page.get_text("dict")
    for b in d["blocks"]:
        for l in b.get("lines", []):
            txt = "".join(s["text"] for s in l["spans"]).strip()
            if not txt or len(txt) > 60:
                continue
            mx = max((s["size"] for s in l["spans"]), default=0)
            bold = any("Bold" in s["font"] or "Hei" in s["font"] or "SimHei" in s["font"] for s in l["spans"])
            if mx > body_sz + 0.4 or (bold and len(txt) < 40):
                key = (i, txt)
                if key not in seen:
                    seen.append(key)
                    print("  p%-3d %5.1f %s %s" % (i+1, mx, "B" if bold else " ", txt))

# ---- 图表题注 ----
print("\n---- CAPTIONS (图/表) ----")
figs, tabs = [], []
for i, page in enumerate(doc):
    for line in page.get_text().split("\n"):
        t = line.strip()
        if re.match(r"^(图|Fig\.?)\s*[0-9]", t):
            figs.append((i+1, t[:80]))
        elif re.match(r"^(表|Table)\s*[0-9]", t):
            tabs.append((i+1, t[:80]))
print("FIGURES:", len(figs))
for p, t in figs:
    print("   p%-3d %s" % (p, t))
print("TABLES:", len(tabs))
for p, t in tabs:
    print("   p%-3d %s" % (p, t))

doc.close()
