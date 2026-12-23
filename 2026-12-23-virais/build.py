import sys,subprocess,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
cv2.setNumThreads(2)
W,H,FPS=1080,1920,30; G=(57,255,20); WH=(255,255,255)
F='/home/claude/w/fonts/'; I='/usr/share/fonts/opentype/inter/'
R=sys.argv[1]; MODE=sys.argv[2]
B=[2.71,4.07,5.43,6.80,8.16,9.52,10.89,12.25]
P,A,C='pearl1','amali','crescent'
# cena: (ini,fim,arquivo,t0,t1,cx0,cx1,zoom0,zoom1)
# texto: (ini,fim,y centro,[(texto,tamanho,peso,cor)])
def T(a,b,y,*l): return (a,b,y,l)
CFG={
'1':dict(dur=15.4,mus='m1.wav',dark=.26,sig=1330,
 sc=[(0,2.71,P,25.3,27.9,.505,.505,1.0,1.10),(2.71,5.43,P,3.6,6.4,.55,.52,1,1),(5.43,8.16,P,6.4,10.0,.52,.5,1,1),(8.16,10.89,P,14.0,17.3,.80,.60,1,1.02),(10.89,12.25,P,18.0,19.6,.86,.84,1.04,1.04),(12.25,15.4,P,27.0,30.1,.505,.505,1.12,1.0)],
 tx=[T(0,2.71,820,('1 apartamento só.',62,'S',WH),('R$ 277',250,'X',G),('MILHÕES',188,'X',G)),
  T(2.71,5.43,820,('2.420 m²',190,'X',G),('no total. Cabem uns 24 apês',54,'S',WH),('de 100 m² aí dentro.',54,'S',WH)),
  T(5.43,8.16,820,('6 quartos',128,'X',WH),('10 banheiros',128,'X',G)),
  T(8.16,10.89,760,('Piscina',150,'X',G),('na varanda. Só sua.',66,'S',WH)),
  T(10.89,12.25,640,('E essa vista',66,'S',WH),('DO SOFÁ',170,'X',G)),
  T(12.25,15.4,800,('Se o dinheiro fosse seu:',56,'S',WH),('esse aqui',120,'X',G),('ou 200 apês no Brasil?',74,'X',WH))],
 rod='One Crescent, Palm Jumeirah · imagens do projeto',capa=(27.6,P,.505,1.05,[('1 apartamento em Dubai',66,'S',WH),('R$ 277',270,'X',G),('MILHÕES',200,'X',G)])),
'2':dict(dur=10.,mus='m2.wav',split=1,dark=.06,sig=1330,
 top=[(0,2.71,A,2.5,4.9,.5,.5,1.03,1.03),(2.71,5.43,A,8.8,11.0,.5,.5,1.03,1.03),(5.43,8.16,A,14.2,16.9,.6,.6,1.03,1.03),(8.16,10,A,11.8,12.9,.5,.5,1.03,1.03)],
 bot=[(0,1.36,A,17.9,19.0,.5,.5,1.03,1.03),(1.36,4.07,A,30.2,32.9,.5,.5,1.03,1.03),(4.07,6.80,A,20.0,22.8,.45,.45,1.03,1.03),(6.80,10,A,24.0,26.2,.45,.45,1.03,1.03)],
 tx=[T(0,2.71,960,('Mansão em ilha privada',60,'S',WH),('R$ 92 MILHÕES',118,'X',G)),
  T(2.71,6.80,960,('Praia, piscina e píer só seus.',58,'S',WH),('Só chega de barco',84,'X',G),('ou helicóptero.',84,'X',G)),
  T(6.80,10,960,('Você moraria aqui?',72,'S',WH),('SIM ou NÃO',140,'X',G))],
 rod='Amali Island, World Islands · imagens do projeto',capa=(3.0,A,.5,1,[('Mansão em ilha privada',64,'S',WH),('R$ 92 MILHÕES',122,'X',G),('Você moraria?',78,'X',WH)])),
'4':dict(dur=10.,mus='m4.wav',dark=.30,sig=1290,
 sc=[(0,6.80,P,10.1,3.5,.5,.55,1,1),(6.80,10,P,18.2,21.4,.86,.80,1.03,1.03)],
 tx=[T(0,10,790,('Em 2027',176,'X',G),('você abre essa porta',76,'X',WH),('com a sua chave.',76,'X',WH),(' ',40,'S',WH),('Manda isso pra você mesmo.',54,'S',WH))],
 rod='One Crescent, Palm Jumeirah · imagens do projeto',capa=(9.3,P,.5,1,[('Em 2027',200,'X',G),('você abre essa porta',80,'X',WH),('com a sua chave',80,'X',WH)])),
'5':dict(dur=15.4,mus='m5.wav',dark=.34,sig=1330,
 sc=[(0,2.71,P,.1,2.8,.33,.33,1,1.08),(2.71,5.43,P,30.45,32.6,.30,.33,1.12,1.0),(5.43,8.16,'ahs3',60.2,62.6,.68,.74,1,1.06),(8.16,10.92,P,3.6,6.9,.55,.52,1,1),(10.92,11.94,P,14.4,15.6,.78,.72,1,1),(11.94,13.6,P,18.0,19.7,.84,.82,1.03,1.03),(13.6,15.4,P,19.7,21.5,.82,.80,1.03,1.03)],
 tx=[T(0,2.71,820,('O luxo de mentira',84,'X',WH),('DE DUBAI',204,'X',G)),
  T(2.71,5.43,820,('Torneira dourada',98,'X',WH),('NÃO É LUXO',150,'X',G)),
  T(5.43,8.16,820,('Grife na porta, sozinha,',72,'X',WH),('TAMBÉM NÃO',150,'X',G)),
  T(8.16,10.92,820,('Luxo de verdade é',78,'X',WH),('ESPAÇO',230,'X',G)),
  T(10.92,11.94,820,('é',78,'X',WH),('SILÊNCIO',196,'X',G)),
  T(11.94,13.6,820,('é vista que ninguém',78,'X',WH),('TAMPA',250,'X',G)),
  T(13.6,15.4,820,('Concorda',150,'X',G),('ou falei besteira?',88,'X',WH))],
 rod='One Crescent, Palm Jumeirah · imagens do projeto',rf=8.16,capa=(1.6,P,.33,1.03,[('O luxo de mentira',88,'X',WH),('DE DUBAI',214,'X',G)]))}
