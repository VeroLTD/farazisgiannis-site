"""Premium printable letters for farazisgiannis.com (owner 30 Nov 18:24: «πολύ grande… μοναδικό… υπέροχο»).
HTML + inline SVG printed to A4 PDF by headless Chrome.
  1. «Το γράμμα στο παιδί μου»   — 2 letter pages + a cut-and-fold envelope with the seal «Να ανοιχτεί στα 18 σου χρόνια».
  2. «Γράμμα στον Άγιο Βασίλη»  — the child's letter, a cut-and-fold envelope with a stamp, and «Η απάντηση του Αγίου
     Βασίλη», a reply the parents fill in and leave by the tree on New Year's morning.
Motifs come from the film «Λίγα βήματα πίσω»: the bitter-orange tree, the one lit lamp, the stone lane, stars.
No Santa figure is drawn. Ink-light: pale paper, dark only in thin bands. Every page carries the small signature line.
Usage: python3 letters.py <outdir>   (writes gramma-sto-paidi-mou.pdf, gramma-ston-agio-vasili.pdf and PNG previews)"""
import sys, math, random, pathlib
from playwright.sync_api import sync_playwright

FONTS = 'file:///home/claude/farazisgiannis-site/assets/fonts/'
LOGO = 'file:///home/claude/farazisgiannis-site/assets/img/gf-logo.png'
SIGN = 'Γιάννης Φαραζής · Ασφαλιστικός Σύμβουλος · 97 840 941 · farazisgiannis.com'

CSS = f"""
@font-face {{ font-family: Didot; src: url('{FONTS}GFSDidot-Regular.woff'); }}
@font-face {{ font-family: Comm; src: url('{FONTS}Commissioner-var.woff'); font-weight: 100 900; }}
@page {{ size: A4; margin: 0; }}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{ -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
body {{ font-family: Comm, sans-serif; color: #1d2230; }}
.page {{ width: 210mm; height: 297mm; position: relative; overflow: hidden; page-break-after: always;
  background: radial-gradient(120% 80% at 50% 0%, #fbf7ee 0%, #f5eedf 60%, #efe5d0 100%); }}
.page:last-child {{ page-break-after: auto; }}
.frame {{ position: absolute; inset: 9mm; border: 0.6mm solid #b8914a; }}
.frame::after {{ content: ''; position: absolute; inset: 1.6mm; border: 0.25mm solid #c9a45c; }}
.corner {{ position: absolute; width: 16mm; height: 16mm; }}
.c-tl {{ left: 6.5mm; top: 6.5mm; }} .c-tr {{ right: 6.5mm; top: 6.5mm; transform: scaleX(-1); }}
.c-bl {{ left: 6.5mm; bottom: 6.5mm; transform: scaleY(-1); }} .c-br {{ right: 6.5mm; bottom: 6.5mm; transform: scale(-1,-1); }}
.inner {{ position: absolute; inset: 18mm 20mm 20mm; display: flex; flex-direction: column; }}
.kicker {{ font: 600 7.5pt Comm; letter-spacing: .32em; color: #8a6a2c; text-align: center; }}
h1 {{ font: 400 34pt/1.05 Didot; text-align: center; color: #141a28; margin-top: 3mm; }}
.sub {{ font: 400 13pt Didot; text-align: center; color: #7a5a22; margin-top: 2mm; }}
.rule {{ display: flex; align-items: center; justify-content: center; gap: 3mm; margin: 5mm 0 2mm; }}
.rule span {{ width: 28mm; height: .3mm; background: linear-gradient(90deg, transparent, #b8914a, transparent); }}
.q {{ font: 400 13.5pt Didot; color: #7a4a1c; margin-top: 7mm; display: flex; align-items: baseline; gap: 2.5mm; }}
.q svg {{ flex: none; transform: translateY(.6mm); }}
.ln {{ height: 9.5mm; border-bottom: .25mm solid #cdbb98; }}
.ln.tall {{ height: 11mm; }}
.inline {{ font: 400 15pt Didot; display: flex; align-items: baseline; gap: 2mm; margin-top: 7mm; white-space: nowrap; }}
.blank {{ flex: 1; border-bottom: .25mm solid #cdbb98; height: 6mm; }}
.blank.s {{ flex: none; width: 16mm; }}
.foot {{ position: absolute; left: 0; right: 0; bottom: 12.5mm; text-align: center; font: 400 6.8pt Comm; color: #6c6a64; letter-spacing: .02em; }}
.foot b {{ font-weight: 600; letter-spacing: .25em; font-size: 6pt; display: block; margin-top: .6mm; color: #8a6a2c; }}
.closing {{ font: 400 17pt/1.3 Didot; color: #6d4a17; text-align: center; margin-top: auto; }}
.signrow {{ display: flex; justify-content: flex-end; align-items: flex-end; gap: 8mm; margin-top: 9mm; }}
.sig {{ width: 72mm; }}
.sig p {{ font: 400 13pt Didot; }}
.sig .blank {{ display: block; margin-top: 9mm; }}
.sig small {{ font: 400 7pt Comm; color: #77736a; }}
.band {{ position: absolute; left: 9mm; right: 9mm; top: 9mm; height: 52mm; overflow: hidden; }}
.cut {{ font: 600 6.5pt Comm; color: #77736a; letter-spacing: .1em; }}
.how {{ font: 400 8.5pt/1.5 Comm; color: #4b4c52; }}
.how b {{ font-weight: 600; color: #1d2230; }}
"""

