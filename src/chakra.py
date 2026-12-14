"""Mr. Chakra: the channel's animated host (original vector character) + branding."""
from engine import *

SKIN, SKIN_D = hexc('c98a5e'), hexc('a86c45')
HAIR = hexc('1a1320')
HOOD, HOOD_D = hexc('ff7a1a'), hexc('d65a00')
VIOLET, VIOLET_L = hexc('a64dff'), hexc('e2b8ff')
GOLD = hexc('ffc83d')


def lotus(c, cx, cy, s, col):
    c.save(); c.translate(cx, cy); c.scale(s, s)
    for a in (-60, -30, 0, 30, 60):
        c.save(); c.rotate(a)
        p = skia.Path(); p.moveTo(0, 0); p.cubicTo(-22, -30, -14, -70, 0, -86); p.cubicTo(14, -70, 22, -30, 0, 0)
        c.drawPath(p, paint(col)); c.restore()
    c.restore()


def chakra_eye(c, x, y, r, t, power=1.0):
    pulse = .5 + .5 * math.sin(t * 5)
    c.drawCircle(x, y, r * (2.6 + .6 * pulse) * power, paint(alpha(VIOLET, .45 * power), blur=r * 1.4))
    c.drawCircle(x, y, r, paint(VIOLET))
    c.drawCircle(x, y, r * .5, paint(VIOLET_L))


def mr_chakra(c, x, y, s, t, expr='talk', talk=None, look=0.0, tilt=0.0, arm=None, power=1.0, glasses=True):
    """Bust of Mr. Chakra centred at (x, y) = middle of face. s = scale (1 => head ~300 px).
    expr: talk | smirk | shock | wink. talk: mouth open 0..1 (None = auto from voice)."""
    if talk is None:
        talk = voice_level(t)
    bob = math.sin(t * 2.2) * 6
    c.save(); c.translate(x, y + bob); c.scale(s, s); c.rotate(tilt)
    # aura
    c.drawCircle(0, 60, 330, paint(alpha(VIOLET, .18 * power), blur=60))
    # body / hoodie
    body = skia.Path(); body.moveTo(-300, 520); body.cubicTo(-300, 300, -200, 220, 0, 220); body.cubicTo(200, 220, 300, 300, 300, 520); body.close()
    c.drawPath(body, paint(HOOD, shader=lin(0, 220, 0, 520, [HOOD, HOOD_D])))
    hood = skia.Path(); hood.moveTo(-170, 250); hood.cubicTo(-120, 330, 120, 330, 170, 250); hood.lineTo(130, 230); hood.cubicTo(60, 280, -60, 280, -130, 230); hood.close()
    c.drawPath(hood, paint(HOOD_D))
    lotus(c, 0, 440, .9, alpha(skia.ColorWHITE, .9))
    c.drawLine(-60, 300, -70, 390, paint(hexc('ffffff'), stroke=8)); c.drawLine(60, 300, 70, 390, paint(hexc('ffffff'), stroke=8))
    # neck
    rrect(c, -55, 140, 110, 110, 30, SKIN_D)
    # arm gesture (pointing / thumbs) drawn before head so head overlaps
    if arm == 'point_up':
        c.drawLine(230, 420, 300, 140, paint(HOOD, stroke=90))
        c.save(); c.translate(305, 100); c.rotate(-28)
        rrect(c, -50, -40, 100, 90, 36, SKIN)          # fist
        rrect(c, -46, -150, 34, 130, 17, SKIN)         # index finger (left edge, pointing)
        c.drawOval(skia.Rect.MakeXYWH(30, -30, 40, 60), paint(SKIN_D))  # thumb
        for k in range(3): c.drawLine(-8 + k * 18, -36, -8 + k * 18, -10, paint(SKIN_D, stroke=5))
        c.restore()
    elif arm == 'point':
        c.drawLine(230, 420, 380, 320, paint(HOOD, stroke=90)); c.drawCircle(400, 305, 52, paint(SKIN)); rrect(c, 420, 285, 120, 32, 16, SKIN)
    elif arm == 'shrug':
        for sx in (-1, 1):
            c.drawLine(sx * 250, 430, sx * 360, 260, paint(HOOD, stroke=90)); c.drawCircle(sx * 370, 235, 55, paint(SKIN))
    # ears
    for sx in (-1, 1):
        c.drawOval(skia.Rect.MakeXYWH(sx * 150 - 30, -20, 60, 90), paint(SKIN_D))
    c.drawCircle(158, 60, 10, paint(GOLD))
    # head
    c.drawOval(skia.Rect.MakeXYWH(-160, -180, 320, 360), paint(SKIN, shader=rad(-40, -60, 300, [hexc('dba077'), SKIN])))
    # hair: top bun + fringe
    c.drawCircle(0, -230, 70, paint(HAIR))
    rrect(c, -40, -180, 80, 30, 10, GOLD)
    hair = skia.Path(); hair.moveTo(-165, 0); hair.cubicTo(-175, -150, -80, -205, 0, -200); hair.cubicTo(90, -205, 175, -150, 165, 0)
    hair.cubicTo(150, -80, 90, -120, 30, -110); hair.cubicTo(0, -80, -40, -130, -90, -110); hair.cubicTo(-130, -90, -150, -60, -165, 0); hair.close()
    c.drawPath(hair, paint(HAIR))
    # beard stubble / goatee
    g = skia.Path(); g.moveTo(-60, 125); g.cubicTo(-40, 185, 40, 185, 60, 125); g.cubicTo(30, 150, -30, 150, -60, 125); c.drawPath(g, paint(alpha(HAIR, .85)))
    for sx in (-1, 1): c.drawCircle(sx * 95, 70, 28, paint(alpha(hexc('ff6b6b'), .25), blur=10))
    # chakra third eye
    chakra_eye(c, 0, -62, 16, t, power)
    # eyes / glasses
    lx = look * 14
    blink = 1.0 if (t % 3.7) > .12 else .1
    if expr == 'shock':
        for sx in (-1, 1):
            c.drawCircle(sx * 62, 2, 42, paint(skia.ColorWHITE)); c.drawCircle(sx * 62 + lx, 2, 16, paint(HAIR))
        c.drawLine(-100, -60, -30, -50, paint(HAIR, stroke=12)); c.drawLine(100, -60, 30, -50, paint(HAIR, stroke=12))
    elif glasses:
        for sx in (-1, 1):
            rrect(c, sx * 62 - 52, -28, 104, 66, 26, hexc('101018'))
            c.drawLine(sx * 62 - 30, -14, sx * 62 - 8, -14, paint(alpha(VIOLET_L, .8), stroke=6))
        c.drawLine(-10, -2, 10, -2, paint(hexc('101018'), stroke=8))
        c.drawLine(-114, -6, -150, -16, paint(hexc('101018'), stroke=8)); c.drawLine(114, -6, 150, -16, paint(hexc('101018'), stroke=8))
        if expr == 'wink':
            c.drawLine(36, 6, 88, 6, paint(VIOLET_L, stroke=6))
        if expr in ('smirk',):
            c.drawLine(-100, -52, -30, -44, paint(HAIR, stroke=12)); c.drawLine(100, -64, 30, -48, paint(HAIR, stroke=12))
    else:
        for sx in (-1, 1):
            c.drawOval(skia.Rect.MakeXYWH(sx * 62 - 22 + lx, 2 - 22 * blink, 44, 44 * blink), paint(HAIR))
    # nose
    c.drawLine(0, 30, -10, 70, paint(SKIN_D, stroke=10)); c.drawLine(-10, 70, 8, 74, paint(SKIN_D, stroke=10))
    # mouth
    if expr == 'shock':
        c.drawOval(skia.Rect.MakeXYWH(-30, 100, 60, 70), paint(hexc('3a0d12')))
    elif expr == 'smirk' and talk < .15:
        p = skia.Path(); p.moveTo(-40, 120); p.cubicTo(0, 132, 30, 120, 50, 100); c.drawPath(p, paint(hexc('3a0d12'), stroke=10))
    else:
        o = clamp(talk) * 46 + 6
        m = skia.Path(); m.moveTo(-48, 112); m.cubicTo(-20, 112 + o * 1.3, 20, 112 + o * 1.3, 48, 112); m.cubicTo(20, 116, -20, 116, -48, 112); m.close()
        c.drawPath(m, paint(hexc('3a0d12')))
        if o > 18: c.drawRect(skia.Rect.MakeXYWH(-30, 113, 60, 10), paint(skia.ColorWHITE))
    c.restore()


