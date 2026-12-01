"""Monta o reel de um projeto: Paulo falando (abertura e fechamento), voo no mapa e tour pelas imagens.
Uso: python3 make_reel.py config.json
"""
import json
import os
import subprocess
import sys
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, '/home/claude/work')
import reel as R
import music

cfg = json.load(open(sys.argv[1]))
OUT = cfg['out']
os.makedirs(OUT, exist_ok=True)
FPS = R.FPS


def words_of(take):
    js = json.load(open(take['words']))
    ws = [w for s in js['segments'] for w in s['words']]
    return ws


def trim(take, ws):
    a = max(0.0, ws[0]['s'] - 0.12) if 'in' not in take else take['in']
    b = ws[-1]['e'] + 0.22 if 'out' not in take else take['out']
    return a, b


def chunks(ws, t_off, a, maxc=20):
    """Agrupa palavras em blocos curtos pra legenda."""
    out, cur = [], []
    for w in ws:
        cur.append(w)
        txt = ' '.join(x['w'] for x in cur)
        if len(txt) >= maxc or w['w'].endswith(('.', ',', '?', '!')):
            out.append(cur); cur = []
    if cur:
        out.append(cur)
    res = []
    for i, c in enumerate(out):
        t0 = c[0]['s'] - a + t_off
        t1 = (out[i + 1][0]['s'] - a + t_off) if i + 1 < len(out) else c[-1]['e'] - a + t_off + 0.3
        res.append(([x['w'] for x in c], t0, t1))
    return res


def hdr_filter(path):
    p = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=color_transfer',
                        '-of', 'csv=p=0', path], capture_output=True, text=True).stdout.strip()
    return p in ('arib-std-b67', 'smpte2084')


def sdr_copy(path, a, b, dst):
    """Recorta o trecho e converte pra SDR 1080x1920 30fps (iPhone grava em HDR)."""
    vf = f'scale={R.W}:{R.H}:force_original_aspect_ratio=increase:flags=lanczos,crop={R.W}:{R.H},fps={FPS}'
    if hdr_filter(path):
        vf = ('zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,'
              'zscale=t=bt709:m=bt709:r=tv,format=yuv420p,' + vf)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{a:.3f}', '-to', f'{b:.3f}', '-i', path, '-vf', vf,
                    '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', '-c:a', 'pcm_s16le', '-ar', '48000', '-ac', '1', dst], check=True)


def all_words(path):
    js = json.load(open(path))
    return [w for sg in js['segments'] for w in sg['words']]


if 'voice' in cfg:  # um arquivo só com as 4 falas
    W_all = all_words(cfg['voice_words'])
    if 'parts' in cfg:
        rngs = cfg['parts']
    else:
        gaps = sorted(range(1, len(W_all)), key=lambda i: W_all[i]['s'] - W_all[i - 1]['e'], reverse=True)[:3]
        cut_idx = sorted(gaps)
        bounds = [0] + cut_idx + [len(W_all)]
        rngs = [[W_all[bounds[k]]['s'], W_all[bounds[k + 1] - 1]['e']] for k in range(4)]
    ws = [[w for w in W_all if a - 0.01 <= w['s'] and w['e'] <= b + 0.01] for a, b in rngs]
    srcs = [cfg['voice']] * 4
else:
    ws = [words_of(t) for t in cfg['takes']]
    srcs = [t['file'] for t in cfg['takes']]
cuts = [(max(0.0, w[0]['s'] - 0.12), w[-1]['e'] + 0.22) for w in ws]
durs = [b - a for a, b in cuts]
clips = []
for i, (src, (a, b)) in enumerate(zip(srcs, cuts)):
    dst = f'{OUT}/voice{i + 1}.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{a:.3f}', '-to', f'{b:.3f}', '-i', src, '-vn', '-ac', '1', '-ar', '48000', dst], check=True)
    clips.append(dst)

GAP = 0.08
starts = [0.0]
for d in durs[:-1]:
    starts.append(starts[-1] + d + GAP)
total = starts[-1] + durs[-1] + 1.1

# ---------- linha do tempo de imagem ----------
ev = json.load(open(cfg['flight_events']))
fl_in = max(0.0, ev['clickT'] - 0.45)
fl_out = ev['landT'] + 1.3
fl_len = fl_out - fl_in
s2, d2 = starts[1], durs[1] + GAP
speed = max(0.85, min(1.6, fl_len / d2))
timeline = []


