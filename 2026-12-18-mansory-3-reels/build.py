import sys,subprocess,numpy as np,cv2,wave
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,'/home/claude/repo/tools/reel'); import music
cv2.setNumThreads(2)
F='/home/claude/m3/fonts/'; MB=F+'Montserrat-ExtraBold.ttf'; W,H,FPS=1080,1920,30
G=(57,255,20); WH=(255,255,255)
which=sys.argv[1]; still='still' in sys.argv; LIST=None
# tiros: (entrada, saida no bruto, batidas, transicao)   textos: (batida ini, fim, linhas(texto,tam,verde))
if which=='1':
    music.BPM=124.0; drop=6; sig_b=22
    music.CHORDS=[[53,57,60,64],[52,55,59,64],[50,53,57,60],[55,59,62,65]]; music.ROOTS=[29,28,26,31]
    music.ARP=[[65,69,72,76],[64,67,71,76],[62,65,69,72],[67,71,74,77]]; music.rng=np.random.default_rng(31)
    SH=[(25.8,27.3,6,None),(27.78,28.68,4,'whip'),(12.2,14.2,4,'zoom'),(2.15,3.35,4,'whip'),(18.3,21.4,9,'leak')]
    TX=[(0,6,[("Essa Ferrari",84,0),("CUSTA MAIS",128,1),("que um apartamento",74,0),("de 2 quartos em Dubai",70,0)]),
        (6,10,[("Uma dessas tá à venda por",60,0),("R$ 5,7 MILHÕES",108,1)]),
        (10,14,[("O 2 quartos começa em",66,0),("R$ 4,9 MILHÕES",108,1)]),
        (14,18,[("E quem assina os dois",72,0),("É A MANSORY",122,1)]),
        (18,27,[("Com esse dinheiro",78,0),("você levava qual?",86,1)])]
    CAP=(26.2,[("Essa Ferrari",92,0),("CUSTA MAIS",142,1),("que um apartamento",84,0),("de 2 quartos",108,0)],'capa1.jpg')
elif which=='2':
    music.BPM=120.0; drop=6; sig_b=26
    music.CHORDS=[[57,60,64,67],[55,59,62,66],[60,64,67,71],[62,66,69,72]]; music.ROOTS=[33,31,36,26]
    music.ARP=[[69,72,76,79],[67,71,74,78],[72,76,79,83],[74,78,81,84]]; music.rng=np.random.default_rng(47)
    SH=[(2.0,3.9,6,None),(9.95,11.6,4,'whip'),(15.95,17.7,4,'zoom'),(4.55,5.75,4,'leak'),(12.0,14.3,4,'whip'),(25.3,27.2,9,'leak')]
    TX=[(0,6,[("Nesse prédio em Dubai",74,0),("O CARRO SOBE",118,1),("DE ELEVADOR",118,1)]),
        (6,10,[("São",70,0),("8 ANDARES",140,1),("só de garagem",78,0)]),
        (10,14,[("2 deles são VIP, com o carro",58,0),("EXPOSTO EM VITRINE",84,1)]),
        (14,18,[("Em algumas coberturas",70,0),("ELE FICA DENTRO",92,1),("DO APARTAMENTO",92,1)]),
        (18,22,[("O nome do prédio?",78,0),("MANSORY",150,1)]),
        (22,31,[("Qual desses você",80,0),("botava na sala?",92,1)])]
    CAP=(2.95,[("Nesse prédio",92,0),("O CARRO SOBE",122,1),("DE ELEVADOR",122,1)],'capa2.jpg')
else:
    music.BPM=126.0; drop=5; sig_b=25
    music.CHORDS=[[55,58,62,65],[51,55,58,62],[53,58,62,65],[53,57,60,65]]; music.ROOTS=[31,27,34,29]
    music.ARP=[[67,70,74,77],[63,67,70,74],[65,70,74,77],[65,69,72,77]]; music.rng=np.random.default_rng(58)
    SH=[(16.0,17.75,5,None),(12.1,13.9,4,'whip'),(7.2,8.25,4,'punch'),(22.1,22.95,4,'whip'),(0.0,0.95,4,'zoom'),(18.9,21.4,9,'leak')]
    TX=[(0,5,[("4 marcas de carro",84,0),("QUE ASSINAM",112,1),("PRÉDIO EM DUBAI",100,1)]),
        (21,30,[("Em qual delas",84,0),("você moraria?",100,1)])]
    LIST=(5,21,4,[("1  PAGANI","DaVinci Tower, já entregue"),("2  BUGATTI","Business Bay, em obra"),("3  MERCEDES","uma torre em Downtown e uma cidade"),("4  MANSORY","Meydan Horizon, entrega em 2028")])
    CAP=(16.9,[("4 marcas de carro",92,0),("QUE ASSINAM",112,1),("PRÉDIO EM",124,1),("DUBAI",150,1)],'capa3.jpg')
