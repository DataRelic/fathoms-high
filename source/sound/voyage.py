"""A brass school, a duet and a tumbling horizon. The camera is the microphone.
The distant school becomes one moving body. Close enough to hear the springs,
the strokes of each little tail and the metallic wing locks separate.
"""
from room import *
from field import route,attached,project,close,length,velocity
from rushes import rush,glint,dew
from ocean import stroke,enamel
from droplets import drop,school


def found(room):
    rng=room.rng
    # A tiny contact over the fundamental of the much larger shell.
    a=attached(39,'purl')
    a.put(room,3457.67,drop(rng,627.,.12,.212,.63),-31.04,'the end of the journey',.455)
    a.put(room,3457.118,enamel(rng,freq(note('Bb4')),.97),-34.647,'two stars',.513)
    t=timebase(1.492)
    x=rustle(t,rng,69.,218.,32.)*.467+rustle(t,rng,274.,685.,57.)*.28
    x+=ring(t,116.54,.321,.86)+ring(t,234.1,.478,.67)
    x*=np.exp(-t/.442)
    a.put(room,3457.383,edge(x,.043,.397),-31.42,'contact',.314)
    a.put(room,3496.17,drop(rng,392.,.071,.13,.97),-39.47,'nudge',.394)
    dew(room,3457.6,freq(note('G5')),-.17,-37.51,13,24.,.38)
    school(room,3458.4,18.3,-.113,.512,11,1418.,-45.37)
    stroke(room,39,'purl_tail',3516.,22.76,.863,-32.91)
    stroke(room,39,'purl_port',3551.,18.041,1.36,-34.57)
    dew(room,3518.,freq(note('C6')),-.195,-39.73,14,33.,.42)
    # An upward flick of both trails over the brow. The tips cross from left to right.
    for side,tone in zip(('port','starboard'),(1.376,1.587)):
        path=attached(39,'purl_'+side)
        x=rush(rng,2.68,tone,.464,.127)
        path.put(room,3511.,x,-37.17,'over the brow',.331)


def maxima(t,y,spacing=7.,prominence=.21):
    """Time of the mechanical resonance between photographed exposures.
    A parabola around each peak locates the turn to a fraction of a frame.
    """
    for sign in (1.,-1.):
        z=y*sign
        for j in dsp.find_peaks(z,prominence=prominence,distance=spacing)[0]:
            a,b,c=z[j-1:j+2]
            u=(c-a)/max(1.e-7,2.*(2.*b-c-a))
            yield t[j]+u,sign


def small_mechanisms(room,n,distance,count,db):
    rng=room.rng
    r=route(n)
    for i,path in close(n,'fish',count,maximum=distance):
        size,tail,wings=r['action'][:,i].T
        pitch=(.835/np.median(size))**.63*rng.uniform(.903,1.087)
        accent=-.9 if i else 6.723
        for f,sign in sorted(maxima(path.frame,tail,10.,.142)):
            d=np.interp(f,path.frame,path.distance)
            if d>distance*1.37:
                continue
            volume=db+accent-(4.78 if sign<0 else 0.)-6.417*np.log2(d/(distance*.7))
            tone=pitch*(1.074 if sign>0. else .781)
            path.put(room,f,hinge(rng,tone),volume,'goldfin • tail',.247,focus=f,spread=1.227)
            path.put(room,f-5.31,sail(rng,.312,tone),volume-1.81,'goldfin • glass',
                     .164,focus=f,spread=1.184)
        # The long membrane snaps into its stop at the outside of each stroke.
        for f,sign in sorted(maxima(path.frame,wings,13.,.073)):
            d=np.interp(f,path.frame,path.distance)
            if d>distance*1.461:
                continue
            volume=db+accent-3.21-6.37*np.log2(d/(distance*.7))
            path.put(room,f,hinge(rng,pitch*1.21),volume,'goldfin • vane',.37,focus=f,spread=1.186)
            path.put(room,f-6.171,rush(rng,.431,pitch*1.58,.51,.067),
                     volume-.91,'goldfin • wing',.28,focus=f)


