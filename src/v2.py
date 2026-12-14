"""Mr. Chakra 02 — Dune: Part Three curiosities (original vector art, no film imagery)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chakra import *
from v1 import iron_mask, person, NEON, GRN

SAND, SAND_D, SAND_L = hexc('d9a45b'), hexc('9c6327'), hexc('f3d39b')
SPICE, BLUE_EYE, NIGHT = hexc('ff8a1f'), hexc('3fa9ff'), hexc('120a1c')
WHT, RED = hexc('fff6ea'), hexc('ff3b3b')

LINES = [
    ('u2-00', 'Dune 3 llega el 18 de diciembre. Y Paul ya no es el héroe. Ahora es el malo.', ['dune', '18', 'héroe.', 'malo.']),
    ('u2-01', 'Han pasado 17 años. Paul es emperador, tiene dos mujeres. Y aun así, duerme fatal.', ['17', 'emperador,', 'dos', 'fatal.']),
    ('u2-02', 'En el libro, el salto era de 12 años. Villeneuve lo ha alargado a 17.', ['libro,', '12', '17.']),
    ('u2-03', 'Jason Momoa vuelve. Sí, el que murió en la primera. Ahora es un clon de Duncan, con otro nombre.', ['momoa', 'murió', 'clon']),
    ('u2-04', 'Y uno de los gemelos de Paul y Chani lo interpreta el hijo de verdad de Jason Momoa.', ['gemelos', 'hijo', 'momoa.']),
    ('u2-05', 'Robert Pattinson es un cambiaformas. Puede ser cualquiera. Incluso alguien de tu lado.', ['pattinson', 'cambiaformas.', 'cualquiera.']),
    ('u2-06', 'Anya Taylor-Joy es Alia, la hermana de Paul. Que en la segunda era un feto que hablaba.', ['alia,', 'feto', 'hablaba.']),
    ('u2-07', 'Y la guerra: Dune 3 le ha quitado los cines IMAX a los Vengadores durante 3 semanas.', ['guerra:', 'imax', 'vengadores', 'semanas.']),
    ('u2-08', '¿Tú a cuál vas primero? ¿Dune o Doomsday? Comenta. Y sígueme.', ['dune', 'doomsday?', 'comenta.']),
]


def dunes(c, t, y0=1150, cols=(SAND_D, SAND, SAND_L), drift=20):
    for i, col in enumerate(cols):
        p = skia.Path(); base = y0 + i * 160; off = t * drift * (i + 1)
        p.moveTo(-50, H)
        for x in range(-50, W + 100, 40):
            p.lineTo(x, base + math.sin((x + off) / (260 - i * 40)) * (60 - i * 12))
        p.lineTo(W + 100, H); p.close()
        c.drawPath(p, paint(col))


def bg(c, t, sc, lt):
    st = sc.get('bg', 'desert')
    if st == 'desert':
        c.drawRect(skia.Rect.MakeWH(W, H), paint(SAND, shader=lin(0, 0, 0, H, [hexc('ffb257'), hexc('e0763a'), hexc('8a3b1a')])))
        c.drawCircle(780, 420, 160, paint(alpha(hexc('fff1c4'), .9), blur=30))
        dunes(c, t)
    elif st == 'night':
        c.drawRect(skia.Rect.MakeWH(W, H), paint(NIGHT, shader=lin(0, 0, 0, H, [hexc('1a1030'), hexc('3a1f3a')])))
        c.drawCircle(260, 330, 90, paint(hexc('e8e4ff'))); c.drawCircle(420, 250, 45, paint(hexc('cfc8f5')))
        rnd = random.Random(3)
        for i in range(90):
            c.drawCircle(rnd.uniform(0, W), rnd.uniform(0, 1100), rnd.uniform(1, 3), paint(alpha(WHT, .3 + .5 * abs(math.sin(t * 2 + i)))))
        dunes(c, t, 1250, (hexc('2a1630'), hexc('3d2240'), hexc('52304f')), 8)
    elif st == 'spice':
        c.drawRect(skia.Rect.MakeWH(W, H), paint(hexc('2a1206'), shader=rad(W / 2, 900, 1200, [hexc('7a3a10'), hexc('1a0a04')])))
        particles(c, t, SPICE, n=70, rise=50, size=(2, 7))
    elif st == 'blue':
        c.drawRect(skia.Rect.MakeWH(W, H), paint(hexc('061424'), shader=rad(W / 2, 900, 1200, [hexc('12406e'), hexc('040a14')])))
        particles(c, t, BLUE_EYE, n=40, rise=30)
    elif st == 'violet':
        c.drawRect(skia.Rect.MakeWH(W, H), paint(hexc('16102a'), shader=rad(W / 2, 900, 1200, [hexc('2c1a52'), hexc('0c0818')])))
        particles(c, t, SAND_L, n=40, rise=40)
    else:
        c.drawRect(skia.Rect.MakeWH(W, H), paint(hexc('0d0a08')))


def worm(c, x, y, s, rise, t):
    """Giant desert worm bursting out of the sand (generic creature)."""
    c.save(); c.translate(x, y); c.scale(s, s)
    up = rise * 900
    body = skia.Path(); body.moveTo(-220, 200); body.cubicTo(-240, -up * .5, -200, -up, 0, -up - 60)
    body.cubicTo(200, -up, 240, -up * .5, 220, 200); body.close()
    c.drawPath(body, paint(hexc('7a5a3a'), shader=lin(-220, 0, 220, 0, [hexc('4a3420'), hexc('9c7a52'), hexc('4a3420')])))
    for i in range(1, 9):
        yy = -i * up / 9
        c.drawLine(-210, yy, 210, yy - 20, paint(alpha(hexc('3a2818'), .7), stroke=10))
    # open mouth with teeth ring
    m = e_out(clamp(rise * 1.4 - .3))
    c.drawOval(skia.Rect.MakeXYWH(-200 * m, -up - 120 * m - 20, 400 * m, 200 * m + 1), paint(hexc('1a0c06')))
    for i in range(18):
        a = i / 18 * 2 * math.pi
        tx, ty = math.cos(a) * 170 * m, -up - 20 + math.sin(a) * 85 * m
        c.drawCircle(tx, ty, 10 * m, paint(SAND_L))
    c.drawOval(skia.Rect.MakeXYWH(-120 * m, -up - 70 * m - 20, 240 * m, 110 * m + 1), paint(alpha(SPICE, .5), blur=20))
    c.restore()
    # sand spray
    rnd = random.Random(5)
    for i in range(40):
        a = rnd.uniform(-2.6, -.5); r = rnd.uniform(100, 600) * rise
        c.drawCircle(x + math.cos(a) * r * s * 1.6, y + math.sin(a) * r * s, rnd.uniform(5, 16), paint(alpha(SAND_L, .8 * (1 - rise * .5))))


def crown(c, x, y, s, col=GOLD):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.drawPath(poly([(-150, 60), (-150, -60), (-75, 0), (0, -100), (75, 0), (150, -60), (150, 60)]), paint(col))
    for xx in (-150, 0, 150): c.drawCircle(xx, -70 if xx else -110, 20, paint(RED))
    c.restore()


def heart(c, x, y, s, col):
    c.save(); c.translate(x, y); c.scale(s, s)
    p = skia.Path(); p.moveTo(0, 60); p.cubicTo(-120, -20, -60, -110, 0, -50); p.cubicTo(60, -110, 120, -20, 0, 60); c.drawPath(p, paint(col))
    c.restore()


def fremen_eyes(c, x, y, s, t):
    c.save(); c.translate(x, y); c.scale(s, s)
    for sx in (-1, 1):
        c.drawOval(skia.Rect.MakeXYWH(sx * 150 - 90, -45, 180, 90), paint(hexc('0c2a52')))
        c.drawCircle(sx * 150, 0, 40, paint(BLUE_EYE)); c.drawCircle(sx * 150, 0, 18, paint(hexc('061424')))
        c.drawCircle(sx * 150, 0, 70, paint(alpha(BLUE_EYE, .4), blur=24))
    c.restore()


# ---------------------------------------------------------------- scenes
def s_hook(c, lt, d, t):
    rise = e_out(prog(lt, 0, .9))
    worm(c, W / 2, 1300, .8, rise, t)
    if lt < d * .5:
        text(c, "DUNE 3", W / 2, 330, 170, WHT, stroke=14, stroke_col=hexc('3a1a06'))
        text(c, "18 DIC", W / 2, 450, 90, hexc('3a1a06'), shadow=False)
    else:
        a = lt - d * .5
        text(c, "HÉROE", W / 2, 360, 150, WHT, stroke=14, stroke_col=hexc('3a1a06'))
        k = e_out(clamp(a / .25)); c.drawLine(W / 2 - 300, 330, W / 2 - 300 + 600 * k, 300, paint(RED, stroke=26))
        stamp(c, "MALO", W / 2, 560, 170, RED, a - .3, rot=-8)
    mr_chakra(c, 190, 1340, .42, t, expr='shock', look=.5)


def s_bait(c, lt, d, t):
    cnt = int(lerp(0, 17, e_out(prog(lt, 0, .7))))
    text(c, f"+{cnt} AÑOS", W / 2, 360, 130, WHT, stroke=12, stroke_col=skia.ColorBLACK)
    k = e_back(prog(lt, .4, .35))
    crown(c, W / 2, 620, .9 * k + .01)
    for i, x in enumerate((360, 720)):
        kk = e_back(prog(lt, d * .35 + i * .2, .3))
        heart(c, x, 860, .9 * kk + .01, hexc('ff4d7a'))
    if lt > d * .65:
        for i in range(3):
            a = (lt * 1.2 + i * .33) % 1
            text(c, "Z", 760 + a * 160, 1150 - a * 260, 60 + i * 20, alpha(WHT, 1 - a), shadow=False)
    mr_chakra(c, W / 2, 1340, .5, t, expr='smirk' if lt > d * .6 else 'talk')


def s_timeline(c, lt, d, t):
    text(c, "SALTO EN EL TIEMPO", W / 2, 360, 70, WHT, stroke=10, stroke_col=skia.ColorBLACK)
    for i, (lab, yrs, col, y) in enumerate((("LIBRO", 12, SAND_L, 720), ("PELI", 17, SPICE, 1020))):
        k = e_out(prog(lt, .2 + i * .5, .7))
        rrect(c, 120, y, 840, 120, 60, alpha(skia.ColorBLACK, .5))
        rrect(c, 120, y, 840 * yrs / 17 * k + 1, 120, 60, col)
        text(c, lab, 120, y - 30, 56, WHT, align='l', stroke=8, stroke_col=skia.ColorBLACK)
        text(c, f"{int(yrs * k)} AÑOS", 160, y + 82, 64, hexc('2a1606'), align='l', shadow=False)
    if lt > d * .7:
        stamp(c, "+5", 860, 1300, 160, RED, lt - d * .7, rot=10)


def s_momoa(c, lt, d, t):
    # tombstone cracks, figure rises with "CLON" tag
    crack = prog(lt, .2, .5); rise = e_out(prog(lt, .6, .8))
    c.save(); c.translate(W / 2, 1150)
    rrect(c, -220, -420, 440, 520, 200, hexc('6b6b70'))
    text(c, "R.I.P.", 0, -230, 90, hexc('3a3a3e'), shadow=False); text(c, "PARTE 1", 0, -130, 56, hexc('3a3a3e'), shadow=False)
    if crack > 0:
        p = poly([(-20, -420), (30, -300), (-30, -200), (40, -80), (0, 100)], close=False)
        pm = skia.PathMeasure(p, False); seg = skia.Path(); pm.getSegment(0, pm.getLength() * crack, seg, True)
        c.drawPath(seg, paint(hexc('111111'), stroke=12))
    c.restore()
    if rise > 0:
        person(c, W / 2, 1100 - rise * 400, 1.1, SAND_L, 'man')
        c.drawCircle(W / 2, 700 - rise * 400 + 400, 260 * rise, paint(alpha(BLUE_EYE, .25 * rise), blur=60))
    if lt > d * .55:
        k = e_back(prog(lt, d * .55, .3))
        c.save(); c.translate(W / 2, 420); c.scale(k, k); c.rotate(-5)
        rrect(c, -220, -80, 440, 160, 30, BLUE_EYE); text(c, "CLON", 0, 45, 120, WHT, shadow=False); c.restore()


def s_twins(c, lt, d, t):
    for i, x in enumerate((340, 740)):
        k = e_back(prog(lt, .1 + i * .2, .35))
        c.save(); c.translate(x, 950); c.scale(k, k)
        c.drawCircle(0, 0, 200, paint(alpha(SAND_L, .25), blur=30))
        person(c, 0, 140, .55, SAND_L, 'teen')
        c.restore()
    text(c, "GEMELOS", W / 2, 420, 120, WHT, stroke=12, stroke_col=skia.ColorBLACK)
    if lt > d * .45:
        k = e_back(prog(lt, d * .45, .35))
        # DNA helix linking twin to "Momoa"
        for j in range(16):
            yy = 1200 + j * 24; ph = j * .6 + lt * 4
            c.drawCircle(340 + math.sin(ph) * 60 * k, yy, 9, paint(BLUE_EYE)); c.drawCircle(340 - math.sin(ph) * 60 * k, yy, 9, paint(SPICE))
        c.save(); c.translate(720, 1330); c.scale(k, k); c.rotate(-4)
        rrect(c, -270, -80, 540, 160, 30, SPICE); text(c, "HIJO REAL", 0, -5, 64, WHT, shadow=False); text(c, "DE MOMOA", 0, 60, 52, hexc('2a1606'), shadow=False)
        c.restore()


def s_shifter(c, lt, d, t):
    forms = ['man', 'woman', 'teen', 'man']
    ph = lt * 2.2; i = int(ph) % len(forms); f = ph % 1
    sq = 1 - math.sin(min(1, f / .25) * math.pi) * .4 if f < .25 else 1
    c.save(); c.translate(W / 2, 1150); c.scale(sq, 2 - sq)
    person(c, 0, 0, 1.2, [hexc('cfd8e3'), SAND_L, hexc('f3c98b'), hexc('9ad1ff')][i], forms[i])
    c.restore()
    for k in range(6):
        a = lt * 3 + k
        c.drawCircle(W / 2 + math.cos(a) * 330, 800 + math.sin(a) * 330, 14, paint(alpha(VIOLET_L, .7), blur=4))
    text(c, "CAMBIAFORMAS", W / 2, 400, 104, WHT, stroke=12, stroke_col=skia.ColorBLACK)
    if lt > d * .6:
        stamp(c, "¿AMIGO?", W / 2, 560, 100, RED, lt - d * .6, rot=-6)


def s_alia(c, lt, d, t):
    k = e_back(prog(lt, .1, .4))
    c.save(); c.translate(W / 2, 900); c.scale(k, k)
    c.drawCircle(0, 0, 300, paint(alpha(BLUE_EYE, .3), blur=50))
    c.drawCircle(0, 0, 260, paint(alpha(hexc('9fe0ff'), .25))); c.drawCircle(0, 0, 260, paint(alpha(WHT, .6), stroke=6))
    # curled embryo shape
    c.drawCircle(-30, -50, 90, paint(hexc('f2b7a0')))
    b = skia.Path(); b.moveTo(-90, 0); b.cubicTo(-120, 160, 120, 200, 110, 40); b.cubicTo(100, -40, 20, -10, -20, 40); b.close(); c.drawPath(b, paint(hexc('f2b7a0')))
    c.drawCircle(0, -60, 12, paint(BLUE_EYE)); c.drawCircle(-70, -60, 12, paint(BLUE_EYE))
    c.restore()
    if lt > d * .5:
        kk = e_back(prog(lt, d * .5, .3))
        c.save(); c.translate(780, 560); c.scale(kk, kk)
        rrect(c, -200, -90, 400, 180, 60, WHT); c.drawPath(poly([(-100, 80), (-160, 160), (-20, 85)]), paint(WHT))
        text(c, "¡HOLA!", 0, 30, 90, hexc('2a1606'), shadow=False); c.restore()
    text(c, "ALIA", W / 2, 380, 130, WHT, stroke=12, stroke_col=skia.ColorBLACK)


def s_imax(c, lt, d, t):
    # cinema screen; sand floods it and pushes the green mask out
    rrect(c, 90, 520, 900, 520, 20, hexc('111111')); rrect(c, 90, 520, 900, 520, 20, hexc('444444'), stroke=10)
    text(c, "IMAX", W / 2, 470, 90, WHT, stroke=8, stroke_col=skia.ColorBLACK)
    push = e_io(prog(lt, .3, d * .5))
    c.save(); c.clipRect(skia.Rect.MakeXYWH(100, 530, 880, 500))
    c.drawRect(skia.Rect.MakeXYWH(100, 530, 880 * push, 500), paint(SAND))
    dunes_p = skia.Path(); dunes_p.moveTo(100, 1030)
    for x in range(100, int(100 + 880 * push) + 40, 40): dunes_p.lineTo(x, 900 + math.sin(x / 90 + lt * 2) * 40)
    dunes_p.lineTo(100 + 880 * push, 1030); dunes_p.close(); c.drawPath(dunes_p, paint(SAND_D))
    iron_mask(c, lerp(W / 2, 1300, push), 780, .45)
    c.restore()
    for i in range(3):
        k = e_back(prog(lt, d * .55 + i * .2, .25))
        c.save(); c.translate(260 + i * 280, 1250); c.scale(k, k)
        rrect(c, -110, -110, 220, 220, 30, WHT); c.drawRect(skia.Rect.MakeXYWH(-110, -110, 220, 60), paint(RED))
        text(c, f"S{i + 1}", 0, 70, 90, hexc('111111'), shadow=False); c.restore()
    if lt > d * .85:
        text(c, "3 SEMANAS", W / 2, 1460, 90, SPICE, stroke=10, stroke_col=skia.ColorBLACK)


def s_end(c, lt, d, t):
    follow_card(c, lt, d, t, prompt="¿DUNE O DOOM?", sub="COMENTA Y SÍGUEME")
    iron_mask(c, 950, 320, .2)


SCENES = [
    dict(fn=s_hook, bg='desert', enter='punch', shakes=[.0, .5]),
    dict(fn=s_bait, bg='night', enter='right'),
    dict(fn=s_timeline, bg='spice', enter='left'),
    dict(fn=s_momoa, bg='night', enter='up', shakes=[.7]),
    dict(fn=s_twins, bg='desert', enter='punch'),
    dict(fn=s_shifter, bg='blue', enter='spin'),
    dict(fn=s_alia, bg='blue', enter='punch'),
    dict(fn=s_imax, bg='dark', enter='right', shakes=[.4]),
    dict(fn=s_end, bg='violet', enter='up', cap_y=780),
]

if __name__ == '__main__':
    run('chakra-02-dune-3', LINES, SCENES, bg, SPICE, [SPICE, GOLD, BLUE_EYE], (100, 73.4, 'synth', 2), cap_y=1720)
