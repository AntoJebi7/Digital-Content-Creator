#!/usr/bin/env python3
"""Write an original dance track that follows a film. Every sound is made here, so nothing is licensed.
Usage: make_beat.py plan.json music.wav [--seed N]. The plan counts in bars; one bar is 240 / bpm seconds. Needs numpy and scipy."""
import argparse, json, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
A=argparse.ArgumentParser(description=__doc__); A.add_argument('plan'); A.add_argument('out'); A.add_argument('--seed',type=int); A=A.parse_args()
SR=48000; P=json.load(open(A.plan,encoding='utf8')); BPM=P['bpm']; BT=60/BPM; S16=BT/4; seed=P.get('seed',1) if A.seed is None else A.seed; rng=np.random.default_rng(seed)
KEYS='C C# D D# E F F# G G# A A# B'.split(); KEY=(KEYS.index(P.get('key','A'))-6+5)%12-5      # semitones from F sharp minor
MODES={'intro','tense','build','stop','groove','full','end'}
for x in P['music']: assert x['mode'] in MODES,'Unknown mode '+x['mode']
for k in('drops','risers','cuts'): P.setdefault(k,[])
P.setdefault('end',P['bars']); P['bars']=max(P['bars'],P['end'])
def f(n): return 440*2**((n+KEY-69)/12)
def filt(x,lo=None,hi=None,o=2):
    if lo and hi: s=butter(o,[lo,hi],'band',fs=SR,output='sos')
    elif lo: s=butter(o,lo,'high',fs=SR,output='sos')
    else: s=butter(o,hi,'low',fs=SR,output='sos')
    return sosfilt(s,x)
T=lambda d: np.arange(int(d*SR))/SR
def kick():
    t=T(.34); ph=2*np.pi*np.cumsum(48+150*np.exp(-t*38))/SR; x=np.sin(ph)*np.exp(-t*8.5); x[:240]+=rng.normal(0,.35,240)*np.linspace(1,0,240); return np.tanh(x*2.0)*.9
def clap():
    t=T(.24); n=rng.normal(0,1,len(t)); e=sum(np.where(t>=d,np.exp(-(t-d)*(120 if i<3 else 20)),0) for i,d in enumerate([0,.011,.021,.031])); return np.tanh(filt(n*e,900,7500)*1.3)*.75
def shaker(v=1):
    t=T(.075); n=filt(rng.normal(0,1,len(t)),6500); e=np.minimum(t/.012,1)*np.exp(-t*48); return n*e*.42*v
def hat():
    t=T(.19); n=filt(rng.normal(0,1,len(t)),7800); return n*np.exp(-t*19)*.36
def rim():
    t=T(.07); return (np.sin(2*np.pi*1720*t)+.6*np.sin(2*np.pi*2470*t))*np.exp(-t*75)*.4
def conga(p,v=1):
    t=T(.26); ph=2*np.pi*np.cumsum(f(p)*(1+.35*np.exp(-t*45)))/SR; x=np.sin(ph)*np.exp(-t*15)+.25*filt(rng.normal(0,1,len(t)),1200,4000)*np.exp(-t*90); return x*.5*v
def logdrum(p,d,v=1):      # deep pitched log drum, the voice of the bass line
    t=T(max(d,.18)); fr=f(p); ph=2*np.pi*np.cumsum(fr*(1+1.1*np.exp(-t*42)))/SR
    x=np.sin(ph+1.5*np.exp(-t*14)*np.sin(ph*2))+.35*np.sin(2*ph)*np.exp(-t*9); e=np.minimum(t/.003,1)*np.exp(-t*4.2)*np.minimum((t[-1]-t)/.03,1); return np.tanh(x*e*1.9)*.62*v
def marimba(p,v=1):
    t=T(.62); fr=f(p); x=np.sin(2*np.pi*fr*t)*np.exp(-t*7)+.42*np.sin(2*np.pi*fr*3.93*t)*np.exp(-t*24)+.16*np.sin(2*np.pi*fr*9.2*t)*np.exp(-t*60); x[:96]*=np.linspace(0,1,96); return x*.40*v
