import cv2,numpy as np,subprocess,sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from common import FIG,W,H
G=(57,255,20); WH=(255,255,255)
def rd(p):
    raw=subprocess.run(['ffmpeg','-v','error','-i',p,'-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.uint8).reshape(-1,1920,1080,3)
def layer(ls,y,flag=0,s=.75,rs=(18,5),align='c'):
    """ls: (text,size,color[,gap]) ; returns premultiplied overlay"""
    im=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(im)
    def emo(ch,h):
        e=Image.new('RGBA',(136,128)); ImageDraw.Draw(e).text((0,0),ch,font=ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf',109),embedded_color=True)
        e=e.crop(e.getbbox()); k=h/e.height; return e.resize((int(e.width*k),int(e.height*k)),Image.LANCZOS)
    if flag: e=emo('🇦🇪',flag); im.alpha_composite(e,((W-e.width)//2,y-e.height-int(flag*.2)))
    fs=[ImageFont.truetype(FIG,l[1]) for l in ls]; mw=max(f.getlength(l[0]) for f,l in zip(fs,ls)); assert mw<960,mw
    for f,l in zip(fs,ls):
        lh=l[1]*1.2; left=align=='l' and l[1]<50
        d.text((W/2-(LW/2 if left else 0),y+lh/2),l[0],font=f,fill=l[2],anchor='lm' if left else 'mm'); y+=lh+(l[3] if len(l)>3 else 0)
    print('ends at',int(y),'width',int(mw))
    a=im.split()[3]; o=Image.new('RGBA',(W,H))
    for r in rs:
        z=Image.new('RGBA',(W,H)); z.putalpha(a.filter(ImageFilter.GaussianBlur(r)).point(lambda v:min(255,int(v*s)))); o.alpha_composite(z,(0,2))
    o.alpha_composite(im); q=np.array(o).astype(np.float32); A=q[...,3:]/255; return A,q[...,:3][...,::-1]*A
def comp(f,L,k=1.): return np.clip(f.astype(np.float32)*k*(1-L[0])+L[1]+.5,0,255).astype(np.uint8)
def save(n,frames,L,mus,cover,cl,k=1.):
    N=len(frames); D=N/30
    e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i',mus,'-map','0:v','-map','1:a','-af',f'atrim=0:{D:.3f},afade=t=out:st={D-.35:.3f}:d=0.35,loudnorm=I=-14:TP=-1.5:LRA=11','-c:a','aac','-b:a','192k','-ar','48000','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','17','-maxrate','14M','-bufsize','24M','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-t',f'{D:.3f}','-map_metadata','-1','-movflags','+faststart',f'out4/{n}.mp4'],stdin=subprocess.PIPE)
    for f in frames: e.stdin.write(comp(f,L,k)[...,::-1].tobytes())
    e.stdin.close(); assert e.wait()==0
    cv2.imwrite(f'out4/{n}-capa.jpg',comp(cover,cl,k),[cv2.IMWRITE_JPEG_QUALITY,93]); print(n,D)
    t=[comp(frames[i],L,k) for i in (0,N//3,2*N//3,N-1)]+[comp(cover,cl,k)]
    cv2.imwrite(f'p_{n}.jpg',cv2.resize(np.hstack(t),None,fx=.4,fy=.4,interpolation=cv2.INTER_AREA))
def carro():
    fr=rd('caminho.mp4'); f=ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Lora-Variable.ttf',56); f.set_variation_by_axes([450])
    im=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(im); y=1200
    for l in ['Era o seu papel de parede.','Hoje é o seu caminho de casa.']: d.text((W/2,y+56*.61),l,font=f,fill=WH,anchor='mm'); y+=56*1.22
    a=im.split()[3]; o=Image.new('RGBA',(W,H))
    for r in(18,5):
        z=Image.new('RGBA',(W,H)); z.putalpha(a.filter(ImageFilter.GaussianBlur(r)).point(lambda v:min(255,int(v*.75)))); o.alpha_composite(z,(0,2))
    o.alpha_composite(im); q=np.array(o)[1130:1420].astype(np.float32); A=q[...,3:]/255; F=q[...,:3]*A; m=cv2.dilate((np.array(a)[1130:1420]>8).astype(np.uint8),np.ones((5,5)))
    out=fr.copy()
    for i in range(len(fr)):
        b=np.clip((fr[i][1130:1420]-F)/np.maximum(1-A,.25),0,255).astype(np.uint8); out[i][1130:1420]=cv2.inpaint(b,m,4,cv2.INPAINT_TELEA)
    L=layer([('I lied.',92,WH,4),('Dubai changed me.',92,WH)],1165,s=.95)
    save('1-i-lied-dubai-changed-me',out,L,'caminho.mp4',out[195],layer([('I lied.',128,WH),('Dubai',128,WH),('changed me.',128,WH)],980))
def estatico(fr,y0,y1,dil,grow=0):
    s=fr[::8,y0:y1].astype(np.int16); mn=s.min(0); w=mn.min(-1)>150; g=(mn[...,1]>150)&(s[...,2].max(0)<150)&(s[...,0].max(0)<130)
    m=(w|g).astype(np.uint8); m=cv2.dilate(m,np.ones((dil,dil))); out=fr.copy()
    for i in range(len(fr)): out[i][y0:y1]=cv2.inpaint(fr[i][y0:y1],m,5,cv2.INPAINT_TELEA)
    print('mask',m.sum()); cv2.imwrite('mask.png',m*255); return out
def sonho():
    out=estatico(rd('sonho.mp4'),820,1080,13)
    L=layer([('Dear Dubai,',114,WH,0),("I’ll be there soon.",90,WH)],822,flag=100)
    save('2-dear-dubai',out,L,'sonho.mp4',out[14],layer([('Dear Dubai,',124,WH),("I’ll be",124,WH),('there soon.',124,WH)],850,flag=140)); cv2.imwrite('s.jpg',np.hstack([out[i][760:1140] for i in (5,60,140,240)]))
def pronto():
    v=np.load('clean.npy',mmap_mode='r'); fr=np.asarray(v[30:180])
    save('3-ready-for-2027',fr,layer([('READY FOR',104,WH),('2027',200,G)],800,flag=100),'calma.mp4',fr[90],layer([('READY FOR',140,WH),('2027',290,G)],760,flag=140),1.1)
def lista():
    global LW
    fr=rd('custa.mp4'); sig=[fr[i][1220:1440,560:760].max(-1)[...].astype(int).mean() for i in range(len(fr))]
    fr=fr[:184]; out=estatico(fr,540,1200,11); LW=800
    T=['Saying “it’s cheaper back home”','Converting every price out loud','Leaving the tag on your designer bag','Renting a Lambo for one story','Telling everyone you know a sheikh','Arguing with the valet','Filming the bill at dinner','Sunglasses inside the mall. At night.','Asking for a discount before hello','Paying your landlord’s mortgage for years']
    ls=[('10 things that instantly make',56,WH),('you look broke in Dubai',56,WH,34)]+[(f'{i+1}. {t}',41,G if i==9 else WH,14) for i,t in enumerate(T)]
    L=layer(ls,500,align='l',s=.85,rs=(26,6)); y=np.arange(1920)[:,None,None]; 
    veil=.45*np.clip((y-380)/160,0,1)*np.clip((1330-y)/160,0,1); out=[np.clip(f*(1-veil)*1.0,0,255).astype(np.uint8) for f in out]
    n=int(len(out)/.75); sl=[]
    for i in range(n-2):
        x=i*.75; j=int(x); t=x-j; sl.append(out[j] if t<.05 or j+1>=len(out) else cv2.addWeighted(out[j],1-t,out[j+1],t,0))
    save('4-look-broke-in-dubai',sl,L,'custa.mp4',out[170],layer([('10 things that',112,WH),('make you',112,WH),('look broke',132,G),('in Dubai',112,WH)],640))
{'1':carro,'2':sonho,'3':pronto,'4':lista}[sys.argv[1]]()
