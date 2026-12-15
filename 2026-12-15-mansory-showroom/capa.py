import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
F='/home/claude/repo/tools/podcast/fonts/Montserrat-ExtraBold.ttf'
def mk(t,lines,out):
    c=cv2.VideoCapture('mezz.mp4'); c.set(cv2.CAP_PROP_POS_FRAMES,int(t*60)); _,im=c.read()
    y=np.linspace(0,1,1920)[:,None,None]; g=1-.5*np.clip((.48-y)/.2,0,1)
    b=Image.fromarray((im[...,::-1]*g).astype(np.uint8)).convert('RGBA')
    L=Image.new('RGBA',b.size); d=ImageDraw.Draw(L); yy=400
    for s,sz,hi in lines:
        f=ImageFont.truetype(F,sz); bb=f.getbbox(s); assert bb[2]-bb[0]<960,(s,bb)
        d.text(((1080-bb[2]+bb[0])/2-bb[0],yy-bb[1]),s,font=f,fill=(224,190,140) if hi else (255,255,255)); yy+=bb[3]-bb[1]+30
    sh=Image.new('RGBA',b.size); sh.putalpha(L.split()[3].point(lambda v:v*210//255)); b.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16))); b.alpha_composite(L)
    b.convert('RGB').save(out,quality=94)
mk(3.0,[('Você só pode',96,0),('levar UM',150,1)],'capa1.jpg')
mk(13.2,[('Eles fazem carro.',92,0),('Agora têm prédio',98,1),('em Dubai',98,1)],'capa2.jpg')
