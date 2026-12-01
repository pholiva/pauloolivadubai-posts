"""Editor dos reels do Paulo Oliva: composição quadro a quadro em Python + ffmpeg.
Estilo editorial de luxo: serifa romana + itálica, caixa alta espaçada, caramelo/preto,
assinatura "Paulo Oliva" escrita à mão por cima dos últimos segundos.
"""
import json
import math
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
F = '/home/claude/work/fonts/'
TAN = (200, 169, 126)
INK = (244, 239, 230)
BK = (11, 10, 9)


def font(name, size, wght=None):
    path = {'serif': 'CormorantGaramond[wght].ttf', 'serif-i': 'CormorantGaramond-Italic[wght].ttf',
            'sans': 'Jost[wght].ttf', 'sig': 'MrsSaintDelafield-Regular.ttf'}[name]
    f = ImageFont.truetype(F + path, size)
    if wght:
        try:
            f.set_variation_by_axes([wght])
        except Exception:
            pass
    return f


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def ease_out(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


# ---------------- texto ----------------
def rich_line(parts, size, wght=420, color=INK, accent=TAN):
    """parts: lista de (texto, italico?) -> RGBA de uma linha, itálico em caramelo."""
    fr, fi = font('serif', size, wght), font('serif-i', size, wght)
    widths = []
    for txt, it in parts:
        f = fi if it else fr
        widths.append(f.getlength(txt))
    asc, desc = fr.getmetrics()
    img = Image.new('RGBA', (int(sum(widths)) + 8, asc + desc + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x = 2
    for (txt, it), w in zip(parts, widths):
        d.text((x, 2), txt, font=fi if it else fr, fill=(accent if it else color) + (255,))
        x += w
    return img


def spaced(text, size, wght=500, color=TAN, track=0.26):
    f = font('sans', size, wght)
    text = text.upper()
    gap = size * track
    w = sum(f.getlength(c) for c in text) + gap * (len(text) - 1)
    asc, desc = f.getmetrics()
    img = Image.new('RGBA', (int(w) + 6, asc + desc + 6), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x = 2
    for c in text:
        d.text((x, 2), c, font=f, fill=color + (255,))
        x += f.getlength(c) + gap
    return img


def shadowed(img, radius=14, opacity=150, spread=2):
    """Sombra suave pra leitura sobre vídeo."""
    pad = radius * 2
    base = Image.new('RGBA', (img.width + pad * 2, img.height + pad * 2), (0, 0, 0, 0))
    a = img.split()[3].point(lambda v: min(255, v * spread))
    sh = Image.new('RGBA', img.size, (0, 0, 0, opacity))
    sh.putalpha(a.point(lambda v: v * opacity // 255))
    base.alpha_composite(sh, (pad, pad + 3))
    base = base.filter(ImageFilter.GaussianBlur(radius))
    base.alpha_composite(img, (pad, pad))
    return base, pad


def stack(items, gap=10, align='left'):
    w = max(i.width for i in items)
    h = sum(i.height for i in items) + gap * (len(items) - 1)
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    y = 0
    for i in items:
        x = 0 if align == 'left' else (w - i.width) // 2
        out.alpha_composite(i, (x, y))
        y += i.height + gap
    return out


def caption_img(words, size=54, hi=()):
    """Legenda em Jost, palavras-chave em caramelo; até 2 linhas, centralizada."""
    f = font('sans', size, 560)
    maxw = W - 200
    lines, cur = [], []
    for w in words:
        test = ' '.join(x for x in cur + [w])
        if cur and f.getlength(test) > maxw:
            lines.append(cur); cur = [w]
        else:
            cur.append(w)
    if cur:
        lines.append(cur)
    asc, desc = f.getmetrics()
    lh = int((asc + desc) * 1.08)
    img = Image.new('RGBA', (maxw + 20, lh * len(lines) + 10), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    sp = f.getlength(' ')
    for li, ln in enumerate(lines):
        lw = sum(f.getlength(w) for w in ln) + sp * (len(ln) - 1)
        x = (img.width - lw) / 2
        for w in ln:
            key = w.lower().strip('.,!?')
            col = TAN if (key in hi or any(ch.isdigit() for ch in w)) else (255, 255, 255)
            d.text((x, li * lh + 4), w, font=f, fill=col + (255,))
            x += f.getlength(w) + sp
    return img


def signature_img(size=150):
    f = font('sig', size)
    txt = 'Paulo Oliva'
    w = int(f.getlength(txt)) + 80
    asc, desc = f.getmetrics()
    img = Image.new('RGBA', (w, asc + desc + 60), (0, 0, 0, 0))
    ImageDraw.Draw(img).text((40, 30), txt, font=f, fill=TAN + (255,))
    return img


def pill(text, size=40):
    t = spaced(text, size, 560, BK, 0.2)
    pw, ph = t.width + 90, t.height + 46
    img = Image.new('RGBA', (pw, ph), (0, 0, 0, 0))
    ImageDraw.Draw(img).rounded_rectangle((0, 0, pw - 1, ph - 1), radius=ph // 2, fill=TAN + (255,))
    img.alpha_composite(t, (45, 23))
    return img


# ---------------- fontes de imagem ----------------
class VideoSrc:
    def __init__(self, path, ss=0.0, dur=None, speed=1.0, mirror=False):
        vf = []
        if speed != 1.0:
            vf.append(f'setpts=PTS/{speed}')
        vf.append(f'scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}')
        if mirror:
            vf.append('hflip')
        vf.append(f'fps={FPS}')
        cmd = ['ffmpeg', '-v', 'error', '-ss', f'{ss:.3f}', '-i', path]
        if dur:
            cmd += ['-t', f'{dur * speed:.3f}']
        cmd += ['-an', '-vf', ','.join(vf), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
        self.p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=W * H * 3 * 4)
        self.i = -1
        self.last = np.zeros((H, W, 3), np.uint8)

    def frame(self, i):
        while self.i < i:
            buf = self.p.stdout.read(W * H * 3)
            if len(buf) < W * H * 3:
                self.i = i
                break
            self.last = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
            self.i += 1
        return self.last


class StillSrc:
    """Ken Burns suave: zoom z0->z1 e deslocamento de (cx0,cy0) a (cx1,cy1), em frações da imagem."""
    def __init__(self, path, n, z=(1.0, 1.1), c0=(0.5, 0.5), c1=(0.5, 0.5)):
        im = Image.open(path).convert('RGB')
        s = max(W / im.width, H / im.height) * max(z) * 1.03
        self.im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2))
        self.n, self.z, self.c0, self.c1 = max(n, 1), z, c0, c1
        self.base = s / (max(z) * 1.02)

    def frame(self, i):
        p = ease(i / self.n)
        z = self.z[0] + (self.z[1] - self.z[0]) * p
        # tamanho do recorte em pixels da imagem redimensionada
        cw = W * (max(self.z) * 1.02) / z
        ch = H * (max(self.z) * 1.02) / z
        cx = (self.c0[0] + (self.c1[0] - self.c0[0]) * p) * self.im.width
        cy = (self.c0[1] + (self.c1[1] - self.c0[1]) * p) * self.im.height
        cw, ch = min(cw, self.im.width), min(ch, self.im.height)
        x0 = max(0.0, min(cx - cw / 2, self.im.width - cw))
        y0 = max(0.0, min(cy - ch / 2, self.im.height - ch))
        crop = self.im.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))
        return np.asarray(crop)


# ---------------- composição ----------------
def alpha_over(frame, rgba, x, y, opacity=1.0):
    if opacity <= 0:
        return
    a = np.asarray(rgba)
    h, w = a.shape[:2]
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    sub = a[y0 - y:y1 - y, x0 - x:x1 - x].astype(np.float32)
    al = sub[..., 3:4] / 255.0 * opacity
    dst = frame[y0:y1, x0:x1].astype(np.float32)
    frame[y0:y1, x0:x1] = (dst * (1 - al) + sub[..., :3] * al).astype(np.uint8)


def vignette_grad(top=0.45, bottom=0.55, strength=0.6):
    y = np.linspace(0, 1, H)[:, None]
    g = np.clip((top - y) / top, 0, 1) ** 1.6 * strength + np.clip((y - bottom) / (1 - bottom), 0, 1) ** 1.6 * strength
    return (1 - g)[..., None].astype(np.float32)


def render(timeline, overlays, total, out, dynamic=None):
    """timeline: [{'src':..., 'start':t, 'end':t, 'xin':seg}] ordenado; overlays: [{'img','x','y','t0','t1','fin','fout','rise'}]"""
    n = int(round(total * FPS))
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                            '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p',
                            '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for k in range(n):
        t = k / FPS
        act = [c for c in timeline if c['start'] - c.get('xin', 0) <= t < c['end']]
        frame = None
        for c in act:
            fi = int(round((t - (c['start'] - c.get('xin', 0))) * FPS))
            img = c['src'].frame(fi)
            if c.get('grade') is not None:
                img = (img.astype(np.float32) * c['grade']).astype(np.uint8)
            if frame is None:
                frame = img.copy()
            else:
                a = ease((t - (c['start'] - c['xin'])) / c['xin']) if c.get('xin') else 1.0
                frame = (frame.astype(np.float32) * (1 - a) + img.astype(np.float32) * a).astype(np.uint8)
        if frame is None:
            frame = np.zeros((H, W, 3), np.uint8)
        for o in overlays:
            if not (o['t0'] <= t < o['t1']):
                continue
            op = 1.0
            if o.get('fin'):
                op = min(op, ease((t - o['t0']) / o['fin']))
            if o.get('fout'):
                op = min(op, ease((o['t1'] - t) / o['fout']))
            dy = int((1 - ease_out((t - o['t0']) / max(o.get('fin', 0.3), 0.01))) * o.get('rise', 0))
            alpha_over(frame, o['img'], o['x'], o['y'] + dy, op)
        if dynamic:
            dynamic(frame, t)
        enc.stdin.write(frame.tobytes())
    enc.stdin.close()
    enc.wait()