K=CFG[R]; N=round(K['dur']*FPS)
fnt={'S':I+'Inter-SemiBold.otf','X':I+'InterDisplay-ExtraBold.otf'}
ease=lambda x:(lambda x:x*x*(3-2*x))(min(max(x,0.),1.)); out3=lambda x:1-(1-min(max(x,0.),1.))**3
def shadow(im,layers):
    o=Image.new('RGBA',im.size); a=im.split()[3]
    for r,k in layers:
        s=Image.new('RGBA',im.size); s.putalpha(a.filter(ImageFilter.GaussianBlur(r)).point(lambda v:min(255,int(v*k)))); o.alpha_composite(s)
    o.alpha_composite(im); return o
def block(ls,maxw=930):
    im=Image.new('RGBA',(W,1100)); d=ImageDraw.Draw(im); y=40; 
    for t,s,w,c in ls:
        f=ImageFont.truetype(fnt[w],s)
        while f.getlength(t)>maxw: s-=2; f=ImageFont.truetype(fnt[w],s)
        h=s*(.98 if s>=110 else 1.24); d.text((W/2,y+h/2),t,font=f,fill=c,anchor='mm'); y+=h
        if s>=110: y+=20
    im=im.crop((0,0,W,int(y+60))); return cv2.cvtColor(np.array(shadow(im,[(26,.75),(6,.75)])),cv2.COLOR_RGBA2BGRA)