# ---------- SVG pieces ----------
def star(cx, cy, r, fill='#c9a45c', op=1):
    p = []
    for i in range(8):
        a = math.pi / 4 * i - math.pi / 2
        rr = r if i % 2 == 0 else r * 0.3
        p.append(f'{cx + rr * math.cos(a):.2f},{cy + rr * math.sin(a):.2f}')
    return f'<polygon points="{" ".join(p)}" fill="{fill}" opacity="{op}"/>'

def qstar():
    return f'<svg width="9" height="9" viewBox="-5 -5 10 10">{star(0, 0, 4.6, "#b8914a")}</svg>'

def corner():
    return ('<svg class="corner {c}" viewBox="0 0 60 60"><path d="M4 56 V14 Q4 4 14 4 H56" fill="none" stroke="#b8914a" stroke-width="1.6"/>'
            '<path d="M10 56 V18 Q10 10 18 10 H56" fill="none" stroke="#c9a45c" stroke-width=".7"/>'
            '<circle cx="14" cy="14" r="3.2" fill="#c9a45c"/><path d="M14 22 q8 0 8 -8" fill="none" stroke="#b8914a" stroke-width=".9"/></svg>')

def corners():
    return ''.join(corner().replace('{c}', c) for c in ('c-tl', 'c-tr', 'c-bl', 'c-br'))

def leaf(x, y, ang, s=1.0, col='#3d5a35'):
    return (f'<g transform="translate({x:.1f},{y:.1f}) rotate({ang:.1f}) scale({s:.2f})">'
            f'<path d="M0 0 C6 -6 18 -6 26 0 C18 6 6 6 0 0 Z" fill="{col}"/>'
            f'<path d="M1 0 H24" stroke="#2c4426" stroke-width=".6" opacity=".7"/></g>')

def orange(x, y, r):
    return (f'<g><circle cx="{x}" cy="{y}" r="{r}" fill="url(#og)"/>'
            f'<circle cx="{x - r * .35:.1f}" cy="{y - r * .35:.1f}" r="{r * .28:.1f}" fill="#fff4dc" opacity=".45"/>'
            f'<circle cx="{x + r * .15:.1f}" cy="{y - r * .95:.1f}" r="{r * .12:.1f}" fill="#5b6b2e"/></g>')

def branch(w=300, h=120, flip=False, seed=3):
    """A bitter-orange branch, as on the tree in the aunt's lane."""
    random.seed(seed)
    g = ['<defs><radialGradient id="og" cx="38%" cy="35%" r="70%"><stop offset="0" stop-color="#f6b25a"/>'
         '<stop offset=".6" stop-color="#e2832a"/><stop offset="1" stop-color="#b85d17"/></radialGradient></defs>']
    g.append(f'<path d="M0 {h * .2} C {w * .3} {h * .05}, {w * .55} {h * .45}, {w} {h * .55}" fill="none" stroke="#5a4330" stroke-width="3.2" stroke-linecap="round"/>')
    g.append(f'<path d="M{w * .42} {h * .27} C {w * .5} {h * .6}, {w * .6} {h * .75}, {w * .7} {h * .85}" fill="none" stroke="#5a4330" stroke-width="2" stroke-linecap="round"/>')
    for i in range(16):
        t = i / 15
        x = w * t; y = h * (.2 + .35 * t * t) + (h * .05 if t > .5 else 0)
        g.append(leaf(x, y, random.choice([-50, -35, 30, 45, 160, 200]) + random.uniform(-12, 12), random.uniform(.7, 1.05),
                      random.choice(['#3d5a35', '#4a6b3f', '#33502d'])))
    for (fx, fy, r) in ((.3, .38, 11), (.52, .55, 13), (.66, .82, 10), (.82, .7, 12)):
        g.append(orange(w * fx, h * fy, r))
    for i in range(5):
        t = .1 + i * .2
        g.append(f'<g transform="translate({w * t:.0f},{h * .14:.0f})"><circle r="3" fill="#fffaf0"/><circle r="1.1" fill="#e9c46a"/></g>')
    tr = f' transform="translate({w},0) scale(-1,1)"' if flip else ''
    return f'<svg viewBox="0 0 {w} {h}" width="100%" height="100%"><g{tr}>{"".join(g)}</g></svg>'

