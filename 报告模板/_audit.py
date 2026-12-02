# -*- coding: utf-8 -*-
"""审计 docx 模板：节属性 / 样式表 / 段落直格式 / 页眉页脚 / 表格"""
import sys, os, zipfile, re
from docx import Document
from docx.oxml.ns import qn

p = sys.argv[1] if len(sys.argv) > 1 else "嵌入式控制系统及应用报告格式要求及模板.docx"
p = os.path.abspath(p)
doc = Document(p)

def cm(v): return v.cm if v is not None else None

print("=" * 78)
print("FILE:", os.path.basename(p))
print("=" * 78)

# ---------- 1. 节属性 ----------
print("\n[1] SECTIONS")
for i, s in enumerate(doc.sections):
    sp = s._sectPr
    pgSz = sp.find(qn('w:pgSz')); pgMar = sp.find(qn('w:pgMar'))
    def a(el, k):
        return el.get(qn('w:'+k)) if el is not None else None
    print("  #%d page  w=%s twips h=%s twips  (%.2f x %.2f cm)" % (
        i, a(pgSz,'w'), a(pgSz,'h'),
        int(a(pgSz,'w') or 0)/567.0, int(a(pgSz,'h') or 0)/567.0))
    print("      orient=%s" % a(pgSz,'orient'))
    for k in ['top','bottom','left','right','gutter','header','footer']:
        v = a(pgMar, k)
        if v is not None:
            print("      %-7s = %5s twips (%.2f cm)" % (k, v, int(v)/567.0))
    print("      header_ref=%s footer_ref=%s" % (
        sp.find(qn('w:headerReference')) is not None,
        sp.find(qn('w:footerReference')) is not None))

# ---------- 2. 样式表 ----------
print("\n[2] STYLES (Heading / Normal)")
WANT = ['Normal','Heading 1','Heading 2','Heading 3','Heading 4','Heading 5','Title']
for nm in WANT:
    try:
        st = doc.styles[nm]
    except KeyError:
        continue
    f = st.font
    pf = st.paragraph_format
    ea = None
    try:
        rpr = st.element.find(qn('w:rPr'))
        if rpr is not None:
            rf = rpr.find(qn('w:rFonts'))
            if rf is not None:
                ea = (rf.get(qn('w:eastAsia')), rf.get(qn('w:ascii')), rf.get(qn('w:hAnsi')))
    except Exception:
        pass
    print("  %-10s font=%s size=%s bold=%s eastAsia=%s" % (
        nm, f.name, f.size.pt if f.size else None, f.bold, ea))
    print("             line=%s rule=%s before=%s after=%s" % (
        pf.line_spacing, pf.line_spacing_rule,
        pf.space_before.pt if pf.space_before else None,
        pf.space_after.pt if pf.space_after else None))

# ---------- 3. docDefaults ----------
print("\n[3] DOC DEFAULTS (styles.xml)")
with zipfile.ZipFile(p) as z:
    sx = z.read('word/styles.xml').decode('utf-8')
m = re.search(r'<w:docDefaults>.*?</w:docDefaults>', sx, re.S)
if m:
    blk = m.group(0)
    for tag in ['rFonts','sz','szCs','spacing','ind']:
        for mm in re.finditer(r'<w:%s [^/]*/>' % tag, blk):
            print("  ", mm.group(0)[:160])
else:
    print("  (none)")

# ---------- 4. 段落：样式 + 大纲级别 + 有效字号 ----------
print("\n[4] PARAGRAPHS: style / outlineLvl / size / bold / spacing")
for i, para in enumerate(doc.paragraphs):
    t = para.text.strip()
    if not t:
        continue
    pPr = para._p.pPr
    ol = None
    if pPr is not None:
        e = pPr.find(qn('w:outlineLvl'))
        if e is not None: ol = e.get(qn('w:val'))
    sizes, bolds, fonts = set(), set(), set()
    for r in para.runs:
        if r.font.size: sizes.add(r.font.size.pt)
        bolds.add(bool(r.font.bold))
        if r.font.name: fonts.add(r.font.name)
    pf = para.paragraph_format
    print("  %3d [%-10s] ol=%-4s sz=%-12s b=%-14s line=%-5s bef=%-5s aft=%-5s | %s" % (
        i, para.style.name, ol, sorted(sizes), sorted(bolds),
        pf.line_spacing, pf.space_before.pt if pf.space_before else None,
        pf.space_after.pt if pf.space_after else None, t[:46]))

# ---------- 5. 页眉页脚 ----------
print("\n[5] HEADERS / FOOTERS")
for i, s in enumerate(doc.sections):
    for label, part in [('header', s.header), ('footer', s.footer),
                        ('first_header', s.first_page_header), ('first_footer', s.first_page_footer)]:
        try:
            txt = " | ".join(x.text for x in part.paragraphs if x.text.strip())
            if txt.strip():
                print("  sec%d %-13s %r" % (i, label, txt[:80]))
            # 域代码
            xml = part._element.xml
            if 'PAGE' in xml:
                print("  sec%d %-13s 含 PAGE 域" % (i, label))
        except Exception as e:
            pass

# ---------- 6. 表格 ----------
print("\n[6] TABLES")
for i, t in enumerate(doc.tables):
    print("  table%d: %d rows x %d cols" % (i, len(t.rows), len(t.columns)))
    if t.rows:
        cells = [c.text.strip().replace('\n','/') for c in t.rows[0].cells]
        print("      header: %s" % cells)

# ---------- 7. 图片 / 对象 ----------
print("\n[7] MEDIA")
with zipfile.ZipFile(p) as z:
    media = [n for n in z.namelist() if n.startswith('word/media/')]
    emb = [n for n in z.namelist() if n.startswith('word/embeddings/')]
print("  media:", media if media else "(none)")
print("  embeddings:", emb if emb else "(none)")
