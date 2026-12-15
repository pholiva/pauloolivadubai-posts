import sys,subprocess,numpy as np,cv2,wave
from PIL import Image,ImageDraw,ImageFont,ImageFilter
sys.path.insert(0,'/home/claude/repo/tools/reel'); import music
F='/home/claude/repo/tools/podcast/fonts/'; W,H,FPS=1080,1920,30
R=sys.argv[1]; still='still' in sys.argv; capa='capa' in sys.argv
C={ # bpm, acordes, baixo, textos, cenas (arquivo,t0,t1,cx0,cx1,z0,z1)
'1':(128,[[57,60,64,67],[53,57,60,64],[60,64,67,71],[55,59,62,66]],[33,29,36,31],
 [["Dá pra comprar em Dubai","sem sair do Brasil?"],["Dá sim. E o imóvel","fica no seu nome"],["O contrato você assina","daí do Brasil mesmo"],["Na planta, o dinheiro fica","em conta protegida","e sai conforme a obra anda"],["E nem precisa de visto","pra comprar"],["Quer saber como?","Me chama no direct"]],
 [('254756',2.4,5.7,.25,.38,1,1),('254756',5.7,9.0,.38,.55,1,1),('254746',.5,3.8,.46,.54,1,1.03),('254746',3.8,7.1,.54,.64,1.03,1.06),('254748',.5,3.8,.36,.42,1,1),('254748',3.8,8.5,.42,.5,1,1.04)]),
'2':(126,[[53,57,60,64],[55,59,62,67],[57,60,64,67],[52,55,59,64]],[29,31,33,28],
 [["Em Dubai o inquilino","paga o aluguel adiantado"],["O normal aqui é pagar","em 1 a 4 cheques por ano"],["Tem dono que recebe","12 meses de uma vez só"],["E Dubai não cobra","imposto sobre esse aluguel"],["Agora já tem opção mensal,","mas o cheque ainda manda"],["Quer um imóvel assim?","Me chama no direct"]],
 [('100365',0,3.3,.2,.27,1,1),('100365',3.3,6.6,.27,.36,1,1.03),('264535',.2,3.6,.7,.72,1,1),('264535',3.6,8.5,.72,.74,1,1),('264535',11,16,.74,.7,1,1.03),('100365',9,13.7,.86,.76,1.05,1)]),
'3':(130,[[60,63,67,70],[56,60,63,67],[58,62,65,68],[55,58,62,65]],[36,32,34,31],
 [["Essas ilhas de Dubai","não existiam"],["O Burj Al Arab fica","numa ilha feita pelo homem"],["A Palm começou em 2001:","94 milhões de m³ de areia"],["Hoje tem mansão lá","de mais de AED 100 milhões"],["E Bluewaters tem a maior","roda-gigante do mundo"],["Em qual você moraria?","Comenta aqui"]],
 [('339596i',0,3.3,.36,.33,1,1),('339596i',3.3,7.6,.33,.3,1,1.05),('39760',4.6,7.9,.5,.5,1,1),('39760',7.9,11.2,.5,.55,1,1),('117430',1,4.3,.4,.42,1,1.02),('117430',4.3,9,.42,.44,1.02,1.06)]),
'4':(127,[[57,60,64,69],[60,64,67,72],[55,59,62,67],[53,57,60,65]],[33,36,31,29],
 [["Quanto custa de verdade","comprar em Dubai?"],["4% de registro,","uma vez só"],["Imóvel pronto tem mais","2% de comissão.","Na planta, normalmente não"],["IPTU? Aqui não existe"],["Mas tem taxa de condomínio","todo ano, então põe na conta"],["Quer a conta do seu?","Me chama no direct"]],
 [('336059',2.4,5.8,.55,.55,1.1,1.1),('336059',5.8,9.2,.55,.55,1.1,1.1),('336059',9.2,12.6,.55,.55,1.1,1.1),('336059',12.6,16,.55,.55,1.1,1.1),('336059',16,19.4,.55,.55,1.1,1.1),('336059',19.4,24.2,.55,.55,1.1,1.1)])}
