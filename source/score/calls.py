"""The two voices and the compressed-air calliope.
Variable-rate air columns, a rubbed glass resonator, and actual players share a pitch envelope.
"""
from dataclasses import replace

from orchestra import *


def breath(t, rng, lo, hi):
    a = band(rng.normal(size=len(t)),lo,hi)
    return a/max(norm(a),.001)


def phase(t, pitch, vibrato, oscillation, slide):
    motion = env(t,slide).astype(np.float64)
    depth = vibrato*np.sin(TAU*oscillation*t-.8)*np.clip(t/.32,0.,1.)
    return TAU*np.cumsum(freq(pitch+motion+depth))/SR


def pipes(e,rng):
    d = e.length
    t = timebase(d+.32)
    strength = e.dyn
    slip = e.params.get('slip',1.)
    attack = min(d*.3,.087)
    fall = min(d*.18,.069)
    air = env(t,[(0,0),(attack*.4,.36),(attack,1),(max(attack+.015,d-fall),.82),
                 (d+.033,.62),(d+.133,.08),(d+.27,0)])
    slide = e.bend or [(0,-.84*slip),(.031,-.39*slip),(attack+.016,.03),(.18,0),
                      (max(.19,d-.032),0),(d+.05,-.21*slip),(d+.28,-1.7*slip)]
    angle = phase(t,e.pitch,.042,4.8,slide)
    buzz = breath(t,rng,290,2900)
    reed = (np.sin(angle)+.38*np.sin(angle*2+.96)+.16*np.sin(angle*3+.66)+
            .112*np.sin(angle*4+1.3)+.058*np.sin(angle*5-1.7)+.035*np.sin(angle*6))
    pipe = (reed*.68+.21*np.sin(angle*.5)+.041*buzz)*air+.085*buzz*np.exp(-25*t)
    sound = place(pipe,e.pan or 0.)
    note_type = 'hn' if e.pitch>44 else 'tb'
    onset = e.start+e.delay-.025
    when,brass,_ = player(replace(e,part=note_type,delay=0,pan=e.pan or 0.,dyn=.68,
                                 bend=(),db=0,legato=False,color=.35))
    add_track(sound,when-onset,scale_to(brass,.47))
    return onset,scale_to(sound,.077*strength**1.32*gain(e.db)),.56


def voice(e,rng,is_mother):
    d = e.length
    t = timebase(d+(.85 if is_mother else .37))
    attack = min(.36 if is_mother else .094,d*.35)
    release = .61 if is_mother else .19
    k = e.params.get('reach',1.)
    tone = env(t,[(0,0),(attack*.4,.27),(attack,1.),(d*.64,.9),(d,.71),
                (d+release*.37,.36),(d+release,.013),(d+release*1.1,0.)])
    if is_mother:
        bend = [(0,-3.4),(.13,-1.7),(attack+.085,.023),(max(d*.61,attack+.1),.08),
                (d-.04,-.08),(d+.225,-.59),(d+release,-3.7)]
    else:
        bend = [(0,-1.8*k),(attack*.44,-.83*k),(attack*1.08,.19*k),
                (max(attack*1.59,d*.54),0),(d,-.064),(d+release*.72,-.5*k),(d+release,-1.7*k)]
    if e.bend:
        bend = e.bend
    a = phase(t,e.pitch,.115 if is_mother else .092,3.4 if is_mother else 5.4,bend)
    air = breath(t,rng,215 if is_mother else 1500,1800 if is_mother else 6150)
    shimmer = .023*air*env(t,[(0,.1),(.04,1.8),(.14,.6),(d,1.),(d+release,0.)])
    if is_mother:
        # Two close resonances move at slightly different rates, like the slow beats
        # heard in a large suspended bell.
        core = (.84*np.sin(a)+.22*np.sin(a*.5)+.33*np.sin(2*a+np.sin(2.1*t))+
                .14*np.sin(3*a+.38)+.087*np.sin(4*a-.96)+.17*np.sin(2.003*a+1.6))
        core += .14*air*np.exp(-3.5*t)+.12*np.sin(a*.998+2.15)
    else:
        core = (.94*np.sin(a+.07*np.sin(2*a))+.185*np.sin(a*2-.35)+
                .042*np.sin(a*3+.7)+.011*np.sin(4*a+1.1))
        core += .045*np.sin(.502*a+1.23)
    wave = (core+shimmer)*tone
    right = (wave+.14*np.sin(1.004*a+.45)*tone)
    sound = place(np.stack([wave,right],axis=1),e.pan or 0.)
    onset = e.start+e.delay-min(attack*.38,.095)
    # The blowing sound is left intelligible in the first 100 ms.
    p = 'glass' if is_mother else 'oc'
    n = e.pitch+24 if is_mother else e.pitch
    _,layer,_ = player(replace(e,part=p,pan=e.pan or 0.,pitch=n,dyn=.7,db=0,bend=()))
    layer = bend_wave(layer,bend)
    add_track(sound,.008,scale_to(layer,.145 if is_mother else .39))
    strength = .105 if is_mother else .067
    return onset,scale_to(sound,strength*e.dyn**1.26*gain(e.db)),.69 if is_mother else .47


def sound(e):
    rng = np.random.default_rng(e.seed+28212)
    if e.part=='pipe':
        return pipes(e,rng)
    if e.part in ('child','mother'):
        return voice(e,rng,e.part=='mother')
    raise KeyError(e.part)
