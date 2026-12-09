"""Corte vertical do podcast do Paulo Oliva.

Pega um ou mais trechos do episódio (já vertical), junta, coloca headline editorial no topo
(serifa romana + itálica caramelo, chapéu em caixa alta espaçada), legenda palavra a palavra,
trilha animada baixinha por baixo da conversa e a assinatura "Paulo Oliva" escrita à mão no fim.

Uso: python3 cut.py clip.json source.mp4 transcript.json out.mp4
clip.json: {"ranges": [[ini, fim], ...], "kicker": "...", "headline": [[["texto", italico?], ...], ...],
            "hi": ["palavras", "em", "destaque"]}
"""
import json
import os
import re
import subprocess
import sys

W, H = 1080, 1920
FPS = int(os.environ.get('CUT_FPS', 25))
GLOBAL_FIX = [('do bike', 'Dubai'), ('sobre construídos,', 'superconstruídos,'), ('oferta de mais,', 'oferta demais,'),
              ('uma pula uma população que que', 'uma população que'), ('afeitação,', 'afetação,'),
              ('europô', 'europeu'), ('não vaga,', 'não paga,'), ('caralho,', 'cara,'), ('com sessão', 'com exceção'),
              ('emersão', 'imersão'), ('nessa lei', 'nessa hora'), ('todo o contrário', 'todo lado'),
              ('tem por 22', 'tem. Pô, 22'), ('vou é,', 'dou é:'), ('esquiá -la.', 'esquiar.')]
HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.environ.get('CUT_FONTS', os.path.join(HERE, 'fonts'))
TAN = '&H7EA9C8&'      # caramelo (BGR)
WHITE = '&HFFFFFF&'
SIG_DUR = 3.2           # segundos finais com a assinatura


def ts(t):
    t = max(t, 0)
    h, r = divmod(t, 3600)
    m, s = divmod(r, 60)
    return f'{int(h)}:{int(m):02d}:{s:05.2f}'


def clip_words(transcript, ranges):
    """Palavras dentro dos trechos, com tempo já no relógio do corte."""
    words, off = [], 0.0
    for a, b in ranges:
        for seg in transcript['segments']:
            if seg['end'] < a or seg['start'] > b:
                continue
            for w in seg['words']:
                mid = (w['s'] + w['e']) / 2
                if a <= mid <= b and w['w']:
                    words.append({'w': w['w'], 's': w['s'] - a + off, 'e': w['e'] - a + off})
        off += b - a
    return words, off


PROPER = {'brasil': 'Brasil', 'dubai': 'Dubai', 'paraguai': 'Paraguai', 'europa': 'Europa', 'flórida': 'Flórida',
          'emirados': 'Emirados', 'portugal': 'Portugal', 'espanha': 'Espanha', 'iphone': 'iPhone', 'méxico': 'México',
          'canadá': 'Canadá', 'letônia': 'Letônia', 'suíça': 'Suíça'}
PAIRS = {('estados', 'unidos'): ('Estados', 'Unidos'), ('são', 'paulo'): ('São', 'Paulo')}


def clean(words, fixes):
    """Aplica correções da transcrição (sequências de palavras), junta '%' e acerta nomes próprios."""
    out = []
    for w in words:
        if w['w'] == '%' and out:
            out[-1] = dict(out[-1], w=out[-1]['w'] + '%', e=w['e'])
            continue
        out.append(dict(w))
    for src, dst in fixes:
        src = src.split()
        dst = dst.split()
        i = 0
        while i <= len(out) - len(src):
            if [x['w'].lower() for x in out[i:i + len(src)]] == [y.lower() for y in src]:
                a, b = out[i]['s'], out[i + len(src) - 1]['e']
                step = (b - a) / max(len(dst), 1)
                new = [{'w': d, 's': a + k * step, 'e': a + (k + 1) * step} for k, d in enumerate(dst)]
                out[i:i + len(src)] = new
                i += max(len(new), 1)
            else:
                i += 1
    for i, w in enumerate(out):
        core = re.sub(r'[^\wà-úÀ-Ú]', '', w['w']).lower()
        if core in PROPER:
            w['w'] = w['w'].replace(re.sub(r'[^\wà-úÀ-Ú]', '', w['w']), PROPER[core])
        if i + 1 < len(out):
            k = (core, re.sub(r'[^\wà-úÀ-Ú]', '', out[i + 1]['w']).lower())
            if k in PAIRS:
                w['w'] = w['w'].replace(re.sub(r'[^\wà-úÀ-Ú]', '', w['w']), PAIRS[k][0])
                nxt = re.sub(r'[^\wà-úÀ-Ú]', '', out[i + 1]['w'])
                out[i + 1]['w'] = out[i + 1]['w'].replace(nxt, PAIRS[k][1])
    return out


