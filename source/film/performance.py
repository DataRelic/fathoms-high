"""Blocking and performance. Feet can be planted independently of the centre of mass."""
from timing import *
from mechanics import pressure,rotor,register_open,stop_depth
from footwork import STEPS
from gestures import FALTER,FLARE_DELAY
from mathutils import Matrix
from instruments import KEYS, STOP
from types import SimpleNamespace



def pedal_notes(f):
    # A three-note call. Left, right, left. The answering descent uses the middle key.
    result=[0.]*5
    for tag in ('watch','goodnight'):
        for i,n in zip([1,3,2],events(tag)):
            result[i]=max(result[i],n.env(f,2.15,3.59,.912))
    for j,n in enumerate(events('stops')):
        i=STEPS[j][1]
        result[i]=max(result[i],n.env(f,1.403,2.8,.738))
    return result


def organ_state(f):
    extent=[]
    for i in range(16):
        t=register_open(i)-49.7
        phase=t-1998.5
        step=smooth(t,t+49.7,f)
        step+=.069*land(f,t+49.7,24.,17.)
        extent.append(step*smooth(2594.+phase,2515.+phase,f))
    hot=sing(f,'stops beacon',1.5,4.18,.91)
    plays=[hot*.224]*len(CHANNELS)
    for e in events('hp stops beacon'):
        if e.start<frame(45)-.1 or e.start>frame(65) or not e.start-2.26<=f<=e.start+e.length+8.4:
            continue
        voice=e.tag in ('stops','beacon')
        j=bell_index(e.pitch)
        level=e.env(f,2.16,8.,.692 if voice else .32)
        plays[j]=max(plays[j],level*(1. if voice else .737))
        if voice:
            for harmonic in (7,12):
                c=bell_index(e.pitch+harmonic)
                plays[c]=max(plays[c],level*.62)
    call=max(sing(f,'watch goodnight',1.63,5.5,.63),hot*.62)
    swivel=.143*sin(f*.076)*smooth(1970.,2047.,f)*smooth(2546.,2504.,f)
    return extent,plays,call,swivel


def machine(tower,f):
    t=f/24.
    a=rotor(f)
    key(tower.lens,f,rotation_euler=(0,0,a))
    force=sing(f,'pipe mother',1.5,9.,.431)
    k=3.06+.42*sin(t*6.41)+.31*sin(t*9.603)+2.11*force
    key(tower.fire,f,default_value=k)
    key(tower.bulb.data,f,energy=240.+21.*k+65.*sin(a*2+.41))
    tower.gauge.pose(f,*pressure(f))
    tower.manual.state(f,pedal_notes(f),stop_depth(f))
    if tower.organ:
        tower.organ.pose(f,*organ_state(f))
    tower.wind(f,t)


def rotate(pt,a):
    x,y,z=pt
    return V((cos(a)*x-sin(a)*y,sin(a)*x+cos(a)*y,z))


def planted(steps,f):
    """Each record contains touchdown frame, world XYZ of sole, heading, and lift.
    A foot stays planted until the next stride begins. Its toe rolls on landing."""
    when,x,y,z,yaw,high=steps[0][:6]
    prev=V((x,y,z))
    for step in steps[1:]:
        hit,x,y,z,angle,lift=step[:6]
        swing=step[6] if len(step)>6 else min(12,hit-when-2.)
        if f<hit:
            point=V((x,y,z))
            t=linear(hit-swing,hit,f)
            u=smooth(.008,.976,t)
            dy=sin(pi*t)
            delta=point-prev
            height=lift*dy*(1.0+.1*sin(tau*t))
            theta=yaw+(angle-yaw)*u
            rise=dy*(.277-.539*t)
            return (prev+u*delta+V((0,0,height)),theta,rise)
        when=hit
        prev=V((x,y,z))
        yaw=angle
    return (prev,yaw,0.)


def cushion(f,left,right):
    """Compress the sewn upper just after contact, then spring back off the welt."""
    weights={}
    for side,chart in ((-1,left),(1,right)):
        amount=0.
        for hit,_,_,_,_,height,*_ in chart[1:]:
            if -.5<=f-hit<8.:
                amount+=(.399+height*3.62)*(thump(f,hit+1.25,1.75,3.82)
                         -.161*thump(f,hit+5.5,2.45,2.5))
        weights[side]=amount
    return weights


def footing(k,side,f,origin,yaw,place,load):
    thickness=1.-.134*load
    if place is None:
        co=(.187*side,-.014,.072*thickness)
        angle=.136*side
        toe=0.
    else:
        v,a,toe=place
        co=rotate(V(v)-V(origin),-yaw)+V((0,0,.072*thickness))
        angle=a-yaw
    state(k.feet[side],f,location=co,rotation_euler=(toe,0,angle),
          scale=(1.+.046*load,1.+.016*load,thickness))


def clearance(k,lean,breathe,hip):
    """Support the weight on the feet. Keep the spun felt just clear of each swinging toe.
    A smooth maximum over toe pads prevents bumps when support transfers between feet.
    """
    down=Euler(lean).to_matrix()
    centre=V(hip)
    needs=[]
    for sign in (-1,1):
        foot=k.feet[sign]
        rotation=foot.rotation_euler.to_matrix()@Matrix.Diagonal(foot.scale)
        for i in (-1,0,1):
            for dy in (-.076,.022):
                pad=V((.099*i+dy*(-.32*i),-.172+.023*abs(i)+dy,.063))
                point=foot.location+rotation@pad
                local=down.transposed()@(point-centre)
                dist=(local.x/.511)**2+(local.y/.497)**2
                if dist<1.:
                    surface=-.553*breathe*sqrt(1.-dist)
                    needs.append(local.z-surface)
    lift=max(needs+[0.])
    # Soft positive part, 11 mm tolerance for compression of wool.
    return (.5*(sqrt(lift*lift+.0002)+lift)-.007071)


