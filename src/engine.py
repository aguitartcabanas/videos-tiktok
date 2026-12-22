"""Vertical motion-graphics engine for Mr. Chakra shorts (skia + ffmpeg)."""
import math, random, subprocess, wave, os, json
import numpy as np
import skia

W, H, FPS = 1080, 1920, 30
BRAND = [lambda c, t: None]
VENV = [None]  # voice loudness per frame, for lip sync
def voice_level(t):
    v = VENV[0]
    if v is None: return 0.0
    i = int(t * FPS)
    return float(v[i]) if 0 <= i < len(v) else 0.0


# ---------------------------------------------------------------- helpers
def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x

def lerp(a, b, t):
    return a + (b - a) * t

def prog(t, start, dur):
    return clamp((t - start) / dur) if dur > 0 else (1.0 if t >= start else 0.0)

def e_out(x):  # cubic out
    x = clamp(x); return 1 - (1 - x) ** 3

def e_in(x):
    x = clamp(x); return x ** 3

def e_io(x):
    x = clamp(x); return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2

def e_back(x, s=1.9):
    x = clamp(x); x -= 1; return x * x * ((s + 1) * x + s) + 1

def e_elastic(x):
    x = clamp(x)
    if x in (0, 1): return x
    return 2 ** (-10 * x) * math.sin((x * 10 - .75) * (2 * math.pi / 3)) + 1

def hexc(h, a=255):
    h = h.lstrip('#'); return skia.Color(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(a))

def alpha(col, a):
    return skia.ColorSetA(col, int(clamp(a) * skia.ColorGetA(col)))

_tf = {}
def tf(name, weight=900, italic=False):
    k = (name, weight, italic)
    if k not in _tf:
        _tf[k] = skia.Typeface(name, skia.FontStyle(weight, 5, skia.FontStyle.kItalic_Slant if italic else skia.FontStyle.kUpright_Slant))
    return _tf[k]

def font(size, name='Inter Display', weight=900, italic=False):
    f = skia.Font(tf(name, weight, italic), size)
    f.setEdging(skia.Font.Edging.kAntiAlias)
    return f

def paint(col, stroke=None, blur=None, shader=None):
    p = skia.Paint(AntiAlias=True, Color=col)
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(stroke)
        p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    if blur:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    if shader is not None:
        p.setShader(shader)
    return p

def text(c, s, x, y, size, col, align='c', name='Inter Display', weight=900, italic=False,
         stroke=None, stroke_col=None, glow=None, shadow=True, track=0):
    f = font(size, name, weight, italic)
    w = f.measureText(s) + track * max(len(s) - 1, 0)
    x0 = x - w / 2 if align == 'c' else x - w if align == 'r' else x
    def draw(p):
        if track:
            xx = x0
            for ch in s:
                c.drawString(ch, xx, y, f, p); xx += f.measureText(ch) + track
        else:
            c.drawString(s, x0, y, f, p)
    if shadow:
        sp = paint(skia.Color(0, 0, 0, 150), blur=size * .08)
        c.save(); c.translate(0, size * .06); draw(sp); c.restore()
    if glow:
        draw(paint(glow, blur=size * .18))
    if stroke:
        draw(paint(stroke_col or skia.ColorBLACK, stroke=stroke))
    draw(paint(col))
    return w

def text_w(s, size, name='Inter Display', weight=900, italic=False):
    return font(size, name, weight, italic).measureText(s)

def rrect(c, x, y, w, h, r, col, stroke=None, blur=None, shader=None):
    c.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r, paint(col, stroke, blur, shader))

def lin(x0, y0, x1, y1, cols, pos=None):
    return skia.GradientShader.MakeLinear([skia.Point(x0, y0), skia.Point(x1, y1)], cols, pos)

def rad(x, y, r, cols, pos=None):
    return skia.GradientShader.MakeRadial(skia.Point(x, y), r, cols, pos)

def poly(pts, close=True):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    if close: p.close()
    return p

# ---------------------------------------------------------------- shared props
def star_burst(c, cx, cy, r, n, col, rot=0, inner=.55):
    pts = []
    for i in range(n * 2):
        a = rot + i * math.pi / n
        rr = r if i % 2 == 0 else r * inner
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    c.drawPath(poly(pts), paint(col))

