"""Conductor's marks, shared by the animation, orchestra desk and foley stage."""
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from math import exp
import json
from tide import frame
from atmosphere import smooth

ROOT=Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class Cue:
    start:float
    length:float
    part:str
    pitch:int
    strength:float
    tag:str

    def env(self,f,lead=1.63,trail=4.46,sustain=.64):
        if f<=self.start:
            return smooth(self.start-lead,self.start,f)
        dt=f-self.start
        ring=sustain+(1.-sustain)*exp(-dt*7./self.length)
        return ring*smooth(self.length+trail,self.length*.83,dt)


CUES=tuple(Cue(*row) for row in json.loads((ROOT/'audio/cues.json').read_text()))


@lru_cache(128)
def events(group):
    names=group.split()
    return tuple(c for c in CUES if c.part in names or c.tag in names)


# The chromatic cylinder plays once before the performer takes over. Each channel leads from
# one follower to one bellows to one throat, in pitch order, clockwise from the front of the set.
PINS=tuple(n for n in events('hp') if frame(45)-.1<=n.start<frame(49)-.1)
CHANNELS=tuple(sorted({n.pitch for n in PINS}))


def bell_index(pitch):
    return min(range(len(CHANNELS)),key=lambda i:abs(CHANNELS[i]-pitch))
