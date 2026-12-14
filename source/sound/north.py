"""The return, a very small gift, a whole procession and the solitary last watch."""
from room import *
from field import route,attached,close,project,length,velocity
from gestures import flutters
from rushes import rush,glint,dew
from droplets import drop,pop,school,intake
from ocean import enamel,keel,stroke,froth,rolling
from machines import bell_metal
from voyage import turning


def parcel(room):
    rng=room.rng
    for n,tag,at,span,pitch,db in [
        (44,'tail',4116.,22.721,.824,-40.41),(44,'port',4134.,19.439,1.045,-41.69),
        (44,'tail',4190.,12.212,.88,-40.83),(45,'port',4205.,19.423,1.142,-40.64),
        (46,'port',4376.,13.61,.981,-40.13),
        (47,'port',4437.,15.833,1.309,-35.73),(47,'tail',4446.,24.417,.853,-32.36)]:
        stroke(room,n,'purl_'+tag,at,span,pitch,db)
    # A little hitch on the intake. Pip remembers exactly what happened last time.
    path=attached(44,'purl')
    path.put(room,4183.461,intake(rng,.712,552.),-37.48,'not again',.187)
    path.put(room,4199.24,drop(rng,819.,.079,.418),-40.6,'the first drops',.233)
    tip=attached(44,'gift')
    tip.put(room,4186.264,glint(rng,freq(note('Eb6')),.46),-42.14,'under the glaze',.441)
    gem=attached(45,'gift')
    # The bubble sings a quieter, warmer version of its previous misadventure.
    # Do the motion at control rate, interpolate, then integrate at audio rate.
    ticks=np.linspace(4196.,4291.34,559)
    radius,oval=np.array([flutters(f) for f in ticks]).T
    t=timebase((ticks[-1]-ticks[0])/FPS)
    f=t*FPS+ticks[0]
    def read(y):
        return np.interp(f,ticks,y)
    swell=np.clip(FPS*read(np.gradient(radius,ticks)),0.,1.)
    stretch=read(oval)
    r=read(radius)
    v=np.interp(f,gem.frame,gem.speed)
    air=rustle(t,rng,417.,921.,43.)*.411+rustle(t,rng,972.,5283.,116.)*.128
    # High formants are the wet glass. The lower resonance tracks the pocket of air.
    hz=512.*np.sqrt(.145/np.maximum(.059,r))*(1.+.167*stretch)
    a=np.cumsum(hz)*(TAU/SR)
    voice=np.sin(a)+.277*np.sin(2.03*a+.31)
    voice+=.23*np.sin(TAU*freq(note('G5'))*t+.287*np.sin(t*13.))
    squeeze=np.clip((swell**.651)+.223*np.abs(stretch)**.56+.105*v,0.,1.)
    tissue=(air+.612*voice)*squeeze*(r/.121)**.67
    gem.put(room,4196.,edge(tissue,.23,.171),-41.71,'a gift under glass',.331,depth=.324)
    for at,hz,level in [(4202.,754.,-35.2),(4208.,947.,-37.14),
                        (4218.79,1124.,-34.89),(4226.17,1461.,-42.63)]:
        gem.put(room,at,drop(rng,hz,.058,.379),level,'lifting free',.381)
    for at,key,db in [(4205.,'G5',-41.33),(4221.,'Eb6',-42.73),
                      (4244.,'G6',-44.93),(4267.,'Bb6',-43.61),(4281.,'F6',-46.36)]:
        gem.put(room,at,enamel(rng,freq(note(key)),.311),db,'turning',.54,depth=.46)
    # It lands softer than the first bubble. A touch of felt, then the pin rings.
    cap=attached(45,'cap')
    cap.put(room,4290.861,pop(rng,1.271,.537),-33.92,'a catch',.316)
    for key,db,length_ in [('F5',-36.31,.741),('C6',-42.24,.521),('F6',-40.84,.461)]:
        cap.put(room,4291.011,enamel(rng,freq(note(key)),length_),db,'true north',.437)
    school(room,4291.,8.31,.006,.458,9,1443.,-44.61)
    dew(room,4291.63,freq(note('F6')),.017,-44.417,8,14.717,.614)
    # A final small stroke in the distance. Leave the close-up to the oboe and wool.
    flare=attached(47,'purl')
    flare.put(room,4441.42,rush(rng,2.271,1.24,.421,.138),-35.3,'turning for home',.382)
    dew(room,4443.8,freq(note('Bb5')),.438,-42.17,10,19.46,.402)
    dew(room,4462.1,freq(note('D6')),.297,-44.17,8,23.47,.384)


