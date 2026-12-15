"""Original 12-bar, 80 BPM MG desk waltz. No samples or external music."""
import wave
from pathlib import Path
import numpy as np

RATE = 44100
BEAT = 60 / 80
N = round(RATE * BEAT * 36)
out = np.zeros((N, 2), dtype=np.float64)
rng = np.random.default_rng(1915)

def key(midi, beat, beats, velocity, pan, bright=1.0, offset=0):
    length = beats * BEAT
    t = np.arange(round((length + .52) * RATE)) / RATE
    f = 440.0 * 2 ** ((midi - 69) / 12)
    attack = 1 - np.exp(-t / .011)
    release = np.exp(-np.maximum(t - length, 0) / .125)
    bell = np.sin(2*np.pi*f*t + .11*np.sin(2*np.pi*2.01*f*t)*np.exp(-t*5))
    bell += .13*bright*np.sin(2*np.pi*2.005*f*t+.15)*np.exp(-t*2.8)
    bell += .05*bright*np.sin(2*np.pi*3.008*f*t+.23)*np.exp(-t*5)
    bell += .024*bright*np.sin(2*np.pi*4.16*f*t+.28)*np.exp(-t*17)
    tone = velocity * bell * attack * np.exp(-t*.85) * release
    tail = np.clip((t[-1]-t)/.03,0,1)
    tone *= tail
    idx=(round((BEAT*beat+offset)*RATE)+np.arange(t.size))%N
    a=np.sqrt((1-pan)/2); b=np.sqrt((1+pan)/2)
    np.add.at(out[:,0],idx,tone*a)
    np.add.at(out[:,1],idx,tone*b)

# Dmaj9 → Bm7 → Gmaj7 → A13; a quieter B section turns back to D.
beds=[
(38,[54,61,64]),(35,[54,57,62]),(43,[54,59,62]),(45,[55,59,66]),
(38,[54,61,64]),(42,[54,57,62]),(40,[55,59,62]),(45,[55,61,66]),
(43,[54,59,64]),(42,[54,57,62]),(40,[55,59,64]),(45,[55,61,66])]
lead=[
[(.04,69,.93),(1.54,73,.50),(2.13,76,.60)],
[(.10,74,1.10),(1.62,71,.55),(2.21,69,.50)],
[(.07,66,1.45),(1.94,67,.61),(2.59,69,.30)],
[(.22,73,.68),(1.20,71,.55),(1.97,69,.88)],
[(.21,69,.55),(.93,73,.65),(1.96,78,.85)],
[(.05,76,1.14),(1.73,74,.54),(2.36,69,.39)],
[(.1,67,.93),(1.22,71,.49),(2.04,74,.72)],
[(.04,76,.75),(1.15,73,.68),(2.08,71,.68)],
[(.04,71,1.06),(1.56,74,.48),(2.15,76,.66)],
[(.04,78,.84),(1.15,76,.55),(1.95,73,.71)],
[(.05,74,.95),(1.54,71,.54),(2.07,67,.69)],
[(.13,66,.83),(1.13,69,.52),(1.93,73,.70)]]
for bar,(bass,chord) in enumerate(beds):
    base=bar*3
    key(bass,base,.90,.119,-.22,.62)
    for b,amp in [(1.03,.052),(2.05,.045)]:
        for i,n in enumerate(chord):
            key(n,base+b+i*.025,.56,amp*(1-.09*i),-.3+.18*i,.8)
    for pos,n,d in lead[bar]:
        key(n,base+pos,d,.146+rng.uniform(-.024,.021),.23,.91)

# Tiny diffuse stereo room, mixed circularly to preserve the loop seam.
dry=out.copy()
for delay,mix in ((.041,.14),(.079,.085),(.128,.053),(.187,.037),(.263,.024)):
    off=round(delay*RATE)
    out[:,0]+=mix*np.roll(dry[:,1],off)
    out[:,1]+=mix*np.roll(dry[:,0],off+round(.012*RATE))
out*=.35/np.max(np.abs(out))
pcm=(out*32767).astype('<i2')
with wave.open(str(Path(__file__).with_name('MG-Waltz-by-the-Window.wav')),'w') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(RATE); w.writeframes(pcm.tobytes())
