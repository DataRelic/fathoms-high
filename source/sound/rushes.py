"""The flight of sound. Pick up a ring first from within the bell, and eventually
from inside the ring. In between, the lamplighter's note winds itself into a chord.
"""
from room import *
from field import route,attached,project,close,length,scalar,velocity
from cues import events
from mechanics import register_open


def rush(rng,dur,ratio=1.,roll=.47,reeds=.193):
    """Air moves over the microphone. Separate the broad pressure wave, the
    sharper stream of dust on its crest and a bowed metallic edge.
    """
    t=timebase(dur)
    u=t/dur
    low=rustle(t,rng,max(25.,61.*ratio),247*ratio,22.)
    middle=rustle(t,rng,245*ratio,1047*ratio,41.)
    white=rustle(t,rng,962*ratio,min(15200.,5330*ratio),127.)
    x=low*np.exp(-((u-roll+.081)*4.766)**2)
    x+=middle*.637*np.exp(-((u-roll)*6.151)**2)
    x+=white*.374*np.exp(-((u-roll-.042)*8.241)**2)
    phi=.723*u+.137*np.tanh((u-roll)*5.4)
    x+=reeds*np.sin(TAU*426.*ratio*dur*phi)*np.exp(-((u-roll)*4.15)**2)
    return edge(x,.141*dur,.197*dur)


def glint(rng,hz,decay=.22,glide=.011):
    t=timebase(max(.17,decay*4.74))
    roll=t/decay
    winding=-np.expm1(-roll*4.1)*glide*decay*.244
    a=(t-winding)*TAU*hz
    soft=np.sin(a)+.157*np.sin(2.019*a+.418)+.077*np.sin(3.47*a)
    soft+=.487*np.cos(a*1.00131+.843)
    dust=rustle(t,rng,1076,7497,217.)
    flare=(soft+.23*dust)*np.exp(-roll*1.82)
    return edge(flare,.0032,.034)


def dew(room,frame,hz,pan,level,shards=5,trail=8.6,space=.28):
    """Tuned fine spray. Use a few glistening octaves and a fifth above the call."""
    rng=room.rng
    for i in range(shards):
        root=hz*2**(float(rng.choice((0.,.58333,1.,1.,1.58333,2.))))
        while root>4800:
            root*=.5
        size=rng.uniform(.113,.412)
        dt=rng.uniform()**1.7
        drift=np.clip(pan+space*rng.uniform(-1.,1.),-.92,.92)
        p=root*rng.uniform(.997,1.004)
        signal=glint(rng,p,size,rng.uniform(-.027,.052))
        room.put(frame+trail*dt,signal,level+rng.uniform(-3.8,-.47)-4.06*dt,drift,.483,label='shard')


def halo(shot,name):
    """The point on the moving circle closest to the listener. Use the world
    matrix of the keyed crest, including expanding radius and launch direction.
    """
    record=route(shot)
    crest=record[name]
    center=crest[:,:3]
    axis=crest[:,3:6]
    to_cam=record['eye']-center
    flat=to_cam-axis*scalar(axis,to_cam)[:,None]
    unit=flat/np.maximum(.00001,length(flat))[:,None]
    nearest=center+unit*crest[:,6,None]
    return project(shot,nearest)