def light_rays(c, cx, cy, n, length, col, rot):
    for i in range(n):
        a = rot + i * 2 * math.pi / n
        w = .09
        pts = [(cx, cy), (cx + math.cos(a - w) * length, cy + math.sin(a - w) * length),
               (cx + math.cos(a + w) * length, cy + math.sin(a + w) * length)]
        c.drawPath(poly(pts), paint(col, shader=rad(cx, cy, length, [col, alpha(col, 0)])))

def speed_lines(c, t, col, n=26, seed=3, y0=0, y1=H, dirx=-1, speed=3200):
    rnd = random.Random(seed)
    for i in range(n):
        y = rnd.uniform(y0, y1); ln = rnd.uniform(200, 700); off = rnd.uniform(0, 3000)
        x = ((off + t * speed) % (W + 1600)) - 800
        if dirx < 0: x = W - x
        c.drawLine(x, y, x - dirx * ln, y, paint(alpha(col, rnd.uniform(.2, .7)), stroke=rnd.uniform(2, 7)))

def particles(c, t, col, n=40, seed=7, rise=60, size=(2, 6)):
    rnd = random.Random(seed)
    for i in range(n):
        x = rnd.uniform(0, W); y0 = rnd.uniform(0, H); sp = rnd.uniform(.5, 1.5)
        y = (y0 - t * rise * sp) % H
        r = rnd.uniform(*size)
        tw = .5 + .5 * math.sin(t * 3 + i)
        c.drawCircle(x + math.sin(t + i) * 12, y, r, paint(alpha(col, .25 + .5 * tw)))

def grid_floor(c, t, col, horizon=1100, speed=1.0):
    p = paint(alpha(col, .5), stroke=2)
    for i in range(-14, 15):
        c.drawLine(W / 2 + i * 40, horizon, W / 2 + i * 260, H + 200, p)
    for k in range(14):
        z = ((k + (t * speed) % 1) / 14)
        y = horizon + (H - horizon + 200) * z ** 2.2
        c.drawLine(0, y, W, y, paint(alpha(col, .15 + .6 * z), stroke=2))

# ----- cars: stylized vector silhouettes (original drawings, no real-car likeness)
CAR_SHAPES = {
    # body outline as fractions of (w, h), roof/glass outline, wheel x-positions
    'hyper': dict(body=[(0, .80), (0, .58), (.04, .50), (.10, .46), (.30, .44), (.42, .24), (.56, .17), (.70, .21), (.90, .46), (1, .54), (1, .80)],
                  glass=[(.43, .43), (.52, .25), (.66, .23), (.80, .43)], wheels=[.21, .8], wr=.19,
                  wing=[(-.02, .36), (.12, .36), (.12, .40), (.02, .40)]),
    'muscle': dict(body=[(0, .80), (0, .48), (.25, .42), (.33, .14), (.62, .14), (.72, .40), (1, .46), (1, .80)],
                   glass=[(.36, .40), (.40, .20), (.60, .20), (.67, .40)], wheels=[.19, .81], wr=.17),
    'pickup': dict(body=[(0, .80), (0, .40), (.06, .38), (.20, .36), (.26, .06), (.50, .06), (.55, .36), (1, .36), (1, .80)],
                   glass=[(.29, .34), (.31, .12), (.47, .12), (.51, .34)], wheels=[.2, .8], wr=.2),
    'sedan': dict(body=[(0, .80), (0, .46), (.20, .40), (.30, .12), (.66, .12), (.78, .40), (1, .46), (1, .80)],
                  glass=[(.33, .38), (.37, .18), (.63, .18), (.72, .38)], wheels=[.2, .8], wr=.16),
    'coupe': dict(body=[(0, .78), (0, .50), (.22, .42), (.36, .14), (.60, .12), (.80, .40), (1, .48), (1, .78)],
                  glass=[(.39, .40), (.43, .19), (.59, .18), (.73, .40)], wheels=[.19, .8], wr=.16),
}