def fit_size(lines, base=104, maxw=950):
    """Diminui a headline até a linha mais larga caber."""
    from PIL import ImageFont
    fr = os.path.join(FONTS, 'Cormorant-SemiBold.ttf')
    fi = os.path.join(FONTS, 'Cormorant-SemiBoldItalic.ttf')
    size = base
    while size > 60:
        R, I = ImageFont.truetype(fr, size), ImageFont.truetype(fi, size)
        widest = max(sum((I if it else R).getlength(t) for t, it in line) for line in lines)
        if widest <= maxw:
            break
        size -= 2
    return size


def groups(words, max_words=4, max_chars=22, gap=0.45):
    out, cur = [], []
    for w in words:
        if cur and (len(cur) >= max_words or len(' '.join(x['w'] for x in cur + [w])) > max_chars
                    or w['s'] - cur[-1]['e'] > gap or re.search(r'[.?!]$', cur[-1]['w'])):
            out.append(cur)
            cur = []
        cur.append(w)
    if cur:
        out.append(cur)
    return out


def esc(t):
    return t.replace('\\', '').replace('{', '(').replace('}', ')')


def build_ass(clip, words, total, path):
    head = clip['headline']
    kicker = clip.get('kicker', '').upper()
    hi = {h.lower() for h in clip.get('hi', [])}
    L = []
    L.append('[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 2\nScaledBorderAndShadow: yes\n')
    L.append('[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, '
             'Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, '
             'Alignment, MarginL, MarginR, MarginV, Encoding')
    L.append('Style: Kick,Jost Med,34,&H007EA9C8,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,9,0,1,0,2,8,80,80,150,1')
    L.append('Style: Head,Cormorant SB,104,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,0,4,8,60,60,200,1')
    L.append('Style: Cap,Montserrat XB,70,&H00FFFFFF,&H00FFFFFF,&H00101010,&H96000000,0,0,0,0,100,100,0,0,1,4.5,3,5,70,70,0,1')
    L.append('Style: Sig,Mrs Saint Delafield,172,&H007EA9C8,&H00FFFFFF,&H90000000,&H50000000,0,0,0,0,100,100,0,0,1,2.5,3,5,0,0,0,1')
    L.append('Style: End,Jost Med,28,&H00FFFFFF,&H00FFFFFF,&H00000000,&H78000000,0,0,0,0,100,100,8,0,1,0,2,5,0,0,0,1')
    L.append('\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text')

    # headline: visível do primeiro quadro (vira a capa) até o fim
    if kicker:
        L.append(f'Dialogue: 2,{ts(0)},{ts(total)},Kick,,0,0,0,,{esc(kicker)}')
    lines = []
    for line in head:
        parts = []
        for txt, it in line:
            if it:
                parts.append('{\\fnCormorant SB Italic\\c' + TAN + '}' + esc(txt) + '{\\fnCormorant SB\\c' + WHITE + '}')
            else:
                parts.append(esc(txt))
        lines.append(''.join(parts))
    fs = fit_size(head)
    L.append(f'Dialogue: 2,{ts(0)},{ts(total)},Head,,0,0,0,,{{\\blur0.6\\fs{fs}}}' + '\\N'.join(lines))

    # legenda palavra a palavra; some quando entra a assinatura
    cap_end = total - SIG_DUR + 0.4
    gs = groups(words)
    for gi, g in enumerate(gs):
        g_end = min(gs[gi + 1][0]['s'] if gi + 1 < len(gs) else g[-1]['e'] + 0.3, g[-1]['e'] + 0.6)
        for wi, w in enumerate(g):
            a = w['s'] if wi else g[0]['s']
            b = g[wi + 1]['s'] if wi + 1 < len(g) else g_end
            if a >= cap_end:
                continue
            b = min(b, cap_end)
            if b - a < 0.02:
                continue
            txt = []
            for wj, x in enumerate(g):
                t = esc(x['w'])
                key = re.sub(r'[^\wà-ú]', '', x['w'].lower())
                if wj == wi:
                    txt.append('{\\c' + TAN + '}' + t + '{\\c' + WHITE + '}')
                elif key in hi or any(ch.isdigit() for ch in x['w']):
                    txt.append('{\\c' + TAN + '}' + t + '{\\c' + WHITE + '}')
                else:
                    txt.append(t)
            pop = '{\\fscx104\\fscy104\\t(0,90,\\fscx100\\fscy100)}' if wi == 0 else ''
            L.append(f'Dialogue: 1,{ts(a)},{ts(b)},Cap,,0,0,0,,{{\\pos(540,1330)}}{pop}' + ' '.join(txt))

    # assinatura escrita à mão (revelada da esquerda pra direita) + Simple Choices · Dubai
    s0 = total - SIG_DUR
    x0, x1 = 130, 950
    ms = int(1.5 * 1000)
    L.append(f'Dialogue: 3,{ts(s0)},{ts(total)},Sig,,0,0,0,,{{\\pos(540,1585)\\blur2\\clip({x0},1450,{x0},1740)'
             f'\\t(0,{ms},\\clip({x0},1450,{x1},1740))}}Paulo Oliva')
    L.append(f'Dialogue: 3,{ts(s0 + 1.0)},{ts(total)},End,,0,0,0,,{{\\pos(540,1712)\\fad(500,0)}}SIMPLE CHOICES · DUBAI')
    open(path, 'w', encoding='utf-8').write('\n'.join(L) + '\n')


