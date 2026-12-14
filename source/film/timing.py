"""A small choreography vocabulary. Times are absolute exposures, including subframes."""
from cues import Cue,CUES,events,CHANNELS,PINS,bell_index
from bisect import bisect_left, bisect_right
from functools import lru_cache
from math import exp
from craft import *
from stage import FPS,frame
from tide import position, STARTS
from movement import (smooth,clamp,linear,pulse,thump,land,blink,quavers,Track,act,travel,sing,beats)


def state(obj,f,**props):
    if f is not None:
        key(obj,f,**props)
    else:
        for name,v in props.items():
            setattr(obj,name,v)


def transform(obj):
    """Evaluate authored handles immediately without pulling the entire dependency graph."""
    from mathutils import Matrix
    m=Matrix.LocRotScale(obj.location,obj.rotation_quaternion if obj.rotation_mode=='QUATERNION'
                          else obj.rotation_euler,obj.scale)
    return transform(obj.parent) @ m if obj.parent is not None else m


def channel(block,f,**values):
    for prop,v in values.items():
        if isinstance(v,(tuple,list,V)):
            v=[float(k) for k in v]
        else:
            v=float(v)
        block[prop]=v
        if f is not None:
            block.keyframe_insert(data_path='["'+prop+'"]',frame=f,group='Air and light')
