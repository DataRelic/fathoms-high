"""The watch and the wind machine. The foley stage uses the animators' controls for
the rack, cylinder, blades, bellows, foot stop and the sixteen sprung register locks.
"""
from room import *
from mechanics import (pressure,rotor,register_open,stop_depth,spindle,bellows_pressure,iris_opening)
from cues import events,CHANNELS,PINS
from felt import knock,brush


def pallet(rand,tone=1.,hardness=.46):
    """The tooth at one end of the rocker and a resonant click against the stop."""
    t=timebase(.451)
    ratio=tone*rand.uniform(.964,1.036)
    u=ratio*t
    sound=rustle(t,rand,1352,11247)*np.exp(-u/.00373)*.729*hardness
    sound+=rustle(t,rand,638,3873,159.)*.273*np.exp(-u/.0093)
    for p,rho,weight in ((487,.024,.264),(835,.009,.318),(1538,.019,.246),
                         (2926,.026,.094),(3689,.085,.058),(5747,.021,.073)):
        sound+=ring(u,p,rho*.73,weight*.74,rand.uniform(-.41,.41))
    v=np.maximum(0.,u-rand.uniform(.0047,.0123))
    sound+=hardness*(ring(v,276,.025,.518)+ring(v,2063,.012,.26)+ring(v,5051,.014,.143))
    return edge(sound,.00037,.091)


def puff(rng,duration,pitch=1.,colour=.21):
    """Pressure drops as air runs through the throat of the valve."""
    t=timebase(duration)
    u=t/duration
    flow=env(u,((0.,0.),(.046,.43),(.161,1.),(.383,.726),(.684,.277),(.89,.057),(1.,0.)))
    gas=rustle(t,rng,422*pitch,1371*pitch,67.)*.587
    gas+=rustle(t,rng,1401*pitch,5466*pitch,136.)*.34
    gas+=rustle(t,rng,92*pitch,316*pitch)*.89
    f=397*pitch
    psi=f*TAU*duration*(u*.731+.052*(1.-np.exp(-u/.17)))
    reed=np.sin(psi+.221*np.sin(psi*2.925))+.456*np.sin(psi*2.023)
    return edge(flow*(gas+colour*reed),min(.021,duration*.047),.047)


def clunk(rng,tone=1.,size=.64):
    """Three events. A leather seal, a hammer bite and its rebound in the brass tube."""
    t=timebase(.764)
    u=t*tone
    attack=rustle(t,rng,53,614,103.)
    x=attack*.161*np.exp(-u/.045)+ring(u,94,.068,.594)+ring(u,143,.041,.341)
    x+=ring(u,373,.074,.151)+ring(u,1065,.048,.063)
    u=np.maximum(u-.0173,0.)
    x+=size*(ring(u,243,.024,.672)+ring(u,1043,.081,.196)+ring(u,1689,.067,.081)+
             ring(u,3406,.023,.086))
    snap=hinge(rng,tone*.817)
    j=int(.018*SR)
    x[j:j+len(snap)]+=size*snap
    u=np.maximum(u-.0347,0.)
    x+=ring(u,66,.111,.456)+ring(u,322,.035,.218)
    return edge(x,.0014,.129)


def rattle(room,start,end,driver,period,volume,pan,ratio,tag):
    """Detect every crossing of a tooth, including reversals and subframe contacts."""
    ts=np.linspace(start,end,round((end-start)*4)+1)
    position=np.array([driver(t) for t in ts])/period
    addresses=np.floor(position).astype(int)
    rng=room.rng
    prev=-3.e5
    for j in np.nonzero(np.diff(addresses))[0]:
        a,b=position[j:j+2]
        direction=1 if b>a else -1
        for step in range(addresses[j],addresses[j+1],direction):
            frac=(step+int(direction>0)-a)/(b-a)
            t=ts[j]+frac*(ts[j+1]-ts[j])
            if t<prev+.31:
                continue
            prev=t
            hit=ratio*rng.normal(1.,.021)*(1. if step%2 else .824)
            db=volume+rng.uniform(-1.96,1.188)+np.clip(4.*np.log10(abs(b-a)*12.),-6.,3.)
            room.put(t,pallet(rng,hit,.496),db,pan,.257,label=tag)


def bell_metal(rng,hz,tone=1.,weight=.58):
    t=timebase(.984)
    u=t*tone
    sound=(ring(t,hz,.219,.242)+ring(t,hz*2.,.145,.155)+
           ring(t,hz*3.013,.096,.123)+ring(t,hz*5.361,.086,.084))
    attack=hinge(rng,tone)
    sound[:len(attack)]+=attack*weight
    sound+=ring(u,1667,.023,.194)+ring(u,271,.021,.414)
    return edge(sound,.00053,.174)