BEAT=60/music.BPM; music.BEAT=BEAT; music.BAR=BEAT*4
NB=sum(s[2] for s in SH); TOT=NB*BEAT; N=round(TOT*FPS)
ease=lambda x:(lambda x:x*x*(3-2*x))(min(max(x,0.),1.)); out3=lambda x:1-(1-min(max(x,0.),1.))**3
# cor: tira a nevoa do salao, segura os leds, um pouco mais de cor
x=np.arange(256)/255.; c=np.clip((x-.055)/.965,0,1)**1.16; c=c+.06*np.sin(2*np.pi*(c-.5))*.9*(c*(1-c)*4)
LUT=(np.clip(c,0,.985)*255).astype(np.uint8)
WB=np.dstack([np.clip(np.arange(256)*k,0,255) for k in (1.13,1.0,.94)]).astype(np.uint8)
def grade(im,t=0):
    if t>25: im=cv2.LUT(im,WB)
    im=cv2.LUT(im,LUT); g=cv2.cvtColor(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR); return cv2.addWeighted(im,.94,g,.06,0)
def shadowed(L,r=15,o=.92):
    a=np.asarray(L).astype(np.float32); al=a[...,3]/255; s=np.clip(cv2.GaussianBlur(al,(0,0),r)*1.5,0,1)*o
    oa=al+s*(1-al); return np.dstack([a[...,:3]*(al/np.maximum(oa,1e-4))[...,None],oa*255]).astype(np.uint8)
def block(lines,gap=26):
    fs=[ImageFont.truetype(MB,min(s,int(s*915/ImageFont.truetype(MB,s).getlength(t)))) for t,s,_ in lines]; P=70
    ws=[f.getlength(t) for f,(t,_,_) in zip(fs,lines)]; w=int(max(ws)); assert w<=925,(lines,ws)
    caps=[f.getbbox('H') for f in fs]; h=sum(c[3]-c[1] for c in caps)+(gap+10)*(len(lines)-1)+20
    im=Image.new('RGBA',(w+2*P,h+2*P)); d=ImageDraw.Draw(im); y=P
    for f,cb,wl,(t,_,hi) in zip(fs,caps,ws,lines):
        d.text((P+(w-wl)/2,y-cb[1]),t,font=f,fill=(G if hi else WH)+(255,)); y+=cb[3]-cb[1]+gap+10
    return shadowed(im)
def over(fr,a,cx,cy,op=1.,sc=1.):
    if op<=0: return
    if sc!=1: a=cv2.resize(a,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA)
    h,w=a.shape[:2]; x=int(cx-w/2); y=int(cy-h/2); x0,y0=max(x,0),max(y,0); x1,y1=min(x+w,W),min(y+h,H)
    s=a[y0-y:y1-y,x0-x:x1-x].astype(np.float32); al=s[...,3:]/255*op; r=fr[y0:y1,x0:x1]
    r[:]=(r*(1-al)+s[...,2::-1]*al).astype(np.uint8)
TB=[(a*BEAT,b*BEAT,block(l)) for a,b,l in TX]
def row(a,b):
    f1,f2=ImageFont.truetype(MB,84),ImageFont.truetype(F+'Jost-Medium.ttf',46); assert max(f1.getlength(a),104+f2.getlength(b))<900,(a,b,f2.getlength(b))
    im=Image.new('RGBA',(1040,250)); d=ImageDraw.Draw(im); n,t=a.split('  ')
    d.text((60,50),n,font=f1,fill=WH+(255,)); d.text((150,50),t,font=f1,fill=G+(255,)); d.text((152,146),b,font=f2,fill=WH+(255,)); return shadowed(im,13)
if LIST: LR=[row(*r) for r in LIST[3]]
def signature(sz=230):
    f=ImageFont.truetype(F+'MrsSaintDelafield-Regular.ttf',sz); bb=f.getbbox('Paulo Oliva')
    S=Image.new('RGBA',(bb[2]-bb[0]+140,bb[3]-bb[1]+140)); ImageDraw.Draw(S).text((70-bb[0],70-bb[1]),'Paulo Oliva',font=f,fill=WH+(255,),stroke_width=1,stroke_fill=WH+(255,)); return shadowed(S,12,.85)