def car(c, kind, x, y, w, col, t=0, spin=0, glow=None, accent=None, flip=False):
    """Draw a car with its left-bottom at (x, y-...). x,y = center bottom."""
    s = CAR_SHAPES[kind]; h = w * .42
    c.save(); c.translate(x, y - h)
    if flip:
        c.scale(-1, 1)
    c.translate(-w / 2, 0)
    # shadow
    c.drawOval(skia.Rect.MakeXYWH(-w * .02, h * .74, w * 1.04, h * .16), paint(skia.Color(0, 0, 0, 140), blur=14))
    body = poly([(px * w, py * h) for px, py in s['body']])
    if glow:
        c.drawPath(body, paint(glow, blur=40))
    c.drawPath(body, paint(col, shader=lin(0, 0, 0, h, [col, skia.Color(0, 0, 0, 255)], [0.45, 1.3])))
    c.drawPath(body, paint(col, shader=lin(0, 0, 0, h * .8, [alpha(skia.ColorWHITE, .45), alpha(skia.ColorWHITE, 0)], [0, .5])))
    if 'wing' in s:
        c.drawPath(poly([(px * w, py * h) for px, py in s['wing']]), paint(skia.Color(15, 15, 20)))
        c.drawLine(w * .06, h * .40, w * .08, h * .47, paint(skia.Color(15, 15, 20), stroke=w * .012))
    c.drawPath(poly([(px * w, py * h) for px, py in s['glass']]), paint(skia.Color(20, 26, 40, 235)))
    c.drawPath(poly([(px * w, py * h) for px, py in s['glass']]), paint(alpha(skia.ColorWHITE, .25), stroke=3))
    # accent stripe
    if accent:
        c.drawRect(skia.Rect.MakeXYWH(w * .05, h * .58, w * .9, h * .05), paint(accent))
    # lights
    c.drawRoundRect(skia.Rect.MakeXYWH(w * .955, h * .5, w * .045, h * .07), 4, 4, paint(skia.Color(255, 250, 220)))
    c.drawCircle(w * 1.0, h * .54, w * .06, paint(skia.Color(255, 240, 200, 90), blur=20))
    c.drawRoundRect(skia.Rect.MakeXYWH(0, h * .5, w * .03, h * .07), 4, 4, paint(skia.Color(255, 40, 60)))
    # wheels
    for wx in s['wheels']:
        r = s['wr'] * w * .5 * 1.0
        cx, cy = wx * w, h * .8
        c.drawCircle(cx, cy, r * 1.12, paint(skia.Color(10, 10, 14)))
        c.drawCircle(cx, cy, r, paint(skia.Color(25, 25, 30)))
        c.drawCircle(cx, cy, r * .62, paint(skia.Color(170, 175, 185)))
        for k in range(5):
            a = spin + k * 2 * math.pi / 5
            c.drawLine(cx, cy, cx + math.cos(a) * r * .6, cy + math.sin(a) * r * .6, paint(skia.Color(60, 60, 70), stroke=r * .14))
        c.drawCircle(cx, cy, r * .15, paint(skia.Color(230, 230, 235)))
    c.restore()

# ----- phone mockup
def phone(c, cx, cy, w, h, screen_col, draw_screen=None):
    rrect(c, cx - w / 2 - 6, cy - h / 2 - 6, w + 12, h + 12, 70, skia.Color(0, 0, 0, 160), blur=30)
    rrect(c, cx - w / 2, cy - h / 2, w, h, 64, skia.Color(28, 28, 34))
    rrect(c, cx - w / 2 + 16, cy - h / 2 + 16, w - 32, h - 32, 50, screen_col)
    c.save()
    c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(cx - w / 2 + 16, cy - h / 2 + 16, w - 32, h - 32), 50, 50), True)
    if draw_screen: draw_screen(cx - w / 2 + 16, cy - h / 2 + 16, w - 32, h - 32)
    c.restore()
    rrect(c, cx - 70, cy - h / 2 + 34, 140, 34, 17, skia.Color(0, 0, 0))

# ----- icons
def toilet_tag(c, cx, cy, s, col, reveal=1.0):
    """Graffiti stamp: toilet with a crossed-out circle (No Flusher)."""
    c.save(); c.translate(cx, cy); c.scale(s, s)
    p = paint(col, stroke=14)
    segs = []
    # bowl
    path = skia.Path(); path.moveTo(-70, -10); path.lineTo(70, -10); path.cubicTo(70, 60, 20, 80, 0, 80); path.cubicTo(-20, 80, -70, 60, -70, -10)
    tank = skia.Path(); tank.addRoundRect(skia.Rect.MakeXYWH(-80, -95, 60, 85), 10, 10)
    base = poly([(-25, 80), (25, 80), (35, 115), (-35, 115)], True)
    ring = skia.Path(); ring.addCircle(0, 0, 150)
    slash = poly([(-106, -106), (106, 106)], False)
    for i, pa in enumerate([tank, path, base, ring, slash]):
        k = clamp(reveal * 5 - i)
        if k <= 0: continue
        if k < 1:
            pm = skia.PathMeasure(pa, False); L = pm.getLength(); dst = skia.Path()
            pm.getSegment(0, L * k, dst, True); c.drawPath(dst, p)
        else:
            c.drawPath(pa, p)
    c.restore()

