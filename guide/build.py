#!/usr/bin/env python3
"""בונה את המדריך המלא: guide.md + צילומי מסך (src/*.png) → index.html, print.html ו-PDF.
הרצה:  python3 shoot.py   (צילום מחדש של כל המסכים)   ואז   python3 build.py
"""
import re, os, html, base64, io, sys
from PIL import Image, ImageFilter
D = os.path.dirname(os.path.abspath(__file__))
SRC, IMG = os.path.join(D, 'src'), os.path.join(D, 'img')
APP = 'ashreichem-israel'
PDF_NAME = f'{APP}-guide.pdf'
PDF_URL = f'https://emona501-prog.github.io/{APP}/guide/{PDF_NAME}'
FONTS = os.path.join(D, 'fonts.css')   # @font-face מוטמע (Assistant + Frank Ruhl Libre)
NAVY, GOLD, BG, INK = '#24456b', '#c49a2c', '#f5f3ee', '#1d2733'
# אזורים לטשטוש (פרטים אישיים בהודעות בתי כנסת) – לפי שם קובץ: (y0,y1) כחלק מהגובה
BLUR = {'shul': [(0.42, 0.93)], 'gabshul': [(0.80, 1.0)]}

def prep_images():
    os.makedirs(IMG, exist_ok=True)
    jp = {}
    for f in sorted(os.listdir(SRC)):
        if not f.endswith('.png'): continue
        n = f[:-4]; im = Image.open(os.path.join(SRC, f)).convert('RGB')
        for (a, b) in BLUR.get(n, []):
            W, H = im.size; box = (0, int(H * a), W, int(H * b))
            im.paste(im.crop(box).filter(ImageFilter.GaussianBlur(14)), box[:2])
        w = im.resize((430, int(im.height * 430 / im.width)), Image.LANCZOS)
        w.save(os.path.join(IMG, n + '.webp'), 'WEBP', quality=72, method=6)
        j = im.resize((300, int(im.height * 300 / im.width)), Image.LANCZOS); b = io.BytesIO(); j.save(b, "JPEG", quality=62, optimize=True)
        jp[n] = 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()
    return jp

def inline(t):
    t = html.escape(t, quote=False)
    return re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', t)

def parse(md):
    title, intro, chs, cur = '', [], [], None
    lines = md.splitlines(); i = 0
    while i < len(lines):
        L = lines[i].rstrip()
        if L.startswith('# '): title = L[2:]; i += 1; continue
        if L.startswith('## '):
            cid, ct = [x.strip() for x in L[3:].split('|', 1)]
            cur = {'id': cid, 'title': ct, 'blocks': []}; chs.append(cur); i += 1; continue
        tgt = cur['blocks'] if cur else intro
        if not L.strip(): i += 1; continue
        m = re.match(r'!\[(.*?)\]\((.*?)\)', L)
        if m: tgt.append(('img', m.group(1), m.group(2).rsplit('.', 1)[0])); i += 1; continue
        if L.startswith('|'):
            rows = []
            while i < len(lines) and lines[i].startswith('|'):
                c = [x.strip() for x in lines[i].strip().strip('|').split('|')]
                if not all(re.fullmatch(r':?-+:?', x) for x in c): rows.append(c)
                i += 1
            tgt.append(('table', rows)); continue
        if re.match(r'\d+\. ', L):
            items = []
            while i < len(lines) and re.match(r'\d+\. ', lines[i]): items.append(re.sub(r'^\d+\. ', '', lines[i])); i += 1
            tgt.append(('ol', items)); continue
        tgt.append(('p', L)); i += 1
    return title, intro, chs

def blocks_html(B, src):
    out, k = [], 0
    while k < len(B):
        b = B[k]
        if b[0] == 'img':
            fig = f'<figure class="shot"><div class="phone"><img src="{src(b[2])}" alt="{html.escape(b[1])}" loading="lazy"></div><figcaption>{inline(b[1])}</figcaption></figure>'
            nxt = B[k + 1] if k + 1 < len(B) else None
            if nxt and nxt[0] in ('table', 'ol'):
                out.append(f'<div class="pair">{fig}<div class="txt">{blocks_html([nxt], src)}</div></div>'); k += 2; continue
            out.append(f'<div class="pair solo">{fig}</div>')
        elif b[0] == 'table':
            h, *rows = b[1]
            out.append('<table><thead><tr>' + ''.join(f'<th>{inline(x)}</th>' for x in h) + '</tr></thead><tbody>' +
                       ''.join('<tr>' + ''.join(f'<td>{inline(x)}</td>' for x in r) + '</tr>' for r in rows) + '</tbody></table>')
        elif b[0] == 'ol': out.append('<ol>' + ''.join(f'<li>{inline(x)}</li>' for x in b[1]) + '</ol>')
        else: out.append(f'<p>{inline(b[1])}</p>')
        k += 1
    return '\n'.join(out)