SIG=signature()
f=ImageFont.truetype(F+'Jost-Medium.ttf',31); t='SIMPLE CHOICES · DUBAI'; w=sum(f.getlength(c)+8 for c in t)
e=Image.new('RGBA',(int(w)+80,120)); d=ImageDraw.Draw(e); xx=40
for c in t: d.text((xx,38),c,font=f,fill=WH+(255,)); xx+=f.getlength(c)+8
END=shadowed(e,9,.9)
yy=np.linspace(0,1,H)
def grad(top,bot):
    g=(1-top*np.clip((.60-yy)/.26,0,1))*(1-bot*np.clip((yy-.56)/.16,0,1)); return np.repeat(np.repeat((g*255).astype(np.uint8)[:,None,None],W,1),3,2)
TOP=.50 if LIST else .44
GB=[grad(TOP,.62*k/10) for k in range(11)]
X,Y=np.meshgrid(np.linspace(0,1,270),np.linspace(0,1,480))
def zoomf(im,z): return im if abs(z-1)<.002 else cv2.warpAffine(im,np.float32([[z,0,W/2*(1-z)],[0,z,H/2*(1-z)]]),(W,H),flags=cv2.INTER_LINEAR)
def trans(im,kind,p):
    a=1-abs(p)
    if kind=='whip':
        k=int(260*a**1.3)|1; dx=(-520*a*a if p<0 else 520*a*a); return cv2.blur(cv2.warpAffine(im,np.float32([[1,0,dx],[0,1,0]]),(W,H),borderMode=cv2.BORDER_REFLECT),(k,1))
    if kind=='zoom':
        z=1+.5*a*a; acc=zoomf(im,z)
        for i in range(1,9): acc=cv2.addWeighted(acc,i/(i+1),zoomf(im,z*(1+.022*a*i)),1/(i+1),0)
        return cv2.add(acc,np.full_like(acc,(int(45*a**2),int(80*a**2),int(110*a**2))))
    if kind=='leak':
        c=.15+.35*(p+1); g=np.exp(-((X+.35*Y-c*1.2)/.28)**2)*a; return cv2.add(im,cv2.resize(np.dstack([g*70,g*150,g*255]).clip(0,255).astype(np.uint8),(W,H)))
    if kind=='punch': return zoomf(im,1+.09*a) if p>=0 else im
    return im