def seal(size=36, text='18'):
    random.seed(7)
    pts = []
    for i in range(36):
        a = 2 * math.pi * i / 36
        r = 46 + random.uniform(-3.5, 3.5)
        pts.append(f'{50 + r * math.cos(a):.1f},{50 + r * math.sin(a):.1f}')
    return (f'<svg width="{size}mm" height="{size}mm" viewBox="0 0 100 100"><defs><radialGradient id="wx" cx="40%" cy="35%" r="75%">'
            '<stop offset="0" stop-color="#c2453b"/><stop offset=".6" stop-color="#8f241f"/><stop offset="1" stop-color="#5e1512"/></radialGradient></defs>'
            f'<polygon points="{" ".join(pts)}" fill="url(#wx)"/>'
            '<circle cx="50" cy="50" r="33" fill="none" stroke="#e7a39a" stroke-width="1.4" opacity=".55"/>'
            '<circle cx="50" cy="50" r="29" fill="none" stroke="#5e1512" stroke-width="1" opacity=".6"/>'
            f'{star(50, 37, 9, "#f2c6bf", .8)}'
            f'<text x="50" y="68" text-anchor="middle" font-family="Didot" font-size="22" fill="#f6d6cf" opacity=".9">{text}</text></svg>')

def village(w=600, h=170, stars_n=40, lamp=True):
    """Night band: the lane's rooftops, the bitter-orange tree and the one lit lamp (the film's lamp)."""
    random.seed(11)
    s = ['<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0c1424"/>'
         '<stop offset=".7" stop-color="#1b2a44"/><stop offset="1" stop-color="#2d3e5c"/></linearGradient>'
         '<radialGradient id="glow"><stop offset="0" stop-color="#ffd58a" stop-opacity=".95"/><stop offset=".35" stop-color="#f2b25a" stop-opacity=".35"/>'
         '<stop offset="1" stop-color="#f2b25a" stop-opacity="0"/></radialGradient></defs>']
    s.append(f'<rect width="{w}" height="{h}" fill="url(#sky)"/>')
    for _ in range(stars_n):
        s.append(star(random.uniform(8, w - 8), random.uniform(6, h * .55), random.uniform(1.2, 3.4), '#f3dca6', random.uniform(.5, 1)))
    s.append(f'<circle cx="{w * .86}" cy="{h * .22}" r="13" fill="#f6ecd2" opacity=".9"/><circle cx="{w * .865 + 5}" cy="{h * .22 - 3}" r="11" fill="#1b2a44"/>')
    roofs = f'M0 {h} V{h * .62} L40 {h * .5} L80 {h * .62} V{h * .58} H150 L175 {h * .46} L205 {h * .58} V{h * .66} H250 V{h * .55} L290 {h * .42} L330 {h * .55} V{h} Z'
    s.append(f'<path d="{roofs}" fill="#0a1220"/>')
    s.append(f'<path d="M330 {h} V{h * .7} H{w} V{h} Z" fill="#0d1626"/>')  # garden wall
    s.append(f'<g fill="#0a1220"><circle cx="{w * .7}" cy="{h * .5}" r="34"/><circle cx="{w * .76}" cy="{h * .44}" r="30"/><circle cx="{w * .82}" cy="{h * .55}" r="28"/>'
             f'<rect x="{w * .75}" y="{h * .55}" width="6" height="{h * .2}"/></g>')
    for (fx, fy) in ((.68, .45), (.74, .5), (.79, .4), (.83, .52), (.71, .58)):
        s.append(f'<circle cx="{w * fx:.0f}" cy="{h * fy:.0f}" r="3.2" fill="#e8892b"/>')
    for x in (30, 60, 180, 270, 305):
        s.append(f'<rect x="{x}" y="{h * .72:.0f}" width="9" height="12" rx="4" fill="#f2b25a" opacity=".85"/>')
    if lamp:
        lx, ly = 318, h * .5
        s.append(f'<circle cx="{lx}" cy="{ly + 8}" r="46" fill="url(#glow)"/>')
        s.append(f'<path d="M330 {ly - 6} H{lx + 4} V{ly}" fill="none" stroke="#0a1220" stroke-width="2"/>')
        s.append(f'<path d="M{lx - 6} {ly} H{lx + 6} L{lx + 4} {ly + 14} H{lx - 4} Z" fill="#ffd58a" stroke="#0a1220" stroke-width="1.2"/>')
    return f'<svg viewBox="0 0 {w} {h}" width="100%" height="100%" preserveAspectRatio="xMidYMid slice">{"".join(s)}</svg>'

def foot(n, total, show=True):
    if not show: return ''
    return f'<div class="foot">{SIGN}<b>AVRASTRO · {n}/{total}</b></div>'

def lines(n, tall=False):
    return ''.join(f'<div class="ln{" tall" if tall else ""}"></div>' for _ in range(n))

def q(text, n, tall=False):
    return f'<div class="q">{qstar()}<span>{text}</span></div>{lines(n, tall)}'