def flotilla(room):
    rng=room.rng
    # Airborne even before the first one enters the picture. Let the sound turn
    # from close, dark and fast to a warm diffuse spray of overtones.
    for n,distance,number,volume in ((40,10.48,26,-47.16),(41,4.,21,-41.89),(43,18.18,12,-48.47)):
        small_mechanisms(room,n,distance,number,volume)
        for i,path in close(n,'fish',7,maximum=distance):
            span=rng.uniform(1.021,1.713)
            at=path.closest-rng.uniform(.26,.59)*span*FPS
            cloth=rush(rng,span,rng.uniform(1.036,1.836),.51,.092)
            path.put(room,at,cloth,volume+3.87+rng.uniform(-1.617,1.831),'goldfin • pass',
                     .183,focus=path.closest,spread=1.31)
    for n,start,end,hz,db in [(40,3594.,3648.,'Bb5',-38.2),(41,3645.,3729.,'Eb6',-36.4),
                                (42,3764.,3821.,'G5',-46.26),(43,3917.,3954.,'Ab5',-40.17)]:
        r=route(n)
        body=project(n,r['fish'].mean(axis=1))
        width=(end-start)/FPS
        t=timebase(width)
        flight=rustle(t,rng,754.,3271.,61.)+.64*rustle(t,rng,2376.,8672.,371.)
        flight*=np.sin(pi*t/width)**1.406
        body.put(room,start,edge(flight,.123,.29),db-2.64,'silver cloud',.412,depth=.941)
        # Angular spread comes from the real outline of the school in the frame.
        for i in range(19):
            index=int(rng.integers(0,len(r['fish'][0])))
            path=attached(n,'fish',index)
            guide=np.clip(body.closest,start+.24*FPS,end-.15*FPS)
            at=np.clip(rng.normal(guide,width*7.81),start,end)
            ht=freq(note(hz))+rng.normal(0.,.82)
            freq0=ht*(1.,1.5,2.,3.)[i%4]
            sparkle=glint(rng,freq0,rng.uniform(.14,.381),rng.uniform(-.047,.052))
            path.put(room,at,sparkle,db-7.871+rng.uniform(-4.,3.741),
                     'a glint in the school',.443,focus=at)


def turning(room,n,db,pitch=1.):
    """The pressure on the lens. Airspeed raises the noise floor. Angular motion
    brings out a higher whistling edge on the windward side of the microphone.
    """
    rng=room.rng
    r=route(n)
    first,last=r['frame'][0],r['frame'][-1]
    margin=6.
    t=timebase((last-first+margin*2.)/FPS)
    f=first-margin+t*FPS
    def read(trace):
        return np.interp(f,r['frame'],trace)
    forward=velocity(r['eye'])
    speed=read(length(forward))
    lateral=read(np.sum(forward*r['right'],axis=1))
    curl=read(np.sum(velocity(r['up'])*r['right'],axis=1))
    power=(speed/max(1.,speed.max()))**1.63
    wind=np.tanh(.047*lateral+.51*curl)
    s=np.clip((f-first+margin)/(2.*margin),0.,1.)
    e=np.clip((last+margin-f)/(2.*margin),0.,1.)
    amp=np.sin(s*pi*.5)*np.sin(e*pi*.5)
    mid=rustle(t,rng,44.*pitch,152.*pitch,9.)
    gust=power*(mid+.438*rustle(t,rng,169.*pitch,423.*pitch,41.))
    channels=[]
    for side in [-1.,1.]:
        pump=.66+side*wind*.41
        hiss=rustle(t,rng,423.*pitch,964.*pitch,33.)*.392
        high=rustle(t,rng,952.*pitch,3814.*pitch,127.)
        z=rustle(t,rng,137.*pitch,354.*pitch,14.)
        sound=gust+power*(hiss+z*.527+high*(.133+.281*np.abs(curl)))*pump
        channels.append(sound*amp)
    room.put(first-margin,edge(np.stack(channels,1),.18,.18),db,0.,.127,label='air on the lens')