bpm,ch,rt,TX,SH=C[R]
music.BPM=float(bpm); music.BEAT=BEAT=60/bpm; music.BAR=BEAT*4; music.CHORDS=ch; music.ROOTS=rt; music.ARP=[[c+12 for c in x] for x in ch]; music.rng=np.random.default_rng(int(R)*7)
nb=[7,7,7,7,7,10]; bb=np.cumsum([0]+nb); B=bb*BEAT; TOT=B[-1]; N=round(TOT*FPS); FB=[round(b*FPS) for b in B]
ease=lambda x:(lambda x:x*x*(3-2*x))(min(max(x,0.),1.)); out3=lambda x:1-(1-min(max(x,0.),1.))**3
def box(ls,s=58):
    f=ImageFont.truetype(F+'Montserrat-ExtraBold.ttf',s); ws=[f.getlength(l) for l in ls]
    while max(ws)>900: s-=2; f=ImageFont.truetype(F+'Montserrat-ExtraBold.ttf',s); ws=[f.getlength(l) for l in ls]
    k=s/58; st=int(92*k); w=int(max(ws))+60; im=Image.new('RGBA',(w,st*len(ls)+20)); d=ImageDraw.Draw(im)
    for i,x in enumerate(ws): d.rounded_rectangle([(w-x)/2-24,i*st,(w+x)/2+24,i*st+int(88*k)],radius=14,fill='white')
    for i,(l,x) in enumerate(zip(ls,ws)): d.text((w/2,i*st+int(44*k)),l,font=f,fill=(12,12,12),anchor='mm')
    return np.array(im)