# ---------- envelope (cut & fold) ----------
def envelope(front_html, back_flap_html, note):
    """Body 150×100 mm centred; side flaps 28 mm; top flap 62 mm, bottom flap 72 mm. Flaps fold BACKWARDS, so their
    printed face ends up outside on the back — the seal on the top flap shows on the back of the envelope."""
    W, H = 210, 297
    bw, bh = 150, 100
    x0, y0 = (W - bw) / 2, 92
    sf, tf, bf = 27, 62, 58
    out = (f'M{x0} {y0} L{x0 + bw / 2} {y0 - tf} L{x0 + bw} {y0} '
           f'L{x0 + bw + sf} {y0 + 14} L{x0 + bw + sf} {y0 + bh - 14} L{x0 + bw} {y0 + bh} '
           f'L{x0 + bw / 2 + 20} {y0 + bh + bf} Q{x0 + bw / 2} {y0 + bh + bf + 6} {x0 + bw / 2 - 20} {y0 + bh + bf} L{x0} {y0 + bh} '
           f'L{x0 - sf} {y0 + bh - 14} L{x0 - sf} {y0 + 14} Z')
    def lab(x, y, t, rot=0, size=2.6, col='#7a5a22', w=600):
        return (f'<text x="{x}" y="{y}" transform="rotate({rot} {x} {y})" text-anchor="middle" font-family="Comm" font-weight="{w}" '
                f'font-size="{size}" fill="{col}" letter-spacing=".25">{t}</text>')
    sc = lambda x, y, rot=0: f'<text x="{x}" y="{y}" transform="rotate({rot} {x} {y})" text-anchor="middle" font-size="4.2" fill="#3b3d44">✂</text>'
    glue = lambda x, y, w, h, rot=0: (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="1.2" fill="#c9a45c" fill-opacity=".16" '
                                      f'stroke="#c9a45c" stroke-width=".25" stroke-dasharray="1 .8"/>')
    svg = (f'<svg viewBox="0 0 {W} {H}" width="210mm" height="297mm" style="position:absolute;inset:0">'
           f'<path d="{out}" fill="#fbf6ea" stroke="#3b3d44" stroke-width=".45" stroke-dasharray="2.4 1.3"/>'
           f'<rect x="{x0}" y="{y0}" width="{bw}" height="{bh}" fill="none" stroke="#b8914a" stroke-width=".45" stroke-dasharray="1.2 1"/>'
           f'<rect x="{x0 + 5}" y="{y0 + 5}" width="{bw - 10}" height="{bh - 10}" fill="none" stroke="#c9a45c" stroke-width=".5"/>'
           # glue areas and words on the flaps
           + glue(x0 - sf + 4, y0 + 20, sf - 8, bh - 40) + glue(x0 + bw + 4, y0 + 20, sf - 8, bh - 40)
           + glue(x0 + bw / 2 - 32, y0 + bh + 10, 64, 26)
           + lab(x0 - sf / 2, y0 + bh / 2, '1 · ΚΟΛΛΑ ΕΔΩ', -90) + lab(x0 + bw + sf / 2, y0 + bh / 2, '1 · ΚΟΛΛΑ ΕΔΩ', 90)
           + lab(x0 + bw / 2, y0 + bh + 21, '2 · ΚΟΛΛΑ ΕΔΩ') + lab(x0 + bw / 2, y0 + bh + 27, 'κολλά πάνω στα δύο πλαϊνά', size=2.2, w=400)
           + lab(x0 + bw / 2, y0 - 6.5, '4 · ΚΛΕΙΝΕΙ ΤΕΛΕΥΤΑΙΟ', size=2.4)
           # fold words on the four gold lines
           + lab(x0 + bw / 2, y0 - 1.4, '— διπλώστε προς τα πίσω —', size=2.2, col='#9a7a3a', w=500)
           + lab(x0 + bw / 2, y0 + bh + 3.4, '— διπλώστε προς τα πίσω —', size=2.2, col='#9a7a3a', w=500)
           + lab(x0 - 1.6, y0 + bh / 2, 'διπλώστε', -90, 2.2, '#9a7a3a', 500) + lab(x0 + bw + 1.6, y0 + bh / 2, 'διπλώστε', 90, 2.2, '#9a7a3a', 500)
           # scissors along the cut line
           + sc(x0 + bw / 4 - 2, y0 - tf / 2 - 3, -40) + sc(x0 + bw * 3 / 4 + 2, y0 - tf / 2 - 3, 40)
           + sc(x0 - sf - 3, y0 + bh / 2, 90) + sc(x0 + bw + sf + 3, y0 + bh / 2, -90)
           + sc(x0 + bw / 4 + 4, y0 + bh + bf / 2 + 2, 40) + sc(x0 + bw * 3 / 4 - 4, y0 + bh + bf / 2 + 2, -40)
           + lab(12, y0 - tf + 2, '✂ κόψτε στη μαύρη διακεκομμένη γραμμή', size=2.6, col='#3b3d44').replace('text-anchor="middle"', 'text-anchor="start"')
           + '</svg>')
    body = (f'<div style="position:absolute;left:{x0}mm;top:{y0}mm;width:{bw}mm;height:{bh}mm;display:flex;flex-direction:column;'
            f'align-items:center;justify-content:center;text-align:center">{front_html}</div>')
    flap = (f'<div style="position:absolute;left:{x0}mm;top:{y0 - tf}mm;width:{bw}mm;height:{tf}mm;display:flex;flex-direction:column;'
            f'align-items:center;justify-content:flex-end;padding-bottom:6mm;transform:rotate(180deg)">{back_flap_html}</div>')
    hint = f'<div class="how" style="position:absolute;left:24mm;right:24mm;bottom:21mm;text-align:center">{note}</div>'
    return svg + flap + body + hint