def migration(room):
    rng=room.rng
    turning(room,48,-31.14,.863)
    turning(room,49,-30.64,.759)
    # Cross a procession, swim for a moment among the pod, leave the whole of it behind.
    for n,count,distance,db in ((48,13,88.,-37.043),(49,9,128.,-39.547)):
        sizes=route(n)['size'][0]
        for i,path in close(n,'pod',count,maximum=distance):
            length0=sizes[i]
            span=1.457+.672*np.log2(1.+length0)
            hue=1.218/(1.+.237*length0)
            swing=path.closest+rng.uniform(-3.776,7.831)
            dist=path.distance.min()
            power=db-5.361*np.log2(dist/43.)+2.27*np.log2(length0/4.)
            at=swing-span*FPS*.5
            x=rush(rng,span,hue,.487,.113)
            path.put(room,at,x,power,'the travelling tide',.271,depth=.963,focus=swing,spread=1.18)
            if length0>6.:
                y=keel(rng,span*.72,hue,.232)
                path.put(room,at+11.7,y,power-2.473,'under the ice',.272,focus=swing)
    for n,tag,at,duration,brightness,volume in [
        (48,'purl_tail',4519.,1.19,1.176,-30.3),
        (48,'atlas',4565.,2.82,.537,-30.71),
        (48,'atlas_port',4613.,2.46,.354,-34.972),
        (48,'atlas',4659.,1.986,.721,-33.8),
        (49,'atlas_tail',4687.,2.64,.316,-33.11)]:
        path=attached(n,tag)
        air=rush(rng,duration,brightness,.494,.226)
        path.put(room,at-duration*FPS*.491,air,volume,'two going home',.261,focus=at)
    # Flashes in the high ribbon meet the little one's last turn.
    for at,hz,pan in [(4525.,'A5',.166),(4561.,'F6',-.451),
                      (4603.,'D6',.427),(4643.,'G5',.541),(4683.,'C6',-.432)]:
        dew(room,at,freq(note(hz)),pan,-41.563,11,26.81,.371)


def comb(rng,duration,pitch):
    """Diffuse metallic flutter. A small fluted wheel on a moving column of air.
    Reserve the punctual attacks for the points of the compass.
    """
    t=timebase(duration)
    u=t/duration
    flight=.276*rustle(t,rng,132.,427.,71.)
    flight+=.513*rustle(t,rng,559.,3747.,37.)
    flight+=.174*rustle(t,rng,2061.,9123.,113.)
    # Varied phases on several banks of flutes. Window the blade noise
    # separately, so the middle register seems to turn inside the high one.
    for i in range(4):
        x=rng.random()
        phase=x*TAU+TAU*t*rng.uniform(4.62,8.72)
        shift=2.641*np.sin(5.64*u+TAU*x)
        c=(.36+.53*np.cos(phase-shift))**2
        hz=pitch*(1.,1.498,2.,2.996)[i]
        carrier=rustle(t,rng,hz*.913,hz*1.162,128.,order=3)
        flight+=c*carrier*.431
    return edge(flight,.352,.573)