def clock(room):
    """The needle starts an unsteady half-bar pulse on the hand-wound ratchet."""
    rng=room.rng
    for at,pitch,pan,level in ((3.37,.858,-.26,-38.34),(13.4,1.103,.24,-41.76),
           (23.5,.871,-.28,-40.32),(33.47,1.19,.24,-40.88),(44.41,.769,-.084,-32.61),
           (54.06,1.041,.28,-39.16),(79.,.48,-.315,-52.77),(127.,.45,.153,-52.32)):
        room.put(at,pallet(rng,pitch,.79),level,pan,.297,label='escapement')
    rattle(room,5,58,lambda f:pressure(f)[0],.138,-48.,-.14,.793,'seconds')
    room.put(12.51,puff(rng,1.614,.814,.117),-45.41,.21,.212,label='lifting air')
    room.put(42.88,clunk(rng,1.347),-40.12,.082,.29,label='lever')
    room.put(45.,bell_metal(rng,freq(note('G5')),.983),-46.75,.15,.19,label='resonance')
    # Wind on the revolving lamp. Discrete passes are locked to the pictured shaft.
    for strike,dur,db,pan in ((144.,1.59,-41.,-.36),(348.,1.24,-44.,.17),
                              (449.,1.46,-43.,-.18),(580.,.586,-47.,.33),
                              (1807.,.68,-46.,-.513),(4939.,.947,-45.,-.47)):
        t=timebase(dur)
        phase=rotor(strike)+np.linspace(-1.,1.,len(t))*dur*FPS*.5*(rotor(strike+1)-rotor(strike))
        lamp=rustle(t,rng,204,997)*.364+rustle(t,rng,1043,5371,53.)*.191
        lamp+=.841*rustle(t,rng,64,275,37.)
        s=lamp*np.exp(-6.9*((phase-rotor(strike))/max(.18,dur*.51))**2)
        room.put(strike-dur*FPS*.5,edge(s,.156,.179),db,[(0.,pan+.16),(1.,pan-.23)],.13,label='lantern')
    rattle(room,365,396,lambda f:pressure(f)[0],.21,-42.,-.39,.73,'taking a breath')
    room.put(354.14,puff(rng,1.824,.443,.199)[::-1],-36.91,-.16,.241,label='valve')
    room.put(379.,clunk(rng,.928),-37.39,-.304,.303,label='stop')
    for i,n in enumerate(events('watch goodnight')):
        level=(-36.7,-31.22,-33.82,-39.32,-38.84,-40.53)[i]
        room.put(n.start-.85,puff(rng,n.length/FPS+.24,.526+i*.061,.064),level,
                 -.34 if i<3 else -.49,.392,label='pipe')
    # A very faint sound of the dial answering, once the characters have met.
    for at,vol in [(581.,-49.44),(1290.,-44.58),(1303.,-50.1),(1738.,-45.3),
                   (3029.,-42.3),(4910.,-46.),(4977.,-46.)]:
        room.put(at,pallet(rng,.831),vol,-.39,.43,label='a twitch')
    for j in range(6):
        room.put(4951.+j*11.41,pallet(rng,.84+(j%2)*.34),-46.2-.94*j,-.53,.413,label='the watch')


def aperture(room):
    rng=room.rng
    t=timebase(22./FPS)
    times=np.linspace(1863.,1885.,177)
    amount=np.array([iris_opening(f) for f in times])
    drag=np.interp(t*FPS+1863.,times,np.gradient(amount,times))
    drag=np.maximum(drag,0.)**.612
    blade=rustle(t,rng,352,2937,212.)*.516+rustle(t,rng,1093,7123)*.306
    blade+=.734*rustle(t,rng,137,522)
    for layer in range(8):
        hue=rng.uniform(.634,1.213)
        edge_t=np.interp(t*FPS+1863.+layer*.107,times,amount)
        phase=TAU*hue*(1237*t+207*edge_t)
        blade+=.109*(np.sin(phase)+.627*np.sin(phase*1.743))*rustle(t,rng,9,79)
    room.put(1863.,edge(drag*blade,.016,.084),-37.1,
             [(0.,.337),(.56,-.513),(1.,.414)],.27,label='iris scrape')
    for j in range(8):
        at=np.interp(.161+j*.113,amount,times)
        room.put(at,pallet(rng,1.+.28*sin(j*TAU/8)), -39.34+.872*sin(j*2.716),
                 .614*cos(j*TAU/8),.389,label='blade')
    room.put(1882.47,clunk(rng,.783,.583),-32.76,.038,.514,label='open')


def pin(rng,index):
    """One sprung pin with a leather pad under the brass tongue."""
    ring0=bell_metal(rng,freq(CHANNELS[index])*2.,.883+.021*index,.581)
    leather=knock(rng,.931+.023*index,'bone')
    ring0[:len(leather)]+=leather*.561
    return ring0


