"""The conductor's curves. Pose and sound can be evaluated at any subframe,
in Blender or in a separate audio process.
"""
from bisect import bisect_right
from functools import lru_cache
from math import exp,sin,tau
import numpy as np
from atmosphere import smooth
from tide import position
from cues import events


def clamp(x,lo=0.,hi=1.):
    return min(hi,max(lo,x))


def linear(a,b,f):
    return clamp((f-a)/(b-a))


def pulse(f,on,peak,hold,off):
    return smooth(on,peak,f)*smooth(off,hold,f)


def thump(f,hit,lead=4.,trail=8.):
    return smooth(hit-lead,hit,f) if f<hit else smooth(hit+trail,hit,f)


def land(f,at,period=9.,tail=8.):
    d=f-at
    return 0. if d<0 else sin(d*tau/period)*exp(-d/tail)


def blink(f,*centers,down=2.7,up=3.5,hold=1.16):
    return 1.-max((pulse(f,c-down,c,c+hold,c+hold+up) for c in centers),default=0.)


def quavers(f):
    b,q=position(f)
    return (b-1.)*6.+q


class Track:
    """Time-aware Hermite curve. Monotone handles hold the poses without ringing.
    Use the free setting for a travelling camera or a path through space.
    """
    def __init__(self,*marks,free=False,loop=False):
        self.frames=tuple(t for t,*_ in marks)
        values=np.asarray([row[1] if len(row)==2 else row[1:] for row in marks],dtype=float)
        assert len(marks)>=2 and np.all(np.diff(self.frames)>0), self.frames
        self.scalar=values.ndim==1
        if self.scalar:
            values=values[:,None]
        self.y=values
        h=np.diff(self.frames)[:,None]
        v=np.diff(values,axis=0)/h
        self.dy=np.zeros_like(values)
        if free:
            self.dy[0],self.dy[-1]=v[0],v[-1]
            if len(marks)>2:
                self.dy[1:-1]=(v[:-1]*h[1:]+v[1:]*h[:-1])/(h[:-1]+h[1:])
        else:
            # Shape-preserving monotone cubic slopes.
            on=(v[:-1]*v[1:])>0.
            w1=2.*h[1:]+h[:-1]
            w2=h[1:]+2.*h[:-1]
            D=w1*v[1:]+w2*v[:-1]
            self.dy[1:-1]=np.where(on,(w1+w2)*v[:-1]*v[1:]/np.where(on,D,1.),0.)
        if loop:
            self.dy[0]=self.dy[-1]=.5*(v[0]+v[-1])
        self.loop=loop

    def __call__(self,f):
        if self.loop:
            f=(f-self.frames[0])%(self.frames[-1]-self.frames[0])+self.frames[0]
        if f<=self.frames[0]:
            a=self.y[0]
        elif f>=self.frames[-1]:
            a=self.y[-1]
        else:
            i=bisect_right(self.frames,f)-1
            dt=self.frames[i+1]-self.frames[i]
            t=(f-self.frames[i])/dt
            u=1.-t
            a=(self.y[i]*((1.+2*t)*u*u)+self.y[i+1]*((1.+2*u)*t*t)
               +dt*t*u*(self.dy[i]*u-self.dy[i+1]*t))
        if self.scalar:
            return float(a[0])
        return tuple(float(x) for x in a)


@lru_cache(1024)
def _track(free,marks):
    return Track(*marks,free=free)


def act(f,*marks):
    return _track(False,marks)(f)


def travel(f,*marks):
    return _track(True,marks)(f)


def sing(f,group,lead=1.63,trail=4.46,sustain=.64,mode=None):
    return max((c.env(f,lead,trail,sustain) for j,c in enumerate(events(group))
                if c.start-lead<=f<c.start+c.length+trail and (mode is None or j%4==mode)),default=0.)


def beats(f,group,lead=2.,trail=6.):
    return max((thump(f,c.start,lead,trail) for c in events(group)
                if c.start-lead<=f<c.start+trail),default=0.)
