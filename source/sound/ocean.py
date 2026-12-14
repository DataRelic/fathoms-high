"""The texture of the tide. Small flexible glass fins cut through tumbling brine.
Let the motion belong to the air but the sound to water.
"""
from room import *
from field import attached,route,project
from rushes import rush,dew,glint
from droplets import drop,school,pop
from cues import events
from gestures import FALTER,FLARE_DELAY


def froth(rng,duration,amount=1.,pitch=1.,rise=.117):
    """Two scales of bubbles, the big, dark ones inside the wave and a second
    much finer layer that breaks as the water disperses. Each has its own clock.
    """
    t=timebase(duration)
    air=rustle(t,rng,1050.*pitch,7510.*pitch,155.,order=3)
    depth=rustle(t,rng,183.*pitch,823.*pitch,57.)
    mass=rustle(t,rng,max(31.,66.*pitch),207.*pitch,22.)
    u=t/duration
    surf=(depth*.623+mass)*np.exp(-u*4.3)
    surf+=air*.53*np.exp(-u*3.6)*(.27+.93*np.sin(pi*u))
    # A water skin breaks into short-lived, tuned resonators. Use a closed
    # phase integral to keep sample-sized chirps clean up to the highest hiss.
    n=int(amount*duration*1164)
    birth=rng.beta(1.116,3.817,n)
    for when,hz,size in zip(birth,rng.normal(0.,.834,n),rng.lognormal(-.43,.63,n)):
        scale=np.clip(2.**(hz+when*1.96),.212,6.3)
        f=min(7315.,pitch*831.*scale)
        decay=.0138/(.39+.73*scale)
        i=frames(duration*when)
        j=min(len(t)-i,frames(decay*4.31))
        x=t[:j]
        nudge=.41*decay
        phase=TAU*f*(x-.38*nudge*(-np.expm1(-x/nudge)))
        hit=np.exp(-x/decay)*np.minimum(1.,x*1430.)*np.sin(phase)
        surf[i:i+j]+=hit*(size*.381/(.458+.648*scale))*(1.-when)
    return edge(surf,rise,.147*duration)


def keel(rng,duration,pitch=1.,chime=.291):
    """One flipper. A low pressure pulse, a glassy leading edge and a short
    turbulent tail dragged out to a fan. The shell tone falls as the tip flexes.
    """
    t=timebase(duration)
    u=t/duration
    sweep=np.exp(-((u-.426)*5.27)**2)
    chamber=rustle(t,rng,max(26.,83.*pitch),331.*pitch)*.88
    air=rustle(t,rng,414.*pitch,1735.*pitch,52.)*.536
    wet=rustle(t,rng,1621.*pitch,6802.*pitch,117.)
    gel=rustle(t,rng,201.*pitch,453.*pitch,31.,order=3)
    a=TAU*pitch*239.*duration*(.924*u+.061*np.tanh((u-.37)*6.73))
    root=chime*(np.sin(a)+.48*np.sin(2.083*a+.132)+.212*np.sin(3.47*a))
    crest=(air+chamber+root)*sweep
    crest+=wet*.21*np.exp(-((u-.486)*6.87)**2)
    crest+=gel*.61*np.exp(-((u-.597)*4.68)**2)
    return edge(crest,.127*duration,.194*duration)


def stroke(room,shot,tag,at,span,pitch,level):
    path=attached(shot,tag)
    x=keel(room.rng,span/FPS,pitch)
    path.put(room,at-span*.437,x,level,tag.replace('_',' '),.247,focus=at,depth=.791)


