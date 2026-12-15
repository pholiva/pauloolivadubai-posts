import sys,subprocess,numpy as np,cv2,wave
from PIL import Image,ImageDraw,ImageFont,ImageFilter
sys.path.insert(0,'/home/claude/repo/tools/reel'); import music
F='/home/claude/repo/tools/podcast/fonts/'; W,H,FPS=1080,1920,30
TAN=(224,190,140); WHT=(255,255,255)
which=sys.argv[1]; still='still' in sys.argv
# tiros: (entrada, saida no bruto, batidas, transicao de entrada, enquadramento cx,cy,zoom0,zoom1)
if which=='1':
    music.BPM=122.0; sig_b=26
    SH=[(3.05,3.75,1,None),(12.9,13.4,1,'punch'),(16.6,17.1,1,'punch'),(25.7,26.2,1,'punch'),
        (2.4,4.0,4,'zoom'),(7.55,8.4,2,'punch'),
        (12.1,14.0,4,'whip'),(14.1,15.15,2,'punch'),
        (15.95,17.9,4,'leak'),(19.7,21.0,2,'punch'),
        (25.4,26.6,4,'whip'),(26.6,27.1,2,'punch'),
        (9.9,11.7,6,'leak')]
    TX=[(0,4,[("Você só pode",78,0),("levar UM pra casa",92,1)]),
        (4,10,[("1",300,1),("a G turquesa",70,0)]),(10,16,[("2",300,1),("o dourado fosco",70,0)]),
        (16,22,[("3",300,1),("carbono com laranja",70,0)]),(22,28,[("4",300,1),("o branco de asa",70,0)]),
        (28,34,[("Qual você leva?",92,0),("Comenta o número",70,1)])]
    sig_b=29; drop=4
else:
    music.BPM=126.0
    music.CHORDS=[[53,57,60,64],[55,59,62,67],[57,60,64,67],[52,55,59,64]]
    music.ROOTS=[29,31,33,28]; music.ARP=[[65,69,72,76],[67,71,74,79],[69,72,76,79],[64,67,71,76]]
    music.rng=np.random.default_rng(21)
    SH=[(16.2,18.4,4,None),(3.0,4.1,4,'whip'),
        (25.4,26.8,4,'zoom'),(12.3,14.2,4,'whip'),
        (21.0,22.7,4,'leak'),(4.55,5.6,4,'whip'),
        (19.1,20.9,4,'zoom'),(14.1,15.15,3,'punch'),
        (0.0,1.05,9,'leak')]
    TX=[(0,4,[("Quem faz",78,0),("esse carro",100,1)]),(4,8,[("e esse aqui também",78,0)]),
        (8,16,[("assinou um prédio",84,0),("em Dubai",110,1)]),
        (16,24,[("48 andares",110,1),("em Meydan Horizon",74,0)]),
        (24,31,[("O primeiro residencial",70,0),("MANSORY do mundo",80,1)]),
        (31,40,[("Você moraria lá",84,0),("ou só levava o carro?",76,1)])]
    sig_b=34; drop=8
BEAT=60/music.BPM; music.BEAT=BEAT; music.BAR=BEAT*4
NB=sum(s[2] for s in SH); TOT=NB*BEAT; N=round(TOT*FPS)
ease=lambda x:(lambda x:x*x*(3-2*x))(min(max(x,0.),1.)); out3=lambda x:1-(1-min(max(x,0.),1.))**3

