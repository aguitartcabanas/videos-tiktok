"""Mr. Chakra 04 — comedy sketch: tu abuela en Navidad cuando le dices que ya no puedes más (original vector art)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v3 import *  # chakra + engine + sketch helpers (bubble, legs, chancla...)

XRED, XGRN, CREAM = hexc('c8102e'), hexc('1f7a3a'), hexc('fff4e0')
GRAN_HAIR, GRAN_SKIN, CARDI = hexc('d9d9e0'), hexc('e8b48c'), hexc('7b3fa0')
LID = hexc('2b8cff')

LINES = [
    ('a1-00', 'Tu abuela en Navidad, cuando le dices que ya no puedes más.', ['abuela', 'navidad,', 'más.']),
    ('a1-01', 'Tú: abuela, estoy lleno. Ella: pero si no has comido nada, hijo.', ['lleno.', 'nada,']),
    ('a1-02', 'Y te pone otro plato. Más grande que el primero.', ['otro', 'plato.', 'grande']),
    ('a1-03', 'Le dices que estás a dieta. Te pone más turrón, por si acaso.', ['dieta.', 'turrón,']),
    ('a1-04', 'Te levantas de la mesa. Ella ya está calentando las sobras.', ['levantas', 'sobras.']),
    ('a1-05', 'Y cuando te vas: toma, un táper para el camino. Bro, son cuatro táperes.', ['táper', 'cuatro', 'táperes.']),
    ('a1-06', '¿Tu abuela cuántos táperes te da? Comenta. Y sígueme.', ['cuántos', 'táperes', 'comenta.']),
]


def bg4(c, t, sc, lt):
    st = sc.get('bg', 'xmas')
    if st != 'xmas':
        return bg(c, t, sc, lt)
    c.drawRect(skia.Rect.MakeWH(W, H), paint(XRED, shader=rad(W / 2, 600, 1400, [hexc('8a1424'), hexc('2a050b')])))
    # garland with twinkling lights
    g = skia.Path(); g.moveTo(-20, 170)
    for i in range(4):
        g.quadTo(i * 280 + 140, 300, i * 280 + 280, 170)
    c.drawPath(g, paint(XGRN, stroke=34))
    for i in range(14):
        x = i * 80 + 20; y = 170 + 120 * math.sin(math.pi * ((x % 280) / 280)) * .85
        on = .5 + .5 * math.sin(t * 4 + i * 1.7)
        col = [GOLD, hexc('3dff8b'), hexc('4db8ff'), hexc('ff5fa2')][i % 4]
        c.drawCircle(x, y + 22, 26, paint(alpha(col, .5 * on), blur=14)); c.drawCircle(x, y + 22, 12, paint(col))
    # table
    c.drawRect(skia.Rect.MakeXYWH(0, 1280, W, H - 1280), paint(CREAM))
    for x in range(0, W, 90):
        c.drawRect(skia.Rect.MakeXYWH(x, 1280, 45, H - 1280), paint(alpha(XRED, .12)))
    c.drawRect(skia.Rect.MakeXYWH(0, 1270, W, 26), paint(hexc('e6d3b0')))


def abuela(c, x, y, s, t, expr='sweet', arm=None, talk=0.0):
    """Abuela: grey curly bun, round glasses, purple cardigan, pearl necklace. (x, y) = face centre."""
    bob = math.sin(t * 2.4) * 5
    c.save(); c.translate(x, y + bob); c.scale(s, s)
    body = skia.Path(); body.moveTo(-250, 560); body.cubicTo(-250, 320, -170, 230, 0, 230); body.cubicTo(170, 230, 250, 320, 250, 560); body.close()
    c.drawPath(body, paint(CARDI))
    c.drawPath(poly([(-60, 240), (60, 240), (0, 400)]), paint(hexc('f2e6d8')))
    for i in range(5): c.drawCircle(0, 300 + i * 50, 9, paint(GOLD))
    for i in range(9):
        a = math.pi * (.15 + .7 * i / 8); c.drawCircle(math.cos(a) * 95, 215 + math.sin(a) * 60, 13, paint(hexc('fffaf0')))
    if arm == 'ladle':
        c.drawLine(190, 360, 330, 150, paint(CARDI, stroke=76)); c.drawCircle(340, 130, 44, paint(GRAN_SKIN))
        c.drawLine(340, 130, 420, -170, paint(hexc('b8bec4'), stroke=18))
        c.drawOval(skia.Rect.MakeXYWH(360, -250, 150, 100), paint(hexc('b8bec4')))
        c.drawOval(skia.Rect.MakeXYWH(372, -244, 126, 60), paint(hexc('c0632b')))
    elif arm == 'give':
        c.drawLine(190, 360, 360, 330, paint(CARDI, stroke=76)); c.drawCircle(380, 330, 44, paint(GRAN_SKIN))
    rrect(c, -45, 140, 90, 100, 28, hexc('cf9a74'))
    c.drawOval(skia.Rect.MakeXYWH(-150, -170, 300, 340), paint(GRAN_SKIN))
    for i in range(8):
        a = i / 8 * 6.28; c.drawCircle(math.cos(a) * 50, -235 + math.sin(a) * 36, 40, paint(GRAN_HAIR))
    for hx in (-150, -120, 120, 150):
        c.drawCircle(hx, -60 if abs(hx) == 150 else -120, 55, paint(GRAN_HAIR))
    fr = skia.Path(); fr.moveTo(-150, -30); fr.cubicTo(-150, -170, 150, -170, 150, -30); fr.cubicTo(80, -110, -80, -110, -150, -30); c.drawPath(fr, paint(GRAN_HAIR))
    for sx in (-1, 1): c.drawCircle(sx * 88, 70, 30, paint(alpha(hexc('ff6b8b'), .5), blur=8))
    # eyes behind round glasses
    for sx in (-1, 1):
        if expr == 'shock':
            c.drawCircle(sx * 58, 5, 26, paint(skia.ColorWHITE)); c.drawCircle(sx * 58, 7, 11, paint(hexc('2a1a10')))
        elif expr == 'evil':
            c.drawLine(sx * 58 - 22, 8, sx * 58 + 22, 0 if sx < 0 else 16, paint(hexc('2a1a10'), stroke=9))
        else:
            p = skia.Path(); p.moveTo(sx * 58 - 24, 12); p.quadTo(sx * 58, -12, sx * 58 + 24, 12); c.drawPath(p, paint(hexc('2a1a10'), stroke=9))
        c.drawCircle(sx * 58, 5, 44, paint(hexc('8a6a2a'), stroke=8))
    c.drawLine(-14, 5, 14, 5, paint(hexc('8a6a2a'), stroke=8))
    c.drawLine(0, 35, -8, 65, paint(hexc('c08860'), stroke=9))
    o = clamp(talk) * 34 + 8
    if expr == 'evil':
        p = skia.Path(); p.moveTo(-55, 100); p.cubicTo(-20, 140, 20, 140, 55, 100); c.drawPath(p, paint(hexc('6a1020'), stroke=10))
    else:
        m = skia.Path(); m.moveTo(-50, 100); m.cubicTo(-20, 100 + o * 1.4, 20, 100 + o * 1.4, 50, 100); m.close(); c.drawPath(m, paint(hexc('6a1020')))
    c.restore()


def food_plate(c, x, y, s, t, heap=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.drawOval(skia.Rect.MakeXYWH(-220, -40, 440, 90), paint(skia.ColorWHITE))
    c.drawOval(skia.Rect.MakeXYWH(-220, -40, 440, 90), paint(hexc('c8b89a'), stroke=6))
    rnd = random.Random(3)
    n = int(6 + 40 * heap)
    for i in range(n):
        lvl = i / max(n - 1, 1)
        w = 170 * (1 - lvl * .8)
        px = rnd.uniform(-w, w); py = -10 - lvl * 360 * heap + rnd.uniform(-10, 10)
        col = rnd.choice([hexc('c0632b'), hexc('e0a030'), hexc('7a8a2a'), hexc('a8322a'), hexc('f0e0b0')])
        c.drawCircle(px, py, rnd.uniform(22, 40), paint(col))
    c.restore()


def turron(c, x, y, s, rot=0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    rrect(c, -130, -55, 260, 110, 14, hexc('f3dca0'))
    for i in range(9):
        c.drawCircle(-105 + i * 26, -15 + (i % 3) * 18, 10, paint(hexc('b07a3a')))
    rrect(c, -130, -55, 260, 110, 14, hexc('8a5a20'), stroke=6)
    c.restore()


def taper(c, x, y, s, rot=0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    rrect(c, -150, -70, 300, 140, 26, alpha(hexc('eaf4ff'), .85))
    c.drawOval(skia.Rect.MakeXYWH(-110, -40, 220, 80), paint(hexc('c0632b')))
    rrect(c, -160, -95, 320, 45, 20, LID)
    c.restore()


def belly(c, x, y, s, k):
    c.drawCircle(x, y, 150 * s * k, paint(HOOD, shader=rad(x - 40, y - 40, 200 * s * k + 1, [hexc('ff9a4a'), HOOD_D])))
    lotus(c, x, y, .8 * s * k, alpha(skia.ColorWHITE, .9))


# ---------------------------------------------------------------- scenes
def s_hook(c, lt, d, t):
    if lt < .55:  # cold open: a ladle of stew swings at the camera
        k = e_in(lt / .55)
        c.drawRect(skia.Rect.MakeWH(W, H), paint(hexc('2a050b')))
        star_burst(c, W / 2, 900, 300 + 900 * k, 14, alpha(GOLD, .45), rot=lt * 3)
        c.save(); c.translate(W / 2, 900); c.scale(.5 + 3 * k, .5 + 3 * k); c.rotate(-20 + 40 * k)
        c.drawOval(skia.Rect.MakeXYWH(-120, -70, 240, 140), paint(hexc('b8bec4'))); c.drawOval(skia.Rect.MakeXYWH(-104, -64, 208, 80), paint(hexc('c0632b')))
        c.drawLine(100, -20, 300, -200, paint(hexc('b8bec4'), stroke=24)); c.restore()
        text(c, "¿MÁS?", W / 2, 380, 150, GOLD, stroke=14, stroke_col=hexc('111111'))
        return
    abuela(c, 640, 740, .78, t, expr='sweet', arm='ladle', talk=0)
    mr_chakra(c, 330, 1060, .62, t, expr='shock')
    food_plate(c, 330, 1400, .9, t, heap=.25)
    k = e_back(prog(lt, .6, .35))
    c.save(); c.translate(W / 2, 400); c.scale(k, k); c.rotate(-4)
    rrect(c, -380, -75, 760, 150, 26, GOLD); rrect(c, -380, -75, 760, 150, 26, hexc('111111'), stroke=8)
    text(c, "ABUELA EN NAVIDAD", 0, 26, 66, hexc('111111'), shadow=False)
    c.restore()


def s_lleno(c, lt, d, t):
    mr_chakra(c, 280, 1050, .6, t, expr='talk')
    belly(c, 280, 1330, .6, 1)
    abuela(c, 800, 1000, .72, t, expr='sweet', talk=voice_level(t) if lt > d * .45 else 0)
    bubble(c, 300, 640, "ESTOY LLENO", 66, k=e_back(prog(lt, .1, .3)), tail=(1, 1))
    if lt > d * .45:
        bubble(c, 700, 420, "¡SI NO HAS COMIDO NADA!", 50, col=hexc('ffd84a'), k=e_back(prog(lt, d * .45, .3)), tail=(1, 1))
    food_plate(c, 280, 1500, .7, t, heap=0)


def s_plato(c, lt, d, t):
    g = e_io(prog(lt, .2, d * .7))
    food_plate(c, W / 2, 1450, .8 + .5 * g, t, heap=.3 + .9 * g)
    mr_chakra(c, 230, 1080, .5, t, expr='shock')
    abuela(c, 800, 820, .6, t, expr='evil', arm='ladle')
    k = e_back(prog(lt, .3, .3))
    c.save(); c.translate(W / 2, 330); c.scale(k, k)
    text(c, f"PLATO {'2' if lt > .3 else '1'}", 0, 0, 120, WHT, stroke=12, stroke_col=hexc('111111'))
    c.restore()
    if lt > d * .55:
        stamp(c, "x2 MÁS GRANDE", W / 2, 520, 76, GOLD, lt - d * .55, rot=-6)


def s_dieta(c, lt, d, t):
    mr_chakra(c, 300, 1100, .6, t, expr='talk', arm='shrug')
    bubble(c, 320, 700, "ESTOY A DIETA", 64, k=e_back(prog(lt, .1, .3)), tail=(1, 1))
    n = int(clamp(prog(lt, d * .4, d * .5)) * 6)
    rnd = random.Random(9)
    for i in range(6):
        if i >= n: break
        land = 1420 - (i // 2) * 90
        fall = e_out(prog(lt, d * .4 + i * d * .08, .3))
        turron(c, 760 + (i % 2) * 90 + rnd.uniform(-20, 20), lerp(-200, land, fall), .9, rot=rnd.uniform(-10, 10))
    if n:
        text(c, f"+{n} TURRONES", 780, 560, 70, GOLD, stroke=10, stroke_col=hexc('111111'))


def microwave(c, x, y, s, t, on=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    rrect(c, -260, -170, 520, 340, 30, hexc('dfe3e6')); rrect(c, -230, -140, 330, 280, 20, hexc('1a1f24'))
    c.drawRect(skia.Rect.MakeXYWH(-230, -140, 330, 280), paint(alpha(hexc('ffc83d'), .35 * on)))
    c.save(); c.translate(-65, 60); c.rotate(t * 120 * on); c.drawOval(skia.Rect.MakeXYWH(-90, -30, 180, 60), paint(hexc('c0632b'))); c.restore()
    rrect(c, 130, -130, 110, 60, 10, hexc('111111')); text(c, f"{int(t * 7) % 60:02d}", 185, -84, 40, hexc('3dff8b'), shadow=False)
    c.restore()


def s_sobras(c, lt, d, t):
    k = e_out(prog(lt, 0, d * .5))
    x = lerp(260, 140, k)
    legs(c, x, 1290, .6, lt, run=.6)
    mr_chakra(c, x, 1050, .5, t, expr='smirk')
    microwave(c, 700, 820, 1.0, lt)
    abuela(c, 780, 1380, .55, t, expr='evil')
    if lt > d * .55:
        stamp(c, "SOBRAS: ON", 700, 480, 84, GOLD, lt - d * .55, rot=-5)


def s_taper(c, lt, d, t):
    abuela(c, 800, 820, .7, t, expr='sweet', arm='give')
    n = 1 + int(clamp(prog(lt, d * .3, d * .55)) * 3.999)
    mr_chakra(c, 300, 960, .55, t, expr='shock' if n >= 3 else 'talk')
    for i in range(n):
        drop = e_out(prog(lt, d * .3 + i * d * .14, .25)) if i else 1
        taper(c, 300 + (i % 2) * 20, lerp(500, 1460 - i * 120, drop), .9, rot=(i % 2) * 6 - 3)
    c.save(); c.translate(780, 1460); s = e_back(prog(lt, d * .3, .3)); c.scale(s, s)
    text(c, f"x{n}", 0, 0, 150, GOLD, stroke=14, stroke_col=hexc('111111')); c.restore()
    if n >= 4:
        stamp(c, "4 TÁPERES", W / 2, 360, 110, LID, lt - (d * .3 + d * .55), rot=-6)


def s_end(c, lt, d, t):
    follow_card(c, lt, d, t, prompt="COMENTA", sub="¿CUÁNTOS TÁPERES?")
    taper(c, 150, 760, .45, rot=-20 + math.sin(t * 3) * 8)
    taper(c, 930, 760, .45, rot=20 + math.sin(t * 3 + 1) * 8)


SCENES = [
    dict(fn=s_hook, bg='xmas', enter='punch', shakes=[.05]),
    dict(fn=s_lleno, bg='xmas', enter='right'),
    dict(fn=s_plato, bg='xmas', enter='punch', shakes=[.4]),
    dict(fn=s_dieta, bg='xmas', enter='left'),
    dict(fn=s_sobras, bg='kitchen', enter='up'),
    dict(fn=s_taper, bg='xmas', enter='right', shakes=[1.6]),
    dict(fn=s_end, bg='violet', enter='up', cap_y=1790),
]

if __name__ == '__main__':
    run('chakra-04-abuela-navidad', LINES, SCENES, bg4, GOLD, [GOLD, hexc('3dff8b'), VIOLET_L], (104, 69.3, 'synth', 5), cap_y=1760, tempo=1.1)