CSS = f"""
*{{box-sizing:border-box}}body{{margin:0;font-family:'Assistant',system-ui,sans-serif;background:{BG};color:{INK};line-height:1.6}}
.hero{{background:linear-gradient(150deg,#1b3352,{NAVY});color:#fff;text-align:center;padding:34px 18px 26px}}
.hero h1{{font-family:'Frank Ruhl Libre',serif;font-weight:500;font-size:2rem;margin:0 0 6px}}.hero p{{margin:0 auto 16px;max-width:640px;opacity:.92}}
.pdf{{display:inline-block;background:{GOLD};color:#1b1300;font-weight:800;text-decoration:none;border-radius:14px;padding:12px 22px;font-size:1.05rem;border:0;cursor:pointer;font-family:inherit}}
.toc{{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:8px;max-width:980px;margin:18px auto 6px;padding:0 14px}}
.toc a{{background:#fff;border:1.5px solid #e6e2d9;border-radius:12px;padding:10px 12px;text-decoration:none;color:{NAVY};font-weight:700;font-size:.95rem}}
main{{max-width:980px;margin:0 auto;padding:6px 14px 60px}}
section{{background:#fff;border:1px solid #e6e2d9;border-radius:18px;padding:18px 18px 8px;margin:16px 0;box-shadow:0 2px 10px rgba(30,40,60,.05)}}
section h2{{margin:0 0 6px;color:{NAVY};font-size:1.45rem}}
.pair{{display:flex;gap:22px;align-items:flex-start;margin:14px 0}}.pair .txt{{flex:1;min-width:0}}.pair.solo{{justify-content:center}}
.shot{{margin:0;flex:none;width:250px;text-align:center}}.phone{{background:#14181f;border-radius:30px;padding:9px;box-shadow:0 10px 26px rgba(20,30,50,.28)}}
.phone img{{display:block;width:100%;border-radius:22px}}figcaption{{font-size:.85rem;color:#6b7480;margin-top:8px}}
table{{width:100%;border-collapse:collapse;font-size:.93rem;margin:6px 0 12px;border-radius:12px;overflow:hidden}}th{{background:{NAVY};color:#fff;text-align:right;padding:8px 10px}}
td{{border-bottom:1px solid #eee;padding:8px 10px;vertical-align:top}}tr td:first-child{{font-weight:700;width:42%}}tbody tr:nth-child(even){{background:#faf8f3}}
ol{{padding-right:22px}}ol li{{margin:4px 0}}
.top{{position:fixed;bottom:18px;left:18px;width:48px;height:48px;border-radius:50%;background:{NAVY};color:#fff;border:0;font-size:1.3rem;box-shadow:0 4px 14px rgba(0,0,0,.25);cursor:pointer}}
.foot{{text-align:center;color:#6b7480;font-size:.85rem;margin-top:24px}}
@media(max-width:700px){{.pair{{flex-direction:column;align-items:center}}.pair .txt{{width:100%}}.hero h1{{font-size:1.6rem}}}}
"""