def over(fr,a,x,y,op=1.):
    h,w=a.shape[:2]; y0,x0=max(y,0),max(x,0); y1,x1=min(y+h,H),min(x+w,W); a=a[y0-y:y1-y,x0-x:x1-x]; r=fr[y0:y1,x0:x1]
    al=a[...,3:].astype(np.float32)*(op/255); r[:]=(r*(1-al)+a[...,:3]*al).astype(np.uint8)
TX=[(a,b,y,block(l)) for a,b,y,l in K['tx']]
f=ImageFont.truetype(F+'MrsSaintDelafield-Regular.ttf',215); b=f.getbbox('Paulo Oliva'); S=Image.new('RGBA',(b[2]-b[0]+120,b[3]-b[1]+120)); ImageDraw.Draw(S).text((60-b[0],60-b[1]),'Paulo Oliva',font=f,fill='white',stroke_width=1,stroke_fill='white'); SIG=cv2.cvtColor(np.array(shadow(S,[(14,.9),(4,.6)])),cv2.COLOR_RGBA2BGRA)
def spaced(t,s,g):
    f=ImageFont.truetype(F+'Jost-Medium.ttf',s); e=Image.new('RGBA',(int(sum(f.getlength(c)+g for c in t))+80,90)); d=ImageDraw.Draw(e); x=40
    for c in t: d.text((x,25),c,font=f,fill='white'); x+=f.getlength(c)+g
    return cv2.cvtColor(np.array(shadow(e,[(10,1.),(3,.7)])),cv2.COLOR_RGBA2BGRA)
END=spaced('SIMPLE CHOICES · DUBAI',27,7); ROD=spaced(K['rod'],29,1.2) if K['rod'] else None
CL={}
def clip(fn,lo,hi):
    c=cv2.VideoCapture(fn+'.mp4'); fps=c.get(5); i0=max(0,int(lo*fps)-2); c.set(1,i0); q=[]
    for _ in range(int((hi-lo)*fps)+6):
        ok,x=c.read()
        if not ok: break
        q.append(x)
    return i0,fps,q
