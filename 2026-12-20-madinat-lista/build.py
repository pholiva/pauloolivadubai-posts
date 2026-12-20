import sys,subprocess,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
cv2.setNumThreads(1)
W,H,N=1080,1920,300; G=(57,255,20); F='/home/claude/repo/tools/podcast/fonts/'
MV='/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
EMO=ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf',109)
def vf(p,sz,wg):
    f=ImageFont.truetype(p,sz); f.set_variation_by_axes([wg]); return f
CFG={
'1':dict(mus='m2.wav',top=295,cf=75,capa=[('w','Esse rio aqui'),('g','DUBAI INVENTOU')],tx=[
 '🏖️ Pega um terreno de praia em Dubai.','🌊 Cava mais de 3 km de canal.','🛶 Bota barquinho pra levar hóspede.',
 '🏰 Levanta hotel com cara de palácio.','🍽️ Abre mais de 40 restaurantes e bares.','🏠 E vende apê do lado por mais de\nR$ 4 milhões.',
 'Não tinha rio aqui.','Não tinha palácio.','Não é cenário de filme.','Inventaram o lugar primeiro\ne venderam a vista depois. 👀','*Isso se chama Dubai. 🇦🇪💎']),
'2':dict(mus='m3.wav',top=330,cf=150,capa=[('w','Morar em hotel'),('g','SEM CHECK-IN')],tx=[
 '🏨 Escolhe o hotel que você mais gosta.','🏠 Compra um apê com o nome dele na porta.','🛎️ Concierge 24 horas por dia.',
 '🚗 Manobrista pra cuidar do seu carro.','🧹 Arrumação quando você chamar.','🍳 Chef cozinhando dentro da sua casa.',
 'Você não fez check-in.','Ninguém te cobra diária.','Não tem hora pra sair do quarto.','A casa é sua e o hotel\ncuida dela pra você. 🔑','*Isso se chama Branded Residence. 💎']),
'3':dict(mus='m5.wav',top=330,cf=215,capa=[('w','Apê de R$ 32 milhões'),('g','SEM IR NO BANCO')],tx=[
 '🔑 Escolhe um apê de R$ 32 milhões.','📝 Assina com 20%: R$ 6,4 milhões.','🏢 Paga 30% enquanto a obra sobe.',
 '📅 A outra metade, só na entrega, em 2030.','🧾 Juros da construtora: zero.',
 'Você não foi no banco.','Não pegou financiamento.','Não pagou tudo de uma vez.','Travou o preço agora\ne vai pagando até 2030. 🔒','*Isso se chama comprar na planta\nem Dubai. 🇦🇪💎'])}
C=CFG[sys.argv[1]]
import re
ER=re.compile('([\U0001F1E6-\U0001F1FF]{2}|[\U0001F300-\U0001FAFF\u2600-\u27BF]\uFE0F?)')
SZ=43
def emoji(e,s):
    im=Image.new('RGBA',(180,160)); ImageDraw.Draw(im).text((10,10),e,font=EMO,embedded_color=True); im=im.crop(im.getbbox())
    k=s/max(im.size); return im.resize((round(im.width*k),round(im.height*k)),Image.LANCZOS)