PCSS = f"""
@page{{size:A4;margin:14mm 13mm}}@page :first{{margin:0}}*{{box-sizing:border-box}}body{{margin:0;font-family:'Assistant',sans-serif;color:{INK};font-size:10.5pt;line-height:1.5;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
.cover{{page-break-after:always;height:296mm;margin:0;padding:40mm 20mm 0;overflow:hidden;background:linear-gradient(160deg,#16294a,{NAVY});color:#fff}}
.cover h1{{font-family:'Frank Ruhl Libre',serif;font-weight:500;font-size:34pt;margin:0 0 6mm;text-align:center}}.cover .sub{{text-align:center;font-size:12.5pt;opacity:.9;margin-bottom:14mm}}
.cover .toc{{columns:2;column-gap:12mm;background:rgba(255,255,255,.08);border-radius:5mm;padding:7mm 9mm;font-size:12pt}}.cover .toc div{{margin:2.2mm 0;break-inside:avoid}}
.cover .gold{{color:{GOLD};font-weight:800}}
section{{page-break-before:always}}section h2{{color:{NAVY};font-size:17pt;margin:0 0 3mm;border-bottom:1.2mm solid {GOLD};padding-bottom:2mm}}
.shot{{margin:5mm auto 2mm;width:52mm;text-align:center;break-inside:avoid}}.phone{{background:#14181f;border-radius:6mm;padding:1.8mm}}.phone img{{display:block;width:100%;border-radius:4.5mm}}
figcaption{{font-size:8.5pt;color:#6b7480;margin-top:1.5mm}}
table{{width:100%;border-collapse:collapse;margin:3mm 0 4mm;font-size:9.8pt}}tr{{break-inside:avoid}}th{{background:{NAVY};color:#fff;text-align:right;padding:1.8mm 2.5mm}}
td{{border-bottom:.3mm solid #ddd;padding:1.8mm 2.5mm;vertical-align:top}}tr td:first-child{{font-weight:700;width:42%}}tbody tr:nth-child(even){{background:#f7f5ef}}
ol{{padding-right:6mm}}.pair{{break-inside:auto}}
"""

def build():
    md = open(os.path.join(D, 'guide.md'), encoding='utf8').read()
    title, intro, chs = parse(md)
    jp = prep_images()
    fonts = open(FONTS, encoding='utf8').read()
    intro_t = ' '.join(b[1] for b in intro if b[0] == 'p')
    toc = ''.join(f'<a href="#{c["id"]}">{inline(c["title"])}</a>' for c in chs)
    secs = ''.join(f'<section id="{c["id"]}"><h2>{inline(c["title"])}</h2>{blocks_html(c["blocks"], lambda n: "img/" + n + ".webp")}</section>' for c in chs)
    page = f"""<!doctype html><html lang="he" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{inline(title)}</title><style>{fonts}{CSS}</style></head><body>
<header class="hero" id="top"><h1>📘 {inline(title)}</h1><p>{inline(intro_t)}</p><button class="pdf" onclick="getPdf()">⬇️ הורדת המדריך כ-PDF</button></header>
<nav class="toc" aria-label="תוכן העניינים">{toc}</nav><main>{secs}<div class="foot">אשריכם ישראל · נבנה ע״י חי אפליקציות · לשאלות: 📮 תיבת הודעות למנהל באפליקציה</div></main>
<button class="top" onclick="scrollTo({{top:0,behavior:'smooth'}})" aria-label="לראש הדף">⬆</button>
<script>
var PDF='{PDF_URL}';
function getPdf(){{try{{if(window.parent&&window.parent!==window){{window.parent.postMessage({{guidePdf:PDF}},'*');return}}}}catch(e){{}}window.open(PDF,'_blank')}}
document.querySelectorAll('.toc a').forEach(function(a){{a.addEventListener('click',function(e){{e.preventDefault();var t=document.querySelector(a.getAttribute('href'));if(t)t.scrollIntoView({{behavior:'smooth'}})}})}});
</script></body></html>"""
    open(os.path.join(D, 'index.html'), 'w', encoding='utf8').write(page)
    ptoc = ''.join(f'<div><span class="gold">{i+1}.</span> {inline(c["title"])}</div>' for i, c in enumerate(chs))
    psecs = ''.join(f'<section><h2>{inline(c["title"])}</h2>{blocks_html(c["blocks"], lambda n: jp[n])}</section>' for c in chs)
    pp = f"""<!doctype html><html lang="he" dir="rtl"><head><meta charset="utf-8"><title>{inline(title)}</title><style>{fonts}{PCSS}
.pair{{display:block}}.pair .txt{{}}</style></head><body>
<div class="cover"><h1>📘 {inline(title)}</h1><div class="sub">{inline(intro_t)}</div><div class="toc">{ptoc}</div>
<div style="text-align:center;margin-top:16mm;opacity:.85">ארנונה · תלפיות · ארמון הנציב · בקעה</div></div>{psecs}</body></html>"""
    pth = os.path.join(D, 'print.html'); open(pth, 'w', encoding='utf8').write(pp)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(); pg.goto('file://' + pth); pg.wait_for_timeout(800)
        pg.pdf(path=os.path.join(D, PDF_NAME), format='A4', print_background=True, prefer_css_page_size=True)
        b.close()
    os.remove(pth)
    tot = sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(D) for f in fs if not r.startswith(SRC))
    print('built', len(chs), 'chapters ·', round(tot / 1e6, 2), 'MB (without src)')

if __name__ == '__main__': build()
