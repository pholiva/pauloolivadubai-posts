"""Prepara um episódio do podcast: baixa o vídeo, transcreve com tempo por palavra,
tira um quadro por minuto e guarda o vídeo original numa release pra renderizar os cortes depois."""
import glob
import json
import os
import subprocess
import sys


def sh(cmd, **kw):
    print('+', cmd if isinstance(cmd, str) else ' '.join(cmd), flush=True)
    return subprocess.run(cmd, check=True, shell=isinstance(cmd, str), **kw)


for cfg_path in sorted(glob.glob('podcast/*/source.json')):
    ep = os.path.dirname(cfg_path)
    if os.path.exists(f'{ep}/transcript.json'):
        continue
    cfg = json.load(open(cfg_path, encoding='utf-8'))
    slug = os.path.basename(ep)
    os.makedirs('/tmp/ep', exist_ok=True)
    src = f'/tmp/ep/{slug}.mp4'

    ok = False
    if cfg.get('url'):
        try:
            sh(['curl', '-fL', '--retry', '3', '-o', src, cfg['url']])
            ok = os.path.getsize(src) > 1_000_000
        except Exception as e:
            print('download direto falhou:', e)
    if not ok and cfg.get('youtube'):
        fmt = 'bv*[height<=1080][ext=mp4]+ba[ext=m4a]/bv*[height<=1080]+ba/b[height<=1080]/b'
        for client in ['default', 'web_safari', 'tv', 'ios', 'mweb']:
            args = ['yt-dlp', '-f', fmt, '--merge-output-format', 'mp4', '-o', src, '--no-playlist']
            if client != 'default':
                args += ['--extractor-args', f'youtube:player_client={client}']
            r = subprocess.run(args + [cfg['youtube']])
            if r.returncode == 0 and os.path.exists(src):
                ok = True
                break
        if not ok:
            sys.exit('não consegui baixar o vídeo do YouTube')

    info = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-print_format', 'json', '-show_format', '-show_streams', src],
                                     capture_output=True, text=True, check=True).stdout)
    v = next(s for s in info['streams'] if s['codec_type'] == 'video')
    dur = float(info['format']['duration'])
    meta = {'duration': dur, 'width': v['width'], 'height': v['height'], 'fps': v.get('r_frame_rate'),
            'bytes': os.path.getsize(src)}
    json.dump(meta, open(f'{ep}/info.json', 'w'), indent=1)
    print(meta, flush=True)

    # guarda o original numa release (até 2 GB) pra etapa de render
    if meta['bytes'] < 2_000_000_000:
        tag = f'podcast-{slug}'
        subprocess.run(['gh', 'release', 'create', tag, '--title', f'Podcast {slug} (original)',
                        '--notes', 'Vídeo original usado pra renderizar os cortes.'], check=False)
        sh(['gh', 'release', 'upload', tag, f'{src}#source.mp4', '--clobber'])

    # um quadro por minuto pra ver o enquadramento
    os.makedirs(f'{ep}/frames', exist_ok=True)
    for t in range(5, int(dur), 60):
        sh(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', src, '-frames:v', '1', '-vf', 'scale=640:-2',
            '-q:v', '4', f'{ep}/frames/{t:05d}.jpg'])
    # salva quadros e info já, antes da transcrição (que demora)
    subprocess.run('git config user.name "github-actions[bot]" && '
                   'git config user.email "41898282+github-actions[bot]@users.noreply.github.com" && '
                   f'git add {ep}/frames {ep}/info.json && git commit -m "Podcast: quadros [skip ci]" && '
                   'git pull --rebase && git push', shell=True, check=False)

    # áudio + transcrição
    wav = f'/tmp/ep/{slug}.wav'
    sh(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vn', '-ac', '1', '-ar', '16000', wav])
    from faster_whisper import WhisperModel
    model = WhisperModel(cfg.get('model', 'medium'), device='cpu', compute_type='int8', cpu_threads=os.cpu_count())
    prompt = cfg.get('prompt', 'Podcast em português sobre Dubai, imóveis, investimento, futebol. Paulo Oliva.')
    segs, _ = model.transcribe(wav, language='pt', word_timestamps=True, vad_filter=True, initial_prompt=prompt,
                               beam_size=5, condition_on_previous_text=False)
    out = {'segments': []}
    lines = []
    for s in segs:
        out['segments'].append({'start': round(s.start, 2), 'end': round(s.end, 2), 'text': s.text.strip(),
                                'words': [{'w': w.word.strip(), 's': round(w.start, 2), 'e': round(w.end, 2),
                                           'p': round(w.probability, 2)} for w in s.words]})
        m, sec = divmod(s.start, 60)
        lines.append(f'[{int(m):02d}:{sec:05.2f}] {s.text.strip()}')
        print(lines[-1], flush=True)
    json.dump(out, open(f'{ep}/transcript.json', 'w', encoding='utf-8'), ensure_ascii=False)
    open(f'{ep}/transcript.txt', 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
