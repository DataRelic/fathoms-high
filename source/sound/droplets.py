"""Air inside water inside air. Small events are tuned by relative bubble size.
The same inflated form can creak, sing, burst, then scatter into much smaller voices.
"""
from room import *
from gestures import hiccup,stubborn


def drop(rng,hz,decay=.051,bend=.44,softness=.31):
    """A very brief unstable onset, rising as the resonator pinches off."""
    length=.024+decay*6.28
    t=timebase(length)
    rise=.0092+.31*decay
    p=TAU*hz*(t*(1.-bend)+bend*(t-rise*(1.-np.exp(-t/rise))))
    p+=.0053*np.sin(TAU*t*94.+.1)
    main=(np.sin(p)+.152*np.sin(2.018*p-.66)+.037*np.sin(3.057*p+1.45))
    main*=np.exp(-t/decay)*(1.-np.exp(-t/(.00068+.0034*softness)))
    lather=rustle(t,rng,623,5319,175.)*.182
    foam=rustle(t,rng,115,623)*.29
    wet=(.57+softness)*foam*np.exp(-t/.023)+(1.-softness)*lather*np.exp(-t/.0096)
    return edge(main+wet,.00047,.0131)


def pop(rng,pitch=1.,body=.32):
    """Membrane and air pressure peak in the same few milliseconds."""
    t=timebase(.294)
    u=t*pitch
    sound=ring(u,157,.039,.43)+ring(u,342,.021,.31)
    n=rustle(t,rng,205,1741)*.49+rustle(t,rng,1827,11481,313.)*.49
    sound+=n*np.exp(-u/.00541)
    dt=np.maximum(0.,u-.0057)
    sound+=body*(np.sin(208.*TAU*dt+4.74*(1.-np.exp(-dt*511.)))*np.exp(-dt/.046))
    sound+=ring(dt,941,.026,.113)+ring(dt,2121,.011,.061)
    return edge(sound,.00033,.045)


def school(room,at,length,pan,spread,count,hub,level,tail=.67):
    """A clustered cloud. Wider and brighter bubbles arrive increasingly late."""
    rng=room.rng
    for i in range(count):
        time=rng.uniform()**1.63
        off=length*time
        atone=np.clip(rng.normal(.644+.74*time,.33),.411,2.467)
        pitch=hub*atone
        decay=(.032+.024*rng.uniform())/(.441+atone*.56)
        p=np.clip(pan+spread*rng.uniform(-1.,1.),-.93,.93)
        db=level-1.638*atone-7.53*tail*time+rng.uniform(-2.83,1.32)
        room.put(at+off,drop(rng,pitch,decay,rng.uniform(.21,.672),.281),db,p,.283,label='bubble')


def membrane(room):
    """It takes three tries to dislodge the bubble. Its size and the catch of the
    calf's breath drive the pitch and pressure. Keep that last intake hanging.
    """
    rng=room.rng
    a=1190.
    b=1291.
    t=timebase((b-a)/FPS)
    u=a+t*FPS
    ts=np.linspace(a-1.,b+1.,517)
    r=np.interp(u,ts,[stubborn(i) for i in ts])
    wait=np.interp(u,ts,[hiccup(i) for i in ts])
    w=np.maximum(0.,np.gradient(r)*SR)
    # As each puff goes in, the tone dips and recovers with the wobble of the skin.
    x=np.maximum(.043,r)
    fluster=np.sin((u-1190.)*.769)*(.022+.041*wait)
    hz=236.*np.sqrt(.431/x)*(1.+fluster)+83.*wait
    phase=np.cumsum(hz*TAU/SR)
    surface=.14*rustle(t,rng,314,1539,38.)
    surface+=np.sin(phase+.193*np.sin(phase*2.))+np.sin(phase*2.002-.4)*.183
    strain=(np.clip(w*.596,0.,1.13)**.823+.204*wait**3)
    strain*=np.minimum(1.,r*9.12)
    pan=[(0.,.241),(.51,.309),(.83,.092),(1.,.214)]
    room.put(a,edge(surface*strain,.132,.114),-37.81,pan,.24,label='the one that will not pop')
    for f,p,l in ((1196.,934.,-33.14),(1230.,737.,-31.91),(1269.2,617.,-37.41),
                  (1284.,678.,-39.6)):
        room.put(f,drop(rng,p,.082,.47),l,.195,.327,label='gulp')
    room.put(1290.84,pop(rng,.912,.841),-24.9,.114,.297,label='burst')
    school(room,1291.,11.,.028,.73,33,1581.,-40.2)
    school(room,1294.,14.,-.573,.381,11,987.,-44.3)


def intake(rng,duration,hz):
    """An upward streak of air catches on the lip, then closes in a soft hiccup."""
    t=timebase(duration)
    u=t/duration
    f=hz*(.819+.185*np.sin(pi*u*.72)+.19*u**3+.033*np.cos(u*18))
    air=rustle(t,rng,524,1662,81.)*.491+rustle(t,rng,1783,6358)*.163
    chest=rustle(t,rng,162,544)*.547
    a=TAU*np.cumsum(f)/SR
    sound=np.sin(a+.131*np.sin(2.*a))+.132*np.sin(2.001*a-.51)
    amp=env(u,[(0.,0.),(.11,.41),(.51,.81),(.83,1.),(.931,.679),(1.,0.)])
    return edge((air+chest+.64*sound*u)*amp,.024,.06)


def sneeze(room):
    rng=room.rng
    membrane(room)
    for f,d,hz,db in [(1188.1,8.69,588.,-37.37),(1220.7,10.32,657.,-35.47),
                       (1252.,29.04,729.,-33.86)]:
        room.put(f,intake(rng,d/FPS,hz),db,.239,.217,label='ah')
    # A quick fall past the lens, to port. The laugh note is played by the ocarina.
    t=timebase(.812)
    u=np.minimum(t/.812,1.)
    spray=rustle(t,rng,687,2857,101.)*.311+rustle(t,rng,3155,9862)*.169
    spray+=rustle(t,rng,213,719,26.)*.617
    hit=rustle(t,rng,77,217)*.622
    rasp=np.sin(TAU*(t*328.+26.1*(1.-np.exp(-7.*t)))+.362*np.sin(TAU*33*t))
    whoosh=env(u,((0.,0.),(.093,.46),(.106,.214),(.134,1.),(.246,.837),(.561,.329),(1.,0.)))
    pressure=(spray+.39*rasp+hit)*whoosh
    room.put(1287.941,edge(pressure,.021,.116),-28.37,[(0.,.32),(.24,.091),(.493,-.424),(1.,-.681)],
             .241,label='choo')