def stills(section, k_sec, end):
    plan = cfg['sections'][k_sec]
    st0 = starts[k_sec]
    marks = []
    for k, p in enumerate(plan):
        if k == 0:
            marks.append(st0)
            continue
        t = None
        if p.get('at_word'):
            for w in ws[k_sec]:
                if p['at_word'] in w['w'].lower():
                    t = st0 + w['s'] - cuts[k_sec][0] - 0.1
                    break
        marks.append(t)
    for k in range(len(marks)):
        if marks[k] is None:
            nj = next((j for j in range(k + 1, len(marks)) if marks[j] is not None), len(marks))
            nxt = marks[nj] if nj < len(marks) else end
            marks[k] = marks[k - 1] + (nxt - marks[k - 1]) / (nj - k + 1)
    for k, p in enumerate(plan):
        st = marks[k]
        en = marks[k + 1] if k + 1 < len(marks) else end
        n = int((en - st + 0.6) * FPS)
        src = R.StillSrc(p['img'], n, z=tuple(p.get('z', (1.0, 1.1))), c0=tuple(p.get('c0', (0.5, 0.5))), c1=tuple(p.get('c1', (0.5, 0.5))))
        timeline.append({'src': src, 'start': st, 'end': en, 'xin': 0.0 if (k_sec == 0 and k == 0) else 0.3})


stills(None, 0, starts[1])
timeline.append({'src': R.VideoSrc(cfg['flight'], ss=fl_in, dur=fl_len, speed=speed), 'start': s2, 'end': starts[2], 'xin': 0.35})
land_t = s2 + (ev['landT'] - fl_in) / speed
tap_t = s2 + (ev['clickT'] - fl_in) / speed
stills(None, 2, starts[3])
stills(None, 3, total)
s3 = starts[2]

# ---------- textos ----------
ov = []
hook = cfg['hook']
eb = R.spaced(hook['eyebrow'], 30)
lines = [R.rich_line(l, 98) for l in hook['lines']]
blk, pad = R.shadowed(R.stack([eb] + lines, gap=4), 22, 150)
ov.append({'img': blk, 'x': 76 - pad, 'y': 210 - pad, 't0': 0.15, 't1': starts[1] + 0.1, 'fin': 0.45, 'fout': 0.3, 'rise': 26})

def grad(h, top=True, a=0.6):
    y = np.linspace(0, 1, h)[:, None]
    al = ((1 - y) if top else y) ** 1.4 * a * 255
    arr = np.zeros((h, R.W, 4), np.uint8)
    arr[..., 3] = np.repeat(al, R.W, 1).astype(np.uint8)
    return Image.fromarray(arr)


ov.insert(0, {'img': grad(780, True, 0.62), 'x': 0, 'y': 0, 't0': 0, 't1': starts[1] + 0.1, 'fin': 0.01, 'fout': 0.3})
ov.insert(0, {'img': grad(900, False, 0.7), 'x': 0, 'y': R.H - 900, 't0': total - 3.2, 't1': total + 1, 'fin': 0.6})
# rótulo no pouso
lab = R.stack([R.spaced(cfg['label']['eyebrow'], 28), R.rich_line(cfg['label']['line'], 74)], gap=2)
lab, pad = R.shadowed(lab, 20, 160)
ov.append({'img': lab, 'x': 76 - pad, 'y': 230 - pad, 't0': land_t - 0.1, 't1': starts[2] + 0.2, 'fin': 0.4, 'fout': 0.3, 'rise': 20})
note = R.spaced('Imagens ilustrativas da incorporadora', 18, 500, (235, 230, 220), 0.18)
ov.append({'img': note, 'x': R.W - note.width - 60, 'y': 1395, 't0': s3 + 0.2, 't1': starts[3], 'fin': 0.3, 'fout': 0.2})

# legendas
cta_word = cfg.get('cta_word', 'comenta')
cta_t = None
for w in ws[3]:
    if cta_word in w['w'].lower():
        cta_t = starts[3] + w['s'] - cuts[3][0]
        break