def brand(c, t):
    """Top-right channel chip: mini Mr. Chakra head + name."""
    label = "MR. CHAKRA"
    tw = text_w(label, 32, weight=900)
    x1 = W - 40; x0 = x1 - tw - 150
    rrect(c, x0, 70, x1 - x0, 76, 38, skia.Color(0, 0, 0, 160))
    rrect(c, x0, 70, x1 - x0, 76, 38, alpha(VIOLET, .8), stroke=3)
    c.save(); c.translate(x0 + 50, 110); c.scale(.16, .16)
    c.drawOval(skia.Rect.MakeXYWH(-160, -180, 320, 360), paint(SKIN)); c.drawCircle(0, -230, 70, paint(HAIR))
    hair = skia.Path(); hair.moveTo(-165, 0); hair.cubicTo(-175, -150, -80, -205, 0, -200); hair.cubicTo(90, -205, 175, -150, 165, 0); hair.cubicTo(80, -120, -80, -120, -165, 0); hair.close()
    c.drawPath(hair, paint(HAIR))
    for sx in (-1, 1): rrect(c, sx * 62 - 52, -28, 104, 66, 26, hexc('101018'))
    chakra_eye(c, 0, -62, 18, t)
    c.restore()
    text(c, label, x1 - 30, 122, 32, skia.ColorWHITE, align='r', weight=900, shadow=False)


BRAND[0] = brand


def follow_card(c, lt, d, t, prompt="COMENTA", sub="Y SÍGUEME"):
    """End scene: Mr. Chakra big, pointing up at a follow button that gets 'pressed'."""
    k = e_back(prog(lt, 0, .45))
    mr_chakra(c, W / 2 - 60, 1080, 1.25 * k + .01, t, expr='talk', arm='point_up')
    bk = e_back(prog(lt, .3, .4))
    press = prog(lt, d - 1.0, .25)
    sc = bk * (1 - .12 * math.sin(math.pi * press))
    c.save(); c.translate(W / 2, 430); c.scale(sc, sc)
    rrect(c, -330, -90, 660, 180, 90, alpha(VIOLET, .6), blur=40)
    rrect(c, -330, -90, 660, 180, 90, VIOLET if press < 1 else hexc('2bd46b'))
    text(c, (prompt if press < 1 else "✓ SIGUIENDO") if press < 1 else "SIGUIENDO", 0, 30, 86, skia.ColorWHITE, shadow=False)
    c.restore()
    text(c, sub, W / 2, 610, 64, GOLD, stroke=10, stroke_col=skia.ColorBLACK)
