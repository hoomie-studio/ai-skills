"""Original AV test. One timeline drives both note events and procedural visuals."""
import math, subprocess, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

DIR=Path(__file__).parent
BPM=128; BEAT=60/BPM; SEC=16*BEAT*2
FPS=30; SR=44100; W,H=720,1280
rng=np.random.default_rng(723)
signal=np.zeros(int(SEC*SR),dtype=np.float32)
events=[]
def add(at,sig,vol):
    i=int(at*SR); n=min(len(sig),len(signal)-i)
    if n>0: signal[i:i+n]+=sig[:n]*vol
def time(seconds): return np.arange(int(seconds*SR))/SR
k=time(.30); kick=np.sin(2*np.pi*(44*k+104*.033*(1-np.exp(-k/.033))))*np.exp(-k*15)
h=time(.10); noise=rng.normal(0,.45,len(h)); hat=np.diff(noise,prepend=0)*np.exp(-h*52)
c=time(.22); raw=rng.normal(0,.65,len(c)); clap=np.diff(raw,prepend=0)*np.exp(-c*29)*(1+.35*np.sin(2*np.pi*41*c))
def note(n,dur):
    t=time(dur); freq=440*2**((n-69)/12)
    harmon=np.sin(2*np.pi*freq*t)+.25*np.sin(2*np.pi*freq*2*t)+.12*np.sin(2*np.pi*freq*3*t)
    return harmon*np.minimum(t/.012,1)*np.exp(-t*7)
# Original rhythm and pitch pattern. No reference soundtrack or samples.
pattern=[36,36,43,38,36,46,41,43]
for n in range(32):
    at=n*BEAT; drums=not (16<=n<24)
    if drums:
        add(at,kick,.58); events.append(('kick',at))
        if n%4 in (1,3): add(at+.014,clap,.12)
        for j in (0,.5):
            add(at+j*BEAT,hat,.055 if j==0 else .12)
            events.append(('hat',at+j*BEAT))
    for j in (0.25,0.75):
        add(at+j*BEAT,note(pattern[(n+int(j*4))%8],.20),.20)
        events.append(('bass',at+j*BEAT))
    if n%4==0:
        for nn in [60,63,67] if n%8==0 else [58,62,65]:
            add(at,note(nn,BEAT*3.7),.028)
        events.append(('pad',at))
signal=np.tanh(signal*1.15)
signal*=np.minimum(np.arange(len(signal))/(SR*.04),1)
signal*=np.minimum((len(signal)-np.arange(len(signal)))/(SR*.15),1)
with wave.open(str(DIR/'audio.wav'),'wb') as f:
    f.setparams((1,2,SR,0,'NONE','not compressed'))
    f.writeframes((signal*32767).astype('<i2').tobytes())
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
BOLD='/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
def font(px,bold=False):return ImageFont.truetype(BOLD if bold else FONT,px)
F={n:font(n) for n in (15,16,18,20,22,25,29)}
TITLE=font(39,True)
vw,vh=480,550
u,v=np.meshgrid(np.linspace(-1.05,1.05,vw,dtype=np.float32),np.linspace(-1.2,1.2,vh,dtype=np.float32))
r=np.sqrt(u*u+v*v)+.04; a=np.arctan2(v,u); scan=(.80+.20*np.cos(np.arange(vh)*math.pi/2))[:,None]
def pulse(kind,t,decay):
    last=max((at for k,at in events if k==kind and at<=t),default=-10)
    return math.exp(-decay*(t-last))
