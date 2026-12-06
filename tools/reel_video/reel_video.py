"""Reel com VÍDEO de fundo (oficial das incorporadoras + Pexels) e texto editorial por cima.
Transições no estilo do exemplo (whip pan, zoom com flash, light leak), cortes na batida (122 BPM),
assinatura "Paulo Oliva" escrita à mão no fim.
Uso: python3 reel3.py <slug>
"""
import os, sys, math, subprocess, wave, html
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright
sys.path.insert(0, '/home/claude/pauloolivadubai-posts/tools/reel')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import music
import pyloudnorm as pyln
from scipy import signal
from reel_content import REELS, SRC, OFFICIAL

slug = sys.argv[1]
R = REELS[slug]
BASE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(BASE, 'out', slug, 'reel3'); os.makedirs(D, exist_ok=True)
FONTS = '/home/claude/work/fonts'
W, H, FPS = 1080, 1920, 30
BEAT = 60.0 / 122.0
N = len(R['scenes'])
BEATS = [8] * (N - 1) + [10]
HW = 0.15
TYPES = ['whip_l', 'zoom', 'whip_u', 'leak', 'whip_l', 'zoom', 'leak']
bounds = np.cumsum([b * BEAT for b in BEATS])
starts = np.concatenate([[0.0], bounds[:-1]])
TOTAL = float(bounds[-1])
NF = int(round(TOTAL * FPS))
BG = np.array([13, 19, 20], np.float32)
GOLD = '#D6B985'
BOXH_LAND = 1180


def is_portrait(path):
    o = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', path],
                       capture_output=True, text=True).stdout.strip().split(',')
    return int(o[1]) > int(o[0])


# ---------------- camadas de texto (HTML -> PNG transparente) ----------------
CSS = f"""
@font-face {{ font-family: 'Corm'; src: url('file://{FONTS}/CormorantGaramond[wght].ttf'); font-weight: 300 700; }}
@font-face {{ font-family: 'Corm'; src: url('file://{FONTS}/CormorantGaramond-Italic[wght].ttf'); font-weight: 300 700; font-style: italic; }}
@font-face {{ font-family: 'Mont'; src: url('file://{FONTS}/Montserrat[wght].ttf'); font-weight: 100 900; }}
html, body {{ margin: 0; background: transparent; }}
body {{ width: 1080px; height: 1920px; position: relative; overflow: hidden; color: #F3EEE7; font-family: 'Mont'; -webkit-font-smoothing: antialiased; }}
.label {{ position: absolute; left: 80px; top: 150px; font: 500 24px 'Mont'; letter-spacing: .36em; text-transform: uppercase; text-shadow: 0 1px 14px rgba(0,0,0,.55); }}
.pill {{ position: absolute; right: 80px; top: 134px; height: 52px; padding: 0 26px; border: 1.5px solid rgba(243,238,231,.9); border-radius: 26px;
        font: 500 21px 'Mont'; letter-spacing: .16em; display: flex; align-items: center; text-shadow: 0 1px 10px rgba(0,0,0,.5); }}
.block {{ position: absolute; left: 80px; right: 130px; }}
h1 {{ font-family: 'Corm'; font-weight: 500; margin: 0; line-height: 1.0; text-shadow: 0 2px 30px rgba(0,0,0,.45); }}
h1 em {{ font-style: italic; color: {GOLD}; }}
.rule {{ width: 120px; height: 2px; background: {GOLD}; margin: 38px 0 32px; }}
.sub {{ font: 500 26px/1.62 'Mont'; letter-spacing: .17em; text-transform: uppercase; text-shadow: 0 1px 14px rgba(0,0,0,.6); }}
.src {{ font: 500 16px 'Mont'; letter-spacing: .3em; text-transform: uppercase; opacity: .78; margin-top: 26px; text-shadow: 0 1px 10px rgba(0,0,0,.6); }}
.ctabox {{ display: inline-block; border: 1.5px solid {GOLD}; color: {GOLD}; padding: 24px 32px; font: 500 22px/1.6 'Mont'; letter-spacing: .24em;
           text-transform: uppercase; background: rgba(13,19,20,.35); }}
.ctabox b {{ color: #F3EEE7; font-weight: 700; }}
.endsub {{ font: 500 19px 'Mont'; letter-spacing: .4em; text-transform: uppercase; color: {GOLD}; }}
.disc {{ font: 500 14px/1.7 'Mont'; letter-spacing: .22em; text-transform: uppercase; opacity: .65; margin-top: 14px; }}
"""