def line(t,f,col):
    parts=[p for p in ER.split(t) if p]; es=int(SZ*1.12); w=0; it=[]
    for p in parts:
        if ER.fullmatch(p): im=emoji(p,es); it.append((w,im)); w+=es+3
        else: it.append((w,p)); w+=f.getlength(p)
    h=int(SZ*1.24); L=Image.new('RGBA',(int(w)+4,h+10)); d=ImageDraw.Draw(L)
    for x,p in it:
        if isinstance(p,str): d.text((x,h*.78+3),p,font=f,fill=col,anchor='ls')
        else: L.alpha_composite(p,(int(x)+(es-p.width)//2,max(0,(h+6-p.height)//2)))
    return L,w
def stack():
    im=Image.new('RGBA',(W,H)); y=C['top']; d=ImageDraw.Draw(im)
    for t in C['tx']:
        hot=t[0]=='*'; t=t.lstrip('*'); f=vf('Outfit.ttf',SZ,560 if hot else 400)
        ls=[line(x,f,G if hot else (16,16,16)) for x in t.split('\n')]
        bw=max(w for _,w in ls)+36; lh=int(SZ*1.24); bh=lh*len(ls)+24
        assert bw<=925,(t,bw)
        x0=(W-bw)/2; d.rectangle([x0,y,x0+bw,y+bh],fill=(10,10,10) if hot else (255,255,255)); yy=y+10
        for L,w in ls: im.alpha_composite(L,(int((W-w)/2),int(yy))); yy+=lh
        y+=bh+5
    print('fim do texto y=',y); return np.array(im),y
def shadow(im,layers):
    out=Image.new('RGBA',im.size); a=im.split()[3]
    for r,o in layers:
        s=Image.new('RGBA',im.size); s.putalpha(a.filter(ImageFilter.GaussianBlur(r)).point(lambda v:min(255,int(v*o)))); out.alpha_composite(s)
    out.alpha_composite(im); return np.array(out)
def prep(a): return cv2.cvtColor(a,cv2.COLOR_RGBA2BGRA)
ST,YE=stack(); ST=prep(ST)
f=ImageFont.truetype(F+'MrsSaintDelafield-Regular.ttf',215); b=f.getbbox('Paulo Oliva'); S=Image.new('RGBA',(b[2]-b[0]+120,b[3]-b[1]+120)); ImageDraw.Draw(S).text((60-b[0],60-b[1]),'Paulo Oliva',font=f,fill='white',stroke_width=1,stroke_fill='white'); SIG=prep(shadow(S,[(14,.9),(4,.6)]))
f=ImageFont.truetype(F+'Jost-Medium.ttf',27); t_='SIMPLE CHOICES · DUBAI'; e=Image.new('RGBA',(int(sum(f.getlength(c)+7 for c in t_))+80,90)); d=ImageDraw.Draw(e); x=40
for c in t_: d.text((x,25),c,font=f,fill='white'); x+=f.getlength(c)+7
END=prep(shadow(e,[(10,1.),(3,.7)]))
def over(fr,a,x,y,op=1.):
    h,w=a.shape[:2]; r=fr[y:y+h,x:x+w]; al=a[...,3:].astype(np.float32)/255*op; r[:]=(r*(1-al)+a[...,:3]*al).astype(np.uint8)
ys,xs=np.where(ST[...,3]>0); bx=(xs.min(),ys.min(),xs.max()+1,ys.max()+1); ST=ST[bx[1]:bx[3],bx[0]:bx[2]]
ease=lambda x:(lambda x:x*x*(3-2*x))(min(max(x,0.),1.))
SX,SY=(W-SIG.shape[1])//2,YE+5
cap=cv2.VideoCapture(f'b{sys.argv[1]}.mp4'); raw=[]
while len(raw)<N:
    ok,q=cap.read()
    if not ok: break
    raw.append(q)
assert len(raw)==N
def compose(k):
    im=raw[k].copy(); over(im,ST,bx[0],bx[1]); ts=k/30-7.6
    if ts>0:
        s=SIG.copy(); w=s.shape[1]; s[...,3]=(s[...,3]*np.clip((ease(ts/1.1)*(w+90)-np.arange(w))/90,0,1)).astype(np.uint8)
        over(im,s,SX,SY); o=ease((ts-.75)/.4)
        if o>0: over(im,END,(W-END.shape[1])//2,SY+SIG.shape[0]-55,o)
    return im
def capa():
    im=raw[C['cf']].copy(); yy=np.arange(H,dtype=np.float32)/H
    im=(im*(1-.55*np.exp(-((yy-.5)/.17)**2))[:,None,None]).astype(np.uint8)
    L=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(L); rows=[]
    for k,t in C['capa']:
        sz,wg=(84,700) if k=='w' else (190,900)
        while vf(MV,sz,wg).getlength(t)>(800 if k=='w' else 940) : sz-=2
        if k=='g' and sz<125:
            ws=t.split(); m=min(range(1,len(ws)),key=lambda i:abs(len(' '.join(ws[:i]))-len(' '.join(ws[i:])))); 
            two=[' '.join(ws[:m]),' '.join(ws[m:])]; sz=190
            while max(vf(MV,sz,wg).getlength(q) for q in two)>920: sz-=2
            rows+=[(q,sz,wg,G) for q in two]
        else: rows.append((t,sz,wg,(255,255,255) if k=='w' else G))
    hs=[r[1]*1.08+(18 if r[3]!=G else 0) for r in rows]; y=H/2-sum(hs)/2
    for (t,sz,wg,c),h in zip(rows,hs): d.text((W/2,y+h/2),t,font=vf(MV,sz,wg),fill=c,anchor='mm'); y+=h
    over(im,prep(shadow(L,[(24,1.),(7,.9)])),0,0); over(im,SIG,SX,int(y)+25); return im
if sys.argv[2]=='still':
    cv2.imwrite(f's{sys.argv[1]}.jpg',np.hstack([cv2.resize(q,(540,960),interpolation=cv2.INTER_AREA) for q in (compose(0),compose(299),capa())])); sys.exit()
cv2.imwrite(f'capa{sys.argv[1]}.jpg',capa(),[1,94])
out=f'reel{sys.argv[1]}.mp4'
en=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-i',C['mus'],'-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-map','0:v','-map','1:a','-c:v','libx264','-preset','medium','-crf','18','-maxrate','14M','-bufsize','22M','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-af','afade=t=out:st=9.75:d=0.25','-c:a','aac','-b:a','256k','-ar','48000','-t','10','-movflags','+faststart',out],stdin=subprocess.PIPE)
for k in range(N): en.stdin.write(compose(k).tobytes())
en.stdin.close(); sys.exit(en.wait())
