"""Mr. Chakra 01 — Avengers: Doomsday theories (original vector art, no film imagery)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chakra import *

GRN, GRN_D, NEON = hexc('1f6b3a'), hexc('0b2414'), hexc('3dff8b')
METAL, METAL_D = hexc('9aa3ad'), hexc('5b636c')
RED, BLU, WHT = hexc('ff3b3b'), hexc('4db8ff'), hexc('f2f5f7')

LINES = [
    ('d1-00', 'Robert Downey Jr. vuelve a Marvel. Pero esta vez, de malo.', ['downey', 'malo.']),
    ('d1-01', 'El Doctor Doom quiere entrar en todos los universos. Y tú no entras ni en uno.', ['entrar', 'universos.', 'uno.']),
    ('d1-02', 'Teoría uno. En toda la peli, nunca le veremos la cara.', ['teoría', 'nunca', 'cara.']),
    ('d1-03', 'Porque si se quita la máscara, todos verán a Tony Stark. Y eso lo rompe todo.', ['máscara,', 'tony', 'stark.', 'rompe']),
    ('d1-04', 'Teoría dos. Doom perdió a su mujer y a su hijo cuando su mundo chocó con otro.', ['teoría', 'mujer', 'hijo', 'chocó']),
    ('d1-05', 'Y en el tráiler, Steve Rogers tiene justo eso. A Peggy, y un hijo adolescente.', ['steve', 'peggy,', 'hijo']),
    ('d1-06', 'Por eso muchos creen que Doom se los va a llevar.', ['llevar.']),
    ('d1-07', 'Y la más oscura. Thor contra Doom, uno contra uno. Y Doom ni se despeina.', ['oscura.', 'thor', 'despeina.']),
    ('d1-08', 'Se estrena el 18 de diciembre. El mismo día que Dune 3.', ['18', 'mismo', 'dune']),
    ('d1-09', '¿Thor sobrevive? Comenta sí o no. Y sígueme, que lo siguiente es Dune.', ['thor', 'sí', 'no.', 'dune.']),
]


def bg(c, t, sc, lt):
    st = sc.get('bg', 'dark')
    if st == 'green':
        c.drawRect(skia.Rect.MakeWH(W, H), paint(GRN_D, shader=rad(W / 2, 700, 1300, [hexc('1c4a2a'), hexc('050d08')])))
        for i in range(7):
            a = t * .4 + i
            c.drawCircle(W / 2 + math.cos(a) * 420, 760 + math.sin(a * 1.3) * 520, 240, paint(alpha(NEON, .05), blur=80))
    elif st == 'space':
        c.drawRect(skia.Rect.MakeWH(W, H), paint(hexc('05060f')))
        rnd = random.Random(4)
        for i in range(120):
            x, y = rnd.uniform(0, W), rnd.uniform(0, H); tw = .4 + .6 * abs(math.sin(t * 2 + i))
            c.drawCircle(x, y, rnd.uniform(1, 3), paint(alpha(WHT, tw)))
    elif st == 'warm':
        c.drawRect(skia.Rect.MakeWH(W, H), paint(hexc('1a0f06'), shader=rad(W / 2, 800, 1100, [hexc('6b3d12'), hexc('140a04')])))
    elif st == 'storm':
        c.drawRect(skia.Rect.MakeWH(W, H), paint(hexc('070a14'), shader=lin(0, 0, W, 0, [hexc('0a1a3a'), hexc('060a10'), hexc('0c2a16')])))
    elif st == 'violet':
        c.drawRect(skia.Rect.MakeWH(W, H), paint(hexc('16102a'), shader=rad(W / 2, 900, 1200, [hexc('2c1a52'), hexc('0c0818')])))
        particles(c, t, VIOLET_L, n=30, rise=40)
    else:
        c.drawRect(skia.Rect.MakeWH(W, H), paint(hexc('0a0c0e')))


def iron_mask(c, x, y, s, rot=0, hood=True, glow=1.0, lift=0.0):
    """Generic armoured mask in a green hood (original drawing)."""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    if hood:
        h = skia.Path(); h.moveTo(-260, 420); h.cubicTo(-300, 40, -220, -300, 0, -320); h.cubicTo(220, -300, 300, 40, 260, 420); h.close()
        c.drawPath(h, paint(GRN, shader=lin(0, -320, 0, 420, [hexc('2a8a4c'), GRN_D])))
        c.drawPath(h, paint(alpha(skia.ColorBLACK, .4), stroke=10))
        # face hollow
        c.drawOval(skia.Rect.MakeXYWH(-175, -230, 350, 470), paint(hexc('050806')))
    c.save(); c.translate(0, -lift * 420)
    face = skia.Path(); face.moveTo(-150, -190); face.cubicTo(-150, -230, 150, -230, 150, -190); face.lineTo(155, 60)
    face.cubicTo(150, 170, 80, 230, 0, 235); face.cubicTo(-80, 230, -150, 170, -155, 60); face.close()
    c.drawPath(face, paint(METAL, shader=lin(-150, 0, 150, 0, [METAL_D, hexc('d3d9df'), METAL_D])))
    c.drawPath(face, paint(alpha(skia.ColorBLACK, .5), stroke=6))
    for sx in (-1, 1):
        eye = poly([(sx * 25, -40), (sx * 120, -55), (sx * 115, -20), (sx * 30, -10)])
        c.drawPath(eye, paint(hexc('050806')))
        c.drawPath(eye, paint(alpha(NEON, .7 * glow), blur=8))
    c.drawLine(0, -170, 0, 0, paint(METAL_D, stroke=8))
    for i in range(-3, 4):
        c.drawLine(i * 22, 130, i * 22, 190, paint(hexc('2a2f35'), stroke=10))
    c.drawLine(-110, 100, 110, 100, paint(METAL_D, stroke=8))
    c.restore()
    c.restore()


def bolt(c, x, y, s, col, rot=0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    p = poly([(30, -200), (-80, 20), (0, 20), (-40, 200), (90, -40), (10, -40), (60, -200)])
    c.drawPath(p, paint(alpha(col, .7), blur=30)); c.drawPath(p, paint(col))
    c.restore()


def person(c, x, y, s, col, kind='man', a=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    p = paint(alpha(col, a))
    hr = 62 if kind != 'teen' else 54
    c.drawCircle(0, -300, hr, p)
    if kind == 'woman':
        c.drawPath(poly([(-60, -230), (60, -230), (120, 60), (-120, 60)]), p)
        c.drawCircle(0, -330, 70, p)
    else:
        w = 95 if kind == 'man' else 75
        rrect(c, -w, -230, w * 2, 260, 50, col if a >= 1 else alpha(col, a))
    rrect(c, -60, 20, 50, 200, 20, alpha(col, a)); rrect(c, 10, 20, 50, 200, 20, alpha(col, a))
    c.restore()


def world(c, x, y, r, col, t, seed=0):
    c.drawCircle(x, y, r * 1.25, paint(alpha(col, .35), blur=r * .4))
    c.drawCircle(x, y, r, paint(col, shader=rad(x - r * .3, y - r * .3, r * 1.4, [WHT, col, alpha(skia.ColorBLACK, 1)], [0, .5, 1])))
    rnd = random.Random(seed)
    for i in range(3):
        c.drawCircle(x + rnd.uniform(-.5, .5) * r, y + rnd.uniform(-.5, .5) * r, r * rnd.uniform(.12, .25), paint(alpha(WHT, .25)))


# ---------------------------------------------------------------- scenes
def s_hook(c, lt, d, t):
    k = e_back(prog(lt, 0, .35))
    light_rays(c, W / 2, 640, 14, 1300, alpha(NEON, .18), t * .3)
    iron_mask(c, W / 2, 640, .95 * k + .01, rot=(1 - k) * 15)
    # "RDJ" -> "DE MALO"
    if lt < d * .45:
        g = int(lt * 20) % 3
        text(c, "ROBERT DOWNEY JR.", W / 2 + (g - 1) * 6, 1160, 74, WHT, stroke=10, stroke_col=skia.ColorBLACK)
        text(c, "VUELVE", W / 2, 1260, 90, NEON, stroke=10, stroke_col=skia.ColorBLACK)
    else:
        stamp(c, "DE MALO", W / 2, 1210, 150, RED, lt - d * .45, rot=-8)
    mr_chakra(c, 190, 1330, .42, t, expr='shock', look=.6)


def s_bait(c, lt, d, t):
    n = 9
    for i in range(n):
        a = i / n * 2 * math.pi + t * .4
        r = 330
        x, y = W / 2 + math.cos(a) * r, 620 + math.sin(a) * r * .8
        k = e_back(prog(lt, i * .07, .3))
        col = [NEON, BLU, VIOLET, GOLD, RED][i % 5]
        world(c, x, y, 70 * k + .1, col, t, seed=i)
        if lt > .4 + i * .12:
            text(c, "✓", x, y + 24, 70, WHT, shadow=False)
    iron_mask(c, W / 2, 620, .38, glow=1)
    cnt = min(99, int(prog(lt, .3, d * .45) * 99))
    rrect(c, 90, 1060, 420, 150, 30, alpha(GRN, .9))
    text(c, "DOOM", 300, 1115, 44, WHT, shadow=False); text(c, f"{cnt}", 300, 1190, 70, NEON, shadow=False)
    if lt > d * .55:
        k = e_back(prog(lt, d * .55, .3))
        c.save(); c.translate(780, 1135); c.scale(k, k)
        rrect(c, -210, -75, 420, 150, 30, alpha(RED, .9)); text(c, "TÚ", 0, -20, 44, WHT, shadow=False); text(c, "0", 0, 55, 70, WHT, shadow=False)
        c.restore()
        mr_chakra(c, 890, 1340, .4, t, expr='wink')


def theory_card(c, lt, num, col):
    k = e_back(prog(lt, 0, .35))
    c.save(); c.translate(W / 2, 330); c.scale(k, k); c.rotate(-4)
    rrect(c, -300, -90, 600, 180, 24, col)
    text(c, f"TEORÍA #{num}", 0, 32, 96, hexc('0a0c0e'), shadow=False)
    c.restore()


def s_theory1(c, lt, d, t):
    theory_card(c, lt, 1, NEON)
    # searchlight sweeping, never finds the face
    sx = W / 2 + math.sin(lt * 2.4) * 380
    c.drawCircle(sx, 900, 220, paint(alpha(hexc('fff7c2'), .18), blur=40))
    iron_mask(c, W / 2, 900, .8)
    k = e_back(prog(lt, d * .4, .35))
    c.save(); c.translate(W / 2, 880); c.scale(k, k)
    c.drawCircle(0, 0, 170, paint(alpha(RED, .85))); text(c, "?", 0, 70, 220, WHT, shadow=False)
    c.restore()
    text(c, "0 SEGUNDOS SIN MÁSCARA", W / 2, 1330, 58, WHT, stroke=8, stroke_col=skia.ColorBLACK)


def s_unmask(c, lt, d, t):
    lift = e_io(prog(lt, .2, d * .4))
    # silhouette underneath with goatee + glow
    c.save(); c.translate(W / 2, 800); c.scale(.8, .8)
    c.drawOval(skia.Rect.MakeXYWH(-150, -200, 300, 400), paint(hexc('1b1f24')))
    g = skia.Path(); g.moveTo(-60, 110); g.lineTo(60, 110); g.lineTo(40, 190); g.lineTo(-40, 190); g.close(); c.drawPath(g, paint(hexc('070809')))
    c.drawLine(-90, 90, 90, 90, paint(hexc('070809'), stroke=14))
    c.restore()
    c.drawCircle(W / 2, 800, 200 * lift, paint(alpha(GOLD, .25 * lift), blur=60))
    iron_mask(c, W / 2, 800, .8, hood=False, lift=lift)
    if lift > .7:
        g = int(lt * 24) % 4
        text(c, "¿TONY?", W / 2 + (g - 2) * 8, 1240, 140, GOLD, stroke=12, stroke_col=skia.ColorBLACK)
    if lt > d * .7:
        a = lt - d * .7
        rnd = random.Random(int(lt * 12))
        for i in range(10):
            y = rnd.uniform(0, H); c.drawRect(skia.Rect.MakeXYWH(0, y, W, rnd.uniform(4, 30)), paint(alpha(rnd.choice([RED, NEON, BLU]), .5)))
        stamp(c, "ERROR", W / 2, 420, 140, RED, a, rot=6)


def s_incursion(c, lt, d, t):
    theory_card(c, lt, 2, GOLD)
    k = e_io(prog(lt, .2, d * .5))
    x1 = lerp(-150, W / 2 - 130, k); x2 = lerp(W + 150, W / 2 + 130, k)
    if k < 1:
        world(c, x1, 900, 230, NEON, t, 1); world(c, x2, 900, 230, VIOLET, t, 2)
        # family silhouettes on the left world
        person(c, x1 - 40, 900, .35, alpha(WHT, .9), 'woman'); person(c, x1 + 60, 920, .26, alpha(WHT, .9), 'teen')
    else:
        a = lt - (.2 + d * .5)
        star_burst(c, W / 2, 900, 380 + a * 400, 14, alpha(GOLD, max(0, 1 - a)), rot=a)
        c.drawCircle(W / 2, 900, 260 + a * 600, paint(alpha(WHT, max(0, .8 - a)), blur=40))
        for i in range(14):
            ang = i / 14 * 6.28; r = 150 + a * 700
            c.drawCircle(W / 2 + math.cos(ang) * r, 900 + math.sin(ang) * r, 26, paint(alpha(NEON if i % 2 else VIOLET, max(0, 1 - a * .7))))
        text(c, "PERDIÓ A SU FAMILIA", W / 2, 1360, 64, WHT, stroke=8, stroke_col=skia.ColorBLACK)


def s_steve(c, lt, d, t):
    light_rays(c, W / 2, 500, 12, 1200, alpha(GOLD, .12), t * .2)
    labels = [("STEVE", 'man', 300, .95), ("PEGGY", 'woman', 560, .85), ("HIJO", 'teen', 800, .75)]
    for i, (lab, kind, x, s) in enumerate(labels):
        k = e_back(prog(lt, .15 + i * .25, .35))
        c.save(); c.translate(x, 1120); c.scale(k, k)
        person(c, 0, 0, s, hexc('f3c98b'), kind)
        rrect(c, -110, 260 * s, 220, 70, 35, hexc('0a0c0e')); text(c, lab, 0, 260 * s + 50, 44, GOLD, shadow=False)
        c.restore()
    if lt > d * .65:
        k = e_back(prog(lt, d * .65, .3))
        c.save(); c.translate(W / 2, 380); c.scale(k, k)
        text(c, "LO QUE DOOM PERDIÓ", 0, 0, 68, WHT, stroke=10, stroke_col=skia.ColorBLACK)
        c.restore()


def s_take(c, lt, d, t):
    shadow = e_io(prog(lt, 0, d * .6))
    for i, (kind, x, s) in enumerate([('man', 300, .95), ('woman', 560, .85), ('teen', 800, .75)]):
        if i == 0:
            person(c, x, 1150, s, hexc('f3c98b'), kind)
        else:
            pull = e_in(prog(lt, d * .55, .6))
            person(c, x + pull * 600, 1150 - pull * 900, s * (1 - pull * .6), hexc('f3c98b'), kind, a=1 - pull)
    c.save(); c.translate(0, lerp(-900, 0, shadow))
    c.drawCircle(W / 2, 300, 600, paint(alpha(skia.ColorBLACK, .7), blur=80))
    iron_mask(c, W / 2 + 120, 330, .6, glow=1.4)
    c.restore()
    for i in range(4):
        a = lt * 6 + i * 1.5
        c.drawCircle(560 + math.sin(a) * 200, 900 + math.cos(a * 1.3) * 150, 18, paint(alpha(NEON, .7), blur=6))


def s_versus(c, lt, d, t):
    c.save(); c.translate(0, 0)
    c.drawRect(skia.Rect.MakeXYWH(0, 0, W / 2, H), paint(alpha(BLU, .18)))
    c.drawRect(skia.Rect.MakeXYWH(W / 2, 0, W / 2, H), paint(alpha(NEON, .14)))
    c.restore()
    kL = e_back(prog(lt, 0, .3)); kR = e_back(prog(lt, .15, .3))
    bolt(c, lerp(-200, 280, kL), 760, 1.4, BLU, rot=8)
    iron_mask(c, lerp(W + 300, 800, kR), 760, .55)
    vk = e_back(prog(lt, .35, .3))
    c.save(); c.translate(W / 2, 760); c.scale(vk * 1.2, vk * 1.2); c.rotate(-8)
    text(c, "VS", 0, 50, 180, GOLD, stroke=14, stroke_col=skia.ColorBLACK); c.restore()
    text(c, "THOR", 280, 1080, 80, BLU, stroke=8, stroke_col=skia.ColorBLACK)
    text(c, "DOOM", 800, 1080, 80, NEON, stroke=8, stroke_col=skia.ColorBLACK)
    # damage bars: thor drains, doom stays full
    dk = prog(lt, d * .45, d * .4)
    for x, val, col in ((90, 1 - .85 * dk, BLU), (610, 1.0, NEON)):
        rrect(c, x, 1140, 380, 40, 20, hexc('222222')); rrect(c, x, 1140, 380 * val, 40, 20, col)
    if dk > .5:
        text(c, "0 DAÑO", 800, 1250, 56, WHT, stroke=8, stroke_col=skia.ColorBLACK)
    for i in range(3):
        at = .5 + i * .5
        if at < lt < at + .15:
            bolt(c, 540 + (i - 1) * 140, 760, .8, WHT, rot=-20 + i * 20)


def s_date(c, lt, d, t):
    k = e_back(prog(lt, 0, .35))
    c.save(); c.translate(W / 2, 560); c.scale(k, k); c.rotate(-3)
    rrect(c, -260, -240, 520, 480, 40, WHT); rrect(c, -260, -240, 520, 120, 40, RED); c.drawRect(skia.Rect.MakeXYWH(-260, -160, 520, 40), paint(RED))
    text(c, "DICIEMBRE", 0, -150, 56, WHT, shadow=False); text(c, "18", 0, 160, 280, hexc('111111'), shadow=False)
    c.restore()
    if lt > d * .45:
        s = e_io(prog(lt, d * .45, .5))
        # split: left green (doom) right sand (dune)
        c.drawRect(skia.Rect.MakeXYWH(0, 950, W / 2, 500), paint(alpha(GRN, s)))
        c.drawRect(skia.Rect.MakeXYWH(W / 2, 950, W / 2, 500), paint(alpha(hexc('d9a45b'), s)))
        dune = skia.Path(); dune.moveTo(W / 2, 1450); dune.cubicTo(700, 1200, 850, 1250, W, 1150); dune.lineTo(W, 1450); dune.close()
        c.drawPath(dune, paint(alpha(hexc('a8702e'), s)))
        iron_mask(c, W / 4, 1180, .3 * s + .01)
        text(c, "DUNE 3", W * .75, 1130, 70, alpha(hexc('2a1606'), s), shadow=False)
        stamp(c, "MISMO DÍA", W / 2, 1000, 90, GOLD, lt - d * .5, rot=-6)


def s_end(c, lt, d, t):
    follow_card(c, lt, d, t, prompt="¿SÍ O NO?", sub="COMENTA Y SÍGUEME")
    bolt(c, 140, 300, .5, BLU, rot=10)
    iron_mask(c, 950, 320, .22)


SCENES = [
    dict(fn=s_hook, bg='green', enter='punch', shakes=[.0]),
    dict(fn=s_bait, bg='space', enter='right'),
    dict(fn=s_theory1, bg='dark', enter='punch', shakes=[.05]),
    dict(fn=s_unmask, bg='dark', enter='up'),
    dict(fn=s_incursion, bg='space', enter='left'),
    dict(fn=s_steve, bg='warm', enter='punch'),
    dict(fn=s_take, bg='warm', enter='spin'),
    dict(fn=s_versus, bg='storm', enter='punch', shakes=[.4, .9]),
    dict(fn=s_date, bg='dark', enter='right', shakes=[.05]),
    dict(fn=s_end, bg='violet', enter='up', cap_y=780),
]

if __name__ == '__main__':
    run('chakra-01-doomsday', LINES, SCENES, bg, NEON, [NEON, GOLD, VIOLET_L], (128, 98.0, 'trap', 1), cap_y=1720)