def signals(room):
    rng=room.rng
    for shot,tag,prefix,span,volume in ((6,'watch','signal',56.,-35.3),
                   (25,'stops','bell',35.,-43.2),(27,'stops','bell',35.,-40.6),
                   (28,'beacon','chorus',23.1,-33.64)):
        record=route(shot)
        for j,cue in enumerate(events(tag)):
            key=prefix+'_'+str(j+int(shot==6))
            if key not in record:
                continue
            path=halo(shot,key)
            valid=(path.frame>=cue.start+.5)&(path.frame<cue.start+span*.963)
            if not np.any(valid):
                continue
            k=np.where(valid)[0][path.distance[valid].argmin()]
            when=path.frame[k]
            reach=path.distance[k]
            # The first pass is expansive. The last ten are short and close.
            secs=(.691 if shot==28 else 1.216)*rng.uniform(.862,1.126)
            speed=(1.11 if shot!=6 else .793)*rng.uniform(.817,1.074)
            signal=rush(rng,secs,speed,reeds=.056)
            db=volume-np.clip(2.47*np.log2(max(.49,reach)/4.7),-3.1,7.26)
            path.put(room,when-.455*secs*FPS,signal,db,'passing ring',.356,
                     focus=when,spread=.842)
            pan=path.pan[k]
            if shot!=25 and (j%3==0 or shot==6):
                dew(room,when-1.,freq(cue.pitch+12),pan,db-9.06,4,7.,.491)
    # First pulse out of the weather vane. The jets move round the lantern
    # as each new pipe opens.
    for i in range(16):
        start=register_open(i)
        src=attached(25,'jet_'+str(i+1))
        hz=freq((63,68,72,75)[i%4])
        tone=.97+.091*sin(i*2.42)
        src.put(room,start-.384,rush(rng,1.493,tone,.338,.127),-43.12+.74*cos(i*1.773),
                'bank of bells',.371)
        p=np.interp(start+18.,src.frame,src.pan)
        dew(room,start+6.,hz*2.,p,-50.6,4,19.71,.183)


def racing(room):
    rng=room.rng
    # All four bodies have slightly different fine structure. Keep each voice
    # continuous at the edit. The camera track matches there too.
    for j,tag in enumerate(('call','treble','bass','high')):
        a=attached(27,tag)
        b=attached(28,tag)
        route0=type(a)(*[np.concatenate([getattr(a,key),getattr(b,key)])
                         for key in ('frame','position','distance','pan','facing')])
        first=2235.
        t=timebase((2547-first)/FPS)
        f=first+t*FPS
        speed=np.interp(f,route0.frame,route0.speed)
        power=env(f,[(2235.,0.),(2243.,1.),(2275.,.233),(2310.,.45),(2358.,.934),
                     (2410.,.563),(2450.,.74),(2481.,.88),(2511.,1.035),(2535.,.197),(2546.,0.)])
        pitch=1.+.106*j
        source=rustle(t,rng,86*pitch,591*pitch,29.)*.462
        source+=rustle(t,rng,528*pitch,1919*pitch,94.)*.284
        source+=rustle(t,rng,2031*pitch,7279*pitch,173.)*.182
        curl=np.sin(.114*(f-2238)+j*TAU/3.+.603*np.sin(f*.0419))
        focus=1.+.427*curl+.167*np.sin(f*.397)
        size=source*power*focus*np.sqrt(np.clip(speed,2.,31.)/17.)
        route0.put(room,first,edge(size,.033,.31),-34.37 if not j else -39.73,
                   'the long note',.157,depth=.483,spread=1.261)
        for i in range(9):
            q=2241.+32.412*i+rng.uniform(-1.,9.)
            if q<2310. or q>2491.:
                continue
            at=round(q-route0.frame[0])
            tone=(60,67,72,79)[j]
            dew(room,q,freq(tone+12),route0.pan[at],-48.61,4,14.,.42)
    # The bridge behaves as a reflecting chamber. A blunt leading edge, a
    # brief overhead shadow and a much narrower rushing sound out the far side.
    for i,path in close(28,'viaduct',3,maximum=18.):
        closest=path.closest
        width=1.68 if path.distance.min()<4 else 1.211
        db=-24.57-4.*np.log2(path.distance.min()/3.43)
        for sign in [-1,1]:
            at=closest-.5*width*FPS+sign*1.65
            air=rush(rng,width,.614 if sign<0 else 1.037,.51,.146)
            x=path.samples(at,air,focus=closest,depth=1.167,spread=.443)
            room.put(at,x,db-3.51,sign*.53,.318,label='viaduct')
            room.put(at+1.771,band(x,151.,1826.),db-12.,-sign*.361,.191,label='stone')
    dew(room,2239.,831.,-.316,-41.17,18,28.7,.611)
    dew(room,2499.,1046.,.082,-39.8,18,21.4,.744)
    h=timebase(1.141)
    final=rustle(h,rng,76,316)+.236*rustle(h,rng,517,2627)
    final*=np.sin(pi*h/1.141)**1.77
    room.put(2519.,edge(final,.101,.267),-31.24,.013,.126,label='the edge of the world')
