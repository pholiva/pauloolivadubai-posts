import sys, numpy as np
sys.path.insert(0,"/home/claude/repo/tools/reel")
import music as M
from scipy import signal
import pyloudnorm as pyln
SR=M.SR; BPM=122.0; B=60/BPM; S16=B/4
TOT=float(sys.argv[2]); DROP=float(sys.argv[3]); SIG=float(sys.argv[4])
n=int((TOT+1)*SR); mix=np.zeros(n); drums=np.zeros(n); bass=np.zeros(n); lead=np.zeros(n); pad=np.zeros(n)
rng=np.random.default_rng(3)
def put(buf,x,t,g=1.0):
    i=int(t*SR)
    if i>=len(buf): return
    m=min(len(x),len(buf)-i); buf[i:i+m]+=x[:m]*g
K=M.kick(); C=M.clap(); H=M.hat(); HO=M.hat(True)
def shaker():
    m=int(0.06*SR); x=rng.standard_normal(m); x=M.bp(x,5000,11000); return x*M.env_exp(m,0.018)
def conga(f):
    m=int(0.25*SR); t=np.arange(m)/SR
    fr=f*(1+0.6*np.exp(-t/0.01)); ph=2*np.pi*np.cumsum(fr)/SR
    return np.sin(ph)*M.env_exp(m,0.07)+0.15*M.bp(rng.standard_normal(m),800,3000)*M.env_exp(m,0.01)
SH=shaker(); CG1=conga(220); CG2=conga(330)
# D minor Mediterranean progression: Dm Bb C A
prog=[(50,[62,65,69]),(46,[58,62,65]),(48,[60,64,67]),(45,[57,61,64])]
BAR=4*B
# melody (16ths index per bar, midi), mandolin-ish
mel=[[(0,74),(3,72),(6,74),(8,77),(12,76)],
     [(0,74),(3,72),(6,70),(8,69),(12,70)],
     [(0,72),(3,74),(6,76),(8,79),(12,77)],
     [(0,76),(4,73),(8,76),(10,79),(12,81)]]
def mando(f,dur):
    # tremolo picked pluck
    out=np.zeros(int(dur*SR)+1); step=S16/2
    k=0; t=0
    while t<dur:
        p=M.pluck(f,int(0.16*SR))*(0.9 if k%2==0 else 0.65)
        put(out,p,t); t+=step; k+=1
    return out
t=0.0; bar=0
while t<TOT+0.5:
    root,ch=prog[bar%4]; post=t>=DROP-1e-3
    # pad all the way (warm)
    m=int(BAR*SR)
    pd=sum(M.lp(M.supersaw(M.midi(x),m,voices=3,spread=0.08),1800 if post else 900) for x in ch)
    put(pad,pd*M.adsr(m,0.3,0.2,0.8,0.3),t,0.05)
    for b in range(4):
        tb=t+b*B
        if post:
            put(drums,K,tb,1.0)
            put(drums,HO,tb+B/2,0.28)
            if b in (1,3): put(drums,C,tb,0.45)
            for s in range(4): put(drums,SH,tb+s*S16+0.006*rng.standard_normal(),0.22 if s%2 else 0.12)
            put(drums,CG1 if b%2==0 else CG2,tb+3*S16,0.35)
            # offbeat rolling bass
            for s in (1,2,3):
                m2=int(S16*0.9*SR); f=M.midi(root-12 if s!=3 else root-12+12*(b%2))
                x=np.sin(2*np.pi*f*np.arange(m2)/SR)+0.35*M.lp(M.saw(f,m2),600)
                put(bass,x*M.adsr(m2,0.003,0.05,0.8,0.03),tb+s*S16,0.55)
        else:
            # intro: filtered percussion + shaker so it already moves
            for s in range(4): put(drums,SH,tb+s*S16,0.15 if s%2 else 0.08)
            put(drums,CG1 if b%2==0 else CG2,tb+3*S16,0.25)
            if b==3 and t+BAR>DROP: put(drums,C,tb+2*S16,0.3)
    # melody
    for (s,note) in mel[bar%4]:
        nxt=[x[0] for x in mel[bar%4] if x[0]>s]; d=((nxt[0] if nxt else 16)-s)*S16*0.95
        put(lead,mando(M.midi(note),d),t+s*S16,0.22 if post else 0.15)
    t+=BAR; bar+=1
# riser before drop and impact
rl=int(1.6*SR); r=rng.standard_normal(rl)*np.linspace(0,1,rl)**2
put(drums,M.sweep_lp(r,300,9000)*0.25,DROP-1.6)
put(drums,K,DROP,0.6)
put(drums,M.lp(rng.standard_normal(int(1.2*SR)),3000)*M.env_exp(int(1.2*SR),0.35)*0.18,DROP)
# little lift at signature
put(drums,M.lp(rng.standard_normal(int(1.0*SR)),4000)*M.env_exp(int(1.0*SR),0.3)*0.12,SIG)
lead_f=M.hp(lead,250)
# simple echo on lead
d=int(B*0.75*SR); e=np.zeros_like(lead_f); e[d:]=lead_f[:-d]*0.3; e[2*d:]+=lead_f[:-2*d]*0.12
# sidechain duck on pad/bass from kick
env=np.ones(n); 
tk=DROP
while tk<TOT+1:
    i=int(tk*SR); L=int(0.22*SR); m=min(L,n-i)
    if m>0: env[i:i+m]=np.minimum(env[i:i+m],0.35+0.65*np.linspace(0,1,m)**1.5)
    tk+=B
mix=drums+bass*env+M.lp(pad,6000)*env+lead_f+M.lp(e,5000)
st=np.stack([mix,mix],1)
# widen pad/echo a bit
st[:,0]+=np.roll(e,int(0.011*SR))*0.3; st[:,1]+=np.roll(pad*env,int(0.017*SR))*0.3
st=st[:int(TOT*SR)]
loud=pyln.Meter(SR).integrated_loudness(st); st=pyln.normalize.loudness(st,loud,-14)
st=np.clip(st,-0.98,0.98)
import wave
w=wave.open(sys.argv[1],"wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((st*32767).astype(np.int16).tobytes()); w.close(); print("ok",loud)
