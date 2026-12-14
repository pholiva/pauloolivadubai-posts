import subprocess, numpy as np
from PIL import Image
SRC="/mnt/user-data/uploads/ScreenRecording_12-10-2026_20-21-53_1.mov"
FONTS="/home/claude/repo/tools/podcast/fonts"
W,H,TOT=1080,1920,16.9
TAN="&H007EA9C8&"; WH="&H00FFFFFF&"
def ts(t):
    h=int(t//3600); m=int(t%3600//60); s=t%60
    return f"{h}:{m:02d}:{s:05.2f}"
def hi(txt, words):
    for w in words: txt=txt.replace(w,"{\\c"+TAN+"}"+w+"{\\c"+WH+"}")
    return txt
P=[(0.0,2.9,"Por que tanto\\Nbrasileiro rico\\Ntá vindo pra cá?",["brasileiro rico"]),
   (2.9,5.36,"Zero imposto\\Nno aluguel e na venda",["Zero imposto"]),
   (5.36,7.82,"Moeda atrelada\\Nao dólar",["dólar"]),
   (7.82,10.28,"Golden Visa\\Nde 10 anos",["Golden Visa"]),
   (10.28,13.7,"E uma vista que\\Nnenhuma cidade\\Ndo Brasil tem",["nenhuma cidade"])]
L=["[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 2\nScaledBorderAndShadow: yes\n",
"[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
"Style: T,Montserrat ExtraBold,82,&H00FFFFFF,&H00FFFFFF,&H00000000,&H8C000000,0,0,0,0,100,100,0,0,1,0,4,5,60,60,0,1",
"Style: Sig,Mrs Saint Delafield,172,&H007EA9C8,&H00FFFFFF,&H90000000,&H50000000,0,0,0,0,100,100,0,0,1,2.5,3,5,0,0,0,1",
"Style: End,Jost Med,28,&H00FFFFFF,&H00FFFFFF,&H00000000,&H78000000,0,0,0,0,100,100,8,0,1,0,2,5,0,0,0,1",
"\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
for i,(a,b,t,k) in enumerate(P):
    pop="" if i==0 else "\\fscx112\\fscy112\\t(0,140,\\fscx100\\fscy100)"
    L.append(f"Dialogue: 1,{ts(a)},{ts(b)},T,,0,0,0,,{{\\pos(540,1530)\\blur0.8\\fad({0 if i==0 else 80},120){pop}}}"+hi(t,k))
s0=13.7
L.append(f"Dialogue: 3,{ts(s0)},{ts(TOT)},Sig,,0,0,0,,{{\\pos(540,1560)\\blur2\\clip(130,1420,130,1720)\\t(0,1500,\\clip(130,1420,950,1720))}}Paulo Oliva")
L.append(f"Dialogue: 3,{ts(s0+1.0)},{ts(TOT)},End,,0,0,0,,{{\\pos(540,1690)\\fad(500,0)}}SIMPLE CHOICES · DUBAI")
open("subs.ass","w").write("\n".join(L)+"\n")
# soft dark gradient top + bottom for legibility
y=np.linspace(0,1,H)[:,None]
a=np.clip((0.2-y)/0.2,0,1)*0.3+np.clip((y-0.62)/0.16,0,1)**1.3*0.72
img=np.zeros((H,W,4),np.uint8); img[...,3]=(np.repeat(a,W,1)*255).astype(np.uint8)
Image.fromarray(img,"RGBA").save("grad.png")
fc=(f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},setsar=1,fps=30,"
    "eq=contrast=1.04:saturation=1.08[v];"
    f"[1:v]format=rgba[g];[v][g]overlay=0:0:shortest=1,ass=subs.ass:fontsdir={FONTS},"
    f"fade=t=out:st={TOT-0.5}:d=0.5,format=yuv420p[vo];"
    f"[2:a]atrim=0:{TOT},asetpts=PTS-STARTPTS,volume=0.9,afade=t=out:st={TOT-1.2}:d=1.2[ao]")
cmd=["ffmpeg","-v","error","-y","-i",SRC,"-loop","1","-framerate","30","-i","grad.png","-i","music.wav",
     "-filter_complex",fc,"-map","[vo]","-map","[ao]","-t",str(TOT),"-c:v","libx264","-preset","veryfast","-crf","18",
     "-profile:v","high","-c:a","aac","-b:a","192k","-ar","48000","-movflags","+faststart","reel_brasileiro_rico_v2.mp4"]
import sys
if len(sys.argv)>1:  # stills
    for t in [0.5,3.4,6,8.5,11.5,15.8]:
        subprocess.run(["ffmpeg","-v","error","-y","-ss",str(t),"-i",SRC,"-loop","1","-i","grad.png","-filter_complex",
          f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1[v];[1:v]format=rgba[g];[v][g]overlay,"
          f"setpts=PTS+{t}/TB,ass=subs.ass:fontsdir={FONTS},scale=360:-1","-frames:v","1",f"s_{t}.jpg"],check=True)
else:
    subprocess.run(cmd,check=True)