def dive(room):
    rng=room.rng
    # Three submerged exhalations. The rising harp meets the brightest overtones.
    bank=project(9,np.broadcast_to([12.81,-1.293,-3.93],route(9)['eye'].shape))
    for i,(at,base,db,detail,count) in enumerate(((681.,392.,-37.37,732.,8),
                  (705.,309.,-35.17,871.,13),(730.,269.,-33.47,1031.,21))):
        pan=np.interp(at,bank.frame,bank.pan)
        bank.put(room,at-1.913,drop(rng,base,.125,.537,.831),db,'underneath',.52)
        room.put(at-3.81,froth(rng,1.051,.332,.628,.321),db-5.19,pan,.294,label='well')
        school(room,at+.88,17.83,pan,.251+.106*i,count,detail,db-6.2)
        for j in range(3):
            room.put(at+2.521+4.773*j,drop(rng,detail*(1.+.34*j),.054,.54),
                     db-6.72-j*1.481,pan+rng.uniform(-.22,.13),.398,label='spheres')
    # Accelerate under the veil, open in stereo, fall away on the sunlit side.
    t=timebase(2.761)
    f=t*FPS+711.
    energy=env(f,[(711,0.),(730,.139),(745,.583),(752,1.),(762,.392),(777,0.)])
    x=rustle(t,rng,44.,152.)+.48*rustle(t,rng,177.,463.,33.)
    hz=env(f,[(711,31.),(738,45.),(752,82.),(756,69.),(778,54.)])
    x+=.873*np.sin(TAU*np.cumsum(hz)/SR)
    room.put(711.,edge(x*energy,.35,.451),-30.61,.034,.211,label='below the swell')
    room.put(751.38,pop(rng,.538,.703),-34.62,-.062,.374,label='surface')
    for sign in [-1,1]:
        pan=[(0.,-.074),(.27,.49*sign),(.881,.781*sign),(1.,.641*sign)]
        room.put(749.64+sign*.431,froth(rng,2.523,1.43,1.113+.153*sign,.172),
                 -31.11,pan,.338,label='white water')
        school(room,753.241,25.728,.386*sign,.471,31,1280.,-42.17,.783)
        dew(room,755.83,freq(note('Bb5')),.213*sign,-43.76,10,19.31,.537)
    stroke(room,10,'purl_tail',766.,24.321,.787,-35.84)
    stroke(room,10,'purl_port',786.,13.856,1.39,-39.6)
    stroke(room,10,'purl_tail',802.,17.741,1.034,-35.26)
    stroke(room,10,'purl_port',817.,13.41,1.168,-38.17)
    # The last three drips are thrown from the tail, in perspective.
    tip=attached(10,'purl_tail')
    for i,(at,hz) in enumerate(((774.6,873.),(782.2,1176.),(791.32,1397.),(809.51,1568.))):
        tip.put(room,at,drop(rng,hz,.066,.307),-39.71-1.106*i,'flung from tail',.43)


def playing(room):
    rng=room.rng
    for n,tag,at,span,pitch,db in [
        (11,'tail',850.,17.77,.917,-40.92),(11,'port',868.,15.3,1.207,-37.64),
        (13,'tail',987.,18.71,.872,-36.76),(13,'port',1010.,15.04,1.08,-35.67),
        (14,'tail',1075.,20.2,.911,-34.87),(14,'port',1091.,15.7,1.36,-35.61),
        (14,'tail',1120.,21.8,.864,-35.41),(14,'port',1126.,17.24,1.317,-35.36),
        (14,'starboard',1152.,15.34,1.217,-38.51),
        (18,'tail',1467.,27.6,.756,-44.17),(19,'starboard',1563.,21.72,.787,-43.23),
        (27,'port',2309.,21.11,.878,-30.14),(27,'starboard',2313.,23.121,1.112,-33.81),
        (27,'tail',2316.,16.78,.753,-31.24)]:
        stroke(room,n,'purl_'+tag,at,span,pitch,db)
    for at,pitch,pan,db,count in [
        (833.,'C6',.187,-45.43,7),(991.3,'Bb5',.54,-45.37,5),
        (1077.,'Bb5',.411,-43.23,9),(1119.,'G5',.513,-42.17,9),
        (2314.51,'G5',-.279,-45.38,8)]:
        dew(room,at,freq(note(pitch)),pan,db,count,15.31,.346)


def enamel(rng,hz,length=.434,damping=1.):
    """A tiny glass compass set in brass, the first two modes slightly split."""
    t=timebase(length*2.87)
    metal=rustle(t,rng,997.,8630.)
    note=.165*metal*np.exp(-t/.0083)
    for mode,weight,decay in ((1.,.789,1.),(1.00273,.427,1.236),(2.017,.233,.426),
                             (2.733,.114,.574),(4.371,.084,.275),(5.114,.019,.167)):
        note+=ring(t,hz*mode,length*decay*.438/damping,weight,rng.uniform(-.614,.76))
    case=ring(t,417.,.017,.26)+ring(t,757.,.006,.167)
    return edge(note+case,.0011,.044)


