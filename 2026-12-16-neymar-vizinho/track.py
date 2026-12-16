import cv2,json,numpy as np
c=cv2.VideoCapture('mezz.mp4'); G=[]
while 1:
    ok,f=c.read()
    if not ok: break
    G.append(cv2.cvtColor(cv2.resize(f,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY))
r=285; x,y=382,675   # placa no quadro 9.5s (meia resolucao)
T={}
def run(order,x,y,r):
    tw,th=70,38; ref=G[r][y-th:y+th,x-tw:x+tw]
    for k in order:
        x0,y0=max(0,x-tw-40),max(0,y-th-40); R=G[k][y0:y+th+40,x0:x+tw+40]
        m=cv2.matchTemplate(R,ref,cv2.TM_CCOEFF_NORMED); _,s,_,p=cv2.minMaxLoc(m)
        x,y=x0+p[0]+tw,y0+p[1]+th; T[k]=(x*2,y*2,round(float(s),2))
        if s>.8: ref=cv2.addWeighted(ref,.85,G[k][y-th:y+th,x-tw:x+tw],.15,0)
run(range(r,min(len(G),510)),x,y,r); run(range(r,-1,-1),x,y,r)
json.dump(T,open('plate.json','w'))
ims=[]
for k in range(5,505,25):
    a=cv2.cvtColor(G[k],cv2.COLOR_GRAY2BGR); X,Y,s=T[k]; cv2.rectangle(a,(X//2-30,Y//2-14),(X//2+30,Y//2+14),(0,0,255),2)
    x0=min(max(X//2-150,0),396);y0=min(max(Y//2-120,0),688); q=a[y0:y0+240,x0:x0+300]; cv2.putText(q,f'{k} {s}',(5,20),0,.6,(0,255,255),2); ims.append(q)
cv2.imwrite('trk.jpg',np.vstack([np.hstack(ims[i:i+5]) for i in range(0,20,5)]))
T2={}; T,keep=T2,T
run(range(504,530),199,580,504); run(range(504,484,-1),199,580,504)
keep.update(T2); json.dump(keep,open('plate.json','w')); print({k:v for k,v in sorted(T2.items())})