def gradient_png(path):
    import numpy as np
    from PIL import Image
    y = np.linspace(0, 1, H)[:, None]
    top = np.clip((0.34 - y) / 0.34, 0, 1) ** 0.9 * 0.86
    bot = np.clip((y - 0.6) / 0.4, 0, 1) ** 1.5 * 0.72
    a = np.clip(top + bot, 0, 1)
    img = np.zeros((H, W, 4), np.uint8)
    img[..., 3] = (np.repeat(a, W, axis=1) * 255).astype(np.uint8)
    Image.fromarray(img, 'RGBA').save(path)


def main(clip_path, src, tr_path, out):
    clip = json.load(open(clip_path, encoding='utf-8'))
    tr = json.load(open(tr_path, encoding='utf-8'))
    ranges = clip['ranges']
    words, total = clip_words(tr, ranges)
    words = clean(words, clip.get('fix', []) + GLOBAL_FIX)
    work = out + '.work'
    os.makedirs(work, exist_ok=True)
    ass = os.path.join(work, 'subs.ass')
    build_ass(clip, words, total, ass)
    grad = os.path.join(work, 'grad.png')
    gradient_png(grad)

    music = os.path.join(work, 'music.wav')
    if not clip.get('no_music'):
        subprocess.run([sys.executable, os.path.join(HERE, '..', 'reel', 'music.py'), music, f'{total + 3:.2f}', '0.5'],
                       check=True, stdout=subprocess.DEVNULL)

    # monta: trechos -> 1080x1920 -> gradiente -> legendas; áudio normalizado + trilha com ducking
    # cada trecho entra como uma entrada própria com busca rápida (-ss antes do -i), sem decodificar o episódio todo
    fc, vl, al, inputs = [], [], [], []
    n = len(ranges)
    for i, (a, b) in enumerate(ranges):
        inputs += ['-ss', f'{a:.3f}', '-t', f'{b - a:.3f}', '-i', src]
        fc.append(f'[{i}:v]setpts=PTS-STARTPTS,scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,'
                  f'crop={W}:{H},setsar=1,fps={FPS}[v{i}]')
        fc.append(f'[{i}:a]asetpts=PTS-STARTPTS,aresample=48000,afade=t=in:d=0.02,'
                  f'afade=t=out:st={b - a - 0.03:.3f}:d=0.03[a{i}]')
        vl.append(f'[v{i}]')
        al.append(f'[a{i}]')
    fc.append(''.join(x + y for x, y in zip(vl, al)) + f'concat=n={n}:v=1:a=1[vc][ac]')
    ass_esc = ass.replace(':', '\\:')
    fc.append(f'[vc][{n}:v]overlay=0:0:shortest=1,ass=\'{ass_esc}\':fontsdir=\'{FONTS}\',format=yuv420p[vout]')
    fc.append('[ac]highpass=f=70,acompressor=threshold=-20dB:ratio=3:attack=10:release=200,'
              'loudnorm=I=-14:TP=-1.5:LRA=9,asplit=2[sp][sc]')
    inputs += ['-loop', '1', '-framerate', str(FPS), '-i', grad]
    if not clip.get('no_music'):
        inputs += ['-i', music]
        fc.append(f'[{n + 1}:a]atrim=1.8:{total + 1.8:.3f},asetpts=PTS-STARTPTS,volume={clip.get("music_vol", 0.16)},'
                  'afade=t=in:d=0.4[mu]')
        fc.append('[mu][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[mud]')
        fc.append(f'[sp][mud]amix=inputs=2:duration=first:normalize=0,afade=t=out:st={total - 0.6:.3f}:d=0.6[aout]')
    else:
        fc.append('[sc]anullsink')
        fc.append('[sp]anull[aout]')
    cmd = ['ffmpeg', '-v', 'error', '-y'] + inputs + ['-filter_complex', ';'.join(fc), '-map', '[vout]', '-map', '[aout]',
           '-t', f'{total:.3f}', '-c:v', 'libx264', '-preset', os.environ.get('CUT_PRESET', 'medium'), '-crf', os.environ.get('CUT_CRF', '19'),
           '-profile:v', 'high', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', out]
    subprocess.run(cmd, check=True)
    print(out, f'{total:.1f}s')


if __name__ == '__main__':
    main(*sys.argv[1:5])
