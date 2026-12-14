"""The room tone is a sea. A breath over the handrail, a slow sea under the town
and the rigging singing in the wind. Distances are expressed through layers that
have their own rates, gust shapes, motion and direction. Timing is in exposures.
"""
from room import *


# Start out behind the crystal. Open to a moving boat of air, come under the eaves
# at the first step. Fall completely still for the breath before the answer.
LEEWARDS=[
    (0,-99),(13,-54),(46,-48),(62,-39),(131,-37),(169,-42),(212,-47),
    (348,-49),(385,-51),(401,-45),(461,-40),(505,-43),(550,-43),(581,-50),
    (637,-48),(673,-43),(735,-39),(779,-43),(865,-48),(1039,-49),(1075,-42),
    (1170,-43),(1234,-49),(1334,-48),(1373,-46),(1406,-51),(1488,-41),(1559,-46),
    (1670,-52),(1715,-51),(1793,-47),(1859,-49),(1871,-90),(2001,-87),
    (2025,-44),(2150,-46),(2223,-42),(2299,-39),(2434,-36),(2522,-35),
    (2545,-43),(2551,-56),(2608,-43),(2671,-46),(2754,-54),(2819,-56),
    (2924,-55),(2982,-61),(3004,-91),(3026,-91),(3052,-53),(3130,-46),
    (3224,-48),(3309,-39),(3404,-45),(3497,-43),(3601,-39),(3711,-42),
    (3792,-41),(3881,-44),(4010,-38),(4070,-41),(4099,-50),(4166,-46),
    (4250,-53),(4303,-50),(4380,-44),(4487,-43),(4574,-38),(4687,-37),
    (4773,-43),(4826,-44),(4857,-55),(4926,-49),(4989,-43),(5035,-46),
    (5078,-56),(5103,-100)
]


def pressure(t,rng,period):
    """A continuous random curve, sampled at control rate, without audible zippering."""
    count=round(t[-1]/period)+3
    c=np.linspace(-period,t[-1]+period,count)
    k=rng.normal(0.,1.,count)
    i=np.interp(t,c,np.arange(count))
    j=i.astype(int)
    u=.5-.5*np.cos(np.pi*(i-j))
    return (1-u)*k[j]+u*k[j+1]


def undercurrent(rng,duration,tilt):
    """Decorrelation increases with height above the water and frequency."""
    t=timebase(duration)
    p=pressure(t,rng,1.29)
    sea=rustle(t,rng,51*tilt,178*tilt,order=3)
    fog=rustle(t,rng,142*tilt,731*tilt)
    high=rustle(t,rng,711*tilt,4124*tilt)
    floor=(np.clip(.8+.322*p,.41,1.35)*sea)
    breath=(np.clip(.73-.117*p+.123*pressure(t,rng,.237),.12,1.67)*fog)
    top=(np.clip(.631+.174*pressure(t,rng,.119),.173,1.43)*high)
    return (floor+.67*breath+.154*top).astype('float32')


def wires(rng,duration,home):
    """Air passing several taut wires. The note is almost lost in its breath."""
    t=timebase(duration)
    a=pressure(t,rng,.473)
    air=rustle(t,rng,78,586)*.66+rustle(t,rng,582,2602,19.)*.185
    f=freq(note(home))
    for k,d,pitch in ((1.,.461,1.),(2.,.28,.9991),(3.,.13,1.003),(5.,.068,1.006)):
        wobble=pressure(t,rng,.14)
        mod=.009*a+.0029*wobble
        phi=np.cumsum((TAU*k*pitch*f/SR)*(1.+mod))
        howl=np.sin(phi)*.68
        hiss=rustle(t,rng,f*k*.95,f*k*1.045)
        air+=d*(howl+hiss*.92)*np.clip(1.+.41*wobble,.06,2.)**1.27
    shape=np.sin(np.pi*t/duration)**2
    return edge(air*shape,.41,.43)


def wind(room):
    # Equal-power overlap. The covariance of the stereo pair comes from a large
    # low component shared across the field and independently moving upper currents.
    rnd=room.rng
    stride=112
    for i,f in enumerate(range(-stride,FRAMES,stride)):
        x=2*stride/FPS
        # Every swell has its own seed so a pickup and a complete pass null.
        seed=rnd.integers(2**31-1)
        if f+2*stride<=room.first or f>=room.end:
            continue
        rng=np.random.default_rng(seed)
        u=np.arange(stride*2*SR//FPS,dtype='float32')/(stride*2*SR//FPS)
        weight=np.sin(pi*u)
        a=undercurrent(rng,x,.938)
        b=undercurrent(rng,x,rng.uniform(1.14,1.38))
        c=undercurrent(rng,x,rng.uniform(1.11,1.43))
        pair=np.column_stack([a+.79*b,a+.79*c])
        pair=scale_to(pair,1.42)
        pair*=weight[:,None]
        gain_track=gain(env(f+u*(stride*2),LEEWARDS))
        val=move(pair,[(0.,.26*sin(i*.896)),(1.,-.22*cos(i*.917))],1.15)
        add_track(room.dry,(f-room.first)/FPS,val*gain_track[:,None])
    for f,duration,root,pan,db in (
        (9,5.8,'Bb3',-.483,-47.),(97,4.8,'Eb4',.68,-49.),
        (421,5.15,'Bb3',.57,-45.6),(539,2.,'F4',.72,-48.8),
        (673,3.79,'Bb3',-.63,-44.8),(1314,5.28,'Bb3',.61,-49.3),
        (1419,5.8,'G3',-.51,-46.7),(2336,4.95,'Ab3',-.544,-45.7),
        (2541,4.82,'G3',.43,-48.36),(2588,4.01,'Bb3',-.437,-51.83),
        (3101,3.91,'Bb2',-.723,-46.63),(3273,4.62,'Eb3',.527,-44.7),
        (4337,4.53,'C4',.532,-47.6),(4406,4.67,'F4',-.622,-49.9),
        (4887,6.55,'C4',-.456,-48.13)):
        room.put(f,wires(rnd,duration,root),db,[(0.,pan),(1.,pan*.4)],.174,label='rigging')
