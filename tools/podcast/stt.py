"""Transcreve o áudio do podcast (podcast/<ep>/audio.ogg) com tempo por palavra, em partes paralelas.
Uso: stt.py <n_parte>   |   stt.py merge"""
import glob
import json
import os
import subprocess
import sys

eps = [os.path.dirname(p) for p in sorted(glob.glob('podcast/*/audio.ogg'))]
eps = [e for e in eps if not os.path.exists(f'{e}/transcript.json')]
os.makedirs('out', exist_ok=True)

if sys.argv[1] == 'merge':
    for ep in eps:
        slug = os.path.basename(ep)
        segs = []
        for p in sorted(glob.glob(f'out/{slug}-*.json')):
            segs += json.load(open(p, encoding='utf-8'))
        segs.sort(key=lambda s: s['start'])
        json.dump({'segments': segs}, open(f'{ep}/transcript.json', 'w', encoding='utf-8'), ensure_ascii=False)
        lines = []
        for s in segs:
            m, sec = divmod(s['start'], 60)
            lines.append(f'[{int(m):02d}:{sec:05.2f}] {s["text"]}')
        open(f'{ep}/transcript.txt', 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
        print(f'{ep}: {len(segs)} trechos')
    sys.exit(0)

k = int(sys.argv[1])
from faster_whisper import WhisperModel
model = WhisperModel('medium', device='cpu', compute_type='int8', cpu_threads=os.cpu_count())
for ep in eps:
    slug = os.path.basename(ep)
    ch = json.load(open(f'{ep}/chunks.json'))[k]
    wav = f'/tmp/{slug}-{k}.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(ch['start']), '-to', str(ch['end']), '-i', f'{ep}/audio.ogg',
                    '-ac', '1', '-ar', '16000', wav], check=True)
    prompt = 'Podcast em português sobre Dubai, imóveis, investimento, futebol, Emirados. Paulo Oliva.'
    segs, _ = model.transcribe(wav, language='pt', word_timestamps=True, vad_filter=True, initial_prompt=prompt,
                               beam_size=5, condition_on_previous_text=False)
    off = ch['start']
    out = []
    for s in segs:
        out.append({'start': round(s.start + off, 2), 'end': round(s.end + off, 2), 'text': s.text.strip(),
                    'words': [{'w': w.word.strip(), 's': round(w.start + off, 2), 'e': round(w.end + off, 2),
                               'p': round(w.probability, 2)} for w in s.words]})
        print(f'[{s.start + off:7.2f}] {s.text.strip()}', flush=True)
    json.dump(out, open(f'out/{slug}-{k}.json', 'w', encoding='utf-8'), ensure_ascii=False)