def credit_for(sc):
    srcs = [c[0] for c in sc['clips']]
    offs = sorted({OFFICIAL[s] for s in srcs if s in OFFICIAL})
    stock = any(s not in OFFICIAL for s in srcs)
    parts = []
    if offs:
        parts.append('Vídeo oficial ' + ' e '.join(offs))
    if stock:
        parts.append('Imagem ilustrativa')
    return ' · '.join(parts)


def text_html(sc, i):
    e = lambda t: html.escape(t, quote=False)
    out = f'<div class="label">{e(sc["label"])}</div>'
    if sc.get('cta'):
        cta = e(sc['cta']).replace(R['word'], f'<b>{R["word"]}</b>')
        out += f'''<div class="block" style="bottom:720px"><h1 style="font-size:118px">{sc["h"]}</h1><div class="rule"></div>
                   <div class="ctabox">{cta}</div></div>
                   <div class="block" style="bottom:330px"><div class="endsub">Simple Choices · Dubai</div>
                   <div class="src" style="margin-top:14px">{e(credit_for(sc))}</div></div>'''
    else:
        size = 132 if sc.get('cover') else 116
        foot = ' · '.join(x for x in [sc.get('src', ''), credit_for(sc)] if x)
        out += f'''<div class="block" style="bottom:360px"><h1 style="font-size:{size}px">{sc["h"]}</h1><div class="rule"></div>
                   <div class="sub">{e(sc["sub"])}</div>{f'<div class="src">{e(foot)}</div>' if foot else ''}</div>'''
    return f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{out}</body></html>'


TXT = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--allow-file-access-from-files'])
    pg = b.new_page(viewport={'width': W, 'height': H})
    for i, sc in enumerate(R['scenes']):
        hp = os.path.join(D, f'text{i + 1}.html'); open(hp, 'w').write(text_html(sc, i))
        pg.goto('file://' + hp); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(200)
        png = os.path.join(D, f'text{i + 1}.png'); pg.screenshot(path=png, omit_background=True)
        a = np.asarray(Image.open(png).convert('RGBA')).astype(np.float32)
        TXT.append(a)
    b.close()

