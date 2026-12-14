"""Close microphones on the two performers. Leather, felt, the hollow bill,
a brushed porcelain cheek, and just a little voice pitched between wind and wood.
"""
from room import *
from cues import events
from footwork import PAD
from gestures import HAT,PIROUETTE,NUZZLE
from felt import knock,brush,flap
from droplets import drop


def clop(rng,size=1.):
    """The chitin shells each speak at a slightly different pitch."""
    t=timebase(.164)
    u=t*size
    x=(ring(u,819,.014,.727)+ring(u,1374,.009,.427)+
       ring(u,2734,.026,.171)+ring(u,3956,.007,.133))
    n=rustle(t,rng,1347,7985)
    x+=n*np.exp(-u/.0038)*.463
    dt=np.maximum(u-.0094,0.)
    x+=ring(dt,753,.009,.267)+ring(dt,1761,.016,.17)
    return edge(x,.00056,.047)


def sigh(rng,duration,tone=1.,inhale=False):
    """The bill is a small wind instrument. A pair of bands of air follow
    the shortening column. Very little of the underlying tone is voiced."""
    t=timebase(duration)
    u=t/duration
    hz=tone*env(u,[(0.,573.),(.192,559.),(.407,488.),(.74,384.),(1.,337.)])
    phi=np.cumsum(hz*(TAU/SR))
    air=.217*rustle(t,rng,735*tone,3784*tone)
    # Modulate the sine/cosine pair with independent slow fluctuations. This
    # sweeps a band of unvoiced air without transposing the entire breath.
    for ratio,span,weight in ((.763,71,.496),(1.513,102,.723),(3.174,251,.354),(5.49,198,.147)):
        air+=weight*(rustle(t,rng,1.53,span)*np.cos(phi*ratio)+
                     rustle(t,rng,1.71,span)*np.sin(phi*ratio))
    air+=.271*np.sin(phi*.527+.093*np.sin(phi))*np.maximum(0.,1.-1.38*u)
    wind=env(u,[(0.,0.),(.113,.41),(.279,1.),(.393,.924),(.753,.278),(1.,0.)])
    beat=1.+.037*np.sin(TAU*4.31*t+np.sin(15.*t))
    s=edge(air*beat*wind,.047,.036)
    return s[::-1] if inhale else s


def pipes(rng,duration,pitches,body=.713):
    """The call before Pip finds the nerve to sing. A little reed in a long bill.
    Breath excites two broad formants behind a rapidly moving pitch.
    """
    t=timebase(duration)
    u=t/duration
    state=env(u,pitches)
    hz=freq(state+.146*np.sin(37.5*t))
    p=np.cumsum(TAU*hz/SR)
    air=rustle(t,rng,188,691,79.)*.672+rustle(t,rng,761,5517,171.)*.539
    fast=.93+.019*rustle(t,rng,24,156)
    wave=np.sin(p+.029*np.sin(p*3))+.315*np.sin(2.*p-.683)+.17*np.sin(3.*p)
    wave+=.141*np.sin(p*.5-1.71)+.037*np.sin(p*5+.617)
    note0=wave*fast+.32*air
    first=band(note0,493,1057)
    second=band(note0,1864,3563)
    shape=env(u,((0.,0.),(.196,.314),(.477,1.),(.752,.721),(.924,.143),(1.,0.)))
    colour=body*(.433*wave+.621*first+.182*second)
    return edge((colour*shape+.267*air*np.sin(pi*u)**1.132),.041,.07)


def knit(rng,size=1.):
    """When a wool cap comes to rest the radial ridges touch one after another."""
    t=timebase(.63)
    x=t*size
    body=ring(x,114,.044,.74)+ring(x,176,.038,.426)+ring(x,293,.036,.257)
    cloth=rustle(t,rng,248,953,47.)*.262+rustle(t,rng,1127,4118,121.)*.138
    down=rustle(t,rng,92,313)*.321
    press=cloth*np.exp(-x/.073)+down*np.exp(-x/.083)
    for i in range(19):
        at=rng.uniform(0.,.095)
        q=np.maximum(0.,x-at)
        press+=ring(q,rng.uniform(711,2073),.006,.167*exp(-at/.037))
    return edge(body*.715+press,.0023,.144)


def costume(room):
    rng=room.rng
    a,b,c=HAT
    room.put(a-2.,flap(rng,.384,1.247),-32.7,-.256,.237,label='lift-off')
    room.put(a,brush(rng,.323),-38.6,-.454,.231,label='ruffle')
    for i in range(3):
        pos=(((0.,-.33),(1.,-.43)),((0.,-.43),(1.,-.18)),((0.,-.18),(1.,.09)))[i]
        room.put(a+1.371+i*(b-a)/3.,flap(rng,.421+i*.026,1.089-.131*i),
                 -41.92+.842*i,pos,.179,label='turn')
    # The distant little jingle comes from the pin. The main two impacts are
    # played by the marimba. Keep the contact sounds much darker.
    for f,db,p in [(a+.4,-45.63,1.19),(b-.282,-41.69,.973),(c-.14,-45.27,1.041)]:
        room.put(f,hinge(rng,p),db,-.123,.321,label='pin')
    room.put(b-.22,knit(rng,.793),-30.4,-.187,.239,label='cap')
    room.put(c-.14,knit(rng,1.071),-35.22,-.161,.213,label='pompom')
    for f,d,tone,db in [(1344.,.496,1.14,-45.78),(1353.,.402,.927,-43.41),
                         (1361.,.484,.832,-38.7),(1371.,.317,.971,-42.31)]:
        room.put(f,brush(rng,d,tone),db,-.223,.214,label='straighten')
    room.put(1368.,knit(rng,1.347),-43.66,-.183,.179,label='cuff')