def stab(ps,d=.17,v=1,bright=3800):
    t=T(d+.22); x=np.zeros((2,len(t)))
    for p in ps:
        for k,(dt,pan) in enumerate([(-.07,-.8),(.0,0),(.07,.8)]):
            fr=f(p+dt); ph=rng.random(); w=2*((fr*t+ph)%1)-1; x[0]+=w*(1-pan)/2; x[1]+=w*(1+pan)/2
    e=np.minimum(t/.004,1)*np.where(t<d,1-.45*t/d,.55*np.exp(-(t-d)*22)); return np.stack([filt(filt(c,None,bright),180) for c in x])*e*.075*v
def riser(d,v=1):
    t=T(d); n=rng.normal(0,1,len(t)); out=np.zeros(len(t)); N=16
    for i in range(N):
        a,b=len(t)*i//N,len(t)*(i+1)//N; c=500*(14**(i/N)); out[a:b]=filt(n,c,min(c*2.2,20000))[a:b]
    ph=2*np.pi*np.cumsum(220*2**(2*t/d))/SR; return (out*.5+.16*np.sin(ph))*(t/d)**2*.55*v
def crash(v=1):
    t=T(1.9); n=np.stack([filt(rng.normal(0,1,len(t)),4200) for _ in 'lr']); return n*np.exp(-t*2.8)*.27*v
def boom(v=1):
    t=T(1.1); ph=2*np.pi*np.cumsum(38+60*np.exp(-t*9))/SR; return np.tanh(np.sin(ph)*np.exp(-t*3.6)*1.6)*.7*v
BARS=P['bars']; L=int((BARS*4*BT+2.5)*SR)
bus={k:np.zeros((2,L)) for k in 'drum bass mel fx'.split()}; kt=[]
def put(b,x,at,pan=0,g=1):
    i=int(at*SR); x=np.atleast_2d(x); x=np.repeat(x,2,0) if len(x)==1 else x
    if i>=L or i<0: return
    x=x[:,:L-i]; bus[b][0,i:i+x.shape[1]]+=x[0]*g*min(1,1-pan); bus[b][1,i:i+x.shape[1]]+=x[1]*g*min(1,1+pan)
# F sharp minor: F#m9, Dmaj9, A add9, E6
CH=[([54,61,64,68,71],30),([54,57,61,64,69],26),([52,57,61,64,71],33),([52,56,59,64,68],28)]
# A new tune for every seed: notes of the minor pentatonic scale that all four chords share, moving in small steps.
def tune():
    pool=[66,69,71,73,76,78,81,83]; out=[]; g=np.random.default_rng(seed+100); shapes=[(0,3,6,8,11,14),(0,3,6,10,12,14),(0,2,6,8,12,15),(0,3,7,10,13,14),(0,4,6,8,11,14)]; rh=[shapes[k] for k in g.permutation(len(shapes))[:2]]; n=int(g.integers(3,6))
    for b in range(4):
        row=[]
        for q in rh[b%2]: n=int(np.clip(n+g.choice([-2,-1,1,2],p=[.15,.37,.33,.15]),1,7)); row.append((q,pool[n]))
        out.append(row)
    out[2]=out[0][:4]+out[2][4:]; return out