def barrel(room):
    rng=room.rng
    # Gear crossing and contact, then the harp hammers. Over the drum we hear
    # the bright end pass left to right according to each pin's real axial seat.
    for first,last,teeth,speed,volume,pan in (
        (1877.38,1954.,47,.731,-44.77,-.614),(1882.,1951.,25,1.13,-43.82,.541),
        (1949.,2013.,63,.474,-46.6,-.18)):
        rattle(room,first,last,spindle,TAU/teeth,volume,pan,speed,'cogs')
    for n in PINS:
        idx=CHANNELS.index(n.pitch)
        pan=np.clip((idx-7)*.0764-(n.start-1915.)*.012,-.692,.692)
        volume=-36.04 if 1892.<n.start<1950. else -42.5
        ring0=pin(rng,idx)
        room.put(n.start-.184,ring0,volume+1.26*sin(n.start*.393),pan,.336,label='pin')
        room.put(n.start+2.437,pallet(rng,.527+.0117*idx),volume-6.17,pan,.248,label='key released')
    # A low eccentric detail under the cylinders.
    t=timebase(6.14)
    u=1870.+t*FPS
    marks=np.arange(1869,2020)
    angle=np.interp(u,marks,[spindle(i) for i in marks])
    hum=.314*np.sin(angle*443.)+.162*np.sin(angle*887.+.4)+.16*np.sin(angle*1770.)
    hum+=rustle(t,rng,81,477,58.)*(.722+.347*np.cos(14.*angle))
    room.put(1870.,edge(hum,1.064,.67),-40.42,.106,.217,label='axle')


def wind_chest(room):
    rng=room.rng
    # The volume displaced by a moving lid determines the air rushing out.
    time=np.linspace(1945.,2019.,297)
    for i in range(16):
        aperture=np.asarray([bellows_pressure(f,i)[0] for f in time])
        speed=np.gradient(aperture,time)
        t=timebase(74./FPS)
        v=np.interp(t*FPS+1945.,time,speed)
        ratio=.61+.024*i
        leather=rustle(t,rng,94*ratio,347*ratio,54.)*.632
        air=rustle(t,rng,673*ratio,2861*ratio,113.)*.363
        reed=rustle(t,rng,178*ratio,521*ratio)*.298
        feed=np.maximum(0.,-v)**.691
        draw=np.maximum(0.,v)**.683
        air=(leather+reed)*(draw+feed*.73)+air*(draw*.42+feed)
        pos=i*TAU/16.
        panning=[(0.,.681*sin(pos+.37)),(.456,.65*sin(pos-.3)),(1.,.727*sin(pos-1.5))]
        strength=-45.35+1.284*cos(pos)
        room.put(1945.,edge(air,.364,.256),strength,panning,.327,label='bellows')
        # Each of the banks has a slightly different return spring.
        closure=np.argmax((time>2000.)&(aperture<.715))
        if closure:
            room.put(time[closure],clunk(rng,ratio*.88,.367),strength-2.8,panning[-1][1],.32,label='fold')
    for j in range(4):
        room.put(1997.+j*3,puff(rng,.618,.963+.088*j,.081),-39.7+.32*j,
                 (j%2-.5)*.781,.244,label='pilot flame')
    room.put(1993.,puff(rng,.97,.458,.167)[::-1],-31.33,.031,.36,label='taking flight')
    room.put(2012.54,clunk(rng,.571),-29.7,-.06,.462,label='release')


def unlock(room):
    rng=room.rng
    for i in range(16):
        at=register_open(i)
        # One arm of the flower on each side, with overtones of the A-flat chord.
        pan=.71*cos(i*TAU/16.+.411)
        pitch=(51,56,60,63)[i%4]
        level=-42.41+.786*(i%4)+1.78*sin(i*1.625)
        room.put(at-27.,puff(rng,1.47,.43+i*.029,.116)[::-1],level-4.36,pan,.261,label='telescoping')
        room.put(at,clunk(rng,.87+i*.026),level,pan,.447,label='register')
        room.put(at+.219,bell_metal(rng,freq(pitch)*2.,.74+.07*(i%3)),
                 level-1.7,pan,.39,label='open bell')
    for n in events('stops'):
        v=-40.9 if n.start<2173 else -37.63
        room.put(n.start-.371,puff(rng,.279+n.length/FPS,.611+(n.pitch-51)*.053,.083),
                 v,.471*sin(n.pitch*TAU/9.),.373,label='horn')


def works(room):
    rng=room.rng
    # A single, much larger step than any of the preceding footfalls.
    room.put(1812.04,knock(rng,.714,'bone'),-31.8,.092,.231,label='boot')
    rattle(room,1812.,1826.,stop_depth,.218,-38.4,-.187,.743,'stop key')
    room.put(1815.81,clunk(rng,.573,.843),-25.91,-.107,.318,label='full steam')
    room.put(1816.,puff(rng,.81,.611),-33.48,-.395,.374,label='safety valve')
    room.put(1829.28,pallet(rng,.744,.836),-37.6,-.28,.241,label='seal')
    rattle(room,1820.7,1851.12,lambda f:pressure(f)[1],TAU/21.,-39.8,.17,.857,'valve train')
    room.put(1847.,puff(rng,.807,1.24,.213)[::-1],-36.87,.279,.29,label='approach')
    aperture(room)
    barrel(room)
    wind_chest(room)
    unlock(room)