# ---------- 1. Το γράμμα στο παιδί μου ----------
def child_letter():
    p1 = f"""<section class="page"><div class="frame"></div>{corners()}
<div style="position:absolute;right:9mm;top:9mm;width:96mm;height:40mm">{branch(300, 120, flip=True, seed=5)}</div>
<div style="position:absolute;left:12mm;bottom:19mm;width:52mm;height:21mm;transform:rotate(180deg)">{branch(300, 120, flip=True, seed=9)}</div>
<div class="inner" style="bottom:36mm">
<div class="kicker" style="margin-top:24mm">ΧΡΙΣΤΟΥΓΕΝΝΑ 2026</div>
<h1>Το γράμμα<br>στο παιδί μου</h1>
<div class="sub">για να το ανοίξει όταν μεγαλώσει</div>
<div class="rule"><span></span><svg width="12" height="12" viewBox="-6 -6 12 12">{star(0, 0, 5.5)}</svg><span></span></div>
<div class="inline"><span>Αγαπημένο μου</span><span class="blank"></span><span>,</span></div>
<div class="inline" style="font-size:12.5pt"><span>σήμερα είναι Χριστούγεννα του 2026 και είσαι</span><span class="blank s"></span><span>χρονών.</span></div>
{q('Αυτό που κάνεις και με κάνει να γελάω:', 3)}
{q('Η πιο όμορφη στιγμή μας φέτος:', 3)}
{q('Κάτι που έμαθα εγώ από σένα:', 3)}
</div>{foot(1, 3)}</section>"""
    p2 = f"""<section class="page"><div class="frame"></div>{corners()}
<div style="position:absolute;left:9mm;top:9mm;width:80mm;height:32mm">{branch(300, 120, seed=21)}</div>
<div class="inner" style="padding-top:20mm">
{q('Αυτό που θέλω να θυμάσαι πάντα:', 4)}
{q('Όταν μεγαλώσεις, σου εύχομαι:', 4)}
{q('Κάτι που δεν σου έχω πει ακόμα:', 4)}
<div class="closing">Όπου κι αν πας,<br>θα είμαι λίγα βήματα πίσω σου.</div>
<div class="signrow"><div style="opacity:.95">{seal(30, '♥')}</div>
<div class="sig"><p>Με αγάπη,</p><span class="blank"></span><small>υπογραφή και ημερομηνία</small></div></div>
</div>{foot(2, 3)}</section>"""
    front = (f'<div class="kicker" style="letter-spacing:.3em">ΠΡΟΣΩΠΙΚΟ</div>'
             f'<div style="font:400 15pt Didot;margin-top:3mm">Για</div>'
             f'<div style="width:90mm;border-bottom:.25mm solid #cdbb98;height:9mm"></div>'
             f'<div style="font:400 17pt/1.2 Didot;color:#7a4a1c;margin-top:6mm">Να ανοιχτεί<br>στα 18 σου χρόνια</div>'
             f'<svg width="10" height="10" viewBox="-6 -6 12 12" style="margin-top:3mm">{star(0, 0, 5.5)}</svg>')
    flap = f'{seal(26, "")}'
    note = ('<b>Κόψτε</b> στη μαύρη γραμμή ✂ · <b>1</b> διπλώστε προς τα πίσω τα δύο πλαϊνά φτερά · <b>2</b> διπλώστε το κάτω φτερό και κολλήστε το πάνω τους · '
            '<b>3</b> βάλτε μέσα το γράμμα και μια φωτογραφία της χρονιάς · <b>4</b> κλείστε με το πάνω φτερό. Φυλάξτε το εκεί που φυλάτε τα σημαντικά του σπιτιού.')
    p3 = f"""<section class="page">{envelope(front, flap, note)}
<div style="position:absolute;left:0;right:0;top:16mm;text-align:center"><div class="kicker">ΚΑΙ ΕΝΑΣ ΦΑΚΕΛΟΣ ΓΙΑ ΝΑ ΤΟ ΦΥΛΑΞΕΤΕ</div></div>
{foot(3, 3, False)}</section>"""
    return p1 + p2 + p3

