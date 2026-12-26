from PIL import Image,ImageDraw,ImageFont,ImageFilter
import glob
FIG=glob.glob('/root/.claude/skills/synced/*/reels-paulo/fonts/Figtree-Bold.ttf')[0]
W,H=1080,1920
def png(ls,y,tam,saida,flag=True,lh=1.22,s=.75):
    f=ImageFont.truetype(FIG,tam); im=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(im)
    if flag:
        e=Image.new('RGBA',(136,128)); ImageDraw.Draw(e).text((0,0),'🇦🇪',font=ImageFont.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf',109),embedded_color=True)
        e=e.crop(e.getbbox()); k=tam*1.25/e.height; e=e.resize((int(e.width*k),int(e.height*k)),Image.LANCZOS); im.alpha_composite(e,((W-e.width)//2,int(y-e.height-tam*.25)))
    for l in ls: d.text((W/2,y+tam*lh/2),l,font=f,fill=(255,255,255),anchor='mm'); assert f.getlength(l)<940,l; y+=tam*lh
    a=im.split()[3]; o=Image.new('RGBA',(W,H))
    for r in(18,5):
        z=Image.new('RGBA',(W,H)); z.putalpha(a.filter(ImageFilter.GaussianBlur(r)).point(lambda v:min(255,int(v*s)))); o.alpha_composite(z,(0,2))
    o.alpha_composite(im); o.save(saida)
