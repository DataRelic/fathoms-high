"""Stereo placement from measured moving sources. The listener rides the lens.
Distances are in set metres, time in exposures and waveforms in 48 kHz samples.
"""
from functools import lru_cache
from dataclasses import dataclass
from scipy.ndimage import gaussian_filter1d
from room import *
from editorial import select


def length(row):
    return np.linalg.norm(row,axis=-1)


def scalar(a,b):
    return np.sum(a*b,axis=-1)


def velocity(position):
    return np.gradient(position,axis=0)*FPS


def control(times,x,v):
    return np.interp(times,x,v)


@lru_cache(24)
def route(number):
    name=select(str(number))[0].name
    with np.load(ROOT/'audio/paths'/(name+'.npz')) as table:
        return {k:v.astype('float64') for k,v in table.items()}


@dataclass
class Path:
    frame:np.ndarray
    position:np.ndarray
    distance:np.ndarray
    pan:np.ndarray
    facing:np.ndarray

    @property
    def closest(self):
        return self.frame[self.distance.argmin()]

    @property
    def speed(self):
        return length(velocity(self.position))

    def samples(self,at,source,focus=None,depth=.82,spread=1.,c=343.):
        """Model arrival with a continuously variable delay relative to the key pose.
        Pin that pose to the picture. Sound can enter and leave before and after a cut.
        Stereo gain and interaural delay share the direction of the arriving front.
        """
        raw=np.asarray(source,dtype='float32')
        if raw.ndim!=1:
            raise ValueError('Spot a moving mono source')
        focus=at+.5*len(raw)*FPS/SR if focus is None else focus
        t=at+np.arange(len(raw))*FPS/SR
        ref=np.interp(focus,self.frame,self.distance)
        median=np.median(self.distance)
        smooth=gaussian_filter1d(self.distance,.651,mode='nearest')
        delay=(smooth-np.interp(focus,self.frame,smooth))/c
        # Incorporate the sound clock before resampling. The two local ear clocks
        # get up to 0.46 ms of additional difference. The picture sync point is exact.
        pan=np.clip(spread*control(t,self.frame,self.pan),-.92,.92)
        arrival=np.arange(len(raw))-control(t,self.frame,delay)*SR
        far=np.clip(control(t,self.frame,self.facing),-1.,1.)
        distance=control(t,self.frame,self.distance)
        # Near material has a finite apparent radius. Reverse directions are
        # progressively occluded by the listener's head.
        core=.213*median+.19
        level=np.clip(((ref+core)/(distance+core))**depth,.16,2.8)
        shade=np.clip(.452-.431*far+distance*.00241,.032,.84)
        low=band(raw,high=3300.)
        raw=raw*(1.-shade)+low*shade
        angle=(pan+1.)*(pi*.25)
        ix=np.arange(len(raw))
        left=np.interp(arrival-.00023*SR*pan,ix,raw,left=0.,right=0.)*np.cos(angle)
        right=np.interp(arrival+.00023*SR*pan,ix,raw,left=0.,right=0.)*np.sin(angle)
        pair=np.stack([left,right],axis=1)*level[:,None]*sqrt(2.)
        return edge(pair,.002,.018)

    def put(self,room,at,source,db,label,send=.26,**kwargs):
        pair=self.samples(at,source,**kwargs)
        room.put(at,pair,db,0.,send,label=label)


def project(number,positions):
    r=route(number)
    pt=np.asarray(positions)
    vec=pt-r['eye']
    dz=np.maximum(.00001,length(vec))
    ray=vec/dz[:,None]
    x,z=scalar(ray,r['right']),scalar(ray,r['front'])
    # The mix lies just outside the projection plane. Keep the front of the
    # image inside the two speakers, even on the widest virtual lens.
    p=np.tanh(x*1.37/(.393+r['span']*.857))
    return Path(r['frame'],pt,dz,p,z)


def attached(number,name,index=None):
    positions=route(number)[name]
    return project(number,positions if index is None else positions[:,index])


def close(number,name,count=8,minimum=0.,maximum=30.):
    r=route(number)
    positions=r[name]
    ds=length(positions-r['eye'][:,None,:]).min(axis=0)
    valid=np.nonzero((ds>=minimum)&(ds<maximum))[0]
    for i in valid[np.argsort(ds[valid])[:count]]:
        yield i,project(number,positions[:,i])
