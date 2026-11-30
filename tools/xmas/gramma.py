"""«Το γράμμα στο παιδί μου» — printable Christmas gift (A4, 3 pages) for farazisgiannis.com/xristougenna/.
A parent writes to their child, to be opened when the child grows up. Ties to the film «Λίγα βήματα πίσω».
No insurance selling inside: only the signature line at the foot. Usage: python3 gramma.py <out.pdf>"""
import sys
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor

D = '/home/claude/xmas/gift/'
pdfmetrics.registerFont(TTFont('Didot', D + 'didot.ttf'))
pdfmetrics.registerFont(TTFont('Comm', D + 'comm400.ttf'))
pdfmetrics.registerFont(TTFont('CommB', D + 'comm600.ttf'))
INK, MUTED, GOLD, DEEP, LINE, PAPER, NIGHT = (HexColor(x) for x in
    ('#161b26', '#5b5e68', '#c9a45c', '#73541a', '#d9ccb2', '#f6f1e7', '#0a101c'))
W, H = A4
M = 62  # margin
LOGO = '/home/claude/farazisgiannis-site/assets/img/gf-logo.png'

def bg(c):
    c.setFillColor(PAPER); c.rect(0, 0, W, H, 0, 1)
    c.setStrokeColor(GOLD); c.setLineWidth(0.8); c.rect(28, 28, W - 56, H - 56)
    c.setLineWidth(0.4); c.rect(33, 33, W - 66, H - 66)

def star(c, x, y, r=4):
    p = c.beginPath(); p.moveTo(x, y + r); p.lineTo(x + r * .28, y + r * .28); p.lineTo(x + r, y); p.lineTo(x + r * .28, y - r * .28)
    p.lineTo(x, y - r); p.lineTo(x - r * .28, y - r * .28); p.lineTo(x - r, y); p.lineTo(x - r * .28, y + r * .28); p.close()
    c.setFillColor(GOLD); c.drawPath(p, stroke=0, fill=1)

def foot(c, n):
    c.setFont('Comm', 8.5); c.setFillColor(MUTED)
    c.drawCentredString(W / 2, 46, 'Γιάννης Φαραζής · Ασφαλιστικός Σύμβουλος · 97 840 941 · farazisgiannis.com')
    c.setFont('Comm', 7.5); c.drawCentredString(W / 2, 37, f'AVRASTRO   ·   {n}/3')

def lines(c, y, n, gap=27, x0=M, x1=W - M):
    c.setStrokeColor(LINE); c.setLineWidth(0.7)
    for i in range(n):
        y -= gap; c.line(x0, y, x1, y)
    return y

def prompt(c, y, text, n):
    y -= 30
    star(c, M + 3, y + 4, 3.2)
    c.setFont('Didot', 14.5); c.setFillColor(DEEP); c.drawString(M + 14, y, text)
    return lines(c, y - 4, n)

