"""The colour script shared by the Cycles stage and the volumetric plate."""
from math import sin, cos, sqrt, pi


def smooth(a,b,t):
    f = max(0.,min(1.,(t-a)/(b-a)))
    return f*f*(3.-2.*f)


def interpolate(keys,t):
    for (a,x),(b,y) in zip(keys,keys[1:]):
        if t<=b:
            return x+(y-x)*smooth(a,b,t)
    return keys[-1][1]


def mood(t):
    night = interpolate([(0.,.005),(16.,.13),(31.,.46),(55.,.695),(73.,.924),(104.,1.),
                         (126.,1.),(143.,.924),(161.,.862),(181.,.95),(193.,.76),(213.,.94)],t)
    rose = interpolate([(0,0.),(126.,0.),(141.,.125),(151.,.46),(171.,.17),(185.,.26),
                        (195.,.948),(201.,.87),(212.,.35)],t)
    silk = interpolate([(0,0.),(76.,0.),(92.,.125),(103.,.32),(106.,.025),(123.,.015),
                        (131.,.23),(145.,1.),(160.,.88),(172.,.19),(184.,.19),
                        (193.,.92),(203.,.62),(213.,.25)],t)
    sea = interpolate([(0.,0.),(46.,.43),(88.,.8),(128.,.3),(148.,.93),(198.,.86),(213.,.5)],t)
    return {'night':night,'rose':rose,'silk':silk,'sea':sea}


def light_directions(t):
    sun_a = -.325
    sun_h = .069-.0044*min(t,61.)
    moon_a = .475+.029*t/213.
    moon_h = -.129+.41*smooth(10.,206.,t)
    def sphere(a,h):
        return (sin(a)*cos(h),cos(a)*cos(h),sin(h))
    return sphere(sun_a,sun_h),sphere(moon_a,moon_h)
