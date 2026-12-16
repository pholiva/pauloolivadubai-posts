import sys,subprocess,numpy as np,cv2,wave
from PIL import Image,ImageDraw,ImageFont,ImageFilter
sys.path.insert(0,'/home/claude/repo/tools/reel'); import music
F='/home/claude/repo/tools/podcast/fonts/'; W,H,FPS=1080,1920,30
TAN=(250,208,128); WHT=(255,255,255)
which='1'; still='still' in sys.argv; import json
music.BPM=124.0
music.CHORDS=[[52,55,59,64],[48,52,55,60],[55,59,62,67],[50,54,57,62]]
music.ROOTS=[28,24,31,26]; music.ARP=[[64,67,71,76],[60,64,67,72],[67,71,74,79],[66,69,74,78]]
music.rng=np.random.default_rng(33)
PL={int(k):v for k,v in json.load(open('plate.json')).items()}
# tiro: entrada, saida, batidas, transicao, (cx,cy,largura0,largura1,rotacao), fonte
SH=[(0.3,2.3,4,None,(735,922,945,890,9),0),
    (4.4,6.1,4,'zoom',(1000,1270,650,610,0),0),
    (6.9,8.3,3,'whip',(760,915,955,900,9),0),(12.2,13.6,3,'punch',(690,660,700,640,9),0),
    (2.4,3.9,4,'leak',(800,560,600,540,9),0),
    (10.3,12.2,4,'whip',(735,912,900,950,9),0),
    (4.9,7.2,4,'zoom',None,1),
    (16.35,17.75,3,'whip',(760,928,1000,1000,0),0),(18.35,19.6,3,'punch',(860,1000,940,900,0),0),
    (8.35,12.15,8,'leak',(745,912,900,960,9),0)]
TX=[(0,4,[("Neymar vai ser",84,0),("MEU VIZINHO",118,1)],1200),
    (4,8,[("e ele nem sabe",88,0),("ainda",120,1)],420),
    (8,14,[("Ele comprou uma",76,0),("cobertura bem aqui",80,1)],1200),
    (14,18,[("AED 200 milhões",100,1)],1200),
    (18,22,[("com elevador que",78,0),("sobe com o carro",84,1)],1200),
    (22,26,[("Bugatti Residences",80,1),("em Business Bay",80,0)],1060),
    (26,32,[("Enquanto a obra",78,0),("não fica pronta",78,0),("eu vou de Audi",100,1)],430),
    (32,40,[("Neymar, bora um futevôlei",62,0),("na praia do prédio?",84,1)],1120)]
sig_b=34.5; drop=4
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
    sh=Image.new('RGBA',im.size,(0,0,0,0)); sh.putalpha(im.split()[3].point(lambda v:v)); sh=sh.filter(ImageFilter.GaussianBlur(16)); sh.putalpha(sh.split()[3].point(lambda v:min(255,int(v*1.5))))
    sh.alpha_composite(im); return np.array(sh)
def over(fr,a,cx,cy,op=1.,sc=1.):
    if sc!=1: a=cv2.resize(a,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA)
    h,w=a.shape[:2]; x=int(cx-w/2); y=int(cy-h/2); x0,y0=max(x,0),max(y,0); x1,y1=min(x+w,W),min(y+h,H)
    s=a[y0-y:y1-y,x0-x:x1-x].astype(np.float32); al=s[...,3:]/255*op; r=fr[y0:y1,x0:x1]
    r[:]=(r*(1-al)+s[...,2::-1]*al).astype(np.uint8)