def write(d,xy,txt,n=18,color='#9ab5b9',f=None):d.text(xy,txt,font=f or F[n],fill=color)
def line(d,xy,color='#243c43',w=1):d.line(xy,fill=color,width=w)
def frame(t):
    beat=t/BEAT; b=int(beat); enabled=not(16<=b<24)
    p=pulse('kick',t,13); hp=pulse('hat',t,26); bp=pulse('bass',t,9)
    # Polar feedback tunnel. Kick directly drives radial expansion and brightness.
    aa=a+t*.27+.22*np.sin(r*5-t*1.7)
    radial=3.15/r+t*2.8+p*.9
    rays=(np.maximum(0,np.cos(aa*11+radial*.2))**12)
    rings=(np.maximum(0,np.cos(radial))**22)
    cables=np.maximum(0,np.cos(aa*5-radial*.12))**16
    rim=(np.maximum(0,np.cos(aa*19+t*2))**22)*rings
    fade=np.clip(1.25-r*.52,0,1)*np.clip((r-.06)*3,0,1)
    base=(rays*(.40+.65*p)+rings*(.20+.45*bp)+rim*.7)*fade*scan
    red=12+80*base+210*cables*rings*fade*(.22+.5*p)
    green=19+175*base+60*cables*fade*hp
    blue=25+185*base+70*cables*fade*hp
    art=Image.fromarray(np.uint8(np.clip(np.stack([red,green,blue],-1),0,255)),'RGB').resize((688,620))
    im=Image.new('RGB',(W,H),'#080d11'); d=ImageDraw.Draw(im)
    write(d,(27,21),'MIRA / LIVE SIGNAL',color='#68dfcc',n=18)
    write(d,(27,58),'PULSE / CODE',color='#f1eee5',f=TITLE)
    write(d,(29,114),'AV STUDY     128 BPM',color='#a1b1b2',n=18)
    line(d,(27,151,693,151))
    write(d,(28,161),'01  SOUND / PATTERN',n=18,color='#68dfcc')
    rows=[('kick','x . . . x . . .',p,enabled),('hat','x . x . x . x .',hp,enabled),('bass','C  G  D  Bb',bp,True),('pad','Cm       Bb',pulse('pad',t,3),True)]
    for i,(name,pat,power,on) in enumerate(rows):
        y=198+i*42
        d.rectangle((28,y,692,y+34),fill='#111c20' if on else '#101317')
        d.rectangle((28,y,28+int(15+power*120),y+34),fill='#355b53' if on else '#352631')
        write(d,(36,y+7),name.upper(),color='#d8eee9' if on else '#806877',n=16)
        write(d,(174,y+7),pat,color='#82adac' if on else '#5a535b',n=16)
        write(d,(599,y+7),'LIVE' if on else 'MUTE',color='#77dfb8' if on else '#e17a9e',n=16)
    line(d,(27,378,693,378))
    write(d,(28,389),'02  VISUAL / FRAME',n=18,color='#68dfcc')
    im.paste(art,(16,428)); d=ImageDraw.Draw(im)
    d.rectangle((17,429,702,1047),outline='#254646',width=1)
    write(d,(36,448),'signal = kick + bass',color='#a8c9c5',n=16)
    write(d,(36,478),f'kick  {p:0.2f}',color='#73ebcd',n=18)
    cmd='DRUMS OUT' if 16<=b<24 else ('DRUMS IN' if b>=24 else 'BUILD THE GROOVE')
    line(d,(27,1065,693,1065))
    write(d,(28,1080),'03  CONDUCTOR',n=18,color='#68dfcc')
    d.rectangle((27,1113,692,1159),fill='#e9ece4')
    write(d,(40,1123),cmd,n=22,color='#101d1b')
    write(d,(28,1181),f'BAR {b//4+1:02d} / 08',n=18)
    for i in range(32):
        x=28+i*20.7
        d.rectangle((int(x),1221,int(x+15),1246),fill='#66ddc6' if i==b else ('#32423f' if i<b else '#182123'))
    return np.asarray(im).tobytes()
args=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',str(DIR/'audio.wav'),'-c:v','libx264','-pix_fmt','yuv420p','-crf','19','-preset','fast','-threads','3','-c:a','aac','-b:a','160k','-shortest','-movflags','+faststart',str(DIR/'MIRA_AV_同步實驗.mp4')]
proc=subprocess.Popen(args,stdin=subprocess.PIPE)
for i in range(round(SEC*FPS)):
    proc.stdin.write(frame(i/FPS))
proc.stdin.close()
assert proc.wait()==0

# First version is 15 s; to reproduce the 3-minute edition, repeat audio.wav 12 times with ffmpeg:\n# ffmpeg -stream_loop 11 -i audio.wav -t 180 -c:a libmp3lame -b:a 80k pulse-original.mp3\n