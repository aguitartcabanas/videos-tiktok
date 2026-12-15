"""Mr. Chakra documentary-style editor: real clips + voice + captions + doc titles.

Usage: python3 doc.py EDL.json CLIPS_DIR VOICE_DIR [OUTDIR] [--preview]
EDL format:
{
  "name": "chakra-01-doomsday-doc",
  "accent": "#3dff8b",
  "lines": [
    {"id": "d1-00", "text": "Caption text", "keys": ["word"],
     "tag": "TEORÍA #1",            # optional chip at top
     "title": "BIG TITLE",           # optional big doc title
     "date": "18.12.2026",           # optional typewriter date/lower third
     "clips": [{"src": "file.mp4", "t": 12.3, "w": 1, "x": 0.5, "mode": "fill"}]}
  ]
}
Each line lasts lead + voice + pad; its clips share that time by weight w.
x = horizontal focus 0..1 for the 9:16 crop. mode "fill" (crop) or "fit" (16:9 on blurred bg).
"""
import sys, os, json, subprocess, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import *
from engine import _env
import chakra  # sets the MR. CHAKRA brand chip

LEAD, PAD = .10, .18


def seg_encode(src, t, dur, x, mode, out):
    nf = round(dur * FPS); pad = 'tpad=stop_mode=clone:stop_duration=1'
    if mode == 'fit':
        vf = (f"split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:3,eq=brightness=-0.15[bg];"
              f"[b]scale=1080:-2[fg];[bg][fg]overlay=0:(H-h)/2")
        args = ['-filter_complex', f"[0:v]{vf},fps=30,{pad},format=yuv420p[v]", '-map', '[v]']
    else:
        vf = f"scale=-2:1920,crop=1080:1920:(iw-1080)*{x}:0,fps=30,{pad},format=yuv420p"
        args = ['-vf', vf]
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', f'{t:.3f}', '-t', f'{dur:.3f}', '-i', src, '-an'] + args + ['-frames:v', str(nf)] +
                   ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-r', '30', out], check=True)


