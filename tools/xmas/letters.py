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

def foot(n, total):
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
    svg = (f'<svg viewBox="0 0 {W} {H}" width="210mm" height="297mm" style="position:absolute;inset:0">'
           f'<path d="{out}" fill="#fbf6ea" stroke="#5b5e68" stroke-width=".35" stroke-dasharray="2.2 1.4"/>'
           f'<rect x="{x0}" y="{y0}" width="{bw}" height="{bh}" fill="none" stroke="#b8914a" stroke-width=".3" stroke-dasharray="1 1.2"/>'
           f'<rect x="{x0 + 5}" y="{y0 + 5}" width="{bw - 10}" height="{bh - 10}" fill="none" stroke="#c9a45c" stroke-width=".5"/>'
           f'<text x="{x0 - sf}" y="{y0 - 4}" font-family="Comm" font-size="2.4" fill="#77736a">✂ κόψτε στη διακεκομμένη γραμμή · διπλώστε στις χρυσές</text>'
           '</svg>')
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
    note = ('<b>Πώς το φτιάχνετε:</b> κόψτε το σχήμα, διπλώστε τα τέσσερα φτερά <b>προς τα πίσω</b> στις χρυσές γραμμές, '
            'κολλήστε τα δύο πλαϊνά και το κάτω, βάλτε μέσα το γράμμα (και μια φωτογραφία της χρονιάς) και κλείστε με το πάνω φτερό. '
            'Φυλάξτε το εκεί που φυλάτε τα σημαντικά του σπιτιού.')
    p3 = f"""<section class="page">{envelope(front, flap, note)}
<div style="position:absolute;left:0;right:0;top:16mm;text-align:center"><div class="kicker">ΚΑΙ ΕΝΑΣ ΦΑΚΕΛΟΣ ΓΙΑ ΝΑ ΤΟ ΦΥΛΑΞΕΤΕ</div></div>
{foot(3, 3)}</section>"""
    return p1 + p2 + p3

# ---------- 2. Γράμμα στον Άγιο Βασίλη ----------
def santa_letter():
    wish = ''.join(f'<div style="display:flex;align-items:flex-end;gap:3mm;height:10mm"><svg width="13" height="13" viewBox="-7 -7 14 14">'
                   f'<rect x="-6" y="-6" width="12" height="12" rx="2" fill="none" stroke="#9e2b25" stroke-width="1"/></svg>'
                   f'<div class="blank" style="height:9mm"></div></div>' for _ in range(3))
    p1 = f"""<section class="page"><div class="frame"></div>
<div class="band">{village(600, 170)}</div>
<div class="inner" style="top:66mm">
<h1 style="font-size:30pt;margin-top:0">Αγαπητέ Άγιε Βασίλη,</h1>
<div class="inline"><span>Με λένε</span><span class="blank"></span><span>και είμαι</span><span class="blank s"></span><span>χρονών.</span></div>
<div class="q" style="color:#9e2b25">{qstar()}<span>Φέτος ήμουν καλό παιδί γιατί:</span></div>{lines(2)}
<div class="q" style="color:#9e2b25">{qstar()}<span>Θα ήθελα πολύ:</span></div>{wish}
<div class="q" style="color:#9e2b25">{qstar()}<span>Και εύχομαι για κάποιον άλλο:</span></div>{lines(2)}
<div class="q" style="color:#9e2b25">{qstar()}<span>Σου ζωγράφισα:</span></div>
<div style="flex:1;margin-top:3mm;border:.5mm dashed #c9a45c;border-radius:4mm;position:relative">
<svg width="14mm" height="14mm" viewBox="-7 -7 14 14" style="position:absolute;right:3mm;top:3mm">{star(0, 0, 6, "#c9a45c", .6)}</svg></div>
<div style="font:400 12pt Didot;margin-top:4mm;text-align:right">Με αγάπη, <span style="display:inline-block;width:55mm;border-bottom:.25mm solid #cdbb98"></span></div>
</div>{foot(1, 3)}</section>"""
    stamp = ('<svg width="24mm" height="29mm" viewBox="0 0 80 96" style="position:absolute;right:5mm;top:5mm">'
             '<path d="M0 0 H80 V96 H0 Z" fill="#fbf6ea"/>'
             + ''.join(f'<circle cx="{x}" cy="0" r="2.6" fill="#f5eedf"/><circle cx="{x}" cy="96" r="2.6" fill="#f5eedf"/>' for x in range(4, 80, 8))
             + ''.join(f'<circle cx="0" cy="{y}" r="2.6" fill="#f5eedf"/><circle cx="80" cy="{y}" r="2.6" fill="#f5eedf"/>' for y in range(4, 96, 8))
             + '<rect x="7" y="7" width="66" height="70" fill="#1b2a44"/>'
             + f'<g transform="translate(7,7)"><svg width="66" height="70" viewBox="0 0 600 170" preserveAspectRatio="xMidYMid slice">{village(600, 170, 25)}</svg></g>'
             + '<text x="40" y="88" text-anchor="middle" font-family="Comm" font-weight="600" font-size="7" fill="#9e2b25" letter-spacing="1">ΒΟΡΕΙΟΣ ΠΟΛΟΣ</text></svg>')
    front = (f'{stamp}<div style="position:absolute;left:14mm;top:22mm;text-align:left">'
             f'<div class="kicker" style="text-align:left">ΠΡΟΣ</div>'
             f'<div style="font:400 24pt Didot;color:#9e2b25;margin-top:1mm">Άγιο Βασίλη</div>'
             f'<div style="font:400 14pt Didot">Βόρειος Πόλος</div>'
             f'<div class="kicker" style="text-align:left;margin-top:9mm">ΑΠΟ</div>'
             f'<div style="width:100mm;border-bottom:.25mm solid #cdbb98;height:8mm"></div></div>')
    flap = f'{seal(24, "")}'
    note = ('<b>Πώς το φτιάχνετε:</b> κόψτε, διπλώστε τα φτερά <b>προς τα πίσω</b> στις χρυσές γραμμές, κολλήστε τα πλαϊνά και το κάτω. '
            'Το γράμμα μπαίνει μέσα και ο φάκελος πάει δίπλα στο δέντρο την παραμονή της Πρωτοχρονιάς.')
    p2 = f"""<section class="page">{envelope(front, flap, note)}
<div style="position:absolute;left:0;right:0;top:16mm;text-align:center"><div class="kicker">Ο ΦΑΚΕΛΟΣ ΓΙΑ ΤΟΝ ΒΟΡΕΙΟ ΠΟΛΟ</div></div>
{foot(2, 3)}</section>"""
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
</div>{foot(3, 3)}</section>"""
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