def compass(room):
    from cues import events
    rng=room.rng
    record=route(49)
    points=record['glitter']
    first=record['frame'][0]
    # Split up the moving column spatially. Each voice borrows the velocity and
    # direction of one guide, chosen across all six arrangements of the goldfins.
    times=record['frame']
    scale=np.median(length(velocity(points)),axis=1)
    for i in rng.choice(points.shape[1],19,replace=False):
        path=attached(49,'glitter',int(i))
        speed=length(velocity(path.position))
        start=4694.16+rng.uniform(0.,16.43)
        duration=(4856.-start)/FPS
        t=timebase(duration)
        f=start+t*FPS
        center=np.interp(f,times,.77*speed+.23*scale)
        pulse=env(f,[(4694.,0.),(4717.,.318),(4739.,.81),(4757.,1.01),(4784.,.618),
                     (4794.,.761),(4806.,.968),(4818.,.384),(4848.,.147),(4856.,0.)])
        pitch=freq(note(rng.choice(('F5','A5','C6','F6'))))
        x=comb(rng,duration,pitch)
        x*=pulse*(.184+.917*np.clip(center/112.,0.,1.16))
        path.put(room,start,x,rng.uniform(-49.13,-44.57),'flight through the rose',
                 .287,focus=4761.,depth=.36,spread=1.64)
    # Fleeting colour at the edges. Keep the attacks of the score recognisable
    # through the current of travelling notes.
    for n in events('hp'):
        if not first<=n.start<4848.:
            continue
        k=int(rng.integers(points.shape[1]))
        path=attached(49,'glitter',k)
        pan=np.interp(n.start,times,path.pan)
        if n.start<4713.:
            continue
        hz=freq(n.pitch)
        while hz<897:
            hz*=2.
        volume=-45.6 if n.start<4809. else -50.17
        dew(room,n.start+1.59,hz,pan,volume,3,7.74,.23)
    # The first rim, eight needle tips, the large bell, then the sharp click
    # back to the tiny enamel ring. The 48 marks are still circling at the cut.
    for i in range(8):
        pan=.73*sin(pi*.25*i)
        hz=freq((72,76,79,82,77,79,84,81)[i])
        at=4771.+4.41*i
        room.put(at,bell_metal(rng,hz*2.,.874+.041*i,.28),-41.61+.79*(i%3),pan,.52,
                 label='compass point')
    rolling(room,4799.37,2.126,'F2',-30.7)
    for i in range(48):
        angle=TAU*i/48.
        at=4807.77+13.14*(.5-.5*cos(2.*angle))+rng.uniform(-.341,.871)
        db=-47.96 if i%6 else -44.3
        hz=freq((77,81,84,89)[i%4])*2.
        room.put(at,glint(rng,hz,.317,.012),db,.86*sin(angle),.477,label='minute mark')
    for sign in (-1.,1.):
        air=froth(rng,2.417,.26,.64,.87)
        room.put(4790.31+1.481*sign,air,-36.71,sign*.437,.261,label='tide mark')
    room.put(4856.,enamel(rng,freq(note('F5')),.773),-38.33,0.,.314,label='the same star')


def one_last_watch(room):
    rng=room.rng
    # Trace the link from the pin to the dot of the i in the title. The last
    # sound is a small after-ring of the tuned glass, below the final breath.
    t=timebase(.983)
    x=rustle(t,rng,732.,2767.,48.)+rustle(t,rng,2769.,7673.,481.)*.581
    x*=np.sin(pi*t/t[-1])**1.681
    room.put(4980.51,edge(x,.27,.31),-47.34,[(0.,-.582),(.59,.012),(1.,.481)],.246,
             label='from the cap')
    for i,key in enumerate(('F6','C7','F7')):
        room.put(4984.321+4.67*i,glint(rng,freq(note(key)),.312,.026),-53.+1.6*i,
                 -.47+.351*i,.53,label='the tail of a star')
    room.put(5000.211,enamel(rng,freq(note('F6')),1.338),-48.71,.431,.447,label='dot of the i')