def pin(c, x, y, s, col, label=None, lcol=skia.ColorWHITE):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.drawOval(skia.Rect.MakeXYWH(-22, -6, 44, 12), paint(skia.Color(0, 0, 0, 120), blur=4))
    p = skia.Path(); p.moveTo(0, 0); p.cubicTo(-10, -30, -38, -50, -38, -80); p.cubicTo(-38, -102, -20, -118, 0, -118)
    p.cubicTo(20, -118, 38, -102, 38, -80); p.cubicTo(38, -50, 10, -30, 0, 0); p.close()
    c.drawPath(p, paint(col)); c.drawCircle(0, -80, 15, paint(skia.ColorWHITE))
    c.restore()
    if label:
        text(c, label, x, y - 135 * s, 40 * s, lcol, weight=800)

def lock_icon(c, cx, cy, s, col, open_=0.0):
    c.save(); c.translate(cx, cy); c.scale(s, s)
    sh = skia.Path(); sh.addArc(skia.Rect.MakeXYWH(-45, -110 - 40 * open_, 90, 100), 180, 180)
    sh.lineTo(45, -60 - 40 * open_)
    sh2 = skia.Path(); sh2.moveTo(-45, -60 - 40 * open_ * 0); sh2.lineTo(-45, -60)
    c.drawPath(sh, paint(col, stroke=18)); c.drawLine(-45, -62, -45, -60 - 0, paint(col, stroke=18))
    rrect(c, -70, -60, 140, 120, 20, col)
    c.drawCircle(0, -5, 14, paint(skia.Color(0, 0, 0, 200))); c.drawRect(skia.Rect.MakeXYWH(-5, -5, 10, 34), paint(skia.Color(0, 0, 0, 200)))
    c.restore()

def x_mark(c, cx, cy, s, col, k=1.0):
    p = paint(col, stroke=s * .22)
    a = clamp(k * 2); b = clamp(k * 2 - 1)
    c.drawLine(cx - s, cy - s, cx - s + 2 * s * a, cy - s + 2 * s * a, p)
    if b > 0: c.drawLine(cx + s, cy - s, cx + s - 2 * s * b, cy - s + 2 * s * b, p)

def check_mark(c, cx, cy, s, col, k=1.0):
    pa = poly([(cx - s, cy), (cx - s * .3, cy + s * .7), (cx + s, cy - s * .7)], False)
    pm = skia.PathMeasure(pa, False); L = pm.getLength(); d = skia.Path(); pm.getSegment(0, L * clamp(k), d, True)
    c.drawPath(d, paint(col, stroke=s * .28))

def stamp(c, s, cx, cy, size, col, t, rot=-12):
    """Rubber stamp slam: scale from 2.4 -> 1 in 0.18 s."""
    if t < 0: return
    k = e_out(t / .18); sc = lerp(2.4, 1, k)
    c.save(); c.translate(cx, cy); c.rotate(rot); c.scale(sc, sc)
    w = text_w(s, size) + size * .7; h = size * 1.25
    a = clamp(t / .1)
    rrect(c, -w / 2, -h / 2, w, h, 16, alpha(col, a), stroke=size * .1)
    text(c, s, 0, size * .36, size, alpha(col, a), shadow=False)
    c.restore()

def guard(c, x, y, s, col, fall=0.0):
    c.save(); c.translate(x, y); c.rotate(fall * 88); c.scale(s, s)
    c.drawCircle(0, -230, 38, paint(col))
    c.drawRoundRect(skia.Rect.MakeXYWH(-55, -185, 110, 120, ), 30, 30, paint(col))
    c.drawRect(skia.Rect.MakeXYWH(-45, -70, 38, 75), paint(col)); c.drawRect(skia.Rect.MakeXYWH(7, -70, 38, 75), paint(col))
    c.drawRect(skia.Rect.MakeXYWH(-40, -250, 80, 14), paint(skia.Color(20, 20, 20)))  # cap brim/visor
    c.restore()

