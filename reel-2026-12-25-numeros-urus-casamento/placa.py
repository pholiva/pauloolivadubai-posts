import cv2,numpy as np,subprocess
K=[(5,365,272),(6,296,265),(7,257,258),(8,255,252),(9,267,249),(10,282,253),(11,280,265),(12,273,275),(13,260,286),(14,249,294),(15,238,296),(16,222,295),(17,215,296),(18,210,296),(19,210,296)]
t=[10+k[0]/3 for k in K]; X=[k[1]/.6+440 for k in K]; Y=[k[2]/.6+1000 for k in K]
c=cv2.VideoCapture('base.mp4'); f=c.get(5); i=int(10.8*f); c.set(1,i)
o=subprocess.Popen('ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 60 -i - -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -preset fast -crf 12 -colorspace bt709 -color_primaries bt709 -color_trc bt709 urus.mp4'.split(),stdin=subprocess.PIPE)
px=py=None; achou=n=0; S=[]
while 1:
    ok,im=c.read()
    if not ok: break
    T=i/f; i+=1
    if T>11.35:
        n+=1
        x=np.interp(T,t,X); y=np.interp(T,t,Y)
        if T<t[0]: x=X[0]+(t[0]-T)*350
        r=42; x0=int(max(0,min(1080-2*r,x-r))); y0=int(y-r); w=im[y0:y0+2*r,x0:x0+2*r]
        g=w[:,:,1].astype(int); m=(g>max(70,np.percentile(g,82))).astype(np.uint8)
        q,l,st,ce=cv2.connectedComponentsWithStats(m)
        b=[k for k in range(1,q) if st[k][4]>60 and st[k][2]>st[k][3]*1.3]
        if b:
            k=min(b,key=lambda k:np.hypot(ce[k][0]-r,ce[k][1]-r)); dx,dy=ce[k][0]+x0,ce[k][1]+y0; achou+=1
            x,y=(dx,dy) if np.hypot(dx-x,dy-y)<35 else (x,y)
        if px is not None and T>12: x,y=.5*px+.5*x,.5*py+.5*y
        px,py=x,y
        h=np.interp(T,[11.5,12,13,16.9],[78,66,48,38]); v=h*.42
        a,b2,c1,d=[int(z) for z in (max(0,x-h),min(1080,x+h),y-v,y+v)]
        if b2-a>4:
            roi=im[c1:d,a:b2]; bl=cv2.GaussianBlur(roi,(0,0),11)
            M=np.zeros(roi.shape[:2],np.float32); cv2.rectangle(M,(5,4),(roi.shape[1]-6,roi.shape[0]-5),1,-1); M=cv2.GaussianBlur(M,(0,0),2.5)[...,None]
            im[c1:d,a:b2]=(roi*(1-M)+bl*M).astype(np.uint8)
        if n%22==1: S.append(cv2.resize(im[1150:1650,480:1080],(360,300)))
    o.stdin.write(im.tobytes())
o.stdin.close(); o.wait(); print(achou,n)
while len(S)%5: S.append(S[-1]*0)
cv2.imwrite('p.jpg',np.vstack([np.hstack(S[j:j+5]) for j in range(0,len(S),5)]))
