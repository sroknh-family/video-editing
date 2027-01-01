"""Voice takes + our own soft music and water, written to voice/mix.wav. No outside recordings."""
import numpy as np, soundfile as sf
from pathlib import Path
H=Path(__file__).resolve().parent; T=15.0; R=48000; n=int(T*R); rng=np.random.default_rng(2027); t=np.arange(n)/R
PICK=[("1-3",.8),("2-3",3.1),("3-3",6.0),("4-3",10.8)]
v=np.zeros(n)
for f,s in PICK:
    x,r=sf.read(H/f"drafts/takes/{f}.wav"); m=int(len(x)*R/r); x=np.interp(np.arange(m)*r/R,np.arange(len(x)),x); x*=.115/np.sqrt((x[np.abs(x)>.02]**2).mean())
    k=int(.012*R); x[:k]*=np.linspace(0,1,k); x[-k:]*=np.linspace(1,0,k); a=int(s*R); v[a:a+m]+=x; print(f,s,round(s+m/R,2))
L=np.zeros(n); Q=np.zeros(n)
def add(x,s,g,pan=0):
    a=int(s*R); x=x[:max(0,n-a)]; L[a:a+len(x)]+=x*g*(1-pan)**.5; Q[a:a+len(x)]+=x*g*(1+pan)**.5
def bell(f,d=2.6):   # soft wooden bar, like a roneat
    q=np.arange(int(d*R))/R; return (np.sin(2*np.pi*f*q)*np.exp(-q*2.6)+.32*np.sin(2*np.pi*f*3.93*q)*np.exp(-q*9)+.1*np.sin(2*np.pi*f*9.2*q)*np.exp(-q*22))*np.minimum(1,q/.004)
def pad(f,d):
    q=np.arange(int(d*R))/R; e=np.minimum(1,q/1.4)*np.minimum(1,(d-q)/1.6); return sum(np.sin(2*np.pi*f*(1+c)*q+p)/3 for c,p in((0,0),(.0021,1),(-.0019,2)))*e+.25*np.sin(4*np.pi*f*q)*e
G=196.0; S=[1,9/8,5/4,3/2,5/3,2,9/4,5/2,3,10/3,4]
for s,d,ch in((0,4.6,(0,2,3)),(3.4,4.6,(4,5,7)),(6.8,4.6,(1,3,5)),(10.2,4.8,(0,3,5,7))):
    for i,c in enumerate(ch): add(pad(G*S[c],d),s,.045,(-.4,.4,0,.2)[i])
    add(pad(G*S[ch[0]]/2,d),s,.06)
mel=[(.2,3),(.95,5),(1.7,4),(2.45,3),(3.2,5),(3.7,6),(4.2,7),(4.7,8),(5.45,10),(6.2,8),(6.95,7),(7.7,5),(8.45,6),(9.2,4),(9.95,3),(10.7,5),(11.075,7),(11.45,8),(12.2,10),(12.95,8),(13.7,7),(14.0,5)]
for i,(s,k) in enumerate(mel): add(bell(G*S[k]),s,.085 if s<10.6 else .11,(-.35,.35)[i%2]); add(bell(G*S[k]),s+.375,.022,(.5,-.5)[i%2])
q=np.arange(int(4*R))/R   # one soft gong for the new year
add(sum(np.sin(2*np.pi*f*q)*np.exp(-q*d) for f,d in((98,.9),(147.3,1.2),(233,1.8),(311,2.6)))*np.minimum(1,q/.02),10.75,.075)
w=np.fft.rfft(rng.normal(size=n)); fr=np.fft.rfftfreq(n,1/R); w*=np.exp(-((np.log(np.maximum(fr,1)/520))/.75)**2); w=np.fft.irfft(w,n); w/=w.std()
stroke=.35+.65*np.maximum(0,np.sin(2*np.pi*t/3.0-.4))**3; add(w*stroke,0,.011,-.1)
env=np.convolve(np.abs(v),np.ones(int(.25*R))/int(.25*R),'same'); duck=1-.42*np.clip(env/.05,0,1)
f=np.minimum(1,t/.4)*np.clip((T-t)/1.1,0,1); out=np.stack([(L*duck+v)*f,(Q*duck+v)*f],1); sf.write(H/"voice/raw.wav",out*.8/np.abs(out).max(),R)