# ---------------------------------------------------------------- captions
class Caption:
    """Word-pop captions: each word timed by its length inside the line."""
    def __init__(self, txt, start, dur, accent, size=86, y=1500, keywords=()):
        self.words = txt.split(); self.start = start; self.dur = dur
        self.accent = accent; self.size = size; self.y = y
        self.keys = {k.lower().strip('.,!?:¿¡"') for k in keywords}
        L = sum(len(w) + 2 for w in self.words); acc = 0; self.times = []
        for w in self.words:
            self.times.append(start + dur * .92 * acc / L); acc += len(w) + 2
        # chunk into groups of <= 3 words or ~16 chars
        self.groups = []; cur = []
        for i, w in enumerate(self.words):
            cur.append(i)
            if len(cur) >= 3 or sum(len(self.words[j]) for j in cur) > 13 or w[-1] in '.,?!:':
                self.groups.append(cur); cur = []
        if cur: self.groups.append(cur)

    def draw(self, c, t):
        if t < self.start or t > self.start + self.dur + .05: return
        gi = 0
        for k, g in enumerate(self.groups):
            if t >= self.times[g[0]]: gi = k
        g = self.groups[gi]
        words = [self.words[i] for i in g]
        sz = self.size
        def lw(sz):
            return sum(text_w(self.words[i].upper(), sz) * (1.12 if self.words[i].lower().strip('.,!?:¿¡"') in self.keys else 1) for i in g) + text_w(' ', sz) * 1.7 * (len(g) - 1)
        while lw(sz) > W - 120: sz -= 4
        x = W / 2 - lw(sz) / 2
        for i, wi in zip(g, words):
            ws = wi.upper()
            age = t - self.times[i]
            key = wi.lower().strip('.,!?:¿¡"') in self.keys
            ww = text_w(ws, sz) * (1.12 if key else 1) + text_w(' ', sz) * 1.7
            if age >= 0:
                k = e_back(age / .14)
                col = self.accent if key else skia.ColorWHITE
                c.save(); cx = x + text_w(ws, sz) * (1.12 if key else 1) / 2
                c.translate(cx, self.y); sc = lerp(.4, 1, k) * (1.12 if key else 1); c.scale(sc, sc)
                c.rotate((1 - k) * -8)
                text(c, ws, 0, 0, sz, col, stroke=14, stroke_col=skia.Color(0, 0, 0), shadow=True)
                c.restore()
            x += ww

# ---------------------------------------------------------------- audio
def wav_dur(path):
    with wave.open(path) as w:
        return w.getnframes() / w.getframerate()

SR = 48000
def _env(n, a, d):
    e = np.ones(n); ai = int(a * SR); e[:ai] = np.linspace(0, 1, ai) if ai else 1
    e *= np.exp(-np.arange(n) / (d * SR)); return e

def sfx_whoosh(dur=.35, seed=0):
    rnd = np.random.default_rng(seed); n = int(dur * SR)
    x = rnd.standard_normal(n)
    # sweeping band via cumulative sum smoothing
    k = np.linspace(0, 1, n); env = np.sin(np.pi * k) ** 2
    y = np.convolve(x, np.ones(18) / 18, 'same') - np.convolve(x, np.ones(90) / 90, 'same')
    return (y * env * .9).astype(np.float32)

def sfx_impact(dur=.6, f=55):
    n = int(dur * SR); t = np.arange(n) / SR
    fr = f * (1 + 2.5 * np.exp(-t * 30))
    y = np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 6)
    y += np.random.default_rng(1).standard_normal(n) * np.exp(-t * 40) * .4
    return (y * .9).astype(np.float32)

def sfx_tick(f=1800, dur=.05):
    n = int(dur * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * t) * np.exp(-t * 90) * .5).astype(np.float32)

def sfx_riser(dur=1.0):
    n = int(dur * SR); t = np.arange(n) / SR
    fr = 200 + 1400 * (t / dur) ** 2
    y = np.sin(2 * np.pi * np.cumsum(fr) / SR) * (t / dur) ** 2 * .35
    y += np.random.default_rng(2).standard_normal(n) * (t / dur) ** 3 * .15
    return y.astype(np.float32)

