"""Sampler for the acoustic players. Events are timed at the musical attack, in seconds.
Samples stay stereo. Octaves use scientific pitch notation (C4 is middle C).
"""
from __future__ import annotations
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
from math import log2, sin, cos, pi, sqrt
import re
import random

import numpy as np
import scipy.signal as dsp
import soundfile as sf
import soxr

ROOT = Path(__file__).resolve().parents[2]
BANK = ROOT / 'assets/music'
SR = 48000
TAU = 2*pi
PITCH = {'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
RATIO = {'':0,'#':1,'b':-1}


@lru_cache(None)
def note(value):
    if not isinstance(value,str):
        return value
    letter,alter,octave = re.fullmatch(r'([A-G])([b#]?)(-?\d)',value).groups()
    return PITCH[letter]+RATIO[alter]+(int(octave)+1)*12


def freq(n):
    return 440.*2**((n-69)/12.)


def gain(db):
    return 10**(db/20)


def frames(t):
    return int(round(t*SR))


def timebase(d):
    return np.arange(frames(d))/SR


def norm(x):
    return np.sqrt(np.mean(x*x)+1e-15)


def band(x, low=0., high=0., sr=SR, order=2):
    if low or high:
        fc,kind = ((low,high),'bandpass') if low and high else (low,'highpass') if low else (high,'lowpass')
        co = dsp.butter(order,fc,fs=sr,btype=kind,output='sos')
        return dsp.sosfilt(co,x,axis=0).astype(np.float32)
    return x


def level(x,sr=SR):
    # Strongest 80 ms of playing, insensitive to leading room tone and long tails.
    step = sr//50
    rms = np.mean(np.square(x[:len(x)//step*step]).reshape(-1,step,2),axis=(1,2))
    if len(rms)==0:
        return max(norm(x),1e-6)
    return max(.000001, np.sqrt(np.max(np.convolve(rms,np.ones(4)*.25))))


def env(t, pairs):
    u,v = zip(*pairs)
    return np.interp(t,u,v).astype(np.float32)


def scale_to(x, amplitude=1., sr=SR):
    return x*(amplitude/level(x,sr))


def place(x, pan, width=1.):
    if x.ndim==1:
        left = right = x
    else:
        mid = (x[:,0]+x[:,1])*.5
        side = (x[:,0]-x[:,1])*(.5*width)
        left,right = mid+side,mid-side
    a = (np.clip(pan,-1,1)+1)*pi/4
    return np.stack([left*(sqrt(2)*cos(a)),right*(sqrt(2)*sin(a))],axis=1).astype(np.float32)


def add_track(bus, start, data, weight=1.):
    a = frames(start)
    b = min(len(bus),a+len(data))
    if b>max(a,0):
        bus[max(0,a):b] += data[max(0,-a):b-a]*weight


def pitch_read(x, source_rate, steps):
    return soxr.resample(x,source_rate*2**(steps/12.),SR,quality='HQ')


def tune(x, sr, expected):
    """Estimate a small fixed intonation error from the first few harmonic peaks.
    The vibrato and drift of each individual recording remain intact.
    """
    n = min(len(x), int(sr*1.7))
    if n<sr*.09:
        return 0.
    signal = x[:n].mean(axis=1)
    spec = np.abs(np.fft.rfft(np.hanning(n)*signal, sr*3))
    offsets = np.linspace(-.61,.61,123)
    h = np.arange(1,7)
    ix = 3.*freq(expected+offsets[:,None])*h[None,:]
    values = np.interp(ix.ravel(),np.arange(len(spec)),spec).reshape(ix.shape)
    score = np.sum(np.sqrt(values)/np.sqrt(h)[None,:],axis=1)
    offset = offsets[score.argmax()]
    return float(offset if abs(offset)<.59 else 0.)


@dataclass(frozen=True)
class Desk:
    path: str
    kind: str
    pan: float
    db: float
    shift: int = 12
    rolloff: int = 15500
    width: float = .67
    room: float = .38
    jitter: float = .009


DESKS = {
    'vn': Desk('Strings/Violin Section/susVib','bow',-.48, -2,rolloff=10600),
    'vn2': Desk('Strings/Violin Section/susVib','bow',-.16, -2.6,rolloff=9000),
    'va': Desk('Strings/Viola Section/susvib','bow',.19, -2.3,rolloff=9900),
    'vc': Desk('Strings/Cello Section/susvib','bow',.39, -1.8,rolloff=9800),
    'db': Desk('Strings/Solo Contrabass/SusNV','bow',.13, 1.,rolloff=6400),
    'solo': Desk('Strings/Solo Violin/Arco Vib','lead',-.32,-.5,0,8500,.73,.35),
    'vt': Desk('Strings/Violin Section/Trem','bow',-.42,-3.2,rolloff=8500,room=.53),
    'ct': Desk('Strings/Cello Section/trem','bow',.34,-2.7,rolloff=7500,room=.5),
    'at': Desk('Strings/Viola Section/trem','bow',.05,-3.3,rolloff=8200,room=.47),
    'vp': Desk('Strings/Violin Section/Pizz','pluck',-.48,-.8,rolloff=11200,jitter=.006),
    'ap': Desk('Strings/Viola Section/pizz','pluck',.07,-.35,rolloff=10800,jitter=.006),
    'cp': Desk('Strings/Cello Section/pizzT','pluck',.35,1.5,rolloff=10500,jitter=.006),
    'bp': Desk('Strings/Solo Contrabass/Pizz','pluck',.13,2.,rolloff=7100,jitter=.005),
    'vs': Desk('Strings/Violin Section/Spic','short',-.45,-.3,rolloff=10500),
    'as': Desk('Strings/Viola Section/spic','short',.16,-.6,rolloff=9900),
    'cs': Desk('Strings/Cello Section/spic','short',.38,.4,rolloff=9300),
    'bs': Desk('Strings/Solo Contrabass/Spic','short',.15,1.7,rolloff=7600),
    'hp': Desk('Strings/Harp','pluck',-.28,-.3,0,13400,.82,.48,.004),
    'pf': Desk('Keys/Upright Nr1','piano',-.12,.15,0,8600,.84,.38,.003),
    'cl': Desk('Woodwinds/Clarinet/susLong','wind',-.12,-.8,rolloff=9700,room=.32),
    'cl.': Desk('Woodwinds/Clarinet/stac','short',-.11,-.5,rolloff=9200),
    'bn': Desk('Woodwinds/Bassoon/sus','wind',.2,-.45,rolloff=8300),
    'bn.': Desk('Woodwinds/Bassoon/stac','short',.21,.4,rolloff=8400),
    'ob': Desk('Woodwinds/Oboe/Vib','wind',.09,-2.3,rolloff=8800,room=.45),
    'ob.': Desk('Woodwinds/Oboe/Stacc','short',.09,-2.6,rolloff=8600),
    'fl': Desk('Woodwinds/Flute/susvib','wind',-.29,-2.65,rolloff=11300,room=.44),
    'fl.': Desk('Woodwinds/Flute/stac','short',-.23,-2.1,rolloff=11800),
    'hn': Desk('Brass/F Horn/sus','horn',-.21,.3,rolloff=8100,room=.56),
    'hn.': Desk('Brass/F Horn/stac','short',-.2,1.,rolloff=8200,room=.51),
    'tb': Desk('Brass/Tenor Trombone/sus','horn',.37,.25,rolloff=7300,room=.59),
    'tp': Desk('Brass/Trumpet/sus','horn',.23,-2.1,rolloff=8200,room=.55),
    'tu': Desk('Brass/Tuba/sus','horn',.11,2.,rolloff=6500,room=.54),
    'tu.': Desk('Brass/Tuba/stac','short',.11,1.,rolloff=7200),
    'mr': Desk('Percussion/Marimba','pluck',.26,-.7,12,13600,.75,.33,.004),
    'gl': Desk('Percussion/Glock','ring',-.32,-5.7,rolloff=12500,room=.52,jitter=.003),
    'oc': Desk('@Aerophones/Edge-blown Aerophones/Ocarina, Typical/Sustains/Sus','wind',.03,-1.5,rolloff=10500,room=.39),
    'ch': Desk('@Idiophones/Struck Idiophones/Hand Chimes','ring',.32,-4.,rolloff=11600,room=.53,jitter=.004),
    'glass': Desk('@Idiophones/Friction Idiophones/Wine Glasses/Sustains/Fast','glass',.18,-5.35,rolloff=9000,room=.7),
    'bell': Desk('@Idiophones/Struck Idiophones/Tubular Bells 1','ring',-.11,-3.9,rolloff=11400,room=.63,jitter=.004),
    'mouth': Desk('@Aerophones/Free Aerophones/Harmonica-Hohner-Special20-C/Sustains/Soft','wind',.03,-1.6,rolloff=7500),
}


@lru_cache(None)
def library(part):
    d = DESKS[part]
    path = BANK/('VCSL' if d.path.startswith('@') else 'VSCO-2-CE')/d.path.lstrip('@')
    table = []
    for p in sorted(path.glob('*.wav')):
        tokens = p.stem.split('_')
        raw = next(s for s in tokens if re.fullmatch('[A-G]#?-?[0-9]',s))
        midi = note(raw)+d.shift
        layer = next((s for s in tokens if re.fullmatch(r'v\d|pp|p|mp|mf|f',s)),'v1')
        level_id = {'pp':1,'p':1,'mp':1,'mf':2,'f':3}.get(layer)
        layer_id = int(layer[1:]) if level_id is None else level_id
        table.append((midi,layer_id,p))
    if not table:
        raise FileNotFoundError(path)
    levels = sorted({v for _,v,_ in table})
    return [(p,n,levels.index(v)/max(1,len(levels)-1)) for n,v,p in table]


@lru_cache(300)
def read_sample(p,midi,kind,rolloff):
    x,sr = sf.read(p,always_2d=True,dtype='float32')
    if x.shape[1]==1:
        x = np.repeat(x,2,axis=1)
    if kind=='glass':
        x = x[int(.8*sr):]
    # Suppress subsonic noise from the stands and room.
    x = band(x,min(120.,freq(midi)*.53,30. if midi<48 else 65.),rolloff,sr)
    rms = level(x,sr)
    d = np.maximum(abs(x[:,0]),abs(x[:,1]))
    threshold = rms*(.46 if kind in ('bow','horn','wind','lead','glass') else .22)
    excess = d>threshold
    attack_frame = int(np.argmax(excess))
    skip = max(0,attack_frame-round(.052*sr))
    x = x[skip:]/rms
    offset = tune(x,sr,midi)
    return x,sr,offset,(attack_frame-skip)/sr


@lru_cache(420)
def sampled(path,pitch,part,target):
    desk = DESKS[part]
    x,sr,off,onset = read_sample(path,pitch,desk.kind,desk.rolloff)
    correction = off*(.65 if desk.kind=='bow' else .92)
    steps = target-pitch-correction
    return pitch_read(x,sr,steps),onset/2**(steps/12.)


@dataclass
class Event:
    part: str
    start: float
    length: float
    pitch: float
    dyn: float
    pan: float|None = None
    db: float = 0.
    shape: tuple = ()
    legato: bool = False
    delay: float = 0.
    color: float|None = None
    send: float|None = None
    tag: str = ''
    seed: int = 0
    bend: tuple = ()
    params: dict = field(default_factory=dict)


def select_sample(e):
    table = library(e.part)
    layer = e.color if e.color is not None else min(1.,max(0.,(e.dyn-.32)*1.52))
    def cost(s):
        p,n,v = s
        return abs(n-e.pitch)+abs(layer-v)*1.22
    best = min(map(cost,table))
    options = [row for row in table if cost(row)-best<.015]
    p,pitch,_ = options[e.seed%len(options)]
    data,lead = sampled(p,pitch,e.part,e.pitch)
    return data,lead


def bend_wave(x, pairs):
    # Fractional-sample Hermite interpolation after bandlimiting. Pairs in seconds and semitones.
    t = np.arange(len(x))/SR
    ix = np.cumsum(2**(env(t,pairs).astype(np.float64)/12.))-1.
    ix = np.clip(ix,1.,len(x)-3.001)
    a = ix.astype(np.int32)
    mu = (ix-a).astype(np.float32)[:,None]
    prev,v,next_,end = x[a-1],x[a],x[a+1],x[a+2]
    return v+.5*mu*((next_-prev)+mu*(2*prev-5*v+4*next_-end+mu*(-prev+3*v-3*next_+end)))


def player(e):
    d = DESKS[e.part]
    rng = random.Random(17531+e.seed)
    data,lead = select_sample(e)
    kind = d.kind
    leg = e.legato
    skip = 0.
    if leg and kind in ('horn','bow','wind','lead'):
        skip = lead+min(.29,len(data)/SR*.14)*rng.uniform(.74,1.)
        lead = .045
    sustain = max(.038,e.length)
    if kind=='bow':
        attack = min(.18,sustain*.3)*(.81 if leg else 1.)
        release = min(.31,sustain*.39+.045)
        lead = max(lead,min(.083,attack*.68))
    elif kind in ('wind','horn','lead','glass'):
        attack = min(.077 if leg else .036,sustain*.35)
        release = min(.189,sustain*.195+.037)
        lead = max(lead,attack*.65)
        if kind=='glass':
            attack,lead,release = .24,.108,.55
    elif kind in ('pluck','short'):
        attack = .002
        release = .23 if kind=='short' else .48
        sustain = max(sustain,.28 if kind=='pluck' else .15)
    else:
        attack = .002
        release = .76 if kind=='piano' else 1.24
    stop = sustain+lead
    limit = frames(skip+stop+release)
    x = data[frames(skip):limit]
    if not len(x):
        raise ValueError(e)
    if len(x)<frames(stop) and kind in ('bow','horn','wind','lead','glass'):
        # Overlap-add in the body of a sustained note, away from its attack and tail.
        chunk = min(len(x)//3,frames(.68))
        first,second = len(x)//4,len(x)//4+chunk
        seam = min(chunk//2,frames(.16))
        part = x[first:second].copy()
        alpha = np.linspace(0.,1.,seam,dtype='float32')[:,None]
        while len(x)<frames(stop+release):
            join = x[second-seam:second]*(1.-alpha)+part[:seam]*alpha
            x = np.concatenate([x[:second-seam],join,part[seam:],x[second:]])
    x = x[:frames(stop+release)]
    t = np.arange(len(x),dtype='float32')/SR
    fade = np.minimum(np.clip(t/attack,0.,1.),np.clip(1.-(t-stop)/release,0.,1.))
    fade = fade*fade*(3.-2.*fade)
    fade *= np.clip((t[-1]-t)*110,0.,1.)
    if kind in ('bow','lead','wind','horn','glass'):
        shape = e.shape or ((0,.84),(.29,1.),(.67,.97),(1.,.76))
        fade *= env(np.maximum(0.,t-lead)/sustain,shape)
    elif e.shape:
        fade *= env(np.maximum(0.,t-lead)/sustain,e.shape)
    if e.bend:
        x = bend_wave(x,e.bend)
    x = x*fade[:,None]
    if kind in ('bow','lead') and e.part not in ('vt','at','ct'):
        # The long bow samples build for several seconds before reaching full tone.
        x *= float(np.clip(.68/max(.1,level(x)),.83,1.87))
    # Keep quiet attacks warm. Natural recorded forte layers remain intact.
    if e.dyn<.6 and kind not in ('ring','glass'):
        x = band(x,high=min(16200,(.3+e.dyn*.92)*d.rolloff))
    weight = .076*e.dyn**1.37*gain(d.db+e.db+rng.uniform(-.52,.48))
    pan = (d.pan if e.pan is None else e.pan)+rng.uniform(-.032,.032)
    audio = place(x,pan,d.width)*weight
    return e.start+e.delay-lead+rng.uniform(-d.jitter,d.jitter),audio,d.room if e.send is None else e.send


def chamber(ir_seconds=2.48,seed=1481):
    """Wide diffuse decay plus discrete early reflections from the curved timber roof."""
    rng = np.random.default_rng(seed)
    t = timebase(ir_seconds*1.12)
    impulse = np.zeros((len(t),2),np.float32)
    for side in (0,1):
        for i,(delay,vol) in enumerate([(.021,.34),(.034,.29),(.047,.245),(.065,.19),(.076,.155),(.109,.138)]):
            sample = frames(delay+rng.uniform(-.004,.004))
            impulse[sample,side] = vol*(-1)**(side+i)
        diffuse = rng.normal(size=len(t))
        for low, high, rt, amplitude in [(90,490,1.06,.206),(490,3400,.88,.48),(3400,12600,.54,.34)]:
            filtered = band(diffuse,low,high,order=2)
            filtered *= (np.clip((t-.034)/.075,0.,1.)**.7 * np.exp(-6.908*np.maximum(0,t-.071)/(rt*ir_seconds)))
            impulse[:,side] += filtered*amplitude/np.linalg.norm(filtered)
    return band(impulse,105,12100)


def reverberate(x,ir):
    out = np.zeros_like(x)
    for side in (0,1):
        blended = x[:,side]+x[:,1-side]*.33
        out[:,side] = dsp.oaconvolve(blended,ir[:,side])[:len(x)]
    return out


class Ensemble:
    def __init__(self):
        self.events = []
        self.round_robin = {}

    def play(self,part,start,length,pitch,dyn=.6,**kw):
        if isinstance(pitch,(tuple,list)):
            for k,p in enumerate(pitch):
                self.play(part,start+k*.008,length,p,dyn,**kw)
            return
        n = note(pitch)
        k = (part,n)
        rr = self.round_robin.get(k,0)
        self.round_robin[k] = rr+1
        seed = rr+int(n)*83+sum(ord(c) for c in part)
        self.events.append(Event(part,float(start),float(length),n,dyn,seed=seed,**kw))

    def render(self,length, parts=None, start=0., synth=None):
        bus = np.zeros((frames(length),2),np.float32)
        send = np.zeros_like(bus)
        for e in sorted(self.events,key=lambda ev:(ev.part,ev.pitch,ev.start)):
            if parts is not None and e.part not in parts:
                continue
            if e.start+e.length+3.<start or e.start-.2>=start+length:
                continue
            onset,sound,amount = player(e) if e.part in DESKS else synth(e)
            add_track(bus,onset-start,sound)
            add_track(send,onset-start,sound,amount)
        return bus,send


def audition(score,seconds,path,start=0.,synth=None):
    dry,send = score.render(seconds,start=start,synth=synth)
    mix = dry+reverberate(send,chamber())
    peak = abs(mix).max()
    print(f'{len(score.events)} events, {peak:.3f} peak, RMS {norm(mix):.4f}')
    sf.write(path,.89*mix/max(peak,.001),SR,subtype='PCM_24')