# ---------- 2. Γράμμα στον Άγιο Βασίλη ----------
def santa_letter():
    wish = ''.join(f'<div style="display:flex;align-items:flex-end;gap:3mm;height:10mm"><svg width="13" height="13" viewBox="-7 -7 14 14">'
                   f'<rect x="-6" y="-6" width="12" height="12" rx="2" fill="none" stroke="#9e2b25" stroke-width="1"/></svg>'
                   f'<div class="blank" style="height:9mm"></div></div>' for _ in range(3))
    RED, GRN, GLD = '#c8342b', '#2f7a46', '#d9a23a'
    def title(t):
        cols = [RED, GRN, GLD, '#2b5fa8']; out = []; k = 0
        for ch in t:
            if ch == ' ': out.append('<span style="display:inline-block;width:3mm"></span>'); continue
            rot = (-6, 4, -3, 6, -4, 3)[k % 6]
            out.append(f'<span style="display:inline-block;color:{cols[k % 4]};transform:rotate({rot}deg)">{ch}</span>'); k += 1
        return ''.join(out)
    def icon(kind, col):
        if kind == 'gift':
            return (f'<svg width="7mm" height="7mm" viewBox="0 0 24 24"><rect x="3" y="9" width="18" height="12" rx="1.5" fill="{col}"/>'
                    f'<rect x="2" y="6" width="20" height="4" rx="1" fill="{col}"/><rect x="10.5" y="6" width="3" height="15" fill="{GLD}"/>'
                    f'<path d="M12 6 C8 0 4 4 8 6 M12 6 C16 0 20 4 16 6" stroke="{GLD}" stroke-width="1.8" fill="none"/></svg>')
        if kind == 'heart':
            return f'<svg width="7mm" height="7mm" viewBox="0 0 24 24"><path d="M12 21 C-2 11 4 1 12 7 C20 1 26 11 12 21Z" fill="{col}"/></svg>'
        return f'<svg width="7mm" height="7mm" viewBox="-12 -12 24 24">{star(0, 0, 11, col)}</svg>'
    def ask(kind, col, text):
        return f'<div style="display:flex;align-items:center;gap:2.5mm;margin-top:5mm;font:700 13.5pt Comm;color:{col}">{icon(kind, col)}<span>{text}</span></div>'
    tag = lambda col: (f'<div style="display:flex;align-items:flex-end;gap:2.5mm;height:10mm"><svg width="11mm" height="7mm" viewBox="0 0 44 28">'
                       f'<path d="M10 2 H42 V26 H10 L2 14 Z" fill="none" stroke="{col}" stroke-width="2"/><circle cx="11" cy="14" r="2.6" fill="{col}"/></svg>'
                       f'<div class="blank" style="height:9mm"></div></div>')
    # outline drawings for the child to colour in
    candy = ('<svg width="16mm" height="24mm" viewBox="0 0 40 60"><path d="M28 58 V18 A10 10 0 0 0 8 18" fill="none" stroke="#3b3d44" stroke-width="7" stroke-linecap="round"/>'
             '<path d="M28 58 V18 A10 10 0 0 0 8 18" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round"/>'
             + ''.join(f'<path d="M25 {y} L31 {y - 5}" stroke="#3b3d44" stroke-width=".8"/>' for y in range(26, 58, 7)) + '</svg>')
    bauble = ('<svg width="18mm" height="21mm" viewBox="0 0 48 56"><rect x="19" y="3" width="10" height="7" rx="1" fill="none" stroke="#3b3d44" stroke-width="1.4"/>'
              '<circle cx="24" cy="32" r="21" fill="none" stroke="#3b3d44" stroke-width="1.6"/><path d="M5 28 Q24 20 43 28 M5 37 Q24 45 43 37" fill="none" stroke="#3b3d44" stroke-width="1.2"/>'
              + ''.join(f'<circle cx="{x}" cy="32" r="2.2" fill="none" stroke="#3b3d44" stroke-width="1"/>' for x in (12, 20, 28, 36)) + '</svg>')
    stocking = ('<svg width="16mm" height="22mm" viewBox="0 0 44 60"><rect x="10" y="2" width="22" height="9" rx="2" fill="none" stroke="#3b3d44" stroke-width="1.5"/>'
                '<path d="M12 11 V38 L5 46 A8 8 0 0 0 16 57 L32 42 V11" fill="none" stroke="#3b3d44" stroke-width="1.6"/>'
                '<path d="M12 22 H32 M12 30 H32" stroke="#3b3d44" stroke-width=".9" stroke-dasharray="2 2"/></svg>')
    giftbox = ('<svg width="18mm" height="18mm" viewBox="0 0 48 48"><rect x="6" y="18" width="36" height="27" rx="2" fill="none" stroke="#3b3d44" stroke-width="1.6"/>'
               '<rect x="3" y="11" width="42" height="8" rx="1.5" fill="none" stroke="#3b3d44" stroke-width="1.6"/><path d="M24 11 V45" stroke="#3b3d44" stroke-width="1.6"/>'
               '<path d="M24 11 C17 0 8 7 16 11 M24 11 C31 0 40 7 32 11" fill="none" stroke="#3b3d44" stroke-width="1.6"/></svg>')
    sleigh = ('<g transform="translate(490 20) scale(.75)" fill="#0a1220">'
              '<path d="M0 22 H40 Q48 22 50 12 L52 12 Q50 28 38 28 H-2 Z"/><path d="M4 22 V10 H30 Q34 10 34 16 V22 Z"/>'
              + ''.join(f'<g transform="translate({-30 - i * 26} 8)"><path d="M0 12 Q6 6 14 8 L20 4 L22 6 L17 10 Q19 16 16 20 L14 20 L13 15 L5 15 L3 20 L1 20 L2 14 Z"/>'
                        f'<path d="M18 4 L16 0 M20 4 L22 0" stroke="#0a1220" stroke-width="1"/></g>' for i in range(2))
              + '<path d="M-8 18 L0 20" stroke="#0a1220" stroke-width=".8"/></g>')
    band = village(600, 170).replace('</svg>', sleigh + '</svg>')
    p1 = f"""<section class="page" style="background:repeating-linear-gradient(45deg,{RED} 0 5mm,#fffaf2 5mm 10mm)">
<div style="position:absolute;inset:7mm;background:radial-gradient(120% 80% at 50% 0%,#fffdf8 0%,#fbf4e6 100%);border-radius:5mm;overflow:hidden">
<div style="position:absolute;left:0;right:0;top:0;height:60mm;background:url('file:///home/claude/xmas/gift/santa_band.jpg') center/cover no-repeat"></div>
<div style="position:absolute;inset:63mm 13mm 9mm;display:flex;flex-direction:column">
<div style="font:800 25pt/1.1 Comm;text-align:center;letter-spacing:.3mm">{title('Αγαπητέ Άγιε Βασίλη,')}</div>
<div class="inline" style="font:600 13pt Comm;margin-top:6mm"><span>Με λένε</span><span class="blank"></span><span>και είμαι</span><span class="blank s"></span><span>χρονών.</span></div>
{ask('star', GRN, 'Φέτος ήμουν καλό παιδί γιατί:')}{lines(2)}
{ask('gift', RED, 'Θα ήθελα πολύ:')}{tag(RED)}{tag(GRN)}{tag(GLD)}
{ask('heart', '#c2477a', 'Και εύχομαι για κάποιον άλλο:')}{lines(1)}
{ask('star', '#2b5fa8', 'Σου ζωγράφισα:')}
<div style="flex:1;margin-top:3mm;border:.7mm dashed {GRN};border-radius:5mm;position:relative;min-height:40mm">
<div style="position:absolute;right:3mm;bottom:2mm;display:flex;gap:3mm;align-items:flex-end;opacity:.9">{candy}{bauble}{stocking}{giftbox}</div>
<div style="position:absolute;right:4mm;top:2.5mm;font:700 8.5pt Comm;color:{RED}">…και χρωμάτισέ με! ✏️</div></div>
<div style="font:700 12pt Comm;margin-top:4mm;text-align:right;color:{RED}">Με αγάπη, <span style="display:inline-block;width:55mm;border-bottom:.3mm solid #cdbb98"></span></div>
</div></div></section>"""
    stamp = ('<svg width="24mm" height="29mm" viewBox="0 0 80 96" style="position:absolute;right:5mm;top:5mm">'
             '<path d="M0 0 H80 V96 H0 Z" fill="#fbf6ea"/>'
             + ''.join(f'<circle cx="{x}" cy="0" r="2.6" fill="#f5eedf"/><circle cx="{x}" cy="96" r="2.6" fill="#f5eedf"/>' for x in range(4, 80, 8))
             + ''.join(f'<circle cx="0" cy="{y}" r="2.6" fill="#f5eedf"/><circle cx="80" cy="{y}" r="2.6" fill="#f5eedf"/>' for y in range(4, 96, 8))
             + '<rect x="7" y="7" width="66" height="70" fill="#1b2a44"/>'
             + f'<g transform="translate(7,7)"><svg width="66" height="70" viewBox="0 0 600 170" preserveAspectRatio="xMidYMid slice">{village(600, 170, 25)}</svg></g>'
             + '<text x="40" y="88" text-anchor="middle" font-family="Comm" font-weight="600" font-size="7" fill="#9e2b25" letter-spacing="1">ΒΟΡΕΙΟΣ ΠΟΛΟΣ</text></svg>')
    postmark = ('<svg width="30mm" height="18mm" viewBox="0 0 100 60" style="position:absolute;right:26mm;top:10mm;transform:rotate(-12deg);opacity:.75">'
                '<rect x="3" y="8" width="94" height="44" rx="8" fill="none" stroke="#c8342b" stroke-width="3"/>'
                '<text x="50" y="28" text-anchor="middle" font-family="Comm" font-weight="800" font-size="13" fill="#c8342b">ΕΠΕΙΓΟΝ</text>'
                '<text x="50" y="44" text-anchor="middle" font-family="Comm" font-weight="600" font-size="9" fill="#c8342b">με έλκηθρο</text></svg>')
    front = (f'{stamp}{postmark}<div style="position:absolute;left:14mm;top:22mm;text-align:left">'
             f'<div class="kicker" style="text-align:left">ΠΡΟΣ</div>'
             f'<div style="font:400 24pt Didot;color:#9e2b25;margin-top:1mm">Άγιο Βασίλη</div>'
             f'<div style="font:400 14pt Didot">Βόρειος Πόλος</div>'
             f'<div class="kicker" style="text-align:left;margin-top:9mm">ΑΠΟ</div>'
             f'<div style="width:100mm;border-bottom:.25mm solid #cdbb98;height:8mm"></div></div>')
    flap = f'{seal(24, "")}'
    note = ('<b>Κόψτε</b> στη μαύρη γραμμή ✂ · <b>1</b> διπλώστε προς τα πίσω τα πλαϊνά · <b>2</b> το κάτω φτερό κολλά πάνω τους · '
            '<b>3</b> το γράμμα μέσα · <b>4</b> κλείστε με το πάνω φτερό. Ο φάκελος πάει δίπλα στο δέντρο την παραμονή της Πρωτοχρονιάς!')
    p2 = f"""<section class="page">{envelope(front, flap, note)}
<div style="position:absolute;left:0;right:0;top:16mm;text-align:center"><div class="kicker">Ο ΦΑΚΕΛΟΣ ΓΙΑ ΤΟΝ ΒΟΡΕΙΟ ΠΟΛΟ</div></div>
{foot(2, 3, False)}</section>"""
    p3 = f"""<section class="page"><div class="frame"></div>{corners()}
<div class="inner">
<div class="kicker" style="margin-top:4mm;color:#9e2b25">ΓΙΑ ΤΟΥΣ ΓΟΝΕΙΣ · ΑΦΗΣΤΕ ΤΟ ΣΤΟ ΔΕΝΤΡΟ ΤΗΝ ΠΡΩΤΟΧΡΟΝΙΑ</div>
<h1 style="font-size:28pt;margin-top:6mm">Η απάντηση του Αγίου Βασίλη</h1>
<div class="rule"><span></span><svg width="12" height="12" viewBox="-6 -6 12 12">{star(0, 0, 5.5, "#9e2b25")}</svg><span></span></div>
<div class="inline"><span>Αγαπημένο μου</span><span class="blank"></span><span>,</span></div>
<p style="font:400 13pt/1.6 Didot;margin-top:5mm">έλαβα το γράμμα σου και η ζωγραφιά σου κρέμεται τώρα στο εργαστήρι μου.
Μου είπαν τα ξωτικά πως φέτος:</p>{lines(2)}
<p style="font:400 13pt/1.6 Didot;margin-top:6mm">Το πιο όμορφο που διάβασα στο γράμμα σου ήταν ότι εύχεσαι για κάποιον άλλο. Αυτό είναι το μεγαλύτερο δώρο. Για τη νέα χρονιά σού αφήνω μια αποστολή:</p>{lines(2)}
<p style="font:400 13pt/1.6 Didot;margin-top:6mm">Να ακούς τους δικούς σου ανθρώπους· είναι πάντα λίγα βήματα πίσω σου.</p>
<div style="margin-top:auto;display:flex;justify-content:space-between;align-items:flex-end">
<div>{seal(30, "★")}</div>
<div style="text-align:right;font:400 15pt Didot;color:#9e2b25">Με αγάπη,<br>ο Άγιος Βασίλης<div style="font:400 9pt Comm;color:#77736a;margin-top:2mm">Βόρειος Πόλος, 1η Ιανουαρίου 2027</div></div></div>
</div>{foot(3, 3, False)}</section>"""
    return p1 + p2 + p3

def html(body, title):
    return f'<!doctype html><html lang="el"><head><meta charset="utf-8"><title>{title}</title><style>{CSS}</style></head><body>{body}</body></html>'

def main(outdir):
    out = pathlib.Path(outdir); out.mkdir(parents=True, exist_ok=True)
    jobs = [('gramma-sto-paidi-mou', 'Το γράμμα στο παιδί μου', child_letter()),
            ('gramma-ston-agio-vasili', 'Γράμμα στον Άγιο Βασίλη', santa_letter())]
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
        for slug, title, body in jobs:
            src = out / f'{slug}.html'; src.write_text(html(body, title), encoding='utf-8')
            pg = b.new_page(); pg.goto(src.resolve().as_uri(), wait_until='networkidle')
            pg.evaluate('document.fonts.ready')
            pg.pdf(path=str(out / f'{slug}.pdf'), format='A4', print_background=True, prefer_css_page_size=True)
            pg.close()
        b.close()

if __name__ == '__main__':
    main(sys.argv[1])
