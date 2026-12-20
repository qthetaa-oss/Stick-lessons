import numpy as np, wave, sys
sys.path.insert(0,'.')
from render import EVENTS, DUR
SR=44100; n=int(SR*DUR); t=np.arange(n)/SR
out=np.zeros(n)
# drone
lfo=0.6+0.4*np.sin(2*np.pi*0.07*t)
for f,a in ((55,.10),(82.4,.06),(110,.035),(164.8,.02)):
    out+=a*lfo*np.sin(2*np.pi*f*t+np.sin(2*np.pi*0.13*t))
def add(t0,sig):
    i=int(t0*SR); j=min(n,i+len(sig)); out[i:j]+=sig[:j-i]
def tone(f,d,a,decay):
    tt=np.arange(int(SR*d))/SR; return a*np.sin(2*np.pi*f*tt)*np.exp(-tt*decay)
for k,te,d in EVENTS:
    add(te+d, tone(1800,0.05,0.18,90)); add(te+d, tone(900,0.08,0.12,60))
    add(te+d+0.02, tone(2400,0.4,0.05,12))
# crash thud
tt=np.arange(int(SR*1.6))/SR
add(24.75, 0.5*np.sin(2*np.pi*(60-25*tt)*tt)*np.exp(-tt*2.5))
# rising sweep 28.5-33.6
i0,i1=int(28.5*SR),int(33.6*SR); tt=np.arange(i1-i0)/SR; L=tt[-1]
fr=110+330*(tt/L)**2; ph=2*np.cs if False else 2*np.pi*np.cumsum(fr)/SR
env=(tt/L)**1.5*0.12
out[i0:i1]+=env*(np.sin(ph)+0.5*np.sin(2*ph)); out[i0:i1]+=env*0.5*np.random.randn(i1-i0)*0.15
# chimes
for t0,base in ((34.2,440),(36.8,494),(39.8,587)):
    for m,a in ((1,.12),(1.5,.07),(2,.05)):
        add(t0, tone(base*m,3.0,a,1.4))
fade=np.minimum(1,np.minimum(t/0.5,(DUR-t)/1.2)); out*=fade
out=out/np.max(np.abs(out))*0.8
st=(np.stack([out,out],1)*32767).astype(np.int16)
w=wave.open('audio.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes()); w.close()
