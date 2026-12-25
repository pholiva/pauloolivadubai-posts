import subprocess,sys,os
from PIL import Image,ImageDraw,ImageFont,ImageFilter
A='/mnt/user-data/uploads/FWA_F4FC3031-570C-4CE8-A4D0-7255364A5A67.MOV'; B='/mnt/user-data/uploads/d38f836e-IMG_3139.mov'
LORA='/usr/share/fonts/truetype/google-fonts/Lora-Variable.ttf'
import glob; FIG=glob.glob('/root/.claude/skills/synced/*/reels-paulo/fonts/Figtree-Bold.ttf')[0]
W,H=1080,1920
def png(ls,y,tam,fonte,saida,flag=False,lh=1.22,s=.75):
    f=ImageFont.truetype(fonte,tam)
    if fonte==LORA: f.set_variation_by_axes([450])
    im=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(im)
    if flag:
        e=Image.new('RGBA',(136,128)); ImageDraw.Draw(e).text((0,0),'🇦🇪',font=ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf',109),embedded_color=True)
        e=e.crop(e.getbbox()); k=tam*1.25/e.height; e=e.resize((int(e.width*k),int(e.height*k)),Image.LANCZOS); im.alpha_composite(e,((W-e.width)//2,int(y-e.height-tam*.25)))
    for l in ls: d.text((W/2,y+tam*lh/2),l,font=f,fill=(255,255,255),anchor='mm'); assert f.getlength(l)<940,l; y+=tam*lh
    a=im.split()[3]; o=Image.new('RGBA',(W,H))
    for r,m in((18,s),(5,s)):
        z=Image.new('RGBA',(W,H)); z.putalpha(a.filter(ImageFilter.GaussianBlur(r)).point(lambda v:min(255,int(v*m)))); o.alpha_composite(z,(0,2))
    o.alpha_composite(im); o.save(saida)
R=[dict(n='reel-caminho-de-casa',v=A,de=2.0,ate=9.35,crop='crop=954:1696,',esc=1.0,ls=['Era o seu papel de parede.','Hoje é o seu caminho de casa.'],y=1200,t=56,f=LORA,flag=False,
  ct=8.55,cls=['Era papel','de parede.','Hoje é caminho','de casa.'],cy=1080,ctam=104),
 dict(n='reel-calma-2027',v=B,de=0.4,ate=6.4,crop='',esc=.8,ls=['Calma. Em 2027','é você aqui.'],y=930,t=66,f=FIG,flag=True,
  ct=4.55,cls=['Calma.','Em 2027 é','você aqui.'],cy=900,ctam=118)]
os.makedirs('out',exist_ok=True)
for r in R:
    base=r['crop']+'scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setsar=1,format=gbrp,colorchannelmixer=rr={0}:gg={0}:bb={0}'
    png(r['ls'],r['y'],r['t'],r['f'],'t.png',r['flag']); png(r['cls'],r['cy'],r['ctam'],r['f'],'c.png',r['flag'],1.14)
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(r['ct']),'-i',r['v'],'-i','c.png','-filter_complex',f"[0:v]{base.format(min(r['esc'],.88))}[a];[a][1:v]overlay=format=gbrp",'-frames:v','1','-q:v','2',f"out/{r['n']}-capa.jpg"],check=True)
    D=r['ate']-r['de']
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(r['de']),'-t',str(D),'-i',r['v'],'-i','t.png','-i','../n/musica.wav','-filter_complex',
     f"[0:v:0]setpts=PTS-STARTPTS,fps=30,{base.format(r['esc'])}[a];[a][1:v]overlay=format=gbrp,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[o];[2:a]atrim=0:{D},afade=t=out:st={D-.35:.3f}:d=0.35,loudnorm=I=-14:TP=-1.5:LRA=11[s]",
     '-map','[o]','-map','[s]','-t',str(D),'-c:v','libx264','-preset','medium','-crf','17','-maxrate','14M','-bufsize','24M','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-ar','48000','-map_metadata','-1','-movflags','+faststart',f"out/{r['n']}.mp4"],check=True)
