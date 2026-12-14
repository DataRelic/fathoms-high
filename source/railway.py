"""Physical dimensions and cue times shared by the sky post, animation and foley."""
from math import sin, pi
from dataclasses import dataclass
from tide import frame
from atmosphere import smooth
from delivery import exposure


RAIL=.351
RADIUS=.239
WHEELBASE=2.112
GAUGE=1.036
CRANK=.119
GONG=.856
# Time of a crossing at midspan, direction, cruising speed in metres/sec.
# The first postal run and the return just ahead of the travelling note
# are visible at street level. Distant crossings keep their own time.
RUNS={(0,1):(2352,-1,3.85), (1,7):(114,1,4.42), (7,15):(86,-1,4.35),
      (15,16):(256,1,4.53), (16,17):(308,-1,3.93), (0,6):(187,1,4.64),
      (4,18):(360,-1,4.51), (10,11):(420,1,4.07), (11,12):(172,1,4.04)}


@dataclass(frozen=True)
class Strike:
    at: float
    pitch: str
    end: int


OPENING=(Strike(76.,'Bb5',-1),Strike(89.83,'G6',1))
OVERHEAD=(Strike(frame(59,3),'Eb6',-1),Strike(frame(59,5),'C6',1))
PLATFORM=(Strike(exposure(1,1),'Bb5',-1),Strike(exposure(1,2),'G6',1),
          Strike(exposure(5,2),'F6',1),Strike(exposure(5,3),'Eb6',-1))


def strike(f,events,end):
    def tap(t):
        if t<0:
            return -.263*smooth(-6.,-3.,t)+1.263*smooth(-2.673,0.,t)
        return 1.-1.176*smooth(0.,2.8,t)+.176*smooth(2.8,5.,t)
    return sum(tap(f-e.at) for e in events if e.end==end)


class Journey:
    def __init__(self,length,run):
        self.centre,self.direction,speed=run
        self.half=length/2-1.806
        self.ramp=29
        self.travel=round(self.half*48/speed)+self.ramp
        # Two seconds at each platform. Eleven crossings separate the opening
        # tram on the west side from its return over the arch in bar 59.
        self.leg=self.travel+48
        self.period=2*self.leg

    def distance(self,f):
        t=(f-self.centre+self.travel/2)%self.period
        direction=self.direction*(1 if t<self.leg else -1)
        t%=self.leg
        # Integral of a raised cosine gives zero acceleration at stops and at cruise.
        coast=min(t,self.travel-t)
        v=self.half*2/(self.travel-self.ramp)
        if coast<0:
            x=self.half
        elif coast<self.ramp:
            x=self.half-v*.5*(coast-self.ramp*sin(pi*coast/self.ramp)/pi)
            if t<self.ramp:
                x=-x
        else:
            x=(t-self.travel/2)*v
        return direction*x
