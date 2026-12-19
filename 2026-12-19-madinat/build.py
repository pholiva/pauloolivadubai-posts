import sys,subprocess,cv2,numpy as np,wave
from PIL import Image,ImageDraw,ImageFont,ImageFilter
cv2.setNumThreads(1)
W,H,FPS=1080,1920,30; TOT=10.0; N=300
U='/mnt/user-data/uploads/'; F='/home/claude/repo/tools/podcast/fonts/'
MV='/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf'
G=(57,255,20)
CFG={
'souk':dict(src=U+'3cae372d-IMG_0745.MOV',mus='m1.wav',cuts=[2.667,6.467],
  # t0 origem, zoom0,zoom1, cx0,cx1, cy0,cy1
  sh=[(.45,1.0,1.06,.5,.5,.5,.48),(2.35,1.47,1.47,.66,.66,.34,.36),(6.05,1.40,1.46,.645,.657,.5,.47)],
  tx=[[('w','Esse mercado antigo'),('g','NÃO É ANTIGO')],[('w','Parece ter 200 anos'),('g','ABRIU EM 2004')],[('w','E dá pra morar'),('g','A UMA PASSARELA'),('w','daqui')]]),
'burj':dict(src=U+'c2458104-IMG_0746.mov',mus='m4.wav',cuts=[2.667,6.467],
  sh=[(1.0,1.14,1.18,.57,.59,.52,.52),(3.0,1.62,1.74,.70,.71,.43,.42),(7.1,1.0,1.04,.5,.5,.5,.5)],
  tx=[[('w','Pagaram uns'),('g','R$ 650 MILHÕES'),('w','num apê com vista pra ele')],[('w','Só que o hotel'),('g','TÁ FECHADO')],[('w','E só reabre'),('g','EM OUTUBRO DE 2027'),('w','os detalhes tão na legenda')]])}
R=sys.argv[1]; C=CFG[R]; FB=[0]+[round(c*FPS) for c in C['cuts']]+[N]
ease=lambda x:(lambda x:x*x*(3-2*x))(min(max(x,0.),1.)); eo=lambda x:1-(1-min(max(x,0.),1.))**3
def mf(sz,wg):
    f=ImageFont.truetype(MV,sz); f.set_variation_by_axes([wg]); return f
def shadow(im,layers):
    out=Image.new('RGBA',im.size); a=im.split()[3]
    for r,o in layers:
        s=Image.new('RGBA',im.size); s.putalpha(a.filter(ImageFilter.GaussianBlur(r)).point(lambda v:min(255,int(v*o)))); out.alpha_composite(s)
    out.alpha_composite(im); return np.array(out)
def block(ls,maxw=930):
    rows=[]
    for k,t in ls:
        sz,wg=(62,700) if k=='w' else (128,900)
        f=mf(sz,wg)
        while f.getlength(t)>maxw: sz-=2; f=mf(sz,wg)
        rows.append((t,f,sz,(255,255,255) if k=='w' else G))
    if len(rows)==3 and len(rows[2][0])>20:
        t=rows[2][0]; rows[2]=(t,mf(48,700),48,(255,255,255))
    hs=[int(r[2]*1.22) for r in rows]; im=Image.new('RGBA',(W,sum(hs)+120)); d=ImageDraw.Draw(im); y=60
    for (t,f,s,c),h in zip(rows,hs): d.text((W/2,y+h/2),t,font=f,fill=c,anchor='mm'); y+=h
    return shadow(im,[(22,1.0),(6,.9)])
BX=[block(t) for t in C['tx']]
f=ImageFont.truetype(F+'MrsSaintDelafield-Regular.ttf',235); b=f.getbbox('Paulo Oliva'); S=Image.new('RGBA',(b[2]-b[0]+120,b[3]-b[1]+120)); ImageDraw.Draw(S).text((60-b[0],60-b[1]),'Paulo Oliva',font=f,fill='white',stroke_width=1,stroke_fill='white'); SIG=shadow(S,[(14,.9),(4,.6)])
f=ImageFont.truetype(F+'Jost-Medium.ttf',30); t_='SIMPLE CHOICES · DUBAI'; e=Image.new('RGBA',(int(sum(f.getlength(c)+8 for c in t_))+80,90)); d=ImageDraw.Draw(e); x=40
for c in t_: d.text((x,25),c,font=f,fill='white'); x+=f.getlength(c)+8
END=shadow(e,[(10,1.),(3,.7)])
def over(fr,a,cx,cy,op=1.,sc=1.):
    if op<=0: return
    if sc!=1: a=cv2.resize(a,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA)
    h,w=a.shape[:2]; x=int(round(cx-w/2)); y=int(round(cy-h/2)); x0=max(x,0); x1=min(x+w,W)
    a=a[:,x0-x:x1-x].astype(np.float32); al=a[...,3:]/255*op; r=fr[y:y+h,x0:x1]; r[:]=(r*(1-al)+a[...,2::-1]*al).astype(np.uint8)