def music_bed(dur, bpm, key_hz, style, seed=0):
    """Procedural beat. style: 'synth' (80s drive) or 'trap' (808 + hats)."""
    n = int(dur * SR); out = np.zeros(n, np.float32); beat = 60 / bpm
    rnd = np.random.default_rng(seed)
    def add(sig, at):
        i = int(at * SR)
        if i >= n: return
        m = min(len(sig), n - i); out[i:i + m] += sig[:m]
    kick = sfx_impact(.35, 48) * .9
    t8 = np.arange(int(.08 * SR)) / SR
    hat = (rnd.standard_normal(len(t8)) * np.exp(-t8 * 60) * .18).astype(np.float32)
    hat = hat - np.convolve(hat, np.ones(6) / 6, 'same')
    tsn = np.arange(int(.25 * SR)) / SR
    snare = ((rnd.standard_normal(len(tsn)) * .5 + np.sin(2 * np.pi * 190 * tsn)) * np.exp(-tsn * 18) * .35).astype(np.float32)
    prog_ = [0, 0, -4, -2] if style == 'synth' else [0, -2, -4, -5]
    nb = int(dur / beat) + 1
    for b in range(nb):
        tb = b * beat; bar = b // 4; root = key_hz * 2 ** (prog_[bar % 4] / 12)
        if style == 'synth':
            add(kick, tb)
            if b % 2 == 1: add(snare, tb)
            for h in range(2): add(hat, tb + h * beat / 2)
            for h in range(4):  # 16th bass
                tt = np.arange(int(beat / 4 * SR)) / SR
                f = root / 2 * (2 if h % 2 else 1)
                saw = (2 * ((tt * f) % 1) - 1) * np.exp(-tt * 9) * .22
                add(saw.astype(np.float32), tb + h * beat / 4)
        else:
            if b % 4 in (0,) or (b % 8 == 6): add(kick, tb)
            if b % 4 == 2: add(snare, tb)
            for h in range(4 if b % 8 != 7 else 6): add(hat * .8, tb + h * beat / (4 if b % 8 != 7 else 6))
            if b % 4 == 0:
                tt = np.arange(int(beat * 2 * SR)) / SR
                sub = np.sin(2 * np.pi * root / 2 * tt) * np.exp(-tt * 1.4) * .5
                add(np.tanh(sub * 2).astype(np.float32) * .5, tb)
        if b % 8 == 0:  # pad chord
            tt = np.arange(int(beat * 8 * SR)) / SR
            pad = sum(np.sin(2 * np.pi * root * r * tt + rnd.uniform(0, 6)) for r in (1, 1.26, 1.5, 2.0))
            pad *= np.minimum(1, tt / .6) * np.minimum(1, (beat * 8 - tt) / .6) * .035
            add(pad.astype(np.float32), tb)
    return out