def rolling(room,at,dur,key,db):
    """Low bow pressure, then a slow shudder in the upper octaves. Carry the
    missing fundamentals on a second and third harmonic for small speakers.
    """
    rng=room.rng
    t=timebase(dur)
    u=t/dur
    tone=freq(note(key))
    h=tone*(1.-.276*np.exp(-17.*u)+.006*np.sin(u*13.9))
    a=TAU*np.cumsum(h)/SR
    bend=np.sin(a+.21*np.sin(2.*a))+.516*np.sin(2.001*a-.514)+.296*np.sin(3.002*a)
    pressure=rustle(t,rng,31.,117.)
    pressure+=.623*rustle(t,rng,123.,349.,21.)
    rasp=rustle(t,rng,280.,771.,37.)
    amp=np.sin(pi*u)**1.317*np.exp(-2.113*u)
    room.put(at,edge((bend+.514*pressure)*amp,.168,.237),db,.034,.314,label='rolling in the deep')
    for side in [-1,1]:
        wire=rustle(t,rng,6.23*tone,6.71*tone)*.63
        wire+=.23*rustle(t,rng,9.813*tone,12.37*tone)+.281*rasp
        wire+=.413*np.sin(a*7.003+.7*np.sin(2.931*a)+1.7*side)
        swell=env(u,[(0.,0.),(.18,.33),(.48,1.),(.61,.412),(.93,.073),(1.,0.)])
        room.put(at+.76*side,edge(wire*swell,.137,.33),db-13.7,.562*side,.415,label='singing glass')


def hailing(room):
    rng=room.rng
    for i,n in enumerate(events('asking alone')):
        thin=rush(rng,1.692+i*.056,1.247+.241*(i%3),.413,.082)
        level=-40.81 if i<3 else -45.72
        room.put(n.start-1.813,thin,level,.081+i*.046,.253,label='where are you')
        dew(room,n.start+1.31,freq(n.pitch+12),.211,level-6.11,4,13.57,.219)
    for j,f in enumerate(FALTER):
        notes=('C6','Ab6','G6') if j<2 else ('Bb5','G6','F6')
        for i,key in enumerate(notes):
            db=(-43.62,-46.8,-54.81)[j]-1.72*i
            pan=((-1.)**j)*(.228-.193*i)
            room.put(f+i*FLARE_DELAY,enamel(rng,freq(note(key)),.357),db,pan,.447,
                     label='three of four')
        # A small metal click, no open resonance.
        mute=band(hinge(rng,.661),157.,3217.)
        room.put(f+3*FLARE_DELAY,mute,(-48.14,-48.91,-62.26)[j],.044,.142,label='vacant')
    # The deep answer. The light catches, its circular wave front travels up
    # the lens, and two smaller echoes follow. The eyelid rises on the next root.
    rolling(room,3022.34,3.461,'Eb2',-29.94)
    room.put(3036.413,enamel(rng,freq(note('Eb5')),1.531),-34.14,.016,.691,label='fourth')
    for j,at in enumerate((3037.,3043.,3053.)):
        freq0=freq(note(('Eb6','Bb6','Eb7')[j]))
        dew(room,at,freq0,.026,-39.42-j*2.113,13-j*3,15.74,.737)
        for sign in [-1,1]:
            pan=[(0.,.063),(.34,.51*sign),(1.,.93*sign)]
            room.put(at-.376,rush(rng,1.134,.886+.37*j,.417,.104),
                     -38.11-j*3.247,pan,.39,label='ripples of light')
    stroke(room,33,'purl_port',3109.,16.846,.94,-37.36)
    rolling(room,3144.73,2.193,'Bb1',-30.17)
    t=timebase(1.77)
    film=rustle(t,rng,314.,703.,47.)+.426*rustle(t,rng,815.,2737.,97.)
    film*=np.sin(pi*t/1.77)**2.47
    room.put(3140.829,edge(film,.28,.26),-38.51,-.043,.288,label='inner light')
    dew(room,3157.11,freq(note('G5')),.026,-43.64,9,23.332,.31)
    # A glistening surface comes to within centimetres of the lens. Let its
    # upper band dissolve into high wind as the scale of the scene sinks in.
    for side in [-1,1]:
        at=3238.63+side*2.16
        room.put(at,rush(rng,3.683,.584+side*.096,.43,.069),
                 -34.08,side*.461,.421,label='pull back')
        room.put(at+18.,froth(rng,2.918,.43,.476,.762),-40.42,side*.727,.294,
                 label='spray below the clouds')
    stroke(room,37,'purl_port',3393.,15.37,.923,-36.81)
    stroke(room,38,'purl_tail',3413.,26.53,.813,-33.46)
    dew(room,3407.,freq(note('Bb5')),.362,-42.71,11,21.02,.53)
