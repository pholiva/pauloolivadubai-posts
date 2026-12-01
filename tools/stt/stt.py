"""v2. Transcreve as falas do Paulo (reels-src/<projeto>/voice/*.wav) com tempo por palavra."""
import glob
import json
import os
from faster_whisper import WhisperModel

files = [f for f in sorted(glob.glob('reels-src/*/voice/*.wav')) if not os.path.exists(f[:-4] + '.json')]
if files:
    model = WhisperModel('medium', device='cpu', compute_type='int8')
for f in files:
    prompt = 'Neymar, Bugatti Residences, Business Bay, Dubai, dirhams, Paulo Oliva.'
    segs, info = model.transcribe(f, language='pt', word_timestamps=True, vad_filter=True, initial_prompt=prompt, beam_size=5)
    out = {'segments': []}
    for s in segs:
        out['segments'].append({'start': s.start, 'end': s.end, 'text': s.text.strip(),
                                'words': [{'w': w.word.strip(), 's': w.start, 'e': w.end, 'p': w.probability} for w in s.words]})
    with open(f[:-4] + '.json', 'w', encoding='utf-8') as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print(f, ' | '.join(s['text'] for s in out['segments']))
