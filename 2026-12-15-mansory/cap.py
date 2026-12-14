import json, re, subprocess, sys
SRC="/mnt/user-data/uploads/copy_4F29D4AC-2AA7-45A3-88E2-3B2B26418C34.mov"
FONTS="/home/claude/pauloolivadubai-posts/tools/podcast/fonts"
TOT=35.8; TAN="&H007EA9C8&"; WH="&H00FFFFFF&"
d=json.load(open('/home/claude/pauloolivadubai-posts/reels-src/2026-12-15-showroom/voice/fala.json'))
W=[{'w':w['w'],'s':w['s'],'e':w['e']} for s in d['segments'] for w in s['words']]
FIX={'Mansoury':'MANSORY','mobiliário.':'imobiliário.','Maiden':'Meydan'}
for w in W:
    for a,b in FIX.items(): w['w']=w['w'].replace(a,b)
# "40, 60" -> "40/60"
for i,w in enumerate(W):
    if w['w']=='40,' and i+1<len(W) and W[i+1]['w'].startswith('60'):
        w['w']='40/60'+W[i+1]['w'][2:]; w['e']=W[i+1]['e']; W[i+1]['w']=''
W=[w for w in W if w['w']]
for w in W: print(w['w'],end=' ')
print()
HI={'luxo','mansory','meydan','horizon','dubai','exclusivos','exclusividade','valorização','supercarros?','40/60','primeiro','mundo','planeta.'}
def ts(t): return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
def esc(t): return t.replace('{','(').replace('}',')')
# groups
G=[];cur=[]
for i,w in enumerate(W):
    if cur and (len(cur)>=4 or len(' '.join(x['w'] for x in cur+[w]))>22 or w['s']-cur[-1]['e']>0.45 or re.search(r'[.,?]$',cur[-1]['w'])):
        G.append(cur);cur=[]
    cur.append(w)
G.append(cur)
L=["[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 2\nScaledBorderAndShadow: yes\n",
"[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
"Style: Cap,Montserrat ExtraBold,70,&H00FFFFFF,&H00FFFFFF,&H00101010,&H96000000,0,0,0,0,100,100,0,0,1,4.5,3,5,70,70,0,1",
"Style: Sig,Mrs Saint Delafield,160,&H007EA9C8,&H00FFFFFF,&H90000000,&H50000000,0,0,0,0,100,100,0,0,1,2.5,3,5,0,0,0,1",
"Style: End,Jost Med,28,&H00FFFFFF,&H00FFFFFF,&H00000000,&H78000000,0,0,0,0,100,100,8,0,1,0,2,5,0,0,0,1",
"\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
for gi,g in enumerate(G):
    gend=min(G[gi+1][0]['s'] if gi+1<len(G) else TOT, g[-1]['e']+0.6)
    for wi,w in enumerate(g):
        a=w['s'] if wi else g[0]['s']; b=g[wi+1]['s'] if wi+1<len(g) else gend
        if b-a<0.02: continue
        txt=[]
        for wj,x in enumerate(g):
            k=re.sub(r'[^\wà-úÀ-Ú/?.]','',x['w'].lower())
            col = wj==wi or k in HI or k.rstrip('.,?') in HI
            txt.append(('{\\c'+TAN+'}'+esc(x['w'])+'{\\c'+WH+'}') if col else esc(x['w']))
        pop='{\\fscx104\\fscy104\\t(0,90,\\fscx100\\fscy100)}' if wi==0 else ''
        L.append(f"Dialogue: 1,{ts(a)},{ts(b)},Cap,,0,0,0,,{{\\pos(540,1300)}}{pop}"+' '.join(txt))
s0=TOT-3.2
L.append(f"Dialogue: 3,{ts(s0)},{ts(TOT)},Sig,,0,0,0,,{{\\pos(540,1560)\\blur2\\clip(150,1440,150,1700)\\t(0,1500,\\clip(150,1440,940,1700))}}Paulo Oliva")
L.append(f"Dialogue: 3,{ts(s0+1)},{ts(TOT)},End,,0,0,0,,{{\\pos(540,1680)\\fad(500,0)}}SIMPLE CHOICES · DUBAI")
open('subs.ass','w').write('\n'.join(L)+'\n')
if len(sys.argv)>1:
    ims=[]
    for t in [1.0,8.0,14.0,27.0,34.5]:
        o=f"c_{t}.jpg"; ims.append(o)
        subprocess.run(["ffmpeg","-v","error","-y","-ss",str(t),"-i",SRC,"-vf",f"setpts=PTS+{t}/TB,ass=subs.ass:fontsdir={FONTS},scale=320:-1","-frames:v","1",o],check=True)
    subprocess.run(["ffmpeg","-v","error","-y"]+sum([["-i",x] for x in ims],[])+["-filter_complex",f"hstack={len(ims)}","check.jpg"],check=True)
else:
    subprocess.run(["ffmpeg","-v","error","-y","-i",SRC,"-vf",f"ass=subs.ass:fontsdir={FONTS},format=yuv420p","-c:v","libx264","-preset","veryfast","-crf","18","-profile:v","high","-c:a","aac","-b:a","192k","-movflags","+faststart","reel_mansory.mp4"],check=True)
