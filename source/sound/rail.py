"""The Listening Isles post. Geared to the distance covered by the carriage.
Record in the travelling listener's frame, including the quick drop under the arch.
"""
from room import *
from field import attached,control,length
from machines import pallet
from railway import RADIUS,OPENING,OVERHEAD


def gong(rng,hz,strike=.46):
    """Small pressed-brass gong with a softer, differently tuned second mode."""
    t=timebase(1.536)
    tone=np.zeros_like(t)
    for partial,decay,power in ((1.,.283,.926),(1.00367,.329,.453),(2.758,.149,.171),
               (3.764,.113,.117),(5.13,.081,.049),(7.81,.037,.022)):
        tone+=ring(t,hz*partial,decay,power)
    y=pallet(rng,1.384,.462)
    tone[:len(y)]+=strike*y
    return edge(tone,.00023,.246)


def chime(room,path,f,pitch,db,send=.3):
    # The onset belongs in the chord on screen. Compensate at the strike only.
    # Subsequent changes of radial velocity pull the decay away from the harmony.
    speed=np.interp(f,path.frame,np.gradient(path.distance)*FPS)
    h=freq(note(pitch))/(1.-speed/343.)
    path.put(room,f,gong(room.rng,h),db,'post bell',send,focus=f,depth=.69,spread=1.24)


def wheel(rng,p):
    t=timebase(.271)
    u=t*p
    a=ring(u,142,.034,.69)+ring(u,389,.019,.41)+ring(u,1097,.026,.27)
    a+=ring(u,818,.039,.166)+ring(u,2872,.041,.047)
    a+=rustle(t,rng,132,3700,171.)*.218*np.exp(-u/.0071)
    b=np.maximum(0.,u-.025)
    return edge(a+ring(b,253,.038,.271)+ring(b,1893,.021,.062),.0012,.044)


def rolling(room,path,start,end,peak):
    """Wheel revolutions and the offset pair of rail joints under each bogie."""
    rng=room.rng
    t=timebase((end-start)/FPS)
    f=t*FPS+start
    arc=np.r_[0.,np.cumsum(length(np.diff(path.position,axis=0)))]
    turns=control(f,path.frame,arc)/(TAU*RADIUS)
    speed=control(f,path.frame,path.speed)
    metal=rustle(t,rng,113,786,87.)+.271*rustle(t,rng,784,3615,177.)
    rattle=.643+.212*np.sin(TAU*turns*2)+.101*np.sin(TAU*turns*7)
    slide=np.sin(83*TAU*turns+.317*np.sin(TAU*turns*2))
    sound=(metal*rattle+.271*slide)*(speed/4.)**1.38
    path.put(room,start,edge(sound,.29,.39),peak,'post wheels',.137,depth=1.03,spread=1.53)
    for j,u in enumerate(np.arange(.459,arc[-1],pi*RADIUS)):
        at=np.interp(u,arc,path.frame)
        if not start+2<at<end-6:
            continue
        v=np.interp(at,path.frame,path.speed)
        d=np.interp(at,path.frame,path.distance)
        gain0=peak+1.46-4.8*np.log2(max(.8,d/path.distance.min()))
        gain0+=5.*np.log2(np.clip(v*.261,.1,1.))+rng.uniform(-2.17,1.37)
        p=.84 if j%2 else 1.
        path.put(room,at,wheel(rng,p),gain0,'post driver',.168,depth=.617,spread=1.28)
        if j%4==0:
            path.put(room,at+1.268,pallet(rng,1.134,.213),gain0-5.6,'post key',.213,depth=.472)


def crossings(room):
    for bell,db in zip(OPENING,(-49.42,-52.43)):
        chime(room,attached(2,f'gong_{bell.end}'),bell.at,bell.pitch,db,.38)
    bridge=attached(28,'post_00_01')
    rolling(room,bridge,2337.,2402.,-40.78)
    for bell,db in zip(OVERHEAD,(-35.78,-39.63)):
        chime(room,attached(28,f'gong_{bell.end}'),bell.at,bell.pitch,db,.31)
