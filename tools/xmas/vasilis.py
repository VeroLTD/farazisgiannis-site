"""«Γράμμα στον Άγιο Βασίλη» — printable for children (A4, 2 pages), second gift on farazisgiannis.com/xristougenna/.
Owner 30 Nov 16:45. Big writing lines for small hands, a drawing box, one line «κάτι για κάποιον άλλο».
No Santa figure is drawn (stars and a sleigh-free design). Usage: python3 vasilis.py <out.pdf>"""
import sys
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from gramma import W, H, M, INK, MUTED, GOLD, DEEP, LINE, PAPER, LOGO, bg, star, lines
from reportlab.lib.colors import HexColor

RED = HexColor('#9e2b25')

def foot(c, n):
    c.setFont('Comm', 8.5); c.setFillColor(MUTED)
    c.drawCentredString(W / 2, 46, 'Γιάννης Φαραζής · Ασφαλιστικός Σύμβουλος · 97 840 941 · farazisgiannis.com')
    c.setFont('Comm', 7.5); c.drawCentredString(W / 2, 37, f'AVRASTRO   ·   {n}/2')

def q(c, y, text, n, gap=31):
    y -= 32; star(c, M + 4, y + 5, 4)
    c.setFont('Didot', 16); c.setFillColor(RED); c.drawString(M + 16, y, text)
    return lines(c, y - 4, n, gap)

def run(out):
    c = canvas.Canvas(out, pagesize=A4)
    c.setTitle('Γράμμα στον Άγιο Βασίλη'); c.setAuthor('Γιάννης Φαραζής'); c.setSubject('Χριστούγεννα 2026')
    bg(c)
    for x, y, r in ((90, H - 80, 5), (W - 95, H - 92, 6), (130, H - 150, 3.5), (W - 140, H - 160, 3.5), (W / 2 + 150, H - 70, 3)):
        star(c, x, y, r)
    c.setFont('Comm', 9); c.setFillColor(MUTED); c.drawCentredString(W / 2, H - 92, 'ΧΡΙΣΤΟΥΓΕΝΝΑ 2026')
    c.setFont('Didot', 36); c.setFillColor(INK); c.drawCentredString(W / 2, H - 135, 'Αγαπητέ Άγιε Βασίλη,')
    y = H - 185
    c.setFont('Didot', 16); c.setFillColor(INK)
    c.drawString(M, y, 'Με λένε'); c.setStrokeColor(LINE); c.setLineWidth(0.8); c.line(M + 66, y - 3, M + 290, y - 3)
    c.drawString(M + 300, y, 'και είμαι'); c.line(M + 372, y - 3, M + 412, y - 3); c.drawString(M + 418, y, 'χρονών.')
    y = q(c, y - 4, 'Φέτος ήμουν καλό παιδί γιατί:', 3)
    y = q(c, y - 4, 'Το δώρο που θα ήθελα:', 2)
    y = q(c, y - 4, 'Κάτι που εύχομαι για κάποιον άλλο:', 2)
    y -= 30
    star(c, M + 4, y + 5, 4); c.setFont('Didot', 16); c.setFillColor(RED); c.drawString(M + 16, y, 'Σου ζωγράφισα:')
    c.setDash(5, 4); c.setStrokeColor(GOLD); c.rect(M, 78, W - 2 * M, y - 92, 1, 0); c.setDash()
    foot(c, 1); c.showPage()
    # page 2: envelope label + note for parents
    bg(c)
    c.setFont('Didot', 24); c.setFillColor(INK); c.drawCentredString(W / 2, H - 100, 'Για το φάκελο')
    star(c, W / 2, H - 120, 4.5)
    lw, lh = 360, 190; lx = (W - lw) / 2; ly = H - 160
    c.setDash(4, 3); c.setStrokeColor(MUTED); c.setLineWidth(0.6); c.rect(lx, ly - lh, lw, lh); c.setDash()
    c.setFont('Comm', 7.5); c.setFillColor(MUTED); c.drawString(lx, ly + 6, 'κόψτε στη διακεκομμένη γραμμή')
    c.setFont('Comm', 10); c.drawString(lx + 24, ly - 34, 'ΠΡΟΣ:')
    c.setFont('Didot', 22); c.setFillColor(RED); c.drawString(lx + 24, ly - 64, 'Άγιο Βασίλη')
    c.setFont('Didot', 15); c.setFillColor(INK); c.drawString(lx + 24, ly - 88, 'Βόρειος Πόλος')
    c.setFont('Comm', 10); c.setFillColor(MUTED); c.drawString(lx + 24, ly - 126, 'ΑΠΟ:')
    c.setStrokeColor(LINE); c.line(lx + 64, ly - 128, lx + lw - 24, ly - 128); c.line(lx + 24, ly - 158, lx + lw - 24, ly - 158)
    star(c, lx + lw - 34, ly - 30, 6); star(c, lx + lw - 56, ly - 48, 3.5)
    c.setFont('Didot', 19); c.setFillColor(DEEP); c.drawCentredString(W / 2, ly - lh - 60, 'Για τους γονείς')
    tips = ['Αφήστε το παιδί να γράψει ή να ζωγραφίσει όπως θέλει.',
            'Βάλτε το γράμμα στο δέντρο ή δίπλα στο τζάκι την παραμονή της Πρωτοχρονιάς.',
            'Κρατήστε ένα αντίγραφο ή μια φωτογραφία του: σε λίγα χρόνια θα είναι θησαυρός.',
            'Φυλάξτε το μαζί με «Το γράμμα στο παιδί μου».']
    y = ly - lh - 96
    for t in tips:
        star(c, M + 26, y + 4, 3); c.setFont('Comm', 11); c.setFillColor(INK); c.drawString(M + 40, y, t); y -= 30
    c.drawImage(LOGO, W / 2 - 34, 92, 68, 39, mask='auto')
    foot(c, 2); c.showPage(); c.save()

if __name__ == '__main__':
    run(sys.argv[1])
