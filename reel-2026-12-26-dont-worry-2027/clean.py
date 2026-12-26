import cv2,numpy as np,subprocess
from common import png
png(['Calma. Em 2027','é você aqui.'],930,66,'old.png')
o=cv2.imread('old.png',cv2.IMREAD_UNCHANGED).astype(np.float32); A=o[...,3]/255; F=o[...,:3]
raw=subprocess.run(['ffmpeg','-v','error','-i','calma.mp4','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
fr=np.frombuffer(raw,np.uint8).reshape(-1,1920,1080,3); n=len(fr); print(n)
# remove the known shadow where it is light, keep a confidence map
conf=np.clip((0.5-A)/0.4,0,1); conf=cv2.erode(conf,np.ones((3,3)))
inv=1/np.maximum(1-A,.3)
Y0,Y1,X0,X1=760,1130,220,860
def bg(i): return np.clip((fr[i].astype(np.float32)-A[...,None]*F)*inv[...,None],0,255)
# homographies i->i+1
g=[cv2.cvtColor(f,cv2.COLOR_BGR2GRAY) for f in fr]; m=(cv2.dilate(A,np.ones((25,25)))<.02).astype(np.uint8)*255
Hs=[]
for i in range(n-1):
    p=cv2.goodFeaturesToTrack(g[i],900,.005,12,mask=m); q,st,_=cv2.calcOpticalFlowPyrLK(g[i],g[i+1],p,None,winSize=(31,31),maxLevel=4)
    k=st[:,0]==1; M,inl=cv2.findHomography(p[k],q[k],cv2.RANSAC,1.5); Hs.append(M)
P=[np.eye(3)]
for M in Hs: P.append(M@P[-1])
c=np.array([[540,940,1.]]).T; tr=[]
for i in range(n): v=P[i]@c; tr.append((v[:2]/v[2]).ravel())
print('track of the text point every 20 frames',[tuple(np.round(t).astype(int)) for t in tr[::20]])
out=np.empty_like(fr); T=np.array([[1,0,-X0],[0,1,-Y0],[0,0,1.]]); sz=(X1-X0,Y1-Y0)
cc=conf[Y0:Y1,X0:X1]; lum=lambda x:x
hole=[]
for i in range(n):
    cur=bg(i)[Y0:Y1,X0:X1]; acc=np.zeros_like(cur); w=np.zeros(cc.shape,np.float32)
    js=[i+s*d for d in (3,6,9,12,16,20,25,30,36,42,50,60,72) for s in(1,-1) if 0<=i+s*d<n]
    for j in js:
        M=T@P[i]@np.linalg.inv(P[j]); b=cv2.warpPerspective(bg(j),M,sz,flags=cv2.INTER_CUBIC); cj=cv2.warpPerspective(conf,M,sz)
        cj[cv2.warpPerspective(np.ones((1920,1080),np.float32),M,sz)<.99]=0
        ov=(cj>.95)&(cc>.95)
        if ov.sum()<2000: continue
        gain=np.median(cur[ov],0)/np.maximum(np.median(b[ov],0),1); gain=np.clip(gain,.8,1.25)
        ww=cj**2/(abs(j-i)**1.6); acc+=b*gain*ww[...,None]; w+=ww
    fill=acc/np.maximum(w,1e-6)[...,None]; hm=(w<1e-4)&(cc<.5); hole.append(int(hm.sum()))
    if hm.any(): fill=cv2.inpaint(np.clip(fill,0,255).astype(np.uint8),cv2.dilate(hm.astype(np.uint8),np.ones((3,3))),5,cv2.INPAINT_TELEA).astype(np.float32)
    r=cur*cc[...,None]+fill*(1-cc[...,None]); f=fr[i].copy(); f[Y0:Y1,X0:X1]=np.clip(r,0,255).astype(np.uint8)
    # light shadow outside the box
    out[i]=np.where((A>0.004)[...,None]&(A<.1)[...,None],np.clip(bg(i),0,255).astype(np.uint8),f) if False else f
print('unfilled px max',max(hole))
np.save('clean.npy',out)
for k,i in enumerate((2,45,90,135,177)): cv2.imwrite(f'k{k}.png',out[i])