def mime(room):
    rng=room.rng
    # On the gallery. The bill closes once, then opens on the intake.
    for hit,size,db,pan in [
        (284.,1.12,-46.,.108),(393.,.851,-37.92,-.173),(548.,.947,-46.3,-.36),
        (630.,1.192,-41.4,.142),(925.41,1.041,-42.3,-.081),(976.,.926,-43.58,-.168),
        (1251.,.849,-45.3,-.546),(1322.4,.936,-46.,-.151),(1392.,1.073,-44.81,-.19),
        (1731.,1.093,-46.12,-.164),(2612.,.814,-52.23,-.214),
        (2746.,.841,-51.4,-.362),(2829.6,.934,-49.67,.13),
        (4133.,.967,-46.47,-.28),(4887.,1.164,-47.7,.21)]:
        room.put(hit,clop(rng,size),db,pan,.151,label='bill')
    for start,dur,pan,db,pitch in [
        (490.,.581,-.217,-43.93,.94),(540.,.648,-.317,-43.61,1.03),
        (588.,.493,.054,-40.746,1.14),(629.,.397,.135,-42.94,1.01),
        (638.,.422,.03,-43.21,.953),(657.,.481,-.122,-45.6,1.11),
        (907.,.571,-.34,-39.28,.88),(931.,.547,-.187,-38.27,.93),
        (950.,.684,-.012,-39.32,.817),(968.,.428,-.37,-43.22,1.17),
        (1015.,.618,-.37,-41.7,.94),(1074.,.53,-.534,-44.21,.987),
        (1130.,.481,-.323,-37.16,.891),(1142.,.527,-.236,-36.24,.87),
        (1152.,.409,-.439,-37.12,.937),(1164.,.483,-.389,-42.61,1.06),
        (1293.,.408,-.421,-39.43,1.04),(1304.,.761,-.273,-44.41,1.17),
        (1740.,.522,-.11,-39.91,1.),(1768.,.628,.124,-39.39,.81),
        (1794.,.682,-.13,-37.67,1.16),(1810.,.412,-.19,-42.23,.943),
        (2659.,.61,-.318,-49.61,1.018),(2733.,.467,-.291,-52.48,1.163),
        (3091.,.63,.041,-41.26,.893),(3134.,.421,-.173,-41.24,.963),
        (3367.,.528,-.186,-35.7,.967),(3380.,.496,-.124,-37.56,.93),
        (3410.,.61,-.289,-38.72,.798),(3588.,.623,-.168,-43.5,.94),
        (4110.,.461,-.35,-43.7,.993),(4174.,.563,-.247,-44.31,.92),
        (4291.,.41,-.31,-43.42,1.01),(4349.,.677,-.139,-45.63,.84),
        (4406.,.594,-.22,-41.6,1.067),(4426.,.547,-.36,-42.42,1.094),
        (4453.,.617,-.367,-43.34,.981),(4953.,.718,-.244,-45.73,.843)]:
        room.put(start,flap(rng,dur,pitch),db,pan,.187,label='flight feathers')
    a,b=PIROUETTE
    for time,size,power in [(a-.821,.91,-36.71),(b-.093,.786,-31.37),(b+1.71,1.22,-37.82)]:
        room.put(time,knock(rng,size,'bone'),power,-.315,.236,label='pirouette')
    room.put(920.773,brush(rng,.404),-40.82,-.197,.112,label='tip of the hat')
    room.put(954.273,knit(rng,1.16),-43.73,-.193,.139,label='to attention')
    costume(room)