raw=[]; cap=cv2.VideoCapture(C['src'])
while 1:
    ok,q=cap.read()
    if not ok: break
    raw.append(q)
assert raw[0].shape==(H,W,3),raw[0].shape
v=np.arange(256)/255.; LUT=np.clip(255*(v-.045*np.sin(2*np.pi*v)),0,255).astype(np.uint8)
TY0=.63 if R=='burj' else .58
yy=np.arange(H,dtype=np.float32)/H
GR=(1-.50*np.exp(-((yy-TY0)/.15)**2)-.16*np.clip((yy-.7)/.3,0,1))[:,None,None]
GR3=cv2.merge([(np.repeat(GR[:,:,0],W,1)*255).astype(np.uint8)]*3)
def src(i,k):
    t0,z0,z1,cx0,cx1,cy0,cy1=C['sh'][i]; n=FB[i+1]-FB[i]; p=k/n
    z=z0+(z1-z0)*p; z*=1+.05*(1-eo(k/10)) if i else 1
    q=raw[min(max(int(round(t0*30))+k,0),len(raw)-1)]
    w,h=W/z,H/z; x=min(max((cx0+(cx1-cx0)*p)*W-w/2,0),W-w); y=min(max((cy0+(cy1-cy0)*p)*H-h/2,0),H-h)
    im=cv2.warpAffine(q,np.float32([[z,0,-z*x],[0,z,-z*y]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    if z>1.2: im=cv2.addWeighted(im,1.3,cv2.GaussianBlur(im,(0,0),1.8),-.3,0)
    return cv2.LUT(im,LUT)
gx,gy=np.meshgrid(np.linspace(0,1,W//4),np.linspace(0,1,H//4))
def leak(p):
    c=.15+.7*p; g=np.exp(-((gx+.25*(gy-.5)-c)/.38)**2); m=np.stack([g*105,g*175,g*255],2).astype(np.uint8); return cv2.resize(m,(W,H),interpolation=cv2.INTER_LINEAR)
def trans(im,p): # p -1..1, 0 = corte: whip pan + clarao dourado
    a=1-abs(p); im=cv2.warpAffine(im,np.float32([[1,0,-p*0 + (-1 if p<0 else 1)*-160*a**2],[0,1,0]]),(W,H),borderMode=cv2.BORDER_REFLECT)
    im=cv2.blur(im,(int(230*a**1.4)|1,1)); return cv2.add(im,cv2.convertScaleAbs(leak((p+1)/2),alpha=1.25*a**1.3))
TR=6
TY=1190 if R=='burj' else 1120; SY=1455 if R=='burj' else 1430
def compose(k,txt=True,cover=False):
    i=max(j for j in range(3) if FB[j]<=k); im=src(i,k-FB[i]); t=k/FPS
    im=cv2.multiply(im,GR3,scale=1/255)
    if i and k-FB[i]<TR: im=trans(im,(k-FB[i]+.5)/TR)
    if i<2 and FB[i+1]-k<=TR: im=trans(im,-(FB[i+1]-k-.5)/TR)
    if not txt: return im
    u=(k-FB[i])/FPS; o=1 if i==0 else ease(u/.16); sc=1 if i==0 else 1.10-.10*eo(u/.28)
    if i<2: o=min(o,ease((FB[i+1]-k)/5))
    ty=TY-(40 if i==2 else 0); over(im,BX[i],W/2,ty,o,sc)
    ts=t-7.75
    if ts>0 or cover:
        s=SIG.copy(); w=s.shape[1]
        if not cover: s[...,3]=(s[...,3]*np.clip((ease(ts/1.1)*(w+90)-np.arange(w))/90,0,1)).astype(np.uint8)
        over(im,s,W/2,SY)
        if not cover: over(im,END,W/2,SY+150,ease((ts-.75)/.4))
    return im
if 'still' in sys.argv:
    ks=[0,40,77,81,95,150,FB[2]-2,FB[2]+2,FB[2]+20,245,299]
    cv2.imwrite(f's_{R}.jpg',np.hstack([cv2.resize(compose(k),(236,420),interpolation=cv2.INTER_AREA) for k in ks])); sys.exit()
if 'capa' in sys.argv: cv2.imwrite(sys.argv[3],compose(int(sys.argv[4]),cover=True),[1,94]); sys.exit()
out=sys.argv[2]
en=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-i',C['mus'],'-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-map','0:v','-map','1:a','-c:v','libx264','-preset','medium','-crf','18','-maxrate','14M','-bufsize','22M','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-af','afade=t=out:st=9.75:d=0.25','-c:a','aac','-b:a','256k','-ar','48000','-t','10','-movflags','+faststart',out],stdin=subprocess.PIPE)
for k in range(N): en.stdin.write(compose(k).tobytes())
en.stdin.close(); sys.exit(en.wait())