def run(out):
    c = canvas.Canvas(out, pagesize=A4)
    c.setTitle('Το γράμμα στο παιδί μου'); c.setAuthor('Γιάννης Φαραζής'); c.setSubject('Χριστούγεννα 2026 · «Λίγα βήματα πίσω»')
    # page 1
    bg(c)
    c.drawImage(LOGO, W / 2 - 39, H - 118, 78, 45, mask='auto')
    c.setFont('Comm', 9); c.setFillColor(MUTED); c.drawCentredString(W / 2, H - 138, 'ΧΡΙΣΤΟΥΓΕΝΝΑ 2026')
    c.setFont('Didot', 34); c.setFillColor(INK); c.drawCentredString(W / 2, H - 180, 'Το γράμμα στο παιδί μου')
    c.setFont('Didot', 14); c.setFillColor(DEEP); c.drawCentredString(W / 2, H - 204, 'για να το ανοίξει όταν μεγαλώσει')
    star(c, W / 2, H - 226, 5)
    y = H - 262
    c.setFont('Didot', 17); c.setFillColor(INK); c.drawString(M, y, 'Αγαπημένο μου'); c.setStrokeColor(LINE); c.line(M + 118, y - 3, W - M - 60, y - 3)
    y -= 34; c.setFont('Didot', 13.5); c.setFillColor(INK)
    c.drawString(M, y, 'Σήμερα είναι Χριστούγεννα του 2026 και είσαι'); c.line(M + 282, y - 3, M + 330, y - 3); c.drawString(M + 336, y, 'χρονών.')
    y = prompt(c, y - 6, 'Αυτό που κάνεις και με κάνει να γελάω:', 4)
    y = prompt(c, y - 6, 'Η πιο όμορφη στιγμή μας φέτος:', 4)
    y = prompt(c, y - 6, 'Κάτι που έμαθα εγώ από σένα:', 4)
    foot(c, 1); c.showPage()
    # page 2
    bg(c)
    y = H - 70
    y = prompt(c, y, 'Αυτό που θέλω να θυμάσαι πάντα:', 4)
    y = prompt(c, y - 6, 'Όταν μεγαλώσεις, σου εύχομαι:', 4)
    y = prompt(c, y - 6, 'Κάτι που δεν σου έχω πει ακόμα:', 4)
    y -= 46
    c.setFont('Didot', 17); c.setFillColor(DEEP)
    c.drawCentredString(W / 2, y, 'Όπου κι αν πας, θα είμαι λίγα βήματα πίσω σου.')
    y -= 44; c.setFont('Didot', 14); c.setFillColor(INK); c.drawString(W - M - 230, y, 'Με αγάπη,')
    c.setStrokeColor(LINE); c.line(W - M - 230, y - 30, W - M, y - 30)
    c.setFont('Comm', 8.5); c.setFillColor(MUTED); c.drawString(W - M - 230, y - 42, 'υπογραφή και ημερομηνία')
    foot(c, 2); c.showPage()
    # page 3: how to, and an envelope label
    bg(c)
    c.setFont('Didot', 24); c.setFillColor(INK); c.drawCentredString(W / 2, H - 100, 'Πώς να το κάνετε δικό σας')
    star(c, W / 2, H - 120, 4.5)
    steps = [('Γράψτε το με το χέρι.', 'Ο γραφικός σας χαρακτήρας είναι κομμάτι του δώρου. Δεν χρειάζεται να γεμίσετε όλα τα κενά.'),
             ('Βάλτε μέσα κάτι από φέτος.', 'Μια φωτογραφία, μια ζωγραφιά του, το εισιτήριο από μια έξοδο.'),
             ('Κλείστε το σε φάκελο.', 'Κόψτε την ετικέτα παρακάτω και κολλήστε την επάνω.'),
             ('Φυλάξτε το εκεί που φυλάτε τα σημαντικά.', 'Μαζί με τα χαρτιά του σπιτιού, για να βρεθεί τη μέρα που πρέπει.')]
    y = H - 168
    for i, (a, b) in enumerate(steps, 1):
        c.setFillColor(GOLD); c.circle(M + 11, y + 4, 11, 0, 1)
        c.setFillColor(NIGHT); c.setFont('CommB', 10.5); c.drawCentredString(M + 11, y + 0.5, str(i))
        c.setFillColor(INK); c.setFont('CommB', 12); c.drawString(M + 34, y, a)
        c.setFillColor(MUTED); c.setFont('Comm', 10.5); c.drawString(M + 34, y - 17, b)
        y -= 58
    # envelope label (cut line)
    y -= 10
    c.setDash(4, 3); c.setStrokeColor(MUTED); c.setLineWidth(0.6)
    lw, lh = 330, 150; lx = (W - lw) / 2
    c.rect(lx, y - lh, lw, lh); c.setDash()
    c.setFont('Comm', 7.5); c.setFillColor(MUTED); c.drawString(lx, y + 6, 'κόψτε στη διακεκομμένη γραμμή')
    c.setFillColor(INK); c.setFont('Didot', 13); c.drawCentredString(W / 2, y - 34, 'Για')
    c.setStrokeColor(LINE); c.line(lx + 50, y - 62, lx + lw - 50, y - 62)
    c.setFont('Didot', 18); c.setFillColor(DEEP); c.drawCentredString(W / 2, y - 96, 'Να ανοιχτεί στα 18 σου χρόνια')
    star(c, W / 2, y - 124, 4.5)
    c.setFont('Comm', 9.5); c.setFillColor(MUTED)
    c.drawCentredString(W / 2, 120, 'Εμπνευσμένο από τη χριστουγεννιάτικη ταινία «Λίγα βήματα πίσω».')
    c.drawCentredString(W / 2, 105, 'Δείτε την στο farazisgiannis.com/xristougenna/ από τις 25 Δεκεμβρίου, 9 το πρωί.')
    foot(c, 3); c.showPage(); c.save()

if __name__ == '__main__':
    run(sys.argv[1])