def bird(k,f,mark,heading,head=ZERO,eyes=1.,look=(0.,0.),worry=.134,lift=.08,beak=0.,lean=ZERO,
         bounce=0.,stretch=0.,sway=0.,left=(0.,.079,0.),right=(0.,-.078,0.),
         cap=ZERO,fluff=ZERO,steps=None,cap_shift=ZERO,breath=1.,gaze_drift=1.,loads=None):
    """Positive head pitch looks down. Positive heading turns the bill towards screen right."""
    tt=(f or 0)/FPS
    b=breath*(.0144*sin(4.024*tt)+.0045*sin(8.238*tt))
    breathe=1.+b*.24+stretch
    mass=(sway,-.041*lean[0],.644+b+bounce+.312*stretch)
    state(k.root,f,location=mark,rotation_euler=(0.,0.,heading))
    state(k.body,f,location=mass,rotation_euler=lean,scale=(1./sqrt(breathe),1./sqrt(breathe),breathe))
    dip,tilt,turn=head
    state(k.head,f,location=(0.,-.04,.581-.154*stretch),
          rotation_euler=(dip-.51*b,tilt+.39*b,turn+.41*b))
    for s,rot in ((-1,left),(1,right)):
        x,y,z=rot
        state(k.arms[s],f,rotation_euler=(x+.32*b,y-s*.79*b,z))
        footing(k,s,f,mark,heading,steps[s] if steps is not None else None,loads[s] if loads else 0.)
    if steps:
        correction=clearance(k,lean,breathe,mass)
        state(k.body,f,location=V(mass)+V((0.,0.,correction)))
    wobble=sin(tt*3.717)*.039+sin(tt*7.673)*.031
    state(k.hat,f,location=V((0.,0.,.35))+V(cap_shift),rotation_euler=V((-.105,-.115,-.27))+V(cap))
    state(k.pom,f,rotation_euler=V((wobble,-.88*wobble-.35*tilt,wobble*.31))+V(fluff))
    glance=(look[0]+gaze_drift*.076*sin(tt*3.99),look[1]+gaze_drift*.052*sin(tt*5.467))
    k.expression(eyes,glance,worry,lift,beak,frame=f)
    m=transform(k.head)
    return SimpleNamespace(nose=m@V((0,-.928,-.176)),eye=m@V((-.29,-.487,.046)),
        face=m@V((0,-.314,0)),pin=transform(k.pin)@V((0.,-.0436,0.)),
        pom=transform(k.pom)@V((-.04,.006,.073)))


def reach(k,f,side,point,weight,shrug=ZERO):
    """Lock a primary to a contact point. Slide the soft shoulder when the arm rises."""
    arm=k.arms[side]
    shoulder=V((.383*side,-.029,.231))+weight*V(shrug)
    goal=transform(k.body).inverted()@V(point)-shoulder
    primary=V((.097*side,.11,-.618))
    current=arm.rotation_euler.copy()
    bend=(current.to_matrix()@primary).rotation_difference(goal)
    extension=goal.length/primary.length
    orientation=(bend@current.to_quaternion()).to_euler('XYZ',current)
    rot=tuple(a+(b-a)*weight for a,b in zip(current,orientation))
    state(arm,f,location=shoulder,rotation_euler=rot,scale=(1.,1.,1.+weight*(extension-1.)))


def music_marks(w,f,chime):
    # Three notes, an empty setting, and the first low E-flat that completes the call.
    for i,mat in enumerate(w.song):
        intensity=2.9+chime*5.
        if w.adult:
            intensity+=8.*sing(f,'mother last',3.,12.,.51,mode=i)
            if i==3:
                intensity+=12.82*sing(f,'answer',1.,9.,.29)
        elif i==3:
            intensity=(.021+smooth(3024,3039,f)*(6.68+chime*5.86)
                         +18.67*thump(f,3037,9.,44.)+19.6*thump(f,4291,17.,31.))
        else:
            for tag in ('greeting','chuckle','asking','alone','listen','jump','flight','nuzzle'):
                for j,note in enumerate(events(tag)):
                    if i==j%3:
                        intensity+=22.*note.env(f,1.6,12.,.59)
            for start in FALTER:
                intensity+=16.9*thump(f,start+FLARE_DELAY*i,2.,12.)
        key(mat.node_tree.nodes['Light'].inputs['Strength'],f,default_value=intensity)


def swim(w,f,pos,rot=ZERO,size=.923,phase=None,push=.828,bank=0.,spread=.21,twist=0.,
         eyes=1.,look=(-.66,0.),chime=None,offset=ZERO,steering=None,stroke=None):
    """Place a swimmer by the very end of its rostrum, keeping articulated motion behind."""
    if phase is None:
        phase=f*(.043 if w.adult else .096)
    if chime is None:
        chime=.146+.083*sin(phase*.71)+.764*sing(f,'mother' if w.adult else 'child',2.,8.,.44)
    state(w.root,f,location=pos,rotation_euler=rot,scale=(size,)*3)
    state(w.floating,f,location=offset)
    w.pose(phase,push,bank,spread,twist,eyes,look,chime,f,steering,stroke)
    music_marks(w,f,chime)
    m=transform(w.floating)
    xeye=.685 if w.adult else .53
    eye=w.surface(xeye,.073 if w.adult else .1,.024)
    star=w.surface(1.165 if w.adult else 1.19,.684 if w.adult else .664,.018)
    return SimpleNamespace(nose=m@V((0.,0.,float(w.profile[0][-1]))),eye=m@V(eye),
                           star=m@V(star),spout=m@V(w.spout_point),mat=m)