HOOK=tune()
BASS=[[(0,0),(3,0),(6,12),(10,0),(11,7),(14,10)],[(0,0),(3,0),(6,7),(8,12),(11,0),(14,7)],[(0,0),(3,12),(6,0),(10,7),(13,0),(14,2)],[(0,0),(3,0),(6,12),(7,7),(10,0),(12,-2),(14,0)]]
for b in range(BARS):
    sec=next((s for s in P['music'] if s['from']<=b<s['to']),{'mode':'stop','from':b,'to':b+1}); m=sec['mode']; t0=b*4*BT; c,root=CH[b%4]; last=b==sec['to']-1; at=lambda s: t0+s*S16+(.011 if s%2 else 0); E={'tense':0,'stop':0,'intro':0,'build':1,'groove':2,'full':3,'end':3}[m]
    if m=='intro':
        put('drum',kick(),at(4)); put('bass',logdrum(30,.9),at(4),0,.9); put('fx',boom(.8),at(4)); put('mel',stab([54,61,66,69,73],.5,1.3,4200),at(4))
        for i,p in enumerate((66,69,71,73,76,78,81,85)): put('mel',marimba(p,1),at(4)+.2+i*.045*(1.6),.3*(-1)**i,.9)
        put('mel',marimba(90,1),at(12)); put('drum',clap(),at(12),0,.6); put('drum',kick(),at(12))
        continue
    if m=='tense':
        for s in range(0,16,2): put('drum',rim(),at(s),.3*(-1)**(s//2),.5)
        put('bass',logdrum(root+12,.5),at(0),0,.8); put('drum',kick(),at(0),0,.8); put('drum',kick(),at(6),0,.45)
        for s,p in HOOK[b%4][:3]: put('mel',marimba(p-12),at(s),.2,.6)
    if m=='stop': continue
    if m in('groove','full','end'):
        for s in(0,4,8,12):
            if last and s==12 and sec.get('fill',1): continue
            put('drum',kick(),at(s)); kt.append(at(s))
        for s in(4,12): put('drum',clap(),at(s),0,.85 if E==3 else .6)
        for s in range(16): put('drum',shaker([1,.35,.62,.45][s%4]),at(s),.35)
        for s in(2,6,10,14): put('drum',hat(),at(s),-.2,1 if E==3 else .6)
        for s,p,v in((3,66,.8),(6,61,1),(7,61,.6),(11,66,.8),(14,68,.9)): put('drum',conga(p-12,v),at(s),-.45,.9)
        for s,p in BASS[b%4]: put('bass',logdrum(root+p+(0 if root>28 else 0),S16*2.6),at(s),0,1)
        if E==3:
            for s in(0,3,6,10,13): put('mel',stab(c,bright=4600 if b%8>=4 else 3300),at(s),0,1.15)
        else:
            for s in(3,10): put('mel',stab(c,bright=2300),at(s),0,.85)
        for i,(s,p) in enumerate(HOOK[b%4]):
            put('mel',marimba(p,1),at(s),.35*(-1)**i,.95)
            if E==3: put('mel',marimba(p+12,.4),at(s)+S16*3,-.35*(-1)**i,.8)
    if m=='build':
        for i in range(16):
            v=(i+1+16*(b-sec['from']))/(16*(sec['to']-sec['from']))
            if i%2==0 or b==sec['to']-1: put('drum',clap(),at(i),0,.15+.5*v)
        for s in(0,3,6,10,13): put('mel',stab(c,bright=900+3500*(b-sec['from']+1)/(sec['to']-sec['from'])),at(s),0,1)
    if last and m in('groove','full') and sec.get('fill',1):
        for s,p in((12,66),(13,66),(14,61),(15,57)): put('drum',conga(p-12,1.2),at(s),0,1.2)
for b in P['drops']: put('fx',crash(),b*4*BT); put('fx',boom(),b*4*BT,0,.75)
for b,d in P['risers']: put('fx',riser(d*4*BT),(b-d)*4*BT)
# the last hit rings out
e=P['end']*4*BT; put('mel',stab([54,61,66,69,73],1.0,1.7,5000),e); put('mel',marimba(90,1),e); put('drum',kick(),e); put('fx',crash(1.2),e); put('fx',boom(1),e); put('bass',logdrum(30,1.2),e)
# pump: everything but the drums dips on each kick
env=np.ones(L); q=int(.27*SR); curve=1-.62*np.exp(-np.linspace(0,5,q))
for k in kt: i=int(k*SR); n=min(q,L-i); env[i:i+n]=np.minimum(env[i:i+n],curve[:n])
ir=np.stack([filt(rng.normal(0,1,int(1.1*SR)),350,7500)*np.exp(-T(1.1)*5.5) for _ in 'lr']); ir/=np.sqrt((ir**2).sum(1,keepdims=True))
def verb(x): return np.stack([fftconvolve(x[i],ir[i])[:L] for i in(0,1)])
mel=(bus['mel']+.20*verb(bus['mel']))*env; out=bus['drum']*.95+.06*verb(bus['drum'])+bus['bass']*(.35+.65*env)+mel*1.05+bus['fx']*.8
stop=np.ones(L)
for a,z in P['cuts']: i,j=int(a*4*BT*SR),int(z*4*BT*SR); stop[i:j]=0; r=int(.02*SR); stop[i-r:i]=np.linspace(1,0,r)
out*=np.convolve(stop,np.ones(200)/200,'same'); out=np.tanh(out*.95/np.percentile(abs(out),99.7)*.8); out/=abs(out).max()/.9
w=wave.open(A.out,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(out.T,-1,1)*32767).astype('<i2').tobytes()); w.close()
print(f'{A.out}: {L/SR:.1f} s, {BPM} beats a minute, one bar {4*BT:.3f} s, seed {seed}')
