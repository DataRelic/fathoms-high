"""Pip. A soft leather step, first on the boards, then on hollow porcelain.
Use the motion chart from the puppet performance, down to a third of a frame.
"""
from room import *
from footwork import L_STEPS,R_STEPS,HEEL,LEFT,RIGHT,STEPS,PIVOT,LAND
from cues import events


def knock(rng,ratio,kind='oak'):
    """Two contacts. A heel excites the whole box. The tips come to rest one by one."""
    t=timebase(.445)
    if kind=='oak':
        modes=((98,.068,.311),(173,.026,.69),(309,.024,.496),(474,.036,.319),
               (695,.022,.27),(991,.014,.12),(1834,.011,.039))
    else:
        modes=((124,.046,.39),(243,.029,.776),(351,.036,.264),(694,.024,.108),
               (1483,.033,.134),(2941,.051,.074),(5186,.021,.047))
    result=.026*rustle(t,rng,73,214,26.)*np.exp(-t/.074)
    for delay,volume in ((0.,1.),(rng.uniform(.012,.021),.64),
                         (rng.uniform(.024,.037),.437),(rng.uniform(.038,.044),.158)):
        x=ratio*np.maximum(0.,t-delay)
        k=rng.normal(1.,.043)
        weight=1.-np.exp(-x/.00118)
        hit=sum(ring(x,hz*k,d,scale) for hz,d,scale in modes)
        pad=rustle(t,rng,217,1611,143.)*.378+rustle(t,rng,2373,6151)*.069
        result+=volume*weight*(hit+np.exp(-x/.0074)*pad)
    # A little give as the welt drags, then the upper unfolds.
    slide=.058+float(rng.uniform(-.016,.021))
    p=np.maximum(0.,t-slide)
    creak=np.sin(TAU*(213.*p+716.*p*p)*ratio+.83*np.sin(49*t))
    r=rustle(t,rng,463,2447,131.)
    result+=np.exp(-((t-slide-.014)/.024)**2)*(.061*r+.166*creak)
    return edge(result,.00047,.088)


def brush(rng,duration=.36,weight=1.):
    """Sliding cloth. A coarse low buzz with irregularly spaced catches in the nap."""
    t=timebase(duration)
    phase=t/duration
    density=rustle(t,rng,6.4,26.1)
    grain=np.clip(density*.139+.871,.5,1.51)
    broad=rustle(t,rng,213*weight,1353*weight)
    high=rustle(t,rng,1686*weight,4894*weight,159.)
    r=grain*(.827*broad+.158*high)
    for hit in rng.uniform(0.,duration,round(63*duration)):
        x=np.maximum(0.,t-hit)
        r+=ring(x,rng.uniform(1104.,2717.)*weight,.0022,rng.uniform(.112,.257))
    return edge(r*(np.sin(pi*phase)**1.561),.019,.019)


def flap(rng,duration=.474,tone=1.):
    t=timebase(duration)
    u=t/duration
    g=rustle(t,rng,56*tone,244*tone)
    a=rustle(t,rng,227*tone,866*tone,19.)
    b=rustle(t,rng,1085*tone,5356*tone,57.)
    f=(g*.611+a*.739)*np.exp(-((u-.389)*5.73)**2)
    f+=.566*(a+.284*b)*np.exp(-((u-.646)*7.15)**2)
    return edge(f+.365*brush(rng,duration,1.034*tone),.041,.082)


def pedal(rng,index,power):
    """Key bed, sprung latch, and a hollow impulse down the brass tube."""
    ratio=2**((index-2)/12.)*rng.uniform(.978,1.047)
    heel=knock(rng,ratio,'bone')
    t=np.arange(len(heel))/SR
    valve=t*ratio
    dull=ring(valve,79,.073,.81)+ring(valve,171,.048,.364)
    brass=ring(valve,792,.039,.21)+ring(valve,2356,.085,.059)+ring(valve,4512,.052,.032)
    snap=np.zeros_like(t)
    strike=hinge(rng,ratio*.629)
    k=frames(.0248)
    snap[k:k+len(strike)]=strike
    key=.91*dull+.56*brass+snap*.562
    return edge(key+heel*power,.00086,.059)


def board(room):
    rng=room.rng
    def step(f,side,pan,level,hard=False):
        tone=(.927 if side<0 else 1.05)*rng.uniform(.941,1.087)
        room.put(f-.148,knock(rng,tone,'bone' if hard else 'oak'),level,pan,.283,label='touch')
        room.put(f-4.66,brush(rng,.228,tone),level-16.13,pan*.697,.102,label='swing')
    for s,chart in [(-1,L_STEPS),(1,R_STEPS)]:
        for hit,x,y,z,ang,height,swing in chart[1:]:
            if hit>390.:
                continue
            volume=-37.41 if hit>285 else -33.38
            if hit<209.:
                volume=-52.11
            if hit>333.:
                volume=-32.69 if s>0 else -36.41
            pan=.307*s if 211.<hit<287. else .134*s+.122
            step(hit,s,pan,volume+.74*sin(hit*.676),z>.08)
    for s,chart in HEEL.items():
        for hit,x,y,z,ang,height,swing in chart[1:]:
            step(hit,s,-.124*s+.105,-37.7+1.8*cos(hit*.843),True)
    for c in (1806.,1813.6):
        room.put(c-6.,brush(rng,.326,.673),-38.3,-.163,.174,label='lift')
    for group in ('watch','stops','goodnight'):
        notes=events(group)
        for j,c in enumerate(notes):
            idx=STEPS[j][1] if group=='stops' else (1,3,2)[j]
            at=c.start
            volume=-33.2
            if group=='stops':
                volume=-34.19 if 2105<at<2174 else -43.6
            elif group=='watch':
                volume=(-31.26,-34.21,-39.37)[j]
            else:
                volume=(-37.95,-38.76,-37.93)[j]
            pan=(idx-2)*.135
            room.put(at-.35,pedal(rng,idx,.657),volume,pan,.287,label='manual')
            room.put(at+c.length-.21,hinge(rng,.69+.084*idx),volume-11.5,pan,.319,label='return')
    for s,chart in [(-1,LEFT),(1,RIGHT)]:
        for f,*_ in chart[1:]:
            room.put(f-5.1,brush(rng,.269),-47.2,.108*s,.11,label='a turn')
    step(4963,1,-.034,-41.8,True)
    for t,pan,db,secs in [(326,.291,-42.5,.43),(336,.124,-35.7,.54),
                          (348,.191,-38.9,.384),(390,-.148,-39.91,.32),
                          (397,.026,-36.9,.41),(2120,-.166,-35.3,.492)]:
        room.put(t-secs*10.4,flap(rng,secs),db-4.674,pan,.186,label='wings')
    for side,feet in PIVOT.items():
        for hit,*_ in feet[1:]:
            db=-42.47 if 626.<hit<637. else -47.16 if hit<610. else -43.31
            step(hit,side,.167*side-.043,db,True)
    for side,feet in LAND.items():
        step(feet[-1][0],side,side*.086,-46.44,True)