def updraft(room):
    rng=room.rng
    for n,db,pitch in ((40,-35.81,.931),(41,-33.742,1.007),(42,-32.79,.819),(43,-31.84,1.021)):
        turning(room,n,db,pitch)
    # Use the measured velocity peaks of the actual fins, counterpointing
    # a few vigorous downstrokes against the short bow strokes of the orchestra.
    for n,tag,at,span,pitch,db in [
        (40,'atlas_port',3579.,44.31,.381,-34.8),(40,'atlas_port',3636.,37.8,.422,-36.937),
        (40,'purl_tail',3596.,17.532,1.212,-40.19),
        (41,'purl_tail',3671.,16.833,1.247,-35.76),
        (41,'atlas_port',3694.,39.913,.384,-33.87),(41,'atlas_port',3752.,48.7,.407,-35.4),
        (42,'atlas_tail',3858.,56.17,.36,-36.52),(42,'atlas_port',3904.,47.3,.473,-35.13),
        (43,'purl_port',3960.,16.611,1.327,-32.94),(43,'purl_tail',3975.,19.632,1.126,-35.3),
        (43,'atlas_starboard',3971.,46.376,.447,-30.69),
        (43,'atlas_port',4050.,39.973,.386,-31.74),(43,'purl_tail',4095.,20.611,.824,-35.9)]:
        stroke(room,n,tag,at,span,pitch,db)
    for n,tag,f,span,db,pitch in [
        (40,'atlas',3582.,67.,-32.774,.742),(41,'atlas',3697.,74.,-34.3,.634),
        (43,'atlas',3931.,43.,-28.61,.612),(43,'purl_port',3937.,29.,-33.34,1.31),
        (43,'atlas_port',3982.,38.,-34.42,.61),(43,'purl_tail',4038.,43.,-33.07,1.238)]:
        path=attached(n,tag)
        at=f-.49*span
        sweep=rush(rng,span/FPS,pitch,.513,.146)
        path.put(room,at,sweep,db,'slipstream',.265,focus=f,depth=1.261,spread=1.28)
    # Each ribbon has a different centre frequency. Auroral harmonics catch
    # the ends of the mother and calf's descending lines as they change places.
    for key,at,pan in [('G5',3785.,-.43),('C5',3824.,.481),
                      ('Ab5',3844.,-.688),('F5',3888.,.394),
                      ('Eb5',3934.,.714),('G5',3974.,-.781),
                      ('Ab5',4006.,-.394),('C6',4044.,.534)]:
        t=timebase(2.861)
        u=t/t[-1]
        amp=np.sin(pi*u)**1.419
        tonic=freq(note(key))
        gliss=tonic*(.985+.0161*np.sin(pi*u)+.0039*np.sin(27.*u))
        theta=TAU*np.cumsum(gliss)/SR
        song=np.sin(theta)+.367*np.sin(theta*2.014)+.168*np.sin(theta*4.003)
        song+=.516*rustle(t,rng,tonic*1.89,tonic*2.18,57.)
        y=[(0.,pan),(.61,pan*.738),(1.,-.394*pan)]
        room.put(at-11.61,edge(song*amp,.196,.53),-43.9,y,.532,label='light curtain')
    # The calf turns back to Pip. Let the last of the gilt wake overtake the camera.
    for at,key,p,db in [(3698.,'Bb6',.53,-45.6),(3790.,'G6',-.428,-43.76),
                       (3846.,'Eb6',-.23,-44.39),(3905.,'Bb5',.724,-42.5),
                       (3940.,'C6',.394,-41.29),(3981.,'G5',-.611,-40.73),
                       (4018.,'F5',-.424,-43.68),(4076.,'Eb6',.381,-43.37)]:
        dew(room,at,freq(note(key)),p,db,8,21.41,.312)
