# -*- coding: utf-8 -*-
"""引用行为分析：参考文献清单 + 引用所在章节 + 孤儿条目 + 上标判定"""
import os, re, collections
import fitz

FILES = [
    "嵌入式设计报告——任维哲，熊霁昀，齐国航.pdf",
    "第十七组嵌入式大作业 (1)(1).pdf",
]
BASE = os.path.dirname(os.path.abspath(__file__))


def analyze(fname):
    doc = fitz.open(os.path.join(BASE, fname))
    n = len(doc)
    print("=" * 78)
    print("FILE:", fname, " PAGES:", n)
    print("=" * 78)

    ref_start = None
    for i in range(n):
        if re.search(r"^\s*参考文献\s*$", doc[i].get_text(), re.M):
            ref_start = i
            break
    if ref_start is None:
        print("未找到参考文献页")
        return
    print("[参考文献] p%d 起（共 %d 页）" % (ref_start + 1, n - ref_start))

    raw = "\n".join(doc[i].get_text() for i in range(ref_start, n))
    raw = re.sub(r"第\s*\d+\s*页\s*[/\s]*共\s*\d+\s*页", "", raw)

    entries = {}
    for chunk in re.split(r"(?=\[\d{1,2}\])", raw):
        m = re.match(r"\[(\d{1,2})\]\s*(.*)", chunk, re.S)
        if not m:
            continue
        num = int(m.group(1))
        body = re.sub(r"\s+", " ", m.group(2)).strip()
        if num not in entries or len(body) > len(entries[num]):
            entries[num] = body

    # ---- 正文扫描：章节归属 ----
    cite_sec = collections.defaultdict(list)   # num -> ["3.4 ..."]
    ocr = collections.Counter()
    sup = norm = total = 0
    cur = "（前置）"
    heading_re = re.compile(r"^\s*(\d+(?:\.\d+)*)\s+\S")
    for i in range(ref_start):
        d = doc[i].get_text("dict")
        for bl in d["blocks"]:
            for ln in bl.get("lines", []):
                txt = "".join(s["text"] for s in ln["spans"]).strip()
                mx = max((s["size"] for s in ln["spans"]), default=0)
                if txt and mx >= 13.5 and len(txt) < 50 and heading_re.match(txt):
                    cur = txt.replace("  ", " ")
                    continue
                for sp in ln["spans"]:
                    for m in re.finditer(r"\[(\d+(?:\s*[,\-，]\s*\d+)*)\]", sp["text"]):
                        total += 1
                        if sp["size"] < 11.0:
                            sup += 1
                        else:
                            norm += 1
                        nums = []
                        for part in re.split(r"[,，]", m.group(1)):
                            if "-" in part:
                                a, b = part.split("-")
                                try:
                                    nums += list(range(int(a), int(b) + 1))
                                except ValueError:
                                    pass
                            else:
                                try:
                                    nums.append(int(part))
                                except ValueError:
                                    pass
                        for x in nums:
                            ocr[x] += 1
                            if cur not in cite_sec[x]:
                                cite_sec[x].append(cur)

    print("[正文引用标记] %d 处　上标 %d　非上标 %d" % (total, sup, norm))

    print("\n%-3s %-4s %-4s %-5s %-4s %s" % ("号", "类型", "年份", "被引", "DOI", "引用所在小节"))
    print("-" * 78)
    orphans = []
    for k in sorted(entries):
        b = entries[k]
        tm = re.search(r"\[(J|D|P|S|C|M|R|N|A|EB/OL|DB/CD)\]", b)
        ym = re.search(r"\b((?:19|20)\d{2})\b", b)
        doi = "有" if ("DOI" in b.upper() or re.search(r"10\.\d{4}", b)) else "-"
        c = ocr.get(k, 0)
        if c == 0:
            orphans.append(k)
        secs = cite_sec.get(k, [])
        print("%-3d %-4s %-4s %-5d %-4s %s" % (
            k, tm.group(1) if tm else "?", ym.group(1) if ym else "?",
            c, doi, "；".join(secs)[:60] if secs else "—"))

    types = collections.Counter()
    years = collections.Counter()
    for b in entries.values():
        tm = re.search(r"\[(J|D|P|S|C|M|R|N|A|EB/OL|DB/CD)\]", b)
        types[tm.group(1) if tm else "?"] += 1
        ym = re.search(r"\b((?:19|20)\d{2})\b", b)
        years[ym.group(1) if ym else "?"] += 1

    print("\n[类型]", dict(types))
    print("[年份]", dict(sorted(years.items())))
    print("[孤儿条目]", orphans if orphans else "无")
    print("[缺号]", [x for x in range(1, max(entries) + 1) if x not in entries] or "无")
    print("[引而未列]", sorted(set(ocr) - set(entries)) or "无")
    print("[总条目]", len(entries))
    print()


for f in FILES:
    analyze(f)
