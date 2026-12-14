"""The evening post. The ranks trail the leader by distance along the route.
Each departure uses a separate pass through the same air, so the fan can peel
away from the head as the camera turns to look back towards Whistler's Reach.
"""
from performance import *
from airmail import Letter
from footwork import PIVOT


ROUTE=Track((6480,-68.13,-4.11,12.),(6541,-55.731,-1.42,8.66),
            (6580,-48.131,.86,4.077),(6595,-44.781,2.083,4.757),
            (6610,-41.313,2.847,4.396),(6628,-35.74,1.07,2.442),
            (6647,-26.457,-3.04,1.739),(6666,-16.22,-5.618,2.451),
            (6682,-7.74,-6.842,2.834),(6694,-1.175,-5.958,2.367),
            (6705,4.221,-5.798,3.212),(6718,10.567,-7.81,7.751),
            (6730,15.111,-13.324,15.113),(6739,19.421,-22.546,24.713),
            (6746,20.958,-26.92,27.035),(6754,21.151,-27.333,27.366),free=True)
TIMES=np.arange(6480.,6754.1,.25)
METRES=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(np.array([ROUTE(f) for f in TIMES]),axis=0),axis=1))]


def where(f,lag,spread,altitude,phase):
    u=np.interp(np.interp(f,TIMES,METRES)-lag,METRES,TIMES) if lag else f
    p=V(ROUTE(u))
    dp=V(ROUTE(u+.25))-V(ROUTE(u-.25))
    axis=V((-dp.y,dp.x,0.)).normalized()
    ease=smooth(6708.,6672.,u)
    # The organ projects into the low air on the west side of the lantern.
    # On this stretch the ranks draw in and keep south of the instrument.
    lateral=spread*(1.-.721*pulse(u,6651.,6678.,6698.,6714.))
    p+=axis*(lateral+.162*sin(phase+u*.092)*min(1.,lag))
    p.z+=altitude+min(1.,lag)*(.09*cos(.132*f+phase)+.12*ease)
    return p


def updraft(f,row,file,side,phase):
    """Pitch over in the rising stream. The rows fork on either side of a
    space for the leading seal, and flatten into the turn in sequence."""
    yaw=act(f,(6702,-.474),(6718,-.735),(6734,-.989),(6751,-1.228))
    pitch=act(f,(6704,.411),(6723,.719),(6749,.697))
    drift=V((cos(pitch)*cos(yaw),cos(pitch)*sin(yaw),sin(pitch)))
    across=V((-sin(yaw),cos(yaw),0.))
    up=drift.cross(across)
    gap=.717+1.07*row+.117*side+.246*file
    arc=phase+.113*f+.539*row
    offset=side*((.562+.483*row)-1.212*file)+.039*sin(arc)
    altitude=(.125+.163*row)*cos(1.671*row+file*2.154+.486*side)
    height=altitude+.039*sin(arc+.4)+.05*side
    return V(ROUTE(f))-drift*gap+across*offset+up*height


def guide(t,lag=0.,spread=0.,altitude=0.,phase=0.,rank=None):
    p=where(t,lag,spread,altitude,phase)
    if not rank:
        return p
    row,file,side=rank
    k=smooth(6699.+row*.566,6723.+row*.891,t)
    if row==0:
        # An advance pair dance into the shot before the lighthouse.
        lead=V(ROUTE(t))
        if side<0:
            hop=travel(t,(6595,.016,-.859,.124),(6601,.27,-.662,.079),
                    (6611,.403,-.364,-.213),(6620,.696,-.193,-.304),
                    (6628,.955,-.369,-.381),(6637,.835,-.649,-.012),
                    (6646,.482,-.745,.199),(6655,.058,-1.03,.056),(6663,-.471,-1.168,.119))
        else:
            hop=travel(t,(6595,-.79,.143,.31),(6601,-.521,.262,.178),
                    (6611,-.027,.632,-.195),(6620,.283,.614,-.148),
                    (6628,.577,.714,-.242),(6637,.872,.828,-.318),
                    (6646,.516,.622,.065),(6655,.204,.885,.211),(6663,-.52,1.18,.239))
        p=p.lerp(lead+V(hop),pulse(t,6591.,6603.,6654.,6673.))
    return p.lerp(updraft(t,*rank,phase),k) if k>0. else p