def grab(s,t,hh,ww):
    a,b,fn,t0,t1,c0,c1,z0,z1=s; p=min(max((t-a)/(b-a),0),1); key=(fn,t0,t1)
    if key not in CL: CL[key]=clip(fn,min(t0,t1),max(t0,t1))
    i0,fps,q=CL[key]; u=(t0+(t1-t0)*p)*fps-i0; i=min(max(int(u),0),len(q)-1); fr=q[i]; w=u-int(u)
    if .15<w<.85 and i+1<len(q): fr=cv2.addWeighted(fr,1-w,q[i+1],w,0)
    h,wd=fr.shape[:2]; z=z0+(z1-z0)*ease(p) if z0!=z1 else z0; ch=h/z; cw=ch*ww/hh
    if cw>wd: cw=wd; ch=cw*hh/ww
    x=min(max((c0+(c1-c0)*p)*wd-cw/2,0),wd-cw); y=(h-ch)/2; k=hh/ch
    im=cv2.warpAffine(fr,np.float32([[k,0,-k*x],[0,k,-k*y]]),(ww,hh),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    return cv2.addWeighted(im,1.45,cv2.GaussianBlur(im,(0,0),2.2),-.45,0)
def pick(L,t): return next((s for s in L if s[0]<=t<s[1]),L[-1])
def trans(im,L,t):
    hh,ww=im.shape[:2]
    for j,s in enumerate(L[1:]):
        d=t-s[0]
        if -.12<d<.24:
            if j%2==0:   # zoom com clarao quente
                e=(1+d/.12) if d<0 else 0; z=1+.22*e*e if d<0 else 1+.16*(1-out3(d/.24)); 
                im=cv2.warpAffine(im,np.float32([[z,0,ww/2*(1-z)],[0,z,hh/2*(1-z)]]),(ww,hh),flags=cv2.INTER_LINEAR)
                g=(.30*e if d<0 else .42*(1-out3(d/.2)))
                if g>0: im=cv2.addWeighted(im,1,np.full_like(im,(150,205,255)),g,0)
            else:        # whip pan
                e=(1+d/.12)**2 if d<0 else 1-out3(d/.24); sh=-ww*.55*e if d<0 else ww*.55*e
                m=np.float32([[1,0,sh],[0,1,0]]); im=cv2.warpAffine(im,m,(ww,hh),borderMode=cv2.BORDER_REFLECT)
                k=int(170*e)|1
                if k>3: im=cv2.blur(im,(k,1))
    return im
yy=np.arange(H,dtype=np.float32)/H
def dk(center,am,wid): return (1-am*np.exp(-((yy-center)/wid)**2))[:,None]
base=1-K['dark']*.55; LM={}
def light(im,yc):
    key=round(yc)
    if key not in LM: LM[key]=np.repeat(np.repeat((np.clip(base*dk(yc/H,K['dark']+.18,.17)*(1-.35*np.clip((yy-.72)/.28,0,1))[:,None],0,1)*255).astype(np.uint8)[...,None],W,1),3,2)
    return cv2.multiply(im,LM[key],scale=1/255)
def bg(t):
    if K.get('split'):
        a=trans(grab(pick(K['top'],t),t,958,W),K['top'],t); c=trans(grab(pick(K['bot'],t),t,958,W),K['bot'],t)
        return np.vstack([a,np.full((4,W,3),255,np.uint8),c])
    return trans(grab(pick(K['sc'],t),t,H,W),K['sc'],t)
def compose(k):
    t=k/FPS; im=bg(t); cur=pick(TX,t); im=light(im,cur[2])
    a,b,y,x=cur; d=t-a; op=1 if a==0 else ease(d/.12); dy=0 if a==0 else int(26*(1-out3(d/.28)))
    over(im,x,0,int(y-x.shape[0]/2)+dy,op)
    if ROD is not None and K.get('rf',0)<=t<K['dur']-2.2: over(im,ROD,(W-ROD.shape[1])//2,1500,.92)
    ts=t-(K['dur']-2.15)
    if ts>0:
        s=SIG.copy(); w=s.shape[1]; s[...,3]=(s[...,3]*np.clip((ease(ts/1.0)*(w+90)-np.arange(w))/90,0,1)).astype(np.uint8); over(im,s,(W-w)//2,K['sig'])
        o=ease((ts-.65)/.35)
        if o>0: over(im,END,(W-END.shape[1])//2,K['sig']+SIG.shape[0]-55,o)
    return im
def capa():
    t0,fn,cx,z,ls=K['capa']; s=(0,1,fn,t0,t0+.1,cx,cx,z,z)
    if K.get('split'): im=np.vstack([grab(s,0,958,W),np.full((4,W,3),255,np.uint8),grab((0,1,A,30.5,30.6,.5,.5,1.03,1.03),0,958,W)])
    else: im=grab(s,0,H,W)
    im=light(im,900); x=block(ls,900); y=int(900-x.shape[0]/2); over(im,x,0,y); over(im,SIG,(W-SIG.shape[1])//2,y+x.shape[0]-40); return im
if MODE=='still':
    ts=[float(v) for v in sys.argv[3].split(',')]; cv2.imwrite(f's{R}.jpg',np.hstack([cv2.resize(q,(360,640),interpolation=3) for q in [compose(int(t*FPS)) for t in ts]+[capa()]])); sys.exit()
nm=sys.argv[3]; cv2.imwrite(f'out/{nm}-capa.jpg',capa(),[1,94])
en=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-i',K['mus'],'-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-map','0:v','-map','1:a','-c:v','libx264','-preset','medium','-crf','18','-maxrate','14M','-bufsize','22M','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-c:a','aac','-b:a','256k','-ar','48000','-t',str(K['dur']),'-movflags','+faststart',f'out/{nm}.mp4'],stdin=subprocess.PIPE)
for k in range(N): en.stdin.write(compose(k).tobytes())
en.stdin.close(); sys.exit(en.wait())
