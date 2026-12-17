import json,numpy as np,soundfile as sf,pyloudnorm as pyln,librosa
from scipy.signal import fftconvolve,butter,sosfilt
from scipy.ndimage import maximum_filter1d,minimum_filter1d,uniform_filter1d
sr=48000; L=json.load(open('timeline/layout.json')); main_end=L['main_end']
XF=0.6; total=main_end+4.5-XF; N=int(round(total*sr)); meter=pyln.Meter(sr)
dry,_=sf.read('build/vo.wav'); voice_d=np.zeros(N); voice_d[:min(N,len(dry))]=dry[:N]
# --- subtle reverb: synthetic small-room IR, stereo decorrelated
rng=np.random.default_rng(7); Lr=int(0.8*sr); t=np.arange(Lr)/sr
pre=int(0.014*sr); rt60=0.45
def ir():
    n=rng.standard_normal(Lr)*np.exp(-6.91*t/rt60); n[:pre]=0
    sos=butter(2,[350,5500],btype='band',fs=sr,output='sos'); return sosfilt(sos,n)
irL,irR=ir(),ir(); norm=np.sqrt(np.sum(irL**2)); irL/=norm; irR/=norm
wetL=fftconvolve(voice_d,irL)[:N]; wetR=fftconvolve(voice_d,irR)[:N]
WET=10**(-20/20)
voice=np.stack([voice_d+WET*wetL, voice_d+WET*wetR],1)
voice*=10**((-16-meter.integrated_loudness(voice))/20)
# voice peak limiter
pk=maximum_filter1d(np.abs(voice).max(1),size=int(0.004*sr)); thr=10**(-4/20)
g=np.minimum(1,thr/np.maximum(pk,1e-9)); g=minimum_filter1d(g,size=int(0.006*sr))
step=1-np.exp(-1/(0.06*sr))
for i in range(1,len(g)):
    if g[i]>g[i-1]: g[i]=min(g[i],g[i-1]+step)
g=uniform_filter1d(g,size=int(0.002*sr)); voice*=g[:,None]
print('voice limiter max GR dB',round(20*np.log10(g.min()),1),'voice LUFS',round(meter.integrated_loudness(voice),1))
# --- music (same extension as before)
m,_=sf.read('build/music_eq.wav')
y22=librosa.resample(librosa.to_mono(m.T),orig_sr=sr,target_sr=22050)
_,beats=librosa.beat.beat_track(y=y22,sr=22050,units='time')
k=int(np.argmin(np.abs(beats-40))); B,S=beats[k],beats[k-16]
Bi,Si=int(B*sr),int(S*sr); x=int(0.03*sr); w=np.sin(np.linspace(0,np.pi/2,x))[:,None]
ext=np.concatenate([m[:Bi],m[Bi:Bi+x]*w[::-1]+m[Si:Si+x]*w,m[Si+x:]])
music=np.zeros((N,2)); n=min(N,len(ext)); music[:n]=ext[:n]
music*=10**((-16-meter.integrated_loudness(music[:int(main_end*sr)]))/20)
# --- ducking from dry voice activity
hop=480; fr=N//hop; vd=voice_d*10**((-16-meter.integrated_loudness(voice_d))/20)
env=np.array([np.sqrt(np.mean(vd[i*hop:(i+1)*hop]**2)) for i in range(fr)])
act=20*np.log10(env+1e-9)>-45
i=0
while i<fr:
    if not act[i]:
        j=i
        while j<fr and not act[j]: j+=1
        if 0<i and j<fr and (j-i)<90: act[i:j]=True
        i=j
    else: i+=1
act=np.concatenate([act[10:],np.zeros(10,bool)])|act
OPEN,DUCK=-7.0,-19.5; tgt=np.where(act,DUCK,OPEN)
gg=np.empty(fr); gg[0]=OPEN; aD=1-np.exp(-1/6); aU=1-np.exp(-1/45)
for t_ in range(1,fr): a_=aD if tgt[t_]<gg[t_-1] else aU; gg[t_]=gg[t_-1]+a_*(tgt[t_]-gg[t_-1])
gs=np.interp(np.arange(N)/hop,np.arange(fr),10**(gg/20))
fade=np.ones(N); fi=int(0.4*sr); fade[:fi]=np.linspace(0,1,fi)
fo0,fo1=int((main_end-1.4)*sr),int((main_end+0.3)*sr); fade[fo0:fo1]=np.linspace(1,0,fo1-fo0); fade[fo1:]=0
music*=(gs*fade)[:,None]
st,_=sf.read('build/sting.wav'); st*=10**((-16-meter.integrated_loudness(st))/20)
full=music+voice; s0=int((main_end-XF)*sr); full[s0:s0+len(st)]+=st[:N-s0]
sf.write('build/mix_pre.wav',full,sr,subtype='FLOAT')
vm=np.pad(act.repeat(hop),(0,max(0,N-fr*hop)))[:N].astype(bool)
print('music under voice LUFS',round(meter.integrated_loudness(music[vm]),1))