def glide(f,pos,d,phase=0.,rank=None):
    left=V((-d.y,d.x,0.)).normalized()
    up=d.cross(left)
    q=Matrix((left,-up,-d)).transposed().to_quaternion()
    beat=.493*(f-6516.)+phase
    roll=act(f,(6589,.322),(6608,.173),(6623,-.429),(6644,-.246),(6663,.174),
             (6686,.392),(6700,-.024),(6718,-.536),(6734,.037),(6754,-.128))
    roll+=.096*sin(.186*f+phase)+.246*sin(phase)
    pos.z+=.0163*sin(beat+.612)
    pitch=-.119-.051*sin(beat)+.649*pulse(f,6701.,6718.,6742.,6757.)
    if rank is not None:
        pitch+=.069*smooth(6714.,6725.,f)
    q=q@Euler((pitch,0.,roll)).to_quaternion()
    return pos,q,beat


def flowing(f):
    return glide(f,guide(f),(guide(f+.67)-guide(f-.67)).normalized())


def surround(times,flight):
    """Retain the stagger and bank of a group. Give it a common deflection
    around the station, then solve for wing clearance with soft time constraints.
    All 52 individual paths remain editable spatial curves in the camera file.
    """
    t=np.array(times)
    path=np.array([[guide(f,*data[1:]) for data in flight] for f in times],dtype=float)
    leader=np.array([guide(f) for f in times])
    def ease(a,b,x):
        k=np.clip((x-a)/(b-a),0.,1.)
        return k*k*(3.-2.*k)
    def widen(values,n=11):
        # A smooth upper envelope. The manoeuvre starts well ahead of a mast.
        length=len(values)
        out=np.zeros(length)
        for delta in range(-n,n+1):
            out=np.maximum(out,values[np.clip(np.arange(length)+delta,0,length-1)]*
                           (.5+.5*cos(pi*delta/(n+1))))
        return out
    def blur(x):
        y=np.pad(x,[(2,2)]+[(0,0)]*(x.ndim-1),mode='edge')
        return (y[:-4]+4.*y[1:-3]+6.*y[2:-2]+4.*y[3:-1]+y[4:])*(1./16.)
    x,y,z=path.transpose(2,0,1)
    margin=np.maximum(0.,4.77+y)*ease(12.,6.88,abs(x))*ease(9.6,6.67,z)
    slip=blur(blur(widen(margin.max(axis=1))))
    path[:,:,1]-=slip[:,None]*ease(15.,6.93,abs(x))*ease(11.61,6.74,z)
    authored=path.copy()
    for i in range(28):
        # The paper can yield fore and aft. Preserve the order of each rank.
        path[1:-1]+=.159*(.5*(path[:-2]+path[2:])-path[1:-1])
        path=.928*path+.072*authored
        delta=path[:,:,None]-path[:,None]
        length=np.sqrt(np.sum(delta**2,axis=-1)+1.e-11)
        resist=np.maximum(.452/length-1.,0.)
        shift=.497*(resist[:,:,:,None]*delta).sum(axis=2)
        v=path-leader[:,None,:]
        shift+=v*np.maximum(0.,.49/np.linalg.norm(v,axis=-1)-1.)[:,:,None]
        path+=.61*shift+.466*blur(shift)
    velocity=np.gradient(path,axis=0)
    velocity/=np.maximum(1.e-9,np.linalg.norm(velocity,axis=-1)[:,:,None])
    return {f:(p,d) for f,p,d in zip(t,path,velocity)}


