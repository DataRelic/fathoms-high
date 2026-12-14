"""Effects session in frames. Local, deterministic, floating point stereo at the score rate."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'source/score'),str(ROOT/'source')]
from orchestra import (SR,TAU,frames,timebase,env,level,band,gain,dsp,sf,np,place,
                       add_track,scale_to,chamber,reverberate,freq,note)
from math import pi,sqrt,sin,cos,exp
from tide import FPS,FRAMES


def move(signal,panning,width=1.):
    """Power pan through a series of positions over the length of one sound."""
    if np.isscalar(panning):
        return place(signal,panning,width)
    x=np.linspace(0.,1.,len(signal))
    pan=env(x,panning)
    a=(np.clip(pan,-1.,1.)+1.)*(pi*.25)
    if signal.ndim>1:
        mid=.5*(signal[:,0]+signal[:,1])
        side=.5*(signal[:,0]-signal[:,1])*width
        l,r=mid+side,mid-side
    else:
        l=r=signal
    return (np.column_stack([l*np.cos(a),r*np.sin(a)])*sqrt(2.)).astype(np.float32)


def ring(time,tuning,decay,weight=1.,angle=0.):
    return weight*np.sin(angle+time*(TAU*tuning))*np.exp(-time/decay)


def edge(data,attack=.001,release=.008):
    """Half Hann at both ends, in seconds."""
    x=np.asarray(data,dtype=np.float32).copy()
    for span,end in ((attack,False),(release,True)):
        n=min(len(x),frames(span))
        if n<2:
            continue
        fade=np.sin(np.linspace(0.,pi*.5,n,dtype=np.float32))**2
        if x.ndim==2:
            fade=fade[:,None]
        if end:
            x[-n:]*=fade[::-1]
        else:
            x[:n]*=fade
    return x


def rustle(t,rng,f0,f1,grains=0.,order=2):
    x=band(rng.standard_normal(len(t)),f0,f1,order=order)
    x/=max(np.std(x),1.e-8)
    if grains>0.:
        y=band(rng.standard_normal(len(t)),high=grains)
        y/=max(np.std(y),1.e-8)
        x*=.237+np.abs(y)
    return x


class Room:
    """Independent spot and acoustic return. 'level' is the loudest 80 ms RMS."""
    def __init__(self,first=0,end=FRAMES,seed=9001):
        self.first,self.end=first,end
        self.dry=np.zeros((frames((end-first)/FPS),2),np.float32)
        self.send=np.zeros_like(self.dry)
        self.rng=np.random.default_rng(seed)
        self.marks=[]

    def put(self,at,raw,db,pan=0.,send=.21,width=1.,label=''):
        if at>=self.end or at+len(raw)*FPS/SR<self.first:
            return
        x=move(raw,pan,width)
        scale=gain(db)/level(x)
        add_track(self.dry,(at-self.first)/FPS,x,scale)
        if send:
            add_track(self.send,(at-self.first)/FPS,x,scale*send)
        if label:
            self.marks.append((round(at,4),round(len(raw)*FPS/SR,3),label,round(db,2)))

    def render(self,decay=1.37,seed=782):
        return self.dry+reverberate(self.send,chamber(decay,seed))


def hinge(rng,ratio=1.):
    """A struck reed with a double stop, short inharmonic brass partials and casing."""
    t=timebase(.256)
    x=t*ratio
    y=(ring(x,2093,.024,.237)+ring(x,627,.0141,.327)+ring(x,3677,.012,.194)
       +ring(x,5587,.011,.166)+ring(x,1248,.043,.152))
    y+=rustle(t,rng,1240,9200)*np.exp(-x/.0028)*.448
    dt=np.maximum(0.,x-.0138)
    y+=(ring(dt,1724,.0081,.354)+ring(dt,528,.016,.327)+ring(dt,5912,.006,.203))
    return edge(y,.00027,.025)


def sail(rng,duration=.29,pitch=1.):
    """A small pressure change and a second, sharper swish across the flexible vanes."""
    t=timebase(duration)
    u=t/duration
    s=rustle(t,rng,334*pitch,1840*pitch,59.)*np.exp(-((u-.46)*4.6)**2)
    s+=rustle(t,rng,2340*pitch,min(15400,7440*pitch),193.)*.441*np.exp(-((u-.626)*6.7)**2)
    s+=rustle(t,rng,116*pitch,319*pitch)*.673*np.sin(pi*u)**2
    return edge(s,.031,.048)


def flyer(room,at,pan,db,speed=1.,pitch=1.):
    """Frame 'at' is the extremum of a stroke. Catch the swish before the pivot."""
    rand=room.rng
    volume=db+rand.uniform(-1.,.76)
    tone=pitch*rand.uniform(.967,1.072)
    room.put(at-5.26/speed,sail(rand,.274/speed,tone),volume-1.47,pan,.19,label='silk')
    room.put(at,hinge(rand,tone),volume,pan,.37,label='goldfin')
