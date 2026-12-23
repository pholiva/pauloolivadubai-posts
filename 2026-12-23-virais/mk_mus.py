import numpy as np
from scipy.io import wavfile
L=lambda n:wavfile.read(f'a/{n}.wav')[1].astype(float)
sr=48000
def splice(a,b,ta,tb,x=.008):
    n=int(x*sr); i,j=int(ta*sr)-n,int(tb*sr)-n; r=np.linspace(0,1,n)[:,None]
    return np.vstack([a[:i],a[i:i+n]*(1-r)+b[j:j+n]*r,b[j+n:]])
def save(n,x,T):
    x=x[:int(T*sr)]; f=int(.22*sr); x[-f:]*=np.linspace(1,0,f)[:,None]; wavfile.write(n,sr,np.clip(x,-32767,32767).astype(np.int16)); print(n,len(x)/sr,abs(x).max()/32767)
save('m1.wav',splice(L('17-noite_reel1'),L('17-noite_reel4'),8.15,2.70),15.4)
save('m5.wav',splice(L('17-noite_reel2'),L('17-noite_reel5'),8.14,2.68),15.4)
save('m4.wav',L('17-noite_reel6'),10); save('m2.wav',L('17-noite_reel3'),10)