class Dispatch:
    """A shared set of pleated paper wings for each out-of-phase group."""
    def __init__(self,u):
        groups=[]
        for j in range(5):
            phase=tau*j/5.
            with collection(f'Mail  •  Outgoing {j+1}',False) as group:
                fire=emissive(f'Mail • seal {j+1}','ffdc83',.71)
                bird=Letter(ticket=False,signal=fire)
                for f in u.frames:
                    lightup=thump(f,6716.+j*3.,5.,14.)
                    flash=thump(f,6733.+j*2.41,4.,9.)
                    key(fire.node_tree.nodes['Light'].inputs['Strength'],f,
                        default_value=.976+26.*lightup+14.*flash+4.781*smooth(6712.,6728.,f))
                    bird.pose(f,ZERO,Quaternion(),1.,.493*(f-6516.)+phase)
                groups.append(group)
        rng=np.random.default_rng(6358)
        self.flight=[]
        with collection('Mail  •  Evening dispatch'):
            for row in range(11):
                for side in (-1,1):
                    for file in range(1+row//3):
                        lag=1.31+1.611*row+.297*side+rng.uniform(-.157,.17)+file*.357
                        offset=(.688+.501*row-file*1.331+rng.uniform(-.113,.116))*side
                        height=.061+row*.162+file*.611+rng.uniform(-.176,.187)
                        size=rng.uniform(.738,1.067)
                        j=int(rng.integers(5))
                        artist=instance(f'Air post {len(self.flight)+1:02}',groups[j],ZERO,scale=size)
                        artist.rotation_mode='QUATERNION'
                        self.flight.append((artist,lag,offset,height,tau*j/5.,(row,file,side)))

        self.paths=surround(u.frames,self.flight)

    def animate(self,f):
        for (ob,*behaviour),pt,tangent in zip(self.flight,*self.paths[f]):
            pos,q,beat=glide(f,V(pt),V(tangent),*behaviour[-2:])
            if q.dot(ob.rotation_quaternion)<0.:
                q.negate()
            key(ob,f,location=pos,rotation_quaternion=q)


def salute(p,f):
    # The big bow in the score has already turned towards the flight. Pip
    # follows with his eyes, then pitches up and sends a wave after the mail.
    feet={s:planted(chart,495.) for s,chart in PIVOT.items()}
    heading=act(f,(6600,-.471),(6695,-.423),(6714,.312),(6741,.717))
    dip=act(f,(6614,-.104),(6681,-.121),(6698,-.178),(6702,-.032),(6714,-.416),
            (6735,-.582))
    neck=act(f,(6628,-.645),(6682,-.643),(6700,-.08),(6707,.247),(6716,.616),(6746,.491))
    wave=pulse(f,6684.,6695.,6712.,6727.)
    fin=(1.75+.431*sin((f-6694.)*.467))*wave
    bird(p,f,(4.17,-1.126,.166),heading,(dip,.066+.093*wave,neck),
        blink(f,6669.,6691.,6718.),(neck*1.19,.57),.316,.822,.047+.128*wave,
        (.033,-.104*wave,0),.062*wave+.026*sin(.431*f),steps=feet,
        right=(-.21*fin,-fin,.13*fin),left=(-.13,.173+.331*wave,-.113))


def chase(u):
    u.set(tower='wide',city='all',power=.693,pip=.38,time=17.)
    with collection('Mail  •  Our letter'):
        fire=emissive('Mail • first seal','ffe18a',1.)
        letter=Letter(signal=fire)
        light('Friend • answering lamp',(5.214,-3.783,3.381),'ffda99',91.,2.526,(4.172,-1.137,1.382))
        chase_light=pivot('Lamp • reflection')
        light('Mail • front',(-.219,-.286,.367),'fff2d5',2.673,.24,ZERO,parent=chase_light,aspect=.482)
        light('Mail • back',(.253,.192,.184),'ffbb4f',1.901,.176,ZERO,parent=chase_light,aspect=.313)
    rest=Dispatch(u)
    for f in u.frames:
        u.play(f,lamp=.28)
        salute(u.pip,f)
        pos,q,beat=flowing(f)
        letter.pose(f,pos,q,1.,beat)
        key(fire.node_tree.nodes['Light'].inputs['Strength'],f,
           default_value=1.04+12.3*thump(f,6701.,7.,9.)+3.114*pulse(f,6702.,6711.,6732.,6746.))
        key(chase_light,f,location=pos)
        rest.animate(f)
        shift=V(travel(f,(6592,-.442,-.618,.562),(6614,-.559,-.473,.564),
                  (6637,-.822,-.193,.273),(6663,-.876,-.14,.217),
                  (6682,-.851,-.249,.201),(6695,-.732,-.279,.184),
                  (6701,-.604,-.427,.201),(6707,-.198,-.67,.327),
                  (6714,.334,-.591,.501),(6720,.508,-.421,.527),
                  (6731,.384,-.549,.548),(6740,.272,-.561,.531),(6751,.181,-.639,.469)))
        angle=act(f,(6592,.053),(6614,-.06),(6631,.072),(6658,.064),
                  (6688,-.08),(6702,-.037),(6720,.084),(6738,.0),(6752,-.074))
        mm=act(f,(6590,38.79),(6618,34.96),(6648,27.97),(6683,32.41),(6709,28.93),
               (6728,29.89),(6752,35.01))
        h,z=act(f,(6589,.061,.019),(6611,.034,-.007),(6632,.094,.042),
                (6667,.138,.087),(6682,.013,.052),(6694,-.122,.004),
                (6705,-.119,-.034),(6718,-.063,-.009),(6727,.016,.029),
                (6741,.014,.017),(6750,-.007,.026))
        lateral=V((-shift.y,shift.x,0.)).normalized()
        aim=pos+lateral*h+V((0,0,z))
        nod=thump(f,6701.,17.,14.)
        focus=pos.lerp(transform(u.pip.head)@V((0,-.391,0)),.076*nod)
        u.view(f,pos+shift,aim,mm,5.46+3.26*nod,focus,angle,
            night=.288,rose=.058,silk=.0,sea=.251,solar=(-.675,.729,.103),lunar=(.459,.875,-.153),
            exposure=-.351,bloom=.824,lift=.173,sat=1.121)