LEN={'whip':5,'zoom':5,'leak':11,'punch':6,None:1}
B=np.cumsum([0]+[s[2] for s in SH])*BEAT; FB=[round(b*FPS) for b in B]
dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST); gx,gy=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32))
class Clip:
    def __init__(s,a,b):
        s.o=max(0,int(a*59.94)-3); n=int((b-a)*59.94)+8; cap=cv2.VideoCapture('mezz.mp4'); cap.set(cv2.CAP_PROP_POS_FRAMES,s.o); s.f=[]
        while len(s.f)<n:
            ok,im=cap.read()
            if not ok: break
            s.f.append(im)
        s.c=None
    def at(s,t,sp):  # sp = quadros do bruto por quadro de saida
        p=min(max(t*59.94-s.o,0),len(s.f)-1.001)
        if sp>2.6: return np.mean(s.f[max(0,int(p-sp*.4)):int(p+sp*.4)+1],0).astype(np.uint8)
        i=int(p); a=float(p-i)
        if a<.12: return s.f[i].copy()
        if a>.88: return s.f[i+1].copy()
        if not s.c or s.c[0]!=i:
            m=[cv2.resize(cv2.cvtColor(q,cv2.COLOR_BGR2GRAY),(360,640),interpolation=cv2.INTER_AREA) for q in s.f[i:i+2]]
            up=lambda f:cv2.resize(f,(W,H))*3; s.c=(i,up(dis.calc(m[0],m[1],None)),up(dis.calc(m[1],m[0],None)))
        _,f,b=s.c
        A=cv2.remap(s.f[i],gx-f[...,0]*a,gy-f[...,1]*a,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); C=cv2.remap(s.f[i+1],gx-b[...,0]*(1-a),gy-b[...,1]*(1-a),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        return cv2.addWeighted(A,1-a,C,a,0)
def tmap(si,k):
    a,b,_,_=SH[si]; p=(k-FB[si])/(FB[si+1]-FB[si]); m=.55 if si else .25; ph=p if si else .5+p/2   # abre e fecha rapido, segura no carro
    q=(p+m*np.sin(2*np.pi*p)/(2*np.pi)) if si else p-.25*np.sin(np.pi*p)/np.pi
    return a+(b-a)*q
def compose(k,im,si):
    t=k/FPS; n=SH[si][3]; L=LEN[n]
    if n and k-FB[si]<L: im=trans(im,n,(k-FB[si]+.5)/L)
    if si+1<len(SH):
        n=SH[si+1][3]; L=LEN[n]
        if n and FB[si+1]-k<=L: im=trans(im,n,-(FB[si+1]-k-.5)/L)
    im=cv2.multiply(im,GB[min(10,max(0,int((t-sig_b*BEAT+.4)/.5*10)))],scale=1/255)
    for a,e,g in TB:
        if a<=t<e-1e-6:
            u=(t-a)/.17; o=1 if a==0 else ease(u*1.5); o=min(o,ease((e-t)/.1)) if e<TOT-.1 else o
            over(im,g,W/2,max(500,230+g.shape[0]/2),o,1 if a==0 else 1+.14*(1-out3(u)))
    if LIST and LIST[0]*BEAT<=t<LIST[1]*BEAT:
        for i,r in enumerate(LR):
            u=(t-(LIST[0]+i*LIST[2])*BEAT)/.22
            if u>0: over(im,r,W/2+30-60*(1-out3(u)),350+i*178,ease(u*1.4)*min(1,ease((LIST[1]*BEAT-t)/.12)))
    ts=t-sig_b*BEAT
    if ts>0:
        a=SIG.copy(); w=a.shape[1]; m=np.clip((ease(ts/1.3)*(w+90)-np.arange(w))/90,0,1); a[...,3]=(a[...,3]*m).astype(np.uint8); over(im,a,W/2,1330)
        if ts>.75: over(im,END,W/2,1475,ease((ts-.75)/.4))
    return im
if 'capa' in sys.argv:
    t,lines,out=CAP; im=grade(Clip(t-.05,t+.1).at(t,1),t); im=cv2.multiply(im,grad(.60,.30),scale=1/255); b=block(lines,34)
    over(im,b,W/2,330+b.shape[0]/2); s=signature(170); over(im,s,W/2,1500); cv2.imwrite(out,im,[1,94]); sys.exit()
if still: ks=sorted({int(b*BEAT*FPS) for b in [.1]+[(a+e)/2 for a,e,_ in TX]+([LIST[0]+3,LIST[0]+11,LIST[1]-.7] if LIST else [])+[NB-.4]}|{FB[2]-2})
else:
    ks=range(N); enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','18','-maxrate','14M','-bufsize','20M','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709',f'v{which}.mp4'],stdin=subprocess.PIPE)
cur=-1; ims=[]
for k in ks:
    si=max(i for i in range(len(SH)) if FB[i]<=k)
    if si!=cur: cur=si; clip=None; clip=Clip(*SH[si][:2])
    t=tmap(si,k); sp=(tmap(si,k+1)-t)*59.94; p=(k-FB[si])/(FB[si+1]-FB[si])
    im=compose(k,zoomf(grade(clip.at(t,sp),t),1+.035*p),si)
    if still: ims.append(cv2.resize(im,(360,640),interpolation=cv2.INTER_AREA))
    else: enc.stdin.write(im.tobytes())
if still: cv2.imwrite(f's{which}.jpg',np.hstack(ims)); sys.exit()
enc.stdin.close(); assert enc.wait()==0
music.render(TOT,drop*BEAT,sig_b*BEAT,f'm{which}.wav')
SR=44100; fx=np.zeros(int(TOT*SR)+SR); r=np.random.default_rng(3)
for i,s in enumerate(SH):
    if s[3] in('whip','zoom','leak'):
        n=int(.5*SR); u=np.linspace(0,1,n); w=music.bp(r.standard_normal(n),500,5200,1)*np.exp(-((u-.62)/.17)**2)*.16; j=int(B[i]*SR-.62*n); fx[max(j,0):j+n]+=w[max(-j,0):]
with wave.open(f'fx{which}.wav','wb') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((fx.clip(-1,1)*32767).astype('<i2').tobytes())
subprocess.run(['ffmpeg','-v','error','-y','-i',f'v{which}.mp4','-i',f'm{which}.wav','-i',f'fx{which}.wav','-filter_complex',f'[1:a][2:a]amix=inputs=2:normalize=0,alimiter=limit=0.89:level=false,afade=t=out:st={TOT-.6}:d=0.6[a]','-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-ar','48000','-t',str(TOT),'-movflags','+faststart',f'reel{which}.mp4'],check=True)
print(which,TOT,N)