def breathing(room):
    """Short intakes in front of a sound, and a much longer one in the silence."""
    rng=room.rng
    for frame,duration,tone,level,pan,ingress in [
        (376.,.526,.92,-44.74,-.12,True),(544.,1.131,.77,-44.34,-.22,False),
        (584.,.477,1.22,-40.81,-.11,True),(638.,.341,1.09,-42.1,.072,True),
        (911.,.327,.958,-46.64,-.21,True),(931.,.547,.937,-42.38,-.17,False),
        (1083.,.613,1.094,-46.21,-.412,True),(1160.,.669,.932,-42.8,-.33,False),
        (1296.,.329,1.189,-38.43,-.267,True),(1340.,.629,.737,-46.93,-.183,False),
        (1382.,.458,.986,-47.2,-.129,False),(1718.,.337,1.097,-43.52,-.074,True),
        (2589.,1.301,.726,-57.27,-.226,False),(2713.,.359,.94,-54.79,-.341,False),
        (2756.,.952,.987,-44.38,-.17,True),(2779.,.591,1.188,-55.56,-.058,False),
        (2804.,.619,1.196,-56.4,.026,False),(2863.,.847,.834,-53.41,-.194,False),
        (2958.,.88,.742,-54.8,.079,False),(3058.,.537,.968,-41.3,-.119,True),
        (3120.,.366,1.26,-42.,-.092,True),(3372.,.548,.914,-40.47,-.12,True),
        (4179.,.418,1.116,-41.24,-.056,True),(4199.,.512,.86,-43.36,-.097,False),
        (4299.,.544,1.064,-41.89,-.192,True),(4332.,1.074,.727,-42.17,-.076,False),
        (4887.,.686,.895,-45.81,.098,False),(4974.,.659,.993,-46.15,-.498,True)]:
        room.put(frame,sigh(rng,duration,tone,ingress),level,pan,.129,
                 label='in' if ingress else 'breath')
    for f,d,notes,db,pan,g in (
        (589.,.324,(60.,64.,65.,64.),-43.42,.026,.511),
        (639.4,.278,(65.,72.,70.,65.),-39.41,.24,.916),
        (952.8,.329,(65.,69.,70.,69.),-43.13,-.178,.719),
        (1016.,.277,(66.,70.,72.,70.),-43.97,-.346,.859),
        (1031.,.244,(65.,69.,70.,69.),-43.42,-.324,.83),
        (1161.,.294,(68.,70.,72.,67.),-41.29,-.29,.701),
        (1171.,.231,(65.,67.,69.,64.),-44.47,-.32,.744),
        (1368.,.338,(63.,65.,67.,64.),-42.68,.053,.854),
        (1720.3,.267,(60.,63.,67.,66.),-40.17,.026,.957),
        (3380.,.427,(62.,67.,70.,69.),-38.61,-.141,.649),
        (4301.,.339,(61.,65.,66.,65.),-44.29,-.156,.462),
        (4380.,.483,(67.,69.,67.,64.),-45.84,-.104,.491)):
        voice=pipes(rng,d,list(zip((0.,.239,.619,1.),notes)),g)
        room.put(f,voice,db,pan,.259,label='pip')
    for n in events('whisper'):
        q=n.length/FPS
        d=q+.082
        onset=n.start-1.413
        hz=n.pitch
        voice=pipes(rng,d,[(0.,hz-1.18),(.12,hz-.39),(.313,hz+.057),(.773,hz),(1.,hz-.62)],.863)
        room.put(onset,voice,-49.86 if q>.3 else -48.32,-.084,.279,label='reed')
    # A slight radio hiss from a very different set of lungs on the right.
    for n in events('child'):
        if n.tag not in ('greeting','chuckle','sigh','listen','asking','nuzzle','alone','look'):
            continue
        d=.169+min(.58,n.length/FPS)
        db={'sigh':-44.83,'nuzzle':-47.1,'listen':-48.,'asking':-47.8,
            'look':-40.49,'greeting':-43.33,'chuckle':-43.62,'alone':-46.}.get(n.tag,-48.)
        room.put(n.start-1.313,sigh(rng,d,.826),db,.233,.201,label='spout')


def together(room):
    rng=room.rng
    for side,steps in PAD.items():
        for f,x,y,z,theta,lift,swing in steps[1:]:
            level=-44.64 if f<2710 else -41.93
            colour=.93+side*.072
            room.put(f,knock(rng,colour,'bone'),level,-.246+side*.064,.217,label='a small step')
            room.put(f-swing*.61,brush(rng,swing*.53/FPS,.793),level-8.81,-.27,.12,label='fold')
    for t,d,db,pan in [(2686.,.53,-56.76,-.086),(2750.,.61,-52.71,-.18),
                        (2826.,.581,-52.72,-.071),(3058.,.487,-44.57,-.103),
                        (4152.,.451,-41.74,-.278),(4192.,.313,-44.62,-.221),
                        (4214.,.596,-45.67,-.282),(4313.,.841,-44.76,-.213),
                        (4376.,.737,-45.31,-.13),(4881.,.694,-43.79,-.012)]:
        room.put(t,brush(rng,d,.883),db,pan,.183,label='felt')
    # Felt, porcelain and the slender hollow beak. The glockenspiel plays
    # the long note in the score, so let the actual sound of contact be tiny.
    tip,press=NUZZLE
    room.put(tip+.56,knit(rng,1.343),-40.21,-.026,.211,label='touch')
    room.put(tip-.03,clop(rng,.691),-45.16,.016,.216,label='nose')
    room.put(press+.4,drop(rng,1233.,.046,.139,.738),-47.41,.053,.419,label='dew')
    room.put(2970.,knit(rng,.739),-54.71,-.008,.261,label='settle')
    room.put(4165.,knit(rng,.891),-43.72,-.252,.219,label='brace')
    room.put(4337.11,knit(rng,.918),-43.48,-.114,.182,label='embrace')