TB=[(a*BEAT,b*BEAT,block(l),y) for a,b,l,y in TX]
f=ImageFont.truetype(F+'MrsSaintDelafield-Regular.ttf',210); bb=f.getbbox('Paulo Oliva')
S=Image.new('RGBA',(bb[2]-bb[0]+120,bb[3]-bb[1]+120)); ImageDraw.Draw(S).text((60-bb[0],60-bb[1]),'Paulo Oliva',font=f,fill=TAN+(255,),stroke_width=1,stroke_fill=TAN+(255,))
q=Image.new('RGBA',S.size); q.putalpha(S.split()[3].point(lambda v:v*200//255)); q=q.filter(ImageFilter.GaussianBlur(12)); q.alpha_composite(S); SIG=np.array(q)
f=ImageFont.truetype(F+'Jost-Medium.ttf',30); t='SIMPLE CHOICES · DUBAI'; w=sum(f.getlength(c)+8 for c in t)
e=Image.new('RGBA',(int(w)+10,60)); d=ImageDraw.Draw(e); x=5
for c in t: d.text((x,8),c,font=f,fill=WHT+(255,)); x+=f.getlength(c)+8
END=np.array(e)
yy=np.linspace(0,1,H)
def grad(bot): # escurece teto (texto) e, no fim, o chao (assinatura)
    g=1-.42*np.clip((yy-.47)/.13,0,1)*(1-.45*np.clip((yy-.76)/.12,0,1))-bot*.42*np.clip((yy-.55)/.16,0,1)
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
SRC=[None,None]
def load(i):
    cap=cv2.VideoCapture(['mezz.mp4','repo/reels-src/bugatti/out/flight.mp4'][i]); return cap
def shade(im,k):
    if k in PL and (k<440 or 484<k<518):
        x,y,_=PL[k]; mir=100<k<200; y+=0 if mir else 14 if k<200 else 4; w,h=100,52
        r=im[y-h:y+h,x-w:x+w]; m=np.zeros(r.shape[:2],np.uint8); cv2.ellipse(m,(w,h),(74,20 if mir else 34),14,0,360,255,-1); m=cv2.GaussianBlur(m,(0,0),5)[...,None]/255.
        r[:]=(r*(1-m)+cv2.GaussianBlur(r,(0,0),13)*m).astype(np.uint8)
    return im
def frame(st,t,p,s):
    n=t*30; i=int(n); fr=n-i
    while st['i']<i+1:
        ok,im=st['cap'].read()
        if not ok: break
        st['i']+=1; st['a'],st['b']=st['b'],(shade(im,st['i']) if s[5]==0 else im)
    a=st['a'] if st['a'] is not None else st['b']
    im=a if fr<.12 else st['b'] if fr>.88 else cv2.addWeighted(a,1-fr,st['b'],fr,0)
    if s[5]: return zoomf(cv2.convertScaleAbs(im,alpha=1.45),1+.06*p)
    cx,cy,w0,w1,rot=s[4]; w=w0+(w1-w0)*p; z=W/w; R=np.deg2rad(rot); C,Sn=np.cos(R)*z,np.sin(R)*z
    M=np.float32([[C,Sn,W/2-C*cx-Sn*cy],[-Sn,C,H/2+Sn*cx-C*cy]])
    q=cv2.transform(np.float32([[[0,0],[W,0],[0,H],[W,H]]]),cv2.invertAffineTransform(M))[0]
    if still and (q.min()<-3 or q[:,0].max()>1395 or q[:,1].max()>1859): print('FORA',s[0],q.round().tolist())
    im=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    g=cv2.cvtColor(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR); return cv2.addWeighted(im,.84,g,.16,0)
def compose(k,im,si):
    t=k/FPS
    n=SH[si][3]; L=LEN[n]
    if n and k-FB[si]<L: im=trans(im,n,(k-FB[si]+.5)/L)
    if si+1<len(SH):
        n=SH[si+1][3]; L=LEN[n]
        if n and FB[si+1]-k<=L: im=trans(im,n,-(FB[si+1]-k-.5)/L)
    b=min(10,max(0,int((t-sig_b*BEAT+.4)/.5*10))); im=cv2.multiply(im,GB[b],scale=1/255)
    for a,e,g,ty in TB:
        if a<=t<e-1e-6:
            u=(t-a)/.17; first=a==0
            o=1 if first else ease(u*1.5); o=min(o,ease((e-t)/.1)) if e<TOT-.1 else o
            over(im,g,W/2,ty,o,1 if first else 1+.14*(1-out3(u)))
    ts=t-sig_b*BEAT
    if ts>0:
        a=SIG.copy(); w=a.shape[1]; m=np.clip((ease(ts/1.35)*(w+90)-np.arange(w))/90,0,1); a[...,3]=(a[...,3]*m).astype(np.uint8)
        over(im,a,W/2,1360); 
        if ts>.8: over(im,END,W/2,1490,ease((ts-.8)/.4))
    return im
if still:
    ks=[int(x*BEAT*FPS) for x in [0,3,5.5,7.5,9.5,12.5,16,20,23,25,27,28.5,30.5,33.5,36,39.5]]
else:
    ks=range(N); enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','17','-profile:v','high','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709',f'v{which}.mp4'],stdin=subprocess.PIPE)
cur=-1; ims=[]
for k in ks:
    si=max(i for i in range(len(SH)) if FB[i]<=k); sh=SH[si]; a,b=sh[:2]
    p=(k-FB[si])/(FB[si+1]-FB[si]); t=a+(b-a)*p
    if si!=cur or still:
        cur=si; cap=load(sh[5]); i0=int((t if still else a)*30); cap.set(cv2.CAP_PROP_POS_FRAMES,i0); st={'i':i0-1,'a':None,'b':None,'cap':cap}
    im=compose(k,frame(st,t,p,sh),si)
    if still: ims.append(cv2.resize(im,(340,604),interpolation=cv2.INTER_AREA))
    else: enc.stdin.write(im.tobytes())
if still:
    while len(ims)%6: ims.append(ims[0]*0)
    cv2.imwrite(f's{which}.jpg',np.vstack([np.hstack(ims[i:i+6]) for i in range(0,len(ims),6)])); sys.exit()
enc.stdin.close(); enc.wait()
music.render(TOT,drop*BEAT,sig_b*BEAT,f'm{which}.wav')
# whoosh em cada transicao
SR=44100; fx=np.zeros(int(TOT*SR)+SR); r=np.random.default_rng(3)
for i,s in enumerate(SH):
    if s[3] in('whip','zoom','leak'):
        n=int(.5*SR); u=np.linspace(0,1,n); w=music.bp(r.standard_normal(n),500,5200,1)*np.exp(-((u-.62)/.17)**2)*.16
        j=int(B[i]*SR-.62*n); fx[max(j,0):j+n]+=w[max(-j,0):]
with wave.open('fx.wav','wb') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((fx.clip(-1,1)*32767).astype('<i2').tobytes())
subprocess.run(['ffmpeg','-v','error','-y','-i',f'v{which}.mp4','-i',f'm{which}.wav','-i','fx.wav','-filter_complex',f'[1:a][2:a]amix=inputs=2:normalize=0,alimiter=limit=0.89:level=false,afade=t=out:st={TOT-.6}:d=0.6[a]','-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-ar','48000','-t',str(TOT),'-movflags','+faststart','Reel Neymar meu vizinho.mp4'],check=True)
print(which,TOT)