def build(edl_path, clips_dir, voice_dir, outdir=None, preview=False):
    E = json.load(open(edl_path))
    name = E['name']; accent = hexc(E.get('accent', '#3dff8b').lstrip('#'))
    outdir = outdir or os.environ.get('OUTDIR', '/mnt/project-files/mr-chakra')
    out = os.path.join(outdir, name); os.makedirs(out, exist_ok=True)
    tmp = f'/tmp/doc-{name}'; os.makedirs(tmp, exist_ok=True)
    # ---- timing
    t = 0.0; lines = []; segs = []
    for L in E['lines']:
        p = os.path.join(voice_dir, L['id'] + '.wav')
        vd = wav_dur(p) if os.path.exists(p) else len(L['text'].split()) / 2.7
        dur = LEAD + vd + PAD + L.get('extra', 0)
        L = dict(L, start=t, dur=dur, vd=vd, wav=p)
        lines.append(L)
        ws = sum(cl.get('w', 1) for cl in L['clips'])
        tt = t
        for cl in L['clips']:
            d = dur * cl.get('w', 1) / ws
            segs.append(dict(cl, start=tt, dur=d, line=len(lines) - 1))
            tt += d
        t += dur
    total = t
    # ---- base footage
    lst = []
    for i, s in enumerate(segs):
        f = f'{tmp}/seg{i:03d}.mp4'
        n = (round((s['start'] + s['dur']) * FPS) - round(s['start'] * FPS)) / FPS  # cumulative rounding: no drift
        seg_encode(os.path.join(clips_dir, s['src']), s['t'], n, s.get('x', .5), s.get('mode', 'fill'), f)
        lst.append(f"file '{f}'")
    open(f'{tmp}/list.txt', 'w').write('\n'.join(lst))
    base = f'{tmp}/base.mp4'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{tmp}/list.txt', '-c', 'copy', base], check=True)
    # ---- captions
    caps = [Caption(L['text'], L['start'] + LEAD, L['vd'], accent, keywords=L.get('keys', []), y=1480, size=80) for L in lines]
    # ---- grain textures
    rnd = np.random.default_rng(3)
    grains = []
    for k in range(6):
        g = rnd.integers(0, 255, (H // 2, W // 2), dtype=np.uint8)
        rgba = np.dstack([g, g, g, np.full_like(g, 14)])
        grains.append(skia.Image.fromarray(np.ascontiguousarray(rgba), colorType=skia.kRGBA_8888_ColorType))
    # ---- overlay pass
    surf = skia.Surface(W, H); c = surf.getCanvas()
    pixfmt = 'rgba' if surf.imageInfo().colorType() == skia.kRGBA_8888_ColorType else 'bgra'
    nframes = int(total * FPS)
    rd = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', base, '-f', 'rawvideo', '-pix_fmt', 'rgba', '-'], stdout=subprocess.PIPE)
    vid_tmp = f'{tmp}/video.mp4'
    wr = None
    if not preview:
        wr = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', pixfmt, '-s', f'{W}x{H}', '-r', str(FPS),
                               '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', vid_tmp], stdin=subprocess.PIPE)
    pv_frames = set()
    if preview:
        for L in lines: pv_frames.add(int((L['start'] + L['dur'] * .6) * FPS))
    fsz = W * H * 4; last = None
    for fi in range(nframes):
        buf = rd.stdout.read(fsz)
        if len(buf) == fsz:
            arr = np.frombuffer(buf, np.uint8).reshape(H, W, 4)
            last = skia.Image.fromarray(np.ascontiguousarray(arr), colorType=skia.kRGBA_8888_ColorType)
        if preview and fi not in pv_frames: continue
        tt = fi / FPS
        seg = max((s for s in segs if s['start'] <= tt + 1e-6), key=lambda s: s['start'])
        li = seg['line']; L = lines[li]; lt = tt - L['start']; st = tt - seg['start']
        c.clear(skia.ColorBLACK)
        # slow push-in per segment, alternating direction
        z = 1.0 + .06 * (st / max(seg['dur'], .1)) if segs.index(seg) % 2 == 0 else 1.06 - .06 * (st / max(seg['dur'], .1))
        # punch on cut
        if st < .12: z += .04 * (1 - st / .12)
        c.save(); c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-W / 2, -H / 2)
        if last is not None:
            c.drawImage(last, 0, 0, skia.SamplingOptions(skia.FilterMode.kLinear))
        c.restore()
        # grade: teal shadows / warm highlights + contrast vignette
        c.drawRect(skia.Rect.MakeWH(W, H), paint(skia.Color(0, 40, 60, 40)))
        c.drawRect(skia.Rect.MakeWH(W, H), paint(skia.ColorBLACK, shader=rad(W / 2, H / 2, H * .7, [alpha(skia.ColorBLACK, 0), alpha(skia.ColorBLACK, .65)], [.45, 1])))
        # top/bottom gradients for text
        c.drawRect(skia.Rect.MakeXYWH(0, 0, W, 420), paint(skia.ColorBLACK, shader=lin(0, 0, 0, 420, [alpha(skia.ColorBLACK, .75), alpha(skia.ColorBLACK, 0)])))
        c.drawRect(skia.Rect.MakeXYWH(0, H - 760, W, 760), paint(skia.ColorBLACK, shader=lin(0, H - 760, 0, H, [alpha(skia.ColorBLACK, 0), alpha(skia.ColorBLACK, .85)])))
        # grain
        g = grains[fi % len(grains)]
        c.save(); c.scale(2, 2); c.drawImage(g, 0, 0); c.restore()
        # cut flash (only between lines)
        if lt < .08 and li > 0:
            c.drawRect(skia.Rect.MakeWH(W, H), paint(skia.Color(255, 255, 255, int(170 * (1 - lt / .08)))))
        # tag chip
        if L.get('tag'):
            k = e_back(prog(lt, .05, .3))
            tw = text_w(L['tag'], 54)
            c.save(); c.translate(70 - (1 - k) * 600, 470)
            rrect(c, 0, -62, tw + 60, 86, 10, accent)
            text(c, L['tag'], 30, 0, 54, skia.Color(10, 10, 10), align='l', shadow=False)
            c.restore()
        # big title
        if L.get('title'):
            k = e_out(prog(lt, .1, .35))
            words = L['title'].split('\\n')
            for j, wtxt in enumerate(words):
                kk = e_out(prog(lt, .1 + j * .12, .35))
                text(c, wtxt, 70, 640 + j * 120, 118, alpha(skia.ColorWHITE, kk), align='l', stroke=10, stroke_col=skia.ColorBLACK)
            c.drawRect(skia.Rect.MakeXYWH(70, 660 + (len(words) - 1) * 120 + 20, 300 * k, 10), paint(accent))
        # typewriter date / lower third
        if L.get('date'):
            n = int(len(L['date']) * prog(lt, .2, .6))
            s = L['date'][:n] + ('▌' if int(tt * 4) % 2 else ' ')
            rrect(c, 60, 1210, text_w(L['date'], 52, name='Inter Display', weight=700) + 80, 80, 8, alpha(skia.ColorBLACK, .7))
            text(c, s, 100, 1268, 52, accent, align='l', weight=700, shadow=False)
        for cap in caps: cap.draw(c, tt)
        BRAND[0](c, tt)
        c.drawRect(skia.Rect.MakeXYWH(0, H - 12, W * tt / total, 12), paint(accent))
        if preview:
            surf.makeImageSnapshot().save(f'{tmp}/pv-{fi:05d}.png', skia.kPNG)
        else:
            wr.stdin.write(surf.makeImageSnapshot().tobytes())
    rd.stdout.close(); rd.wait()
    if preview:
        fs = sorted(f for f in os.listdir(tmp) if f.startswith('pv-'))
        args = []
        for f in fs: args += ['-i', f'{tmp}/{f}']
        n = len(fs)
        flt = ''.join(f'[{i}]scale=216:384[s{i}];' for i in range(n)) + ''.join(f'[s{i}]' for i in range(n)) + f'hstack={n}'
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + args + ['-filter_complex', flt, f'{out}/{name}-preview.png'], check=True)
        return f'{out}/{name}-preview.png'
    wr.stdin.close(); wr.wait()
    # ---- audio
    n = int(total * SR) + SR; mix = np.zeros(n, np.float32)
    def add(sig, at, gain=1.0):
        i = int(at * SR); m = min(len(sig), n - i)
        if m > 0: mix[i:i + m] += sig[:m] * gain
    voice = np.zeros(n, np.float32)
    for L in lines:
        if os.path.exists(L['wav']):
            v = read_wav(L['wav']); v = v / (np.abs(v).max() + 1e-6) * .9
            i = int((L['start'] + LEAD) * SR); m = min(len(v), n - i); voice[i:i + m] += v[:m]
    envv = np.convolve(np.abs(voice), np.ones(2400) / 2400, 'same')
    duck = 1 - .65 * np.clip(envv * 8, 0, 1)
    music = music_bed(total + 1, *E.get('music', [84, 55.0, 'trap', 4]))
    m = music[:n] if len(music) >= n else np.pad(music, (0, n - len(music)))
    end = int(total * SR); fade = np.ones(n); fo = int(1.0 * SR); fade[end - fo:end] = np.linspace(1, 0, fo); fade[end:] = 0
    mix += m * duck * .5 * fade
    if E.get('whoosh', False):  # off by default: Albert hates the air pass on every cut
        for i, s in enumerate(segs):
            if i: add(sfx_whoosh(.3, i), max(0, s['start'] - .12), .35)
    for L in lines:
        if L.get('tag') or L.get('title'): add(sfx_impact(.6, 50), L['start'] + .05, .6)
    mix += voice
    mix = (np.tanh(mix * 1.1) * .92)[:end]
    aud = f'{tmp}/audio.wav'
    with wave.open(aud, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
    res = f'{out}/{name}.mp4'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', vid_tmp, '-i', aud, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
                    '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', '-shortest', res], check=True)
    return res, total


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    print(build(a[0], a[1], a[2], a[3] if len(a) > 3 else None, preview='--preview' in sys.argv))
