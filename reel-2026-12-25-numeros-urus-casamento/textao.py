#!/usr/bin/env python3
"""Reels de numeros Dubai: textao parado por cima de UM video. Uso: textao.py config.json quadros|final"""
import json, os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
k = json.load(open(sys.argv[1], encoding='utf-8')); modo = sys.argv[2]
W, H, G, B = 1080, 1920, (57, 255, 20), (255, 255, 255)
def fonte(nome, tam):
    for p in (f'/usr/share/fonts/opentype/inter/Inter-{nome}.otf', os.path.join(k.get('fontes', '.'), 'Figtree-Bold.ttf')):
        if os.path.exists(p): return ImageFont.truetype(p, tam)
    sys.exit('Sem fonte: instale a Inter ou aponte "fontes" pra pasta fonts da skill reels-paulo')
def bloco(pars, y, tam, nome, lh, gap, larg):
    f = fonte(nome, tam); im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im)
    for t in pars:
        cor = G if t.startswith('*') else B; pal = re.sub(r'(\d) ', '\\1\u00a0', t.strip('*')).split(' ')   # numero nao separa da palavra
        def corta(m):
            ls = ['']
            for w in pal:
                if ls[-1] and f.getlength(ls[-1] + ' ' + w) > m: ls.append('')
                ls[-1] = (ls[-1] + ' ' + w).strip()
            return ls
        m = larg; n0 = len(corta(m))   # linhas equilibradas, sem palavra sozinha
        while m > 200 and len(corta(m - 10)) == n0 and max(f.getlength(l) for l in corta(m - 10)) <= larg: m -= 10
        ls = corta(m)
        for l in ls: d.text((W / 2, y + tam * lh / 2), l, font=f, fill=cor, anchor='mm'); y += tam * lh
        y += tam * gap
    a = im.split()[3]; o = Image.new('RGBA', (W, H))
    for r, m in ((14, .8), (4, .8)):
        s = Image.new('RGBA', (W, H)); s.putalpha(a.filter(ImageFilter.GaussianBlur(r)).point(lambda v: min(255, int(v * m)))); o.alpha_composite(s, (0, 2))
    o.alpha_composite(im); print('texto termina em y =', int(y - tam * gap)); return o
v = k['video']; de = float(k.get('de', 0)); vel = float(k.get('velocidade', 1)); esc = float(k.get('escuro', .62))
j = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=color_transfer:format=duration', '-of', 'json', v]))
ate = float(k.get('ate', j['format']['duration'])); dur = (ate - de) / vel
hdr = j['streams'][0].get('color_transfer') in ('arib-std-b67', 'smpte2084')
base = 'scale=1080:1920:force_original_aspect_ratio=increase:flags=bicubic,crop=1080:1920,setsar=1' + (',zscale=t=linear:npl=300,format=gbrpf32le,zscale=p=bt709,tonemap=mobius:desat=0,zscale=t=bt709:m=bt709:r=tv,eq=saturation=0.9' if hdr else '')
tom = lambda e: f'{base},format=gbrp,colorchannelmixer=rr={e}:gg={e}:bb={e}'
bloco(k['texto'], k.get('y', 260), k.get('tamanho', 44), 'SemiBold', 1.3, .65, 950).save('texto.png')
c = k['capa']; bloco(c['texto'], c.get('y', 380), c.get('tamanho', 92), 'ExtraBold', 1.12, .1, 920).save('capa.png'); os.makedirs('out', exist_ok=True); n = k['saida']
def quadro(t, png, e, s):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.3f}', '-i', v, '-i', png, '-filter_complex', f'[0:v]{tom(e)}[a];[a][1:v]overlay=format=gbrp', '-frames:v', '1', '-q:v', '2', s], check=True)
quadro(c['tempo'], 'capa.png', c.get('escuro', .8), f'out/{n}-capa.jpg')
if modo == 'quadros':
    ims = []
    for i in range(6): quadro(de + (ate - de) * (i + .3) / 6.3, 'texto.png', esc, f'q{i}.jpg'); ims.append(Image.open(f'q{i}.jpg'))
    ims.append(Image.open(f'out/{n}-capa.jpg')); f = Image.new('RGB', (360 * 7, 640))
    for i, x in enumerate(ims): f.paste(x.resize((360, 640)), (360 * i, 0))
    f.save('quadros.jpg', quality=90); print('quadros.jpg'); sys.exit()
af = f'atrim=0:{dur:.3f},afade=t=out:st={dur - .4:.3f}:d=0.4,loudnorm=I=-14:TP=-1.5:LRA=11'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(de), '-t', f'{ate - de:.3f}', '-i', v, '-i', 'texto.png', '-i', k['musica'], '-filter_complex',
    f'[0:v]setpts=(PTS-STARTPTS)/{vel},fps=30,{tom(esc)}[a];[a][1:v]overlay=format=gbrp,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[o];[2:a]{af}[s]', '-map', '[o]', '-map', '[s]', '-t', f'{dur:.3f}',
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-maxrate', '14M', '-bufsize', '24M', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-map_metadata', '-1', '-movflags', '+faststart', f'out/{n}.mp4'], check=True)
print(f'out/{n}.mp4 ({dur:.1f}s) e out/{n}-capa.jpg')
