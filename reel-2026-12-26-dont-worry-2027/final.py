import cv2,numpy as np,subprocess
from common import png
png(["Don’t worry, you’ll","be here in 2027."],930,66,'t.png'); png(["Don’t worry,","you’ll be here","in 2027."],880,118,'c.png',lh=1.14)
v=np.load('clean.npy',mmap_mode='r')
def ov(p):
    o=cv2.imread(p,-1).astype(np.float32); return o[...,3:]/255,o[...,:3]*o[...,3:]/255
A,F=ov('t.png'); lut=np.clip(np.arange(256)*1.1,0,255).astype(np.uint8)
e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i','calma.mp4','-map','0:v','-map','1:a','-c:a','copy','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','17','-maxrate','14M','-bufsize','24M','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-map_metadata','-1','-movflags','+faststart','-shortest','out/reel-dont-worry-2027.mp4'],stdin=subprocess.PIPE)
for f in v:
    x=(cv2.LUT(np.asarray(f),lut)*(1-A)+F+.5).astype(np.uint8); e.stdin.write(x[...,::-1].tobytes())
e.stdin.close(); assert e.wait()==0
A,F=ov('c.png'); cv2.imwrite('out/reel-dont-worry-2027-capa.jpg',(v[120]*(1-A)+F+.5).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,93])
