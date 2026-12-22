"""Mr. Chakra 03 — comedy sketch: qué hacer si tu madre te dice que friegues los platos (original vector art)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chakra import *

WHT, RED, BLU, PINK = hexc('f7f3ee'), hexc('ff3b3b'), hexc('4db8ff'), hexc('ff5fa2')
TILE, TILE_D = hexc('2f7f8a'), hexc('1d5560')
WOOD, WOOD_D = hexc('9b5e34'), hexc('6b3a1c')
MOM_SKIN, MOM_HAIR, APRON = hexc('e0a878'), hexc('3a2418'), hexc('ffd84a')
BRO_SKIN, CAP = hexc('b97a52'), hexc('2b6cff')

LINES = [
    ('m1-00', 'Tu madre te dice: friega los platos. Tranqui, bro, que tengo un plan.', ['friega', 'platos.', 'plan.']),
    ('m1-01', 'Paso uno. Dices: ahora voy. Y ya tú sabes, ese ahora puede ser mañana.', ['ahora', 'voy.', 'mañana.']),
    ('m1-02', 'Paso dos. Te metes en el baño. Veinte minutos. Nadie hace preguntas.', ['baño.', 'veinte', 'preguntas.']),
    ('m1-03', 'Paso tres. La sartén la dejas en remojo. Tres días en remojo, loco.', ['sartén', 'remojo.', 'tres', 'loco.']),
    ('m1-04', 'Paso cuatro. Friegas un vaso. Uno. Y dices que ya has empezado.', ['vaso.', 'uno.', 'empezado.']),
    ('m1-05', 'Paso cinco. Le dices a tu hermano que hoy le toca a él. Spoiler: no cuela.', ['hermano', 'él.', 'no', 'cuela.']),
    ('m1-06', 'Y entonces lo oyes. Ese ruido. Tu madre se está quitando la chancla.', ['ruido.', 'chancla.']),
    ('m1-07', 'Ahí ya no hay plan, tío. Ahí solo te queda correr.', ['plan,', 'correr.']),
    ('m1-08', '¿Tu madre qué usaba, chancla o zapatilla? Comenta. Y sígueme.', ['chancla', 'zapatilla?', 'comenta.']),
]


# ---------------------------------------------------------------- backgrounds
def bg(c, t, sc, lt):
    st = sc.get('bg', 'kitchen')
    if st == 'kitchen':
        c.drawRect(skia.Rect.MakeWH(W, H), paint(TILE, shader=lin(0, 0, 0, H, [hexc('3c97a3'), TILE_D])))
        for y in range(0, 1150, 120):
            c.drawLine(0, y, W, y, paint(alpha(WHT, .12), stroke=4))
        for x in range(0, W + 1, 120):
            c.drawLine(x, 0, x, 1150, paint(alpha(WHT, .12), stroke=4))
        c.drawRect(skia.Rect.MakeXYWH(0, 1150, W, H - 1150), paint(WOOD, shader=lin(0, 1150, 0, H, [WOOD, WOOD_D])))
        c.drawRect(skia.Rect.MakeXYWH(0, 1140, W, 30), paint(hexc('d8d2c8')))
    elif st == 'living':
        c.drawRect(skia.Rect.MakeWH(W, H), paint(hexc('3a2a5c'), shader=rad(W / 2, 700, 1300, [hexc('5a3f8a'), hexc('1a1230')])))
        c.drawRect(skia.Rect.MakeXYWH(0, 1350, W, H - 1350), paint(hexc('2a1c40')))
    elif st == 'bath':
        c.drawRect(skia.Rect.MakeWH(W, H), paint(hexc('dfe9ee'), shader=lin(0, 0, 0, H, [hexc('eef5f8'), hexc('a9c3cf')])))
        for y in range(0, H, 90):
            c.drawLine(0, y, W, y, paint(alpha(hexc('7fa3b3'), .35), stroke=3))
    elif st == 'dark':
        c.drawRect(skia.Rect.MakeWH(W, H), paint(hexc('07070b')))
    elif st == 'alarm':
        c.drawRect(skia.Rect.MakeWH(W, H), paint(hexc('1a0306'), shader=rad(W / 2, 800, 1200, [hexc('5a0a12'), hexc('0a0103')])))
        a = .5 + .5 * math.sin(t * 14)
        c.drawRect(skia.Rect.MakeWH(W, H), paint(alpha(RED, .12 * a)))
    elif st == 'run':
        c.drawRect(skia.Rect.MakeWH(W, H), paint(hexc('ffcf3d'), shader=rad(W / 2, 900, 1300, [hexc('ffe27a'), hexc('ff8a1f')])))
    elif st == 'violet':
        c.drawRect(skia.Rect.MakeWH(W, H), paint(hexc('16102a'), shader=rad(W / 2, 900, 1200, [hexc('2c1a52'), hexc('0c0818')])))
        particles(c, t, VIOLET_L, n=30, rise=40)


# ---------------------------------------------------------------- props & characters (original drawings)
def plate(c, x, y, w, col=WHT, dirty=True, seed=0):
    c.drawOval(skia.Rect.MakeXYWH(x - w / 2, y - w * .12, w, w * .24), paint(col))
    c.drawOval(skia.Rect.MakeXYWH(x - w / 2, y - w * .12, w, w * .24), paint(alpha(hexc('9aa0a6'), .8), stroke=4))
    if dirty:
        rnd = random.Random(seed)
        for i in range(3):
            c.drawCircle(x + rnd.uniform(-.3, .3) * w, y + rnd.uniform(-.05, .05) * w, rnd.uniform(6, 14),
                         paint(rnd.choice([hexc('c0632b'), hexc('7a8a2a'), hexc('a8322a')])))


def dish_pile(c, x, y, s, t, n=14, wobble=1.0, glass_gone=False):
    c.save(); c.translate(x, y); c.scale(s, s)
    for i in range(n):
        off = math.sin(t * 3 + i * .7) * 10 * wobble * (i / n)
        plate(c, off + (i % 3 - 1) * 12, -i * 34, 300 - (i % 4) * 18, seed=i)
    # pot on top + cups
    top = -n * 34
    rrect(c, -90 + math.sin(t * 3) * 8 * wobble, top - 110, 180, 110, 20, hexc('5b636c'))
    c.drawLine(-120 + math.sin(t * 3) * 8 * wobble, top - 80, -90, top - 80, paint(hexc('3a3f45'), stroke=14))
    for k, (cx, col) in enumerate([(-150, PINK), (150, BLU)]):
        if glass_gone and k == 1: continue
        rrect(c, cx - 40, -70, 80, 90, 14, alpha(col, .85))
    # stink lines
    for i in range(3):
        ph = (t * .8 + i / 3) % 1
        c.drawPath(_squiggle(-60 + i * 60, top - 140 - ph * 160), paint(alpha(hexc('8fd14f'), (1 - ph) * .8), stroke=8))
    c.restore()


def _squiggle(x, y):
    p = skia.Path(); p.moveTo(x, y)
    for k in range(4):
        p.quadTo(x + (18 if k % 2 == 0 else -18), y - 20 - k * 40, x, y - 40 - k * 40)
    return p


def chancla(c, x, y, s, rot=0, glow=0.0):
    """Flip-flop seen from above (original drawing)."""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    if glow:
        c.drawOval(skia.Rect.MakeXYWH(-150, -280, 300, 560), paint(alpha(RED, .5 * glow), blur=60))
    sole = skia.Path(); sole.moveTo(0, -240); sole.cubicTo(110, -240, 120, -60, 100, 40); sole.cubicTo(90, 140, 110, 240, 0, 250)
    sole.cubicTo(-110, 240, -90, 140, -100, 40); sole.cubicTo(-120, -60, -110, -240, 0, -240); sole.close()
    c.drawPath(sole, paint(hexc('1f8fff'), shader=lin(-100, 0, 100, 0, [hexc('1666c4'), hexc('3fa9ff'), hexc('1666c4')])))
    c.drawPath(sole, paint(hexc('0d3d7a'), stroke=10))
    inner = skia.Path(); inner.addOval(skia.Rect.MakeXYWH(-70, -200, 140, 400)); c.drawPath(inner, paint(alpha(WHT, .18)))
    strap = paint(hexc('ffcf3d'), stroke=34)
    c.drawLine(0, -150, -95, 40, strap); c.drawLine(0, -150, 95, 40, strap)
    c.drawCircle(0, -150, 22, paint(hexc('ffcf3d')))
    c.restore()


def mama(c, x, y, s, t, expr='angry', arm='point', talk=0.0, hand_chancla=False):
    """Mamá: curly bun with clip, rosy cheeks, yellow apron with heart. (x, y) = face centre."""
    bob = math.sin(t * 2.6) * 5
    c.save(); c.translate(x, y + bob); c.scale(s, s)
    # body + dress
    body = skia.Path(); body.moveTo(-260, 560); body.cubicTo(-260, 320, -180, 230, 0, 230); body.cubicTo(180, 230, 260, 320, 260, 560); body.close()
    c.drawPath(body, paint(hexc('c2185b')))
    ap = skia.Path(); ap.moveTo(-150, 300); ap.lineTo(150, 300); ap.lineTo(180, 560); ap.lineTo(-180, 560); ap.close()
    c.drawPath(ap, paint(APRON))
    hp = skia.Path(); hp.moveTo(0, 460); hp.cubicTo(-70, 410, -50, 350, 0, 385); hp.cubicTo(50, 350, 70, 410, 0, 460); c.drawPath(hp, paint(RED))
    # arms
    if arm == 'point':
        c.drawLine(200, 360, 380, 220, paint(hexc('c2185b'), stroke=80)); c.drawCircle(395, 205, 46, paint(MOM_SKIN))
        rrect(c, 410, 190, 110, 28, 14, MOM_SKIN)
    elif arm == 'hip':
        for sx in (-1, 1):
            c.drawLine(sx * 200, 340, sx * 290, 450, paint(hexc('c2185b'), stroke=76)); c.drawCircle(sx * 240, 500, 42, paint(MOM_SKIN))
    elif arm == 'raise':
        c.drawLine(200, 340, 330, 60, paint(hexc('c2185b'), stroke=80)); c.drawCircle(340, 30, 48, paint(MOM_SKIN))
        if hand_chancla:
            chancla(c, 360, -110, .55, rot=20, glow=1)
    rrect(c, -50, 140, 100, 110, 30, hexc('c98e62'))
    # hair behind
    for i, (hx, hy, r) in enumerate([(-150, -40, 70), (150, -40, 70), (-130, 60, 60), (130, 60, 60)]):
        c.drawCircle(hx, hy, r, paint(MOM_HAIR))
    c.drawOval(skia.Rect.MakeXYWH(-150, -170, 300, 340), paint(MOM_SKIN))
    # curly bun + clip
    for i in range(7):
        a = i / 7 * 6.28
        c.drawCircle(math.cos(a) * 55, -240 + math.sin(a) * 40, 42, paint(MOM_HAIR))
    rrect(c, -55, -205, 110, 26, 12, PINK)
    fringe = skia.Path(); fringe.moveTo(-155, -10); fringe.cubicTo(-160, -150, -60, -200, 0, -190); fringe.cubicTo(60, -200, 160, -150, 155, -10)
    fringe.cubicTo(120, -110, 40, -130, 0, -100); fringe.cubicTo(-40, -130, -120, -110, -155, -10); fringe.close()
    c.drawPath(fringe, paint(MOM_HAIR))
    for sx in (-1, 1): c.drawCircle(sx * 90, 60, 30, paint(alpha(hexc('ff6b8b'), .45), blur=8))
    c.drawCircle(150, 40, 12, paint(GOLD))
    # eyes + brows
    for sx in (-1, 1):
        c.drawCircle(sx * 58, 0, 30, paint(skia.ColorWHITE)); c.drawCircle(sx * 58, 4, 13, paint(hexc('2a1a10')))
    if expr == 'angry':
        c.drawLine(-100, -55, -25, -30, paint(MOM_HAIR, stroke=14)); c.drawLine(100, -55, 25, -30, paint(MOM_HAIR, stroke=14))
    elif expr == 'evil':
        c.drawLine(-100, -40, -25, -50, paint(MOM_HAIR, stroke=14)); c.drawLine(100, -40, 25, -50, paint(MOM_HAIR, stroke=14))
        for sx in (-1, 1): c.drawCircle(sx * 58, 4, 13, paint(RED))
    c.drawLine(0, 25, -8, 60, paint(hexc('b97a52'), stroke=9))
    if expr == 'evil':
        p = skia.Path(); p.moveTo(-50, 100); p.cubicTo(-20, 130, 20, 130, 50, 100); c.drawPath(p, paint(hexc('5a0d1a'), stroke=10))
    else:
        o = clamp(talk) * 40 + 10
        c.drawOval(skia.Rect.MakeXYWH(-36, 95, 72, o), paint(hexc('5a0d1a')))
    c.restore()


def mama_silhouette(c, x, y, s, a=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    p = paint(alpha(skia.ColorBLACK, a))
    for i in range(7):
        ang = i / 7 * 6.28; c.drawCircle(math.cos(ang) * 55, -240 + math.sin(ang) * 40, 42, p)
    c.drawOval(skia.Rect.MakeXYWH(-150, -170, 300, 340), p)
    body = skia.Path(); body.moveTo(-260, 700); body.cubicTo(-260, 320, -180, 230, 0, 230); body.cubicTo(180, 230, 260, 320, 260, 700); body.close()
    c.drawPath(body, p)
    for sx in (-1, 1): c.drawCircle(sx * 58, 0, 22, paint(alpha(RED, a)))
    c.restore()


def hermano(c, x, y, s, t, shake=0.0):
    c.save(); c.translate(x + math.sin(t * 18) * 14 * shake, y); c.scale(s, s)
    body = skia.Path(); body.moveTo(-220, 500); body.cubicTo(-220, 300, -150, 220, 0, 220); body.cubicTo(150, 220, 220, 300, 220, 500); body.close()
    c.drawPath(body, paint(hexc('3ddc84')))
    rrect(c, -45, 140, 90, 100, 26, hexc('9b6440'))
    c.drawOval(skia.Rect.MakeXYWH(-140, -160, 280, 320), paint(BRO_SKIN))
    cap = skia.Path(); cap.moveTo(-145, -40); cap.cubicTo(-150, -190, 150, -190, 145, -40); cap.close(); c.drawPath(cap, paint(CAP))
    rrect(c, -10, -80, 230, 40, 20, CAP)
    for sx in (-1, 1):
        c.drawCircle(sx * 52, 10, 26, paint(skia.ColorWHITE)); c.drawCircle(sx * 52 - 6, 12, 11, paint(hexc('1a1010')))
    c.drawLine(-85, -25, -20, -35, paint(hexc('1a1010'), stroke=10)); c.drawLine(85, -25, 20, -35, paint(hexc('1a1010'), stroke=10))
    c.drawLine(-35, 105, 35, 105, paint(hexc('4a1010'), stroke=12))
    c.restore()


def bubble(c, x, y, txt, size, col=WHT, tcol=hexc('111111'), k=1.0, tail=(-1, 1)):
    if k <= 0: return
    w = text_w(txt, size) + size * 1.2; h = size * 1.7
    c.save(); c.translate(x, y); c.scale(k, k)
    tl = poly([(tail[0] * w * .15, h * .3), (tail[0] * w * .38, h * .3 + 90 * tail[1]), (tail[0] * w * .3, h * .2)])
    c.drawPath(tl, paint(col)); rrect(c, -w / 2, -h / 2, w, h, h / 2, col)
    rrect(c, -w / 2, -h / 2, w, h, h / 2, hexc('111111'), stroke=8)
    text(c, txt, 0, size * .36, size, tcol, shadow=False)
    c.restore()


def step_tag(c, lt, n, col=GOLD):
    k = e_back(prog(lt, 0, .3))
    c.save(); c.translate(W / 2, 300); c.scale(k, k); c.rotate(-4)
    rrect(c, -230, -80, 460, 160, 26, col)
    rrect(c, -230, -80, 460, 160, 26, hexc('111111'), stroke=8)
    text(c, f"PASO {n}", 0, 32, 92, hexc('111111'), shadow=False)
    c.restore()


def clock(c, x, y, r, t, speed=1.0):
    c.drawCircle(x, y, r + 14, paint(hexc('111111'))); c.drawCircle(x, y, r, paint(WHT))
    for i in range(12):
        a = i / 12 * 6.28; c.drawLine(x + math.cos(a) * r * .82, y + math.sin(a) * r * .82, x + math.cos(a) * r * .95, y + math.sin(a) * r * .95, paint(hexc('111111'), stroke=8))
    am = t * speed * 6.28 - 1.57; ah = t * speed * .52 - 1.57
    c.drawLine(x, y, x + math.cos(am) * r * .8, y + math.sin(am) * r * .8, paint(hexc('111111'), stroke=10))
    c.drawLine(x, y, x + math.cos(ah) * r * .5, y + math.sin(ah) * r * .5, paint(RED, stroke=14))
    c.drawCircle(x, y, 14, paint(hexc('111111')))


def legs(c, x, y, s, t, run=0.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    for k, sx in enumerate((-1, 1)):
        a = math.sin(t * 16 + k * math.pi) * .9 * run
        c.save(); c.translate(sx * 80, 0); c.rotate(math.degrees(a))
        rrect(c, -45, 0, 90, 300, 40, hexc('2a2a3a')); rrect(c, -55, 270, 140, 60, 28, WHT)
        c.restore()
    c.restore()


# ---------------------------------------------------------------- scenes
def s_hook(c, lt, d, t):
    if lt < .55:  # cold open: a chancla flies straight at the camera
        k = e_in(lt / .55)
        c.drawRect(skia.Rect.MakeWH(W, H), paint(hexc('1a0306')))
        star_burst(c, W / 2, 860, 300 + 900 * k, 14, alpha(RED, .5), rot=lt * 3)
        chancla(c, W / 2, 860, .4 + 3.2 * k, rot=lt * 700, glow=1)
        text(c, "SI TU MADRE TE DICE...", W / 2, 360, 84, WHT, stroke=12, stroke_col=hexc('111111'))
        return
    dish_pile(c, 800, 1140, .95, t, n=15, wobble=1.4)
    mama(c, 330, 640, .95, t, expr='angry', arm='point', talk=voice_level(t) if lt < d * .45 else 0)
    bubble(c, 520, 280, "¡FRIEGA LOS PLATOS!", 64, k=e_back(prog(lt, .1, .3)))
    if lt > d * .45:
        k = e_back(prog(lt, d * .45, .35))
        c.save(); c.translate(0, (1 - k) * 600)
        mr_chakra(c, 300, 1360, .62, t, expr='smirk', arm='point_up')
        c.restore()
        stamp(c, "TENGO UN PLAN", 700, 1230, 64, VIOLET_L, lt - d * .5, rot=-6)


def sofa(c, x, y, s):
    c.save(); c.translate(x, y); c.scale(s, s)
    rrect(c, -460, -180, 920, 260, 60, hexc('d94f3d')); rrect(c, -520, -60, 1040, 260, 70, hexc('b83a2b'))
    rrect(c, -560, -160, 120, 360, 50, hexc('9c2e21')); rrect(c, 440, -160, 120, 360, 50, hexc('9c2e21'))
    c.restore()


def s_paso1(c, lt, d, t):
    step_tag(c, lt, 1)
    sofa(c, W / 2, 1420, 1.0)
    mr_chakra(c, W / 2, 1120, .62, t, expr='talk')
    phone(c, W / 2 + 230, 1340, 150, 270, hexc('2bd46b'))
    bubble(c, W / 2 - 200, 760, "AHORA VOY", 70, k=e_back(prog(lt, .2, .3)), tail=(1, 1))
    sp = 1 + 8 * prog(lt, d * .4, d * .4)
    clock(c, 830, 620, 120, lt * sp, speed=1.0)
    if lt > d * .6:
        k = e_back(prog(lt, d * .6, .3))
        c.save(); c.translate(830, 860); c.scale(k, k)
        rrect(c, -170, -60, 340, 120, 20, RED); text(c, "MAÑANA", 0, 24, 64, WHT, shadow=False)
        c.restore()


def s_paso2(c, lt, d, t):
    step_tag(c, lt, 2, BLU)
    # door
    close = e_out(prog(lt, .15, .45))
    rrect(c, 260, 520, 560, 1100, 20, hexc('5b3a22'))
    c.save(); c.translate(260, 520); c.scale(lerp(.15, 1, close), 1)
    rrect(c, 0, 0, 560, 1100, 20, hexc('f0e6d6')); rrect(c, 0, 0, 560, 1100, 20, hexc('8a7860'), stroke=10)
    rrect(c, 60, 80, 440, 400, 16, hexc('e3d6c2')); rrect(c, 60, 560, 440, 460, 16, hexc('e3d6c2'))
    c.drawCircle(480, 600, 26, paint(GOLD))
    c.restore()
    if close < .8:
        mr_chakra(c, 540, 1000, .55, t, expr='wink')
    if lt > .6:
        rrect(c, 360, 640, 360, 110, 20, RED); text(c, "OCUPADO", 540, 718, 64, WHT, shadow=False)
        mins = int(clamp(prog(lt, .7, d - 1.2)) * 20)
        rrect(c, 330, 1320, 420, 150, 30, hexc('111111')); text(c, f"{mins:02d}:00", 540, 1425, 110, hexc('3dff8b'), shadow=False)
    for i in range(4):
        ph = (lt * .6 + i / 4) % 1
        c.drawCircle(860 + math.sin(i * 3 + lt) * 40, 1100 - ph * 500, 20 + ph * 30, paint(alpha(WHT, (1 - ph) * .7)))


def sink(c, x, y, s):
    c.save(); c.translate(x, y); c.scale(s, s)
    rrect(c, -460, -40, 920, 300, 40, hexc('c8ced4')); rrect(c, -400, 0, 800, 220, 30, hexc('6c7a85'))
    rrect(c, -40, -260, 80, 240, 20, hexc('9aa3ad')); rrect(c, -40, -260, 220, 60, 30, hexc('9aa3ad'))
    c.restore()


def s_paso3(c, lt, d, t):
    step_tag(c, lt, 3, PINK)
    sink(c, W / 2, 1040, 1.0)
    # pan sitting in grey water
    c.drawOval(skia.Rect.MakeXYWH(250, 1020, 480, 140), paint(hexc('7d8a63')))
    c.drawOval(skia.Rect.MakeXYWH(330, 1000, 300, 120), paint(hexc('22262b')))
    c.drawLine(620, 1060, 900, 980, paint(hexc('22262b'), stroke=40))
    for i in range(6):
        ph = (lt * .7 + i / 6) % 1
        c.drawCircle(300 + i * 70, 1060 - ph * 160, 12 + ph * 12, paint(alpha(hexc('cfe8a0'), (1 - ph))))
    days = 1 + int(clamp(prog(lt, .3, d * .7)) * 2.999)
    k = e_back(((lt - .3) * (3 / max(d * .7, .1))) % 1 / .3) if lt > .3 else 0
    c.save(); c.translate(W / 2, 640); c.scale(1 + .1 * (1 - clamp(k)), 1 + .1 * (1 - clamp(k)))
    rrect(c, -230, -150, 460, 300, 30, WHT); rrect(c, -230, -150, 460, 90, 30, RED); c.drawRect(skia.Rect.MakeXYWH(-230, -90, 460, 30), paint(RED))
    text(c, "EN REMOJO", 0, -88, 46, WHT, shadow=False); text(c, f"DÍA {days}", 0, 110, 130, hexc('111111'), shadow=False)
    c.restore()
    # fly
    fx = W / 2 + math.sin(lt * 7) * 260; fy = 880 + math.cos(lt * 9) * 80
    c.drawCircle(fx, fy, 14, paint(hexc('111111')))
    for sx in (-1, 1): c.drawOval(skia.Rect.MakeXYWH(fx + sx * 16 - 12, fy - 26, 24, 30), paint(alpha(WHT, .7)))


def s_paso4(c, lt, d, t):
    step_tag(c, lt, 4, hexc('3dff8b'))
    dish_pile(c, 760, 1260, 1.0, t, n=16, wobble=.6, glass_gone=True)
    shine = .5 + .5 * math.sin(lt * 8)
    rrect(c, 180, 900, 150, 200, 24, alpha(BLU, .55)); rrect(c, 180, 900, 150, 200, 24, WHT, stroke=8)
    star_burst(c, 255, 880, 90 + 20 * shine, 8, alpha(WHT, .9), rot=lt)
    mr_chakra(c, 300, 1440, .5, t, expr='smirk', arm='shrug')
    cnt = "1 / 247"
    k = e_back(prog(lt, d * .35, .3))
    c.save(); c.translate(330, 640); c.scale(k, k)
    text(c, cnt, 0, 0, 120, WHT, stroke=12, stroke_col=hexc('111111'))
    c.restore()
    if lt > d * .6:
        stamp(c, "YA HE EMPEZADO", 330, 1230, 52, GOLD, lt - d * .6, rot=4)


def s_paso5(c, lt, d, t):
    step_tag(c, lt, 5, hexc('ff9f1a'))
    mr_chakra(c, 300, 1050, .62, t, expr='talk', arm='point')
    shake = 1 if lt > d * .45 else 0
    hermano(c, 800, 1060, .78, t, shake=shake)
    bubble(c, 300, 640, "HOY TE TOCA", 62, k=e_back(prog(lt, .15, .3)), tail=(1, 1))
    if lt > d * .45:
        bubble(c, 790, 780, "NI DE BROMA", 62, col=hexc('ffcf3d'), k=e_back(prog(lt, d * .45, .3)), tail=(-1, 1))
    if lt > d * .7:
        stamp(c, "NO CUELA", W / 2, 1520, 110, RED, lt - d * .7, rot=-8)


def s_chancla(c, lt, d, t):
    beam = e_io(prog(lt, 0, .6))
    c.drawPath(poly([(W / 2 - 60, 0), (W / 2 + 60, 0), (W / 2 + 420, 1700), (W / 2 - 420, 1700)]), paint(alpha(hexc('fff2c2'), .14 * beam), blur=30))
    mama_silhouette(c, W / 2, 900, 1.05, a=.95)
    # the foot lifting, the chancla coming off
    off = e_back(prog(lt, d * .45, .5))
    chancla(c, W / 2 + 30 + off * 180, 1580 - off * 900, .7 + .2 * off, rot=-10 + off * 40, glow=off)
    if lt > d * .5:
        star_burst(c, W / 2 + 210, 680, 260, 12, alpha(RED, .35), rot=lt)
        stamp(c, "LA CHANCLA", W / 2, 360, 120, RED, lt - d * .55, rot=-6)
    # "ese ruido": sound rings
    if lt < d * .5:
        for i in range(3):
            ph = (lt * 1.4 + i / 3) % 1
            c.drawCircle(W / 2, 1600, 60 + ph * 420, paint(alpha(WHT, (1 - ph) * .5), stroke=8))


def s_run(c, lt, d, t):
    speed_lines(c, lt, hexc('ffffff'), n=30, dirx=1, speed=3600)
    bob = abs(math.sin(lt * 16)) * 40
    x = W / 2 + 40
    legs(c, x, 1340 - bob, .7, lt, run=1)
    mr_chakra(c, x, 1060 - bob, .62, t, expr='shock', tilt=8)
    for i in range(4):
        c.drawCircle(x - 340 - i * 120, 1700, 40 + i * 14, paint(alpha(hexc('c48a3a'), .5 - i * .1)))
    # chancla chasing, spinning
    cx = lerp(-260, 220, e_out(prog(lt, .1, d * .6))) + math.sin(lt * 5) * 30
    chancla(c, cx, 700 + math.sin(lt * 6) * 60, .55, rot=lt * 900, glow=1)
    for i in range(4):
        c.drawLine(cx - 120 - i * 60, 700 + (i - 1.5) * 30, cx - 260 - i * 60, 700 + (i - 1.5) * 30, paint(alpha(RED, .6), stroke=8))
    if lt > d * .45:
        stamp(c, "¡CORRE!", W / 2 + 120, 400, 150, RED, lt - d * .45, rot=8)


def s_end(c, lt, d, t):
    follow_card(c, lt, d, t, prompt="COMENTA", sub="¿CHANCLA O ZAPATILLA?")
    chancla(c, 150, 760, .45, rot=-25 + math.sin(t * 3) * 10)
    # slipper (zapatilla de casa)
    c.save(); c.translate(940, 760); c.rotate(20 + math.sin(t * 3 + 1) * 10)
    rrect(c, -80, -170, 160, 340, 80, hexc('8a5cd6')); rrect(c, -86, -60, 172, 150, 60, hexc('d9c2ff'))
    c.restore()


SCENES = [
    dict(fn=s_hook, bg='kitchen', enter='punch', shakes=[.05]),
    dict(fn=s_paso1, bg='living', enter='right'),
    dict(fn=s_paso2, bg='bath', enter='left'),
    dict(fn=s_paso3, bg='kitchen', enter='punch'),
    dict(fn=s_paso4, bg='kitchen', enter='up'),
    dict(fn=s_paso5, bg='living', enter='right'),
    dict(fn=s_chancla, bg='dark', enter='punch', shakes=[1.2], flash=False),
    dict(fn=s_run, bg='run', enter='spin', shakes=[.05]),
    dict(fn=s_end, bg='violet', enter='up', cap_y=1790),
]

if __name__ == '__main__':
    run('chakra-03-madre-platos', LINES, SCENES, bg, VIOLET, [GOLD, VIOLET_L, hexc('3dff8b')], (100, 65.0, 'synth', 3), cap_y=1760, tempo=1.1)