def block(lines):
    fs=[ImageFont.truetype(F+'Montserrat-ExtraBold.ttf',s) for _,s,_ in lines]
    bb=[f.getbbox(t) for f,(t,_,_) in zip(fs,lines)]
    P=50; w=max(b[2]-b[0] for b in bb); gap=22; h=sum(b[3]-b[1] for b in bb)+gap*(len(bb)-1)
    assert w<=930,(lines,w)
    im=Image.new('RGBA',(w+2*P,h+2*P),(0,0,0,0)); d=ImageDraw.Draw(im); y=P
    for f,b,(t,_,hi) in zip(fs,bb,lines):
        d.text((P+(w-(b[2]-b[0]))//2-b[0],y-b[1]),t,font=f,fill=(TAN if hi else WHT)+(255,)); y+=b[3]-b[1]+gap
    sh=Image.new('RGBA',im.size,(0,0,0,0)); sh.putalpha(im.split()[3].point(lambda v:v*200//255)); sh=sh.filter(ImageFilter.GaussianBlur(14))
    sh.alpha_composite(im); return np.array(sh)
def over(fr,a,cx,cy,op=1.,sc=1.):
    if sc!=1: a=cv2.resize(a,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA)
    h,w=a.shape[:2]; x=int(cx-w/2); y=int(cy-h/2); x0,y0=max(x,0),max(y,0); x1,y1=min(x+w,W),min(y+h,H)
    s=a[y0-y:y1-y,x0-x:x1-x].astype(np.float32); al=s[...,3:]/255*op; r=fr[y0:y1,x0:x1]
    r[:]=(r*(1-al)+s[...,2::-1]*al).astype(np.uint8)
TB=[(a*BEAT,b*BEAT,block(l)) for a,b,l in TX]
f=ImageFont.truetype(F+'MrsSaintDelafield-Regular.ttf',210); bb=f.getbbox('Paulo Oliva')
S=Image.new('RGBA',(bb[2]-bb[0]+120,bb[3]-bb[1]+120)); ImageDraw.Draw(S).text((60-bb[0],60-bb[1]),'Paulo Oliva',font=f,fill=TAN+(255,),stroke_width=1,stroke_fill=TAN+(255,))
q=Image.new('RGBA',S.size); q.putalpha(S.split()[3].point(lambda v:v*200//255)); q=q.filter(ImageFilter.GaussianBlur(12)); q.alpha_composite(S); SIG=np.array(q)
f=ImageFont.truetype(F+'Jost-Medium.ttf',30); t='SIMPLE CHOICES · DUBAI'; w=sum(f.getlength(c)+8 for c in t)
e=Image.new('RGBA',(int(w)+10,60)); d=ImageDraw.Draw(e); x=5
for c in t: d.text((x,8),c,font=f,fill=WHT+(255,)); x+=f.getlength(c)+8
END=np.array(e)
yy=np.linspace(0,1,H)
def grad(bot): # escurece teto (texto) e, no fim, o chao (assinatura)
    g=1-0.30*np.clip((.42-yy)/.2,0,1)-bot*.72*np.clip((yy-.6)/.16,0,1)
    return np.repeat(np.repeat((g*255).astype(np.uint8)[:,None,None],W,1),3,2)
GB=[grad(k/10) for k in range(11)]
X,Y=np.meshgrid(np.linspace(0,1,270),np.linspace(0,1,480))
def zoomf(im,z):
    return im if abs(z-1)<.002 else cv2.warpAffine(im,np.float32([[z,0,W/2*(1-z)],[0,z,H/2*(1-z)]]),(W,H),flags=cv2.INTER_LINEAR)
def trans(im,kind,p):  # p: -1..0 saindo, 0..1 entrando
    a=1-abs(p)
    if kind=='whip':
        k=int(260*a**1.3)|1; dx=(-520*a*a if p<0 else 520*a*a)
        im=cv2.warpAffine(im,np.float32([[1,0,dx],[0,1,0]]),(W,H),borderMode=cv2.BORDER_REFLECT)
        return cv2.blur(im,(k,1))
    if kind=='zoom':
        z=1+.5*a*a; acc=zoomf(im,z)
        for i in range(1,9): acc=cv2.addWeighted(acc,i/(i+1),zoomf(im,z*(1+.022*a*i)),1/(i+1),0)
        return cv2.add(acc,np.full_like(acc,(int(45*a**2),int(90*a**2),int(130*a**2))))
    if kind=='leak':
        c=.15+.35*(p+1); g=np.exp(-((X+.35*Y-c*1.2)/.28)**2)*a
        L=np.dstack([g*70,g*150,g*255]).clip(0,255).astype(np.uint8); return cv2.add(im,cv2.resize(L,(W,H)))
    if kind=='punch': return zoomf(im,1+.09*a) if p>=0 else im
    return im
LEN={'whip':5,'zoom':5,'leak':11,'punch':6,None:1}
B=np.cumsum([0]+[s[2] for s in SH])*BEAT; FB=[round(b*FPS) for b in B]
def grab(cap,state,t):
    """quadro com mistura entre vizinhos, pro slow ficar liso"""
    k=t*60; i=int(k); fr=k-i
    while state['i']<i+1:
        ok,im=cap.read()
        if not ok: break
        state['a'],state['b']=state.get('b'),im; state['i']+=1
    a=state['a'] if state['a'] is not None else state['b']
    return a if fr<.15 else state['b'] if fr>.85 else cv2.addWeighted(a,1-fr,state['b'],fr,0)
def compose(k,im,si):
    t=k/FPS
    n=SH[si][3]; L=LEN[n]
    if n and k-FB[si]<L: im=trans(im,n,(k-FB[si]+.5)/L)
    if si+1<len(SH):
        n=SH[si+1][3]; L=LEN[n]
        if n and FB[si+1]-k<=L: im=trans(im,n,-(FB[si+1]-k-.5)/L)
    b=min(10,max(0,int((t-sig_b*BEAT+.4)/.5*10))); im=cv2.multiply(im,GB[b],scale=1/255)
    for a,e,g in TB:
        if a<=t<e-1e-6:
            u=(t-a)/.17; first=a==0
            o=1 if first else ease(u*1.5); o=min(o,ease((e-t)/.1)) if e<TOT-.1 else o
            over(im,g,W/2,470,o,1 if first else 1+.14*(1-out3(u)))
    ts=t-sig_b*BEAT
    if ts>0:
        a=SIG.copy(); w=a.shape[1]; m=np.clip((ease(ts/1.35)*(w+90)-np.arange(w))/90,0,1); a[...,3]=(a[...,3]*m).astype(np.uint8)
        over(im,a,W/2,1360); 
        if ts>.8: over(im,END,W/2,1490,ease((ts-.8)/.4))
    return im
if still:
    ks=[int(x*BEAT*FPS) for x in ([.5,2.5,6,9,12,15,18,21,24.5,27.3,33] if which=='1' else [1,5.5,10,14,18,22,26,30,33,39])]+[FB[4],FB[6]-1,FB[8]+3]
else:
    ks=range(N); enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','17','-profile:v','high','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709',f'v{which}.mp4'],stdin=subprocess.PIPE)
cur=-1; ims=[]
for k in ks:
    si=max(i for i in range(len(SH)) if FB[i]<=k); a,b=SH[si][:2]
    if si!=cur or still:
        cur=si; cap=cv2.VideoCapture('mezz.mp4')
    p=(k-FB[si])/(FB[si+1]-FB[si]); pr=p if SH[si][2]<4 else .55*p+.45*out3(p)   # rampa: entra rapido e segura no carro
    t=a+(b-a)*pr
    if k==FB[si] or still:
        i0=int((t if still else a)*60); cap.set(cv2.CAP_PROP_POS_FRAMES,i0); st={'i':i0-1,'a':None,'b':None}
    im=compose(k,zoomf(grab(cap,st,t),1.0+.035*p),si)
    if still: ims.append(cv2.resize(im,(300,533),interpolation=cv2.INTER_AREA))
    else: enc.stdin.write(im.tobytes())
if still:
    while len(ims)%7: ims.append(ims[0]*0)
    cv2.imwrite(f's{which}.jpg',np.vstack([np.hstack(ims[i:i+7]) for i in range(0,len(ims),7)])); sys.exit()
enc.stdin.close(); enc.wait()
music.render(TOT,drop*BEAT,sig_b*BEAT,f'm{which}.wav')
# whoosh em cada transicao
SR=44100; fx=np.zeros(int(TOT*SR)+SR); r=np.random.default_rng(3)
for i,s in enumerate(SH):
    if s[3] in('whip','zoom','leak'):
        n=int(.5*SR); u=np.linspace(0,1,n); w=music.bp(r.standard_normal(n),500,5200,1)*np.exp(-((u-.62)/.17)**2)*.16
        j=int(B[i]*SR-.62*n); fx[max(j,0):j+n]+=w[max(-j,0):]
with wave.open('fx.wav','wb') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((fx.clip(-1,1)*32767).astype('<i2').tobytes())
subprocess.run(['ffmpeg','-v','error','-y','-i',f'v{which}.mp4','-i',f'm{which}.wav','-i','fx.wav','-filter_complex',f'[1:a][2:a]amix=inputs=2:normalize=0,alimiter=limit=0.89:level=false,afade=t=out:st={TOT-.6}:d=0.6[a]','-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-ar','48000','-t',str(TOT),'-movflags','+faststart',f'Reel_{which}_MANSORY.mp4'],check=True)
print(which,TOT)