for i in range(4):
    for words, t0, t1 in chunks(ws[i], starts[i], cuts[i][0]):
        if cta_t and t0 >= cta_t - 0.05:
            continue
        if cta_t and t1 > cta_t:
            t1 = cta_t
        img, pad = R.shadowed(R.caption_img(words, 56, hi=tuple(cfg.get('highlight', []))), 12, 200, 3)
        ov.append({'img': img, 'x': (R.W - img.width) // 2, 'y': 1235 - pad, 't0': t0, 't1': t1, 'fin': 0.08, 'fout': 0.05, 'rise': 8})

# CTA e assinatura
sig_t = total - 2.4
if cta_t:
    pl, pad = R.shadowed(R.pill(cfg['cta']), 18, 140)
    ov.append({'img': pl, 'x': (R.W - pl.width) // 2, 'y': 1150 - pad, 't0': cta_t, 't1': total, 'fin': 0.3, 'fout': 0.0, 'rise': 30})
SIG, spad = R.shadowed(R.signature_img(170), 18, 210, 4)
sig_xy = ((R.W - SIG.width) // 2, 1300 - spad)

tap_xy = (ev['pin']['x'], ev['pin']['y'])


def dynamic(frame, t):
    # toque no pino
    if tap_t - 0.25 <= t < tap_t + 0.55:
        p = (t - (tap_t - 0.25)) / 0.8
        ov_ = Image.new('RGBA', (220, 220), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov_)
        r = 26 + 70 * R.ease_out(p)
        a = int(200 * (1 - p))
        d.ellipse((110 - r, 110 - r, 110 + r, 110 + r), outline=(255, 255, 255, a), width=5)
        if p < 0.45:
            d.ellipse((110 - 30, 110 - 30, 110 + 30, 110 + 30), fill=(255, 255, 255, int(120 * (1 - p / 0.45))))
        R.alpha_over(frame, ov_, tap_xy[0] - 110, tap_xy[1] - 110)
    # assinatura escrita à mão
    if t >= sig_t:
        p = R.ease_out((t - sig_t) / 1.7)
        a = np.asarray(SIG).copy()
        w = a.shape[1]
        feather = 90
        xs = np.arange(w)
        m = np.clip((p * (w + feather) - xs) / feather, 0, 1)
        a[..., 3] = (a[..., 3] * m[None, :]).astype(np.uint8)
        R.alpha_over(frame, Image.fromarray(a), sig_xy[0], sig_xy[1])


video = f'{OUT}/video.mp4'
R.render(timeline, ov, total, video, dynamic)

# ---------- áudio ----------
mus = f'{OUT}/music.wav'
music.render(total + 0.2, land_t, None, mus)
inputs, filt, labels = [], [], []
for i, c in enumerate(clips):
    inputs += ['-i', c]
    ms = int(starts[i] * 1000)
    filt.append(f'[{i}:a]highpass=f=80,lowpass=f=14000,acompressor=threshold=-22dB:ratio=3:attack=5:release=90:makeup=2,'
                f'loudnorm=I=-16:TP=-2:LRA=7,aresample=48000,adelay={ms}|{ms}[v{i}]')
    labels.append(f'[v{i}]')
inputs += ['-i', mus]
mi = len(clips)
filt.append(''.join(labels) + f'amix=inputs={len(clips)}:normalize=0:duration=longest,asplit=2[voice][key]')
filt.append(f'[{mi}:a]aresample=48000,volume={cfg.get("music_gain", 0.36)}[m]')
filt.append(f'[key]apad=whole_dur={total + 0.3:.3f}[k2]')
filt.append('[m][k2]sidechaincompress=threshold=0.025:ratio=5:attack=10:release=300[duck]')
filt.append(f'[voice][duck]amix=inputs=2:normalize=0:duration=longest,atrim=0:{total:.3f},alimiter=limit=0.89:level=false[out]')
raw = f'{OUT}/audio_raw.wav'
subprocess.run(['ffmpeg', '-v', 'error', '-y'] + inputs + ['-filter_complex', ';'.join(filt), '-map', '[out]', '-ar', '48000', '-ac', '2', raw], check=True)
import wave, pyloudnorm as pyln
with wave.open(raw) as w:
    x = np.frombuffer(w.readframes(w.getnframes()), dtype='<i2').astype(np.float64).reshape(-1, 2) / 32768
gain_db = -14 - pyln.Meter(48000).integrated_loudness(x)
audio = f'{OUT}/audio.wav'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', f'volume={gain_db:.2f}dB,alimiter=limit=0.89:attack=4:release=60:level=false',
                '-ar', '48000', audio], check=True)
if os.environ.get('DEBUG_MO'):
    f2 = [x.replace('alimiter=limit=0.89:level=false[out]', 'anull[out]') for x in filt]
    f2[-1] = f2[-1].replace('[voice][duck]amix=inputs=2', '[voice]volume=0[vz];[vz][duck]amix=inputs=2')
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + inputs + ['-filter_complex', ';'.join(f2), '-map', '[out]', '-ar', '48000', '-ac', '1',
                    f'{OUT}/dbg_music.wav'], check=True)
final = cfg['final']
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', video, '-i', audio, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
                '-shortest', '-movflags', '+faststart', final], check=True)
print(json.dumps({'total': total, 'starts': starts, 'durs': durs, 'land': land_t, 'tap': tap_t, 'speed': speed, 'cta': cta_t}))
