"""Original 3-minute procedural rave, created from the Pulse / Code sound palette."""
import math, subprocess, wave
from pathlib import Path
import numpy as np
from scipy.signal import butter, sosfilt
P=Path(__file__).parent
BPM=144; B=60/BPM; SR=44100; DURATION=180; N=SR*DURATION
out=np.zeros((N,2),np.float32); rng=np.random.default_rng(967)
def ts(s): return np.arange(round(s*SR),dtype=np.float64)/SR
def mix(sec, y, gain=1, pan=0):
    i=round(sec*SR); n=min(len(y),N-i)
    if n<=0:return
    if y.ndim==1:
        out[i:i+n,0]+=y[:n]*gain*math.sqrt(1-pan)
        out[i:i+n,1]+=y[:n]*gain*math.sqrt(1+pan)
    else: out[i:i+n]+=y[:n]*gain
# The original four voices: kick, hat/clap, bass and quiet chord.
t=ts(.37); phase=2*np.pi*(46*t+111*.034*(1-np.exp(-t/.034)))
kick=np.tanh(1.3*np.sin(phase))*np.exp(-t*9.7)*(1-np.exp(-t*650))
kick+=(np.sin(2*np.pi*1320*t)+.25*np.sin(2*np.pi*2400*t))*.035*np.exp(-t*110)
t=ts(.135); white=rng.normal(0,1,len(t)); sos=butter(2,[5500,15000],fs=SR,btype='bandpass',output='sos')
hat=sosfilt(sos,white)*np.exp(-t*40)
t=ts(.24); white=rng.normal(0,1,len(t)); sos=butter(2,[950,8500],fs=SR,btype='bandpass',output='sos')
clap=sosfilt(sos,white)*np.exp(-t*25)*(.6+.4*np.cos(2*np.pi*48*t)**2)
def pitch(n):return 440*2**((n-69)/12)
def bass(n,length=.19):
    t=ts(length); f=pitch(n)
    y=np.sin(2*np.pi*f*t)+.24*np.sin(2*np.pi*2*f*t)+.10*np.sin(2*np.pi*3*f*t)
    return np.tanh(y*1.2)*np.minimum(t/.008,1)*np.exp(-t*6)*np.minimum((length-t)/.026,1)
def chord(n, length):
    t=ts(length); f=pitch(n); env=np.minimum(t/.14,1)*np.minimum((length-t)/.25,1)*np.exp(-t*.85)
    l=(np.sin(2*np.pi*f*t)+.25*np.sin(2*np.pi*f*2*t))*env
    r=(np.sin(2*np.pi*f*1.0015*t)+.25*np.sin(2*np.pi*f*2.003*t))*env
    return np.stack([l,r],1)
def section(bar):
    if bar<8:return 'intro'
    if bar<24:return 'groove'
    if bar<32:return 'build'
    if bar<56:return 'drop'
    if bar<68:return 'break'
    if bar<76:return 'build2'
    if bar<100:return 'drop2'
    return 'outro'
roots=[36,36,43,38,36,46,41,43]
for bar in range(108):
    mode=section(bar)
    for b in range(4):
        now=(4*bar+b)*B; n=bar*4+b
        active=(mode!='break' and not ((bar==31 or bar==75) and b>=2))
        if mode=='intro' and bar<2: active=False
        if mode=='outro' and bar>=104:active=False
        if active:
            amp=.70 if mode in ('drop','drop2') else .57
            mix(now,kick,amp)
            if b%2 and bar>=4: mix(now+.007,clap,.16 if mode.startswith('drop') else .12,.0)
            if bar>=4:
                mix(now+B*.5,hat,.20 if mode.startswith('drop') else .14,.23)
                if mode.startswith('drop') or mode.startswith('build'):
                    mix(now+B*.25,hat,.060,-.18); mix(now+B*.75,hat,.073,.15)
        if mode in ('build','build2') and bar%8>=4:
            subdivisions=2 if bar%8<6 else 4
            if b<3 or bar%8<7:
                for j in range(subdivisions): mix(now+B*j/subdivisions,clap,.065+.018*(bar%8),-.12 if j%2 else .12)
        if mode!='break' and not(bar>=106):
            root=roots[(n+(bar//8)%2)%8]
            if mode.startswith('drop'):
                mix(now+B*.49,bass(root,.195),.32)
                if b==3 and bar%4==3: mix(now+B*.77,bass(root+12,.083),.12)
            elif bar>=2:
                mix(now+B*.55,bass(root,.155),.21 if mode not in ('build','build2') else .24)
        if mode=='break' and b in (1,3):mix(now+B*.5,bass(roots[n%8],.22),.17)
    if bar%2==0 and bar>=2 and bar<106:
        notes=[60,63,67] if (bar//2)%4 in (0,1) else ([58,62,65] if (bar//2)%4==2 else [57,60,65])
        g=.035 if mode.startswith('drop') else (.070 if mode=='break' else .043)
        for j,note in enumerate(notes):
            mix(4*bar*B,chord(note,3.35*B),g,(-.14+j*.14))
# Keep the attack direct, and let the last few bars fade before the ending.
out*=np.minimum(np.arange(N,dtype=np.float32)/(SR*.08),1)[:,None]
out*=np.minimum((N-np.arange(N,dtype=np.float32))/(SR*6),1)[:,None]
out=np.tanh(out*1.13)*.96
assert np.isfinite(out).all()
with wave.open(str(P/'rave.wav'),'wb') as w:
 w.setparams((2,2,SR,0,'NONE','not compressed'));w.writeframes((out*32767).astype('<i2').tobytes())
subprocess.run(['ffmpeg','-y','-v','error','-i',str(P/'rave.wav'),'-codec:a','libmp3lame','-b:a','96k',str(P/'pulse-rave.mp3')],check=True)
print('peak',float(np.abs(out).max()),'seconds',len(out)/SR)