# ---------------- leitores de vídeo por cena ----------------
class Scene:
    def __init__(self, i, sc):
        self.i = i
        self.t0 = max(0.0, starts[i] - HW)
        self.t1 = min(TOTAL, bounds[i] + HW)
        self.n = int(math.ceil((self.t1 - self.t0) * FPS)) + 2
        first = SRC[sc['clips'][0][0]]
        self.portrait = is_portrait(first)
        self.boxh = H if self.portrait else BOXH_LAND
        args = ['ffmpeg', '-v', 'error']
        fl = []
        for k, (s, a, bb) in enumerate(sc['clips']):
            args += ['-ss', f'{a:.3f}', '-to', f'{bb:.3f}', '-i', SRC[s]]
            sh = self.boxh if self.portrait else 1350
            fl.append(f'[{k}:v]fps={FPS},scale={W}:{sh}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{self.boxh}:(iw-{W})/2:0,setsar=1,format=rgb24[c{k}]')
        nclip = len(sc['clips'])
        fl.append(''.join(f'[c{k}]' for k in range(nclip)) + f'concat=n={nclip}:v=1:a=0,tpad=stop_mode=clone:stop_duration=6[v]')
        args += ['-filter_complex', ';'.join(fl), '-map', '[v]', '-frames:v', str(self.n), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
        self.proc = subprocess.Popen(args, stdout=subprocess.PIPE)
        self.k = -1
        self.cur = None
        self.fsize = W * self.boxh * 3

    def frame(self, t):
        want = min(int(round((t - self.t0) * FPS)), self.n - 1)
        while self.k < want:
            buf = self.proc.stdout.read(self.fsize)
            if len(buf) < self.fsize:
                break
            self.cur = np.frombuffer(buf, np.uint8).reshape(self.boxh, W, 3)
            self.k += 1
        return self.cur


scenes = [Scene(i, sc) for i, sc in enumerate(R['scenes'])]

yy = np.arange(H, dtype=np.float32)[:, None]
top_g = np.clip(1 - yy / 330, 0, 1) * 0.55
bot_p = np.clip((yy - 560) / (1480 - 560), 0, 1) ** 1.1 * 0.9          # retrato: escurece embaixo
GRAD_P = np.maximum(top_g, bot_p)[..., None]
yb = np.arange(BOXH_LAND, dtype=np.float32)[:, None]
fade_l = np.clip((yb - (BOXH_LAND - 380)) / 380, 0, 1) ** 1.2          # paisagem: funde no preto
GRAD_L = np.maximum(np.clip(1 - yb / 330, 0, 1) * 0.55, fade_l)[..., None]


def ease_out(x):
    x = min(max(x, 0.0), 1.0); return 1 - (1 - x) ** 3


def ease_in(x):
    x = min(max(x, 0.0), 1.0); return x ** 3


def ease_io(x):
    x = min(max(x, 0.0), 1.0); return 0.5 - 0.5 * math.cos(math.pi * x)


def scaled(img, s):
    if abs(s - 1) < 1e-3:
        return img.astype(np.float32)
    h, w = img.shape[:2]
    m = cv2.getRotationMatrix2D((w / 2, h / 2), 0, s)
    return cv2.warpAffine(img, m, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32)


def compose(i, t, extra=1.0):
    """Quadro final (vídeo + degradê + texto) da cena i no instante t."""
    S = scenes[i]
    src = S.frame(t)
    lt = t - starts[i]
    dur = BEATS[i] * BEAT
    s = (1.0 + 0.05 * min(max(lt / dur, 0), 1.2)) * extra
    bar = (max(lt, 0) % (4 * BEAT))
    s += 0.005 * math.exp(-bar / 0.09)
    v = scaled(src, s)
    if S.portrait:
        fr = v * (1 - GRAD_P) + BG * GRAD_P
    else:
        fr = np.empty((H, W, 3), np.float32); fr[:] = BG
        fr[:BOXH_LAND] = v * (1 - GRAD_L) + BG * GRAD_L
    if R['scenes'][i].get('cta'):
        fr = fr * 0.7 + BG * 0.3
    # texto entra com fade e sobe
    ta = 1.0 if R['scenes'][i].get('cover') and lt < 0.05 else ease_out((lt - 0.06) / 0.32)
    if ta > 0:
        T = TXT[i]
        dy = int(round(26 * (1 - ta)))
        al = T[..., 3:4] / 255.0 * ta
        if dy:
            al = np.roll(al, dy, axis=0); col = np.roll(T[..., :3], dy, axis=0)
        else:
            col = T[..., :3]
        fr = fr * (1 - al) + col * al
    return fr


yyf, xxf = np.mgrid[0:H, 0:W].astype(np.float32)


def leak_layer(cx, cy, rx, ry, color, alpha):
    g = np.exp(-(((xxf - cx) / rx) ** 2 + ((yyf - cy) / ry) ** 2))
    return g[..., None] * np.array(color, np.float32)[None, None, :] * alpha


def frame_at(t):
    for k, T in enumerate(bounds[:-1]):
        if T - HW <= t < T + HW:
            p = (t - (T - HW)) / (2 * HW)
            typ = TYPES[k % len(TYPES)]
            if typ in ('whip_l', 'whip_u'):
                A = compose(k, t); B = compose(k + 1, t)
                e = ease_io(p); v = math.sin(math.pi * p); L = int(1 + 260 * v) | 1
                if typ == 'whip_l':
                    off = int(round(e * W)); fr = np.concatenate([A, B], axis=1)[:, off:off + W]; fr = cv2.blur(fr, (L, 1))
                else:
                    off = int(round(e * H)); fr = np.concatenate([A, B], axis=0)[off:off + H]; fr = cv2.blur(fr, (1, L))
                return fr * (1 + 0.10 * v)
            if typ == 'zoom':
                if p < 0.5:
                    q = ease_in(p / 0.5)
                    fr = sum(compose(k, t, (1 + 0.45 * q) * (1 + 0.10 * q * j / 3)) for j in range(4)) / 4
                else:
                    q = 1 - ease_out((p - 0.5) / 0.5)
                    fr = sum(compose(k + 1, t, (1 + 0.22 * q) * (1 + 0.08 * q * j / 3)) for j in range(4)) / 4
                fl = math.exp(-((t - T) / 0.06) ** 2) * 0.9
                return fr * (1 - fl) + np.array([255, 241, 218], np.float32) * fl
            if typ == 'leak':
                fr = compose(k, t) if t < T else compose(k + 1, t)
                w = math.exp(-((t - T) / 0.11) ** 2)
                cx = -300 + 1700 * p
                lk = leak_layer(cx, H * 0.42, 620, 900, (255, 176, 92), 0.95 * w)
                lk += leak_layer(cx + 180, H * 0.55, 900, 70, (255, 238, 205), 0.9 * w)
                lk = np.clip(lk, 0, 255)
                fr = 255 - (255 - fr) * (255 - lk) / 255
                return fr * (1 + 0.18 * w)
    i = min(int(np.searchsorted(bounds, t, side='right')), N - 1)
    return compose(i, t)


# ---------------- assinatura escrita à mão ----------------
sig_font = ImageFont.truetype(f'{FONTS}/MrsSaintDelafield-Regular.ttf', 160)
asc, desc = sig_font.getmetrics()
SIG = Image.new('RGBA', (int(sig_font.getlength('Paulo Oliva')) + 80, asc + desc + 60), (0, 0, 0, 0))
ImageDraw.Draw(SIG).text((40, 30), 'Paulo Oliva', font=sig_font, fill=(214, 185, 133, 255))
SIGA = np.asarray(SIG).astype(np.float32)
SIG_X, SIG_Y = 40, 1215
SIG_T = TOTAL - 2.7


def add_signature(fr, t):
    if t < SIG_T:
        return fr
    p = ease_out((t - SIG_T) / 1.8)
    a = SIGA
    w = a.shape[1]; feather = 90
    m = np.clip((p * (w + feather) - np.arange(w, dtype=np.float32)) / feather, 0, 1)
    al = (a[..., 3] / 255.0 * m[None, :])[..., None]
    h_ = a.shape[0]
    sub = fr[SIG_Y:SIG_Y + h_, SIG_X:SIG_X + w]
    fr[SIG_Y:SIG_Y + h_, SIG_X:SIG_X + w] = sub * (1 - al) + a[..., :3] * al
    return fr


out_v = os.path.join(D, 'video.mp4')
proc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                         '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out_v], stdin=subprocess.PIPE)
for n in range(NF):
    t = n / FPS
    fr = frame_at(t)
    fr = add_signature(fr, t)
    proc.stdin.write(np.clip(fr, 0, 255).astype(np.uint8).tobytes())
proc.stdin.close(); proc.wait()
for s in scenes:
    s.proc.kill()

# ---------------- áudio ----------------
mus = os.path.join(D, 'music.wav')
music.render(TOTAL + 0.2, float(bounds[0]), None, mus)
with wave.open(mus) as wv:
    sr = wv.getframerate(); ch = wv.getnchannels()
    x = np.frombuffer(wv.readframes(wv.getnframes()), dtype='<i2').astype(np.float64).reshape(-1, ch) / 32768
if x.shape[1] == 1:
    x = np.repeat(x, 2, axis=1)
rng = np.random.default_rng(3)
sfx = np.zeros_like(x)
for k, T in enumerate(bounds[:-1]):
    dur = 0.55; n = int(dur * sr); tt = np.arange(n) / sr
    env = np.exp(-((tt - dur * 0.55) / 0.11) ** 2)
    bb, aa = signal.butter(2, [600 / (sr / 2), 7000 / (sr / 2)], btype='band')
    wh = signal.lfilter(bb, aa, rng.standard_normal(n)) * env * 0.22
    if TYPES[k % len(TYPES)] == 'zoom':
        wh = wh + np.sin(2 * np.pi * 55 * tt) * np.exp(-np.maximum(tt - dur * 0.55, 0) / 0.12) * (tt >= dur * 0.55) * 0.35
    s0 = int((T - dur * 0.55) * sr)
    seg = sfx[max(0, s0):s0 + n]
    seg += np.stack([wh[:len(seg)] * (0.8 if k % 2 else 1.0), wh[:len(seg)] * (1.0 if k % 2 else 0.8)], axis=1)
L = int(TOTAL * sr)
mix = x[:L] + sfx[:L]
fade = int(1.2 * sr); mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
mix = np.clip(mix * 10 ** ((-14 - pyln.Meter(sr).integrated_loudness(mix)) / 20), -0.89, 0.89)
aud = os.path.join(D, 'audio.wav')
with wave.open(aud, 'wb') as wv:
    wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(sr); wv.writeframes((mix * 32767).astype('<i2').tobytes())
final = os.path.join(BASE, 'out', slug, 'reel_video.mp4')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', out_v, '-i', aud, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest',
                '-movflags', '+faststart', final], check=True)
print('ok', slug, round(TOTAL, 2))