def read_wav(path):

    with wave.open(path) as w:
        sr = w.getframerate(); ch = w.getnchannels(); sw = w.getsampwidth()
        raw = w.readframes(w.getnframes())
    dt = {2: np.int16, 4: np.int32}[sw]
    a = np.frombuffer(raw, dt).astype(np.float32) / np.iinfo(dt).max
    if ch > 1: a = a.reshape(-1, ch).mean(1)
    if sr != SR:
        from scipy.signal import resample_poly
        g = math.gcd(sr, SR); a = resample_poly(a, SR // g, sr // g).astype(np.float32)
    return a

# ---------------------------------------------------------------- renderer
class Video:
    def __init__(self, name, bg_fn, scenes, accent, outdir):
        self.name = name; self.bg = bg_fn; self.scenes = scenes; self.accent = accent
        self.outdir = outdir

    def render(self, total, captions, sfx_events, voice_events, music, preview_frames=None, fps=FPS):
        os.makedirs(self.outdir, exist_ok=True); self.total = total
        surf = skia.Surface(W, H); c = surf.getCanvas()
        vid_tmp = f'/tmp/{self.name}-video.mp4'
        frames = range(int(total * fps)) if preview_frames is None else preview_frames
        if preview_frames is not None:
            for fi in frames:
                self.frame(c, fi / fps, captions)
                surf.makeImageSnapshot().save(f'{self.outdir}/frame-{fi:05d}.png', skia.kPNG)
            return
        ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', ('rgba' if surf.imageInfo().colorType() == skia.kRGBA_8888_ColorType else 'bgra'), '-s', f'{W}x{H}', '-r', str(fps),
                               '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', vid_tmp], stdin=subprocess.PIPE)
        for fi in frames:
            self.frame(c, fi / fps, captions)
            ff.stdin.write(surf.makeImageSnapshot().tobytes())
        ff.stdin.close(); ff.wait()
        # audio mix
        n = int(total * SR) + SR; mix = np.zeros(n, np.float32)
        def add(sig, at, g=1.0):
            i = int(at * SR); m = min(len(sig), n - i)
            if m > 0: mix[i:i + m] += sig[:m] * g
        voice = np.zeros(n, np.float32)
        for path, at in voice_events:
            if not os.path.exists(path): continue
            v = read_wav(path); v = v / (np.abs(v).max() + 1e-6) * .9
            i = int(at * SR); m = min(len(v), n - i); voice[i:i + m] += v[:m]
        # sidechain duck music under voice
        envv = np.convolve(np.abs(voice), np.ones(2400) / 2400, 'same')
        duck = 1 - .6 * np.clip(envv * 8, 0, 1)
        m = music[:n] if len(music) >= n else np.pad(music, (0, n - len(music)))
        fade = np.ones(n); fo = int(1.2 * SR); end = int(total * SR); fade[end - fo:end] = np.linspace(1, 0, fo); fade[end:] = 0
        mix += m * duck * .55 * fade
        for sig, at, g in sfx_events: add(sig, at, g)
        mix += voice
        mix = np.tanh(mix * 1.1) * .92
        mix = mix[:end]
        aud_tmp = f'/tmp/{self.name}-audio.wav'
        with wave.open(aud_tmp, 'wb') as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((mix * 32767).astype(np.int16).tobytes())
        out = f'{self.outdir}/{self.name}.mp4'
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', vid_tmp, '-i', aud_tmp, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
                        '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', '-shortest', out], check=True)
        return out

    def frame(self, c, t, captions):
        c.clear(skia.ColorBLACK)
        # find scene
        cur = None
        for sc in self.scenes:
            if sc['start'] <= t < sc['start'] + sc['dur']: cur = sc
        if cur is None: cur = self.scenes[-1]
        lt = t - cur['start']
        c.save()
        # entrance transition: punch-in + directional slide, varies per scene
        k = e_out(lt / .28)
        mode = cur.get('enter', 'punch')
        if mode == 'punch':
            s = lerp(1.25, 1, k); c.translate(W / 2, H / 2); c.scale(s, s); c.translate(-W / 2, -H / 2)
        elif mode in ('left', 'right'):
            c.translate((1 - k) * (W if mode == 'right' else -W) * .9, 0)
        elif mode == 'up':
            c.translate(0, (1 - k) * H * .6)
        elif mode == 'spin':
            c.translate(W / 2, H / 2); c.rotate((1 - k) * -14); s = lerp(.6, 1, k); c.scale(s, s); c.translate(-W / 2, -H / 2)
        # camera shake events
        sh = 0
        for st in cur.get('shakes', []):
            a = lt - st
            if 0 <= a < .35: sh = max(sh, (1 - a / .35) * 26)
        if sh:
            c.translate(math.sin(t * 91) * sh, math.cos(t * 77) * sh)
        self.bg(c, t, cur, lt)
        cur['fn'](c, lt, cur['dur'], t)
        c.restore()
        # white flash at cut
        if lt < .12 and cur.get('flash', True) and cur['start'] > 0:
            c.drawRect(skia.Rect.MakeWH(W, H), paint(skia.Color(255, 255, 255, int(200 * (1 - lt / .12)))))
        # wipe bar
        if lt < .3 and mode in ('left', 'right'):
            x = lerp(-300, W + 300, lt / .3) if mode == 'left' else lerp(W + 300, -300, lt / .3)
            c.save(); c.translate(x, H / 2); c.rotate(12)
            c.drawRect(skia.Rect.MakeXYWH(-90, -H, 180, H * 2), paint(self.accent)); c.restore()
        for cap in captions: cap.draw(c, t)
        BRAND[0](c, t)
        # vignette + grain-ish scanline
        c.drawRect(skia.Rect.MakeWH(W, H), paint(skia.ColorBLACK, shader=rad(W / 2, H / 2, H * .75, [alpha(skia.ColorBLACK, 0), alpha(skia.ColorBLACK, .55)], [.55, 1])))
        # progress bar (retention)
        c.drawRect(skia.Rect.MakeXYWH(0, H - 14, W * t / self.total, 14), paint(self.accent))