BX=[box(t) for t in TX]
def shadow(im,r,o):
    s=Image.new('RGBA',im.size); s.putalpha(im.split()[3].point(lambda v:v*o//255)); s=s.filter(ImageFilter.GaussianBlur(r)); s.alpha_composite(im); return np.array(s)
f=ImageFont.truetype(F+'MrsSaintDelafield-Regular.ttf',215); b_=f.getbbox('Paulo Oliva'); S=Image.new('RGBA',(b_[2]-b_[0]+120,b_[3]-b_[1]+120)); ImageDraw.Draw(S).text((60-b_[0],60-b_[1]),'Paulo Oliva',font=f,fill='white',stroke_width=1,stroke_fill='white'); SIG=shadow(S,12,200)
f=ImageFont.truetype(F+'Jost-Medium.ttf',30); t_='SIMPLE CHOICES · DUBAI'; e=Image.new('RGBA',(int(sum(f.getlength(c)+8 for c in t_))+40,70)); d=ImageDraw.Draw(e); x=20
for c in t_: d.text((x,12),c,font=f,fill='white'); x+=f.getlength(c)+8
END=shadow(e,8,200)
def over(fr,a,cx,y,op=1.,sc=1.):
    if op<=0: return
    h0=a.shape[0]
    if sc!=1: a=cv2.resize(a,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA)
    h,w=a.shape[:2]; x=int(cx-w/2); y=int(y+(h0-h)/2); s=a.astype(np.float32); al=s[...,3:]/255*op; r=fr[y:y+h,x:x+w]; r[:]=(r*(1-al)+s[...,2::-1]*al).astype(np.uint8)
LUT=np.array([np.clip(255*((v/255)+.10*np.sin(2*np.pi*(v/255-.5))*.5),0,255) for v in range(256)]).astype(np.uint8)
caps={}
def frame(fn,t):
    if fn not in caps:
        c=cv2.VideoCapture(fn+'.mp4'); caps[fn]=[c,-1,None,c.get(cv2.CAP_PROP_FPS)]
    q=caps[fn]; i=int(round(t*q[3]))
    if i<q[1] or i>q[1]+90: q[0].set(1,i); q[1]=i-1
    while q[1]<i:
        ok=q[0].grab(); q[1]+=1
        if not ok: break
        if q[1]==i:
            _,q[2]=q[0].retrieve()
    return q[2]
def src(s,p):
    fn,a,b,c0,c1,z0,z1=s; f=frame(fn,a+(b-a)*p); h,w=f.shape[:2]
    z=z0+(z1-z0)*p; ch=h/z; cw=ch*9/16; x=min(max((c0+(c1-c0)*p)*w-cw/2,0),w-cw); y=(h-ch)/2; k=H/ch
    f=f[:,int(x):int(x)+int(cw)+3]; x-=int(x)
    im=cv2.warpAffine(f,np.float32([[k,0,-k*x],[0,k,-k*y]]),(W,H),flags=cv2.INTER_CUBIC if k>1 else cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE)
    if k>1.4: im=cv2.addWeighted(im,1.35,cv2.GaussianBlur(im,(0,0),2),-.35,0)
    im=cv2.LUT(im,LUT); g=cv2.cvtColor(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR); return cv2.addWeighted(im,1.12,g,-.12,0)
def trans(im,p): # desfoque vertical com clarao quente, como no original
    a=1-abs(p); im=cv2.blur(im,(1,int(170*a**1.3)|1)); return cv2.addWeighted(im,1,np.full_like(im,(150,200,235)),.42*a*a,0)
CUT=[0]+[i for i in range(1,6) if SH[i][0]!=SH[i-1][0]]
if R=='4': CUT=[0,2,4]
def compose(k,txt=True):
    t=k/FPS; si=max(i for i in range(6) if FB[i]<=k); im=src(SH[si],(k-FB[si])/(FB[si+1]-FB[si]))
    if si in CUT and si and k-FB[si]<6: im=trans(im,(k-FB[si]+.5)/6)
    if si+1 in CUT and FB[si+1]-k<=5: im=trans(im,-(FB[si+1]-k-.5)/5)
    ts=t-(B[5]+1.5*BEAT)
    if ts>0:
        a=ease(ts/.5); im=cv2.convertScaleAbs(im,alpha=1-.42*a)
        s=SIG.copy(); w=s.shape[1]; s[...,3]=(s[...,3]*np.clip((ease(ts/1.35)*(w+90)-np.arange(w))/90,0,1)).astype(np.uint8); over(im,s,W/2,1230)
        if ts>.8: over(im,END,W/2,1490,ease((ts-.8)/.4))
    if txt:
        u=(t-B[si])/.16; o=1 if si==0 else ease(u*1.4)
        if si<5: o=min(o,ease((B[si+1]-t)/.1))
        over(im,BX[si],W/2,({0:1200,1:1200,4:1010,5:1010}.get(si,330) if R=='3' else 330),o,1 if si==0 else .9+.1*out3(u))
    return im
if capa:
    im=compose(int({'1':2.2,'2':1.5,'3':2.0,'4':.3}[R]*FPS),False); over(im,box(TX[0],68),W/2,1180 if R=='3' else 470); cv2.imwrite(f'capa{R}.jpg',im,[1,93]); sys.exit()
if still:
    ims=[cv2.resize(compose(FB[i]+int(x*(FB[i+1]-FB[i]))),(270,480),interpolation=cv2.INTER_AREA) for i in range(6) for x in ((.15,.85) if i<5 else (.1,.95))]
    cv2.imwrite(f's{R}.jpg',np.hstack(ims)); sys.exit()
en=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','19','-maxrate','12M','-bufsize','20M','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709',f'v{R}.mp4'],stdin=subprocess.PIPE)
for k in range(N): en.stdin.write(compose(k).tobytes())
en.stdin.close(); en.wait()
music.render(TOT,7*BEAT,B[5]+1.5*BEAT,f'm{R}.wav')
SR=44100; fx=np.zeros(int(TOT*SR)+SR); r=np.random.default_rng(3)
for i in CUT[1:]:
    n=int(.5*SR); u=np.linspace(0,1,n); w=music.bp(r.standard_normal(n),500,5200,1)*np.exp(-((u-.62)/.17)**2)*.13; j=int(B[i]*SR-.62*n); fx[j:j+n]+=w
with wave.open(f'fx{R}.wav','wb') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((fx.clip(-1,1)*32767).astype('<i2').tobytes())
subprocess.run(['ffmpeg','-v','error','-y','-i',f'v{R}.mp4','-i',f'm{R}.wav','-i',f'fx{R}.wav','-filter_complex',f'[1:a][2:a]amix=inputs=2:normalize=0,alimiter=limit=0.89:level=false,afade=t=out:st={TOT-.7}:d=0.7[a]','-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','160k','-ar','48000','-t',str(TOT),'-movflags','+faststart',f'final{R}.mp4'],check=True); print(R,TOT)