# ---------------------------------------------------------------- generic builder
def make(name, lines, scenes, bg_fn, accent, cap_cols, music_args, voice_dir, extra=None, sfx_fn=None,
         cap_y=1600, cap_size=84, preview=False, outdir=None, button=None, whoosh=False, tempo=1.0):
    """lines: [(id, text, keywords)], scenes: [dict(fn=, bg=, enter=, shakes=[...], **kw)]"""
    outdir = outdir or os.environ.get('OUTDIR', '/mnt/project-files/mr-chakra')
    out = '/tmp/prev-' + name if preview else f'{outdir}/{name}'
    extra = extra or {}
    t = 0.0; scs = []; caps = []; sfx = []; voice = []
    tempo = float(os.environ.get('TEMPO', tempo))
    for i, ((lid, txt, keys), sc) in enumerate(zip(lines, scenes)):
        p = os.path.join(voice_dir, lid + '.wav') if voice_dir else ''
        if p and os.path.exists(p) and abs(tempo - 1) > 1e-3:  # speed the voice up (retention), pitch kept
            q = f'/tmp/{name}-{lid}-t{tempo:.2f}.wav'
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', p, '-filter:a', f'atempo={tempo}', '-ar', str(SR), '-ac', '1', q], check=True)
            p = q
        vd = wav_dur(p) if p and os.path.exists(p) else len(txt.split()) / 2.7
        lead = .12; dur = lead + vd + .22 + extra.get(lid, 0)
        sc = dict(sc); sc.update(start=t, dur=dur, vd=vd, idx=i)
        scs.append(sc)
        caps.append(Caption(txt, t + lead, vd, cap_cols[i % len(cap_cols)], keywords=keys, y=sc.get('cap_y', cap_y), size=cap_size))
        voice.append((p, t + lead))
        if whoosh: sfx.append((sfx_whoosh(.35, i + hash(name) % 50), max(0, t - .15), .5))  # off by default (Albert)
        for st in sc.get('shakes', []):
            sfx.append((sfx_impact(.5, 55 + 10 * (i % 3)), t + st, .7))
        t += dur
    if sfx_fn: sfx += sfx_fn(scs)
    total = t
    env = np.zeros(int(total * FPS) + 2, np.float32)
    for p, at in voice:
        if p and os.path.exists(p):
            a = read_wav(p); a = a / (np.abs(a).max() + 1e-6)
            hop = SR // FPS
            for k in range(len(a) // hop):
                fi = int(at * FPS) + k
                if fi < len(env): env[fi] = max(env[fi], float(np.sqrt(np.mean(a[k * hop:(k + 1) * hop] ** 2))) * 3)
        else:
            pass
    VENV[0] = np.clip(env, 0, 1)
    music = music_bed(total + 1, *music_args)
    v = Video(name, bg_fn, scs, accent, out); v.total = total
    if preview:
        frames = [int((s['start'] + s['dur'] * f) * FPS) for s in scs for f in (.2, .8)]
        v.render(total, caps, sfx, voice, music, preview_frames=frames)
        fs = sorted(f for f in os.listdir(out) if f.startswith('frame-'))[1::2]
        args = []
        for f in fs: args += ['-i', f'{out}/{f}']
        n = len(fs)
        flt = ''.join(f'[{i}]scale=240:427[s{i}];' for i in range(n)) + ''.join(f'[s{i}]' for i in range(n)) + f'hstack={n}'
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + args + ['-filter_complex', flt, f'/tmp/sheet-{name}.png'])
        return total
    res = v.render(total, caps, sfx, voice, music)
    def ts(x):
        return f"{int(x // 3600):02d}:{int(x % 3600 // 60):02d}:{int(x % 60):02d},{int(round(x * 1000) % 1000):03d}"
    with open(f'{out}/{name}-narration.srt', 'w') as f:
        for i, cap in enumerate(caps):
            f.write(f"{i + 1}\n{ts(cap.start)} --> {ts(cap.start + cap.dur)}\n{lines[i][1]}\n\n")
    if button and not os.environ.get('NO_OUTRO'):
        raw = f'/tmp/raw-{name}.mp4'; os.replace(res, raw) if False else subprocess.run(['cp', res, raw], check=True)
        oc = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'outro_connected.py')
        subprocess.run(['python3', oc, raw, res, '--srt', f'{out}/{name}-narration.srt', '--variant', 'a', '--button', button], check=True)
        return res, total + 1.85
    def ts(x):
        return f"{int(x // 3600):02d}:{int(x % 3600 // 60):02d}:{int(x % 60):02d},{int(round(x * 1000) % 1000):03d}"
    with open(f'{out}/{name}-narration.srt', 'w') as f:
        for i, cap in enumerate(caps):
            f.write(f"{i + 1}\n{ts(cap.start)} --> {ts(cap.start + cap.dur)}\n{lines[i][1]}\n\n")
    return res, total

def run(name, lines, scenes, bg_fn, accent, cap_cols, music_args, **kw):
    import sys
    vd = sys.argv[1] if len(sys.argv) > 1 else ''
    pv = len(sys.argv) > 2 and sys.argv[2] == 'preview'
    print(make(name, lines, scenes, bg_fn, accent, cap_cols, music_args, vd, preview=pv, **kw))
