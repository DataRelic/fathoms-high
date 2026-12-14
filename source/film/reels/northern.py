"""Twelfth watch. A view under the bill and out through the last watch call."""
from math import asin,atan
from performance import *
from reels.watch_again import station
from lettering import letters,credit,ACCENT,SLANT,X0,X1
from atelier import compass
from lightplay import light_ball,fin_tip,sprinkle,wake
from swimmer import Swimmer

HORIZON=V((0.,0.,1.))


def sightline(pos,pivot,x,y,mm):
    # Keep a fixed point on the deck at a marked position on the film gate.
    span=36./mm
    u,v=(x-.5)*span,(.5-y)*span/2.2
    a=(V(pivot)-V(pos)).normalized()
    height=asin(clamp(a.z*sqrt((1+u*u+v*v)/(1+v*v)),-1,1))-atan(v)
    bearing=atan2(a.y,a.x)+atan2(u,cos(height)-v*sin(height))
    return V((cos(bearing)*cos(height),sin(bearing)*cos(height),sin(height)))


def dolly(f):
    pos=V(travel(f,(4960,3.084,-6.582,.652),(4976,2.732,-7.025,.513),
                 (4996,2.328,-7.682,.439),(5021,2.016,-8.313,.389),
                 (5053,1.839,-8.825,.365),(5108,1.716,-9.161,.321)))
    x,y=act(f,(4960,.263,.541),(4976,.242,.589),(5006,.211,.64),
            (5029,.196,.646),(5107,.19,.65))
    mm=act(f,(4960,28.017),(4977,27.529),(5004,26.434),(5041,25.846),(5107,25.019))
    at=pos+sightline(pos,(4.164,-1.074,1.39),x,y,mm)*7.41
    return pos,at,mm


def main(u):
    u.s.cycles.transparent_max_bounces=39
    with collection('Light  •  A last glimmer'):
        light('Halo',(3.17,2.851,5.31),'85d9ff',582.,1.461,(4.137,-1.142,1.191))
    for f,k in station(u,wide=True):
        pos,at,mm=dolly(f)
        farewell=sing(f,'last',3.51,14.,.581)
        u.view(f,pos,at,mm,5.378,k.face,night=.986,rose=.171,silk=.439,
               solar=(-.716,.493,-.494),lunar=(-.462,.701,.542),lift=-5.478,
               sea=.603,exposure=-.428+.061*farewell,bloom=1.047,sat=1.124,
               callPoint=k.pin,callColor=(.274,.841,1.482),
               callRange=.134,callPower=.028+.176*farewell,fade=smooth(5103.,5079.,f))
    with collection('Light writing  •  Fathoms High'):
        star=letterpress(u)
    with collection('The last note  •  Two in the night'):
        last_note(u,star)


class SkyFrame:
    """Fix a physical plane in space, parallel to the gate at one exposure.
    Subsequent camera motion is independent of the writing or performers."""
    def __init__(self,name,distance,ref=5028):
        pos,at,mm=dolly(ref)
        self.forward=(at-pos).normalized()
        self.x=self.forward.cross(HORIZON).normalized()
        self.z=self.x.cross(self.forward).normalized()
        self.width=distance*36./mm
        self.origin=pos+self.forward*distance
        frame=Matrix((self.x,self.forward,self.z)).transposed()
        self.plane=pivot(name,self.origin,rot=frame.to_euler())
    def point(self,x,y,depth=0.):
        return V(((x-.5)*self.width,depth,(.5-y)*self.width/2.2))
    def world(self,x,y,depth=0.):
        return transform(self.plane)@self.point(x,y,depth)


def draw(ob,start,length):
    end=start+length
    ob.data.bevel_factor_mapping_end='SPLINE'
    # Lettering is trimmed as the nib moves. Retain the camera shutter
    # but keep the tips sharp during the changes in curve topology.
    ob.cycles.use_deform_motion=False
    ob.cycles.use_motion_blur=False
    for f in range(int(start)-1,int(end)+3):
        key(ob.data,f,bevel_factor_end=smooth(start,end,f))


# Cues for the pen, in brush order. Overlap at the joins and lift at each return.
# The H is almost complete when the higher glockenspiel drops into the i.
SCRIPT=(
    (4974.2,4.6),(4976.2,4.5),(4978.2,2.9),(4979.9,3.8),    # F
    (4979.3,4.3),(4980.6,4.1),                               # a
    (4981.3,4.1),(4983.1,2.8),                               # t
    (4982.7,5.3),(4985.1,3.9),                               # h
    (4985.7,4.5),(4987.5,2.9),                               # o
    (4987.8,2.8),(4988.9,3.4),(4990.1,3.5),                  # m
    (4991.1,2.4),(4992.0,3.6),(4993.5,3.2),                  # s
    (4992.4,5.5),(4993.5,4.8),(4995.4,3.1),                  # H
    (4996.2,3.7),(4997.6,4.1),(4998.2,5.2),                  # i g
    (4999.4,5.2),(5001.5,4.1),(5004.1,2.8),                  # h
)


def sparks(page,strokes,cx):
    rng=np.random.default_rng(46479)
    time=[]
    points=[]
    for (_,path),(start,length) in zip(strokes,SCRIPT,strict=True):
        # Invert the drawing curve to release the filings at the moving tip.
        t=np.linspace(0.,1.,65)
        s=np.interp(np.arange(len(path))/(len(path)-1),t*t*(3.-2.*t),t)
        for j in rng.choice(len(path),size=round(.178*len(path)),replace=False):
            x,y,r=path[j]
            time.append(start+length*s[j])
            points.append((x-cx,-r-1.,y))
    n=len(time)
    sprinkle('Fairy gold',range(4973,5026),time,rng.uniform(5.,16.,n),points,
             rng.normal((.93,-.14,1.1),(1.43,.18,1.94),size=(n,3)),
             rng.lognormal(.246,.42,n),acceleration=(.031,0.,-.251),
             tints=('ffe9a4','ffcd78'),power=8.62,seed=411,parent=page)


def letterpress(u):
    frame=SkyFrame('Horizon  •  Title block',46.873)
    origin=frame.point(.63,.546)
    size=.60*frame.width/(X1-X0)
    cx=.5*(X1+X0)
    page=pivot('Pen  •  A fair copy',origin,frame.plane,scale=size)
    paper=emissive('Pen • old ivory','ffedae',3.37)
    gilt=emissive('Pen • edge','e98d36',1.786)
    cyan=emissive('Pen • signature','cffbff',2.687)
    spark=emissive('Pen • first light','a1fcff',6.294)
    strokes=letters()
    sparks(page,strokes,cx)
    for (letter,path),(begin,length) in zip(strokes,SCRIPT,strict=True):
        for mat,mod,offset in [(gilt,.687,1.112),(paper,0.,0.)]:
            ink=[(x-cx,offset,-offset+y,r+mod) for x,y,r in path]
            pen=line('Hand • '+letter,ink,1.,mat,page,sides=3)
            draw(pen,begin,length)
    x,y=ACCENT
    i=pivot('I • guiding star',(x+SLANT*y-cx,0.,y),page)
    compass(i,12.61,spark,name='I • pearl')
    compass(i,8.414,paper,(0.,-1.3,0.),(0.,.214,0.),name='I • flame')
    place=pivot('A film by Astra',(0.,0.,-84.7),page)
    signature=credit()
    for j,p in enumerate(signature):
        path=[(x*16.937,0.,y*16.937) for x,y in p]
        line('Signature • '+str(j+1),path,1.16,cyan,place,sides=3)
    dim(cyan,5006.,5020.,recede=False)
    for s in (-1,1):
        n=1.38
        path=[(s*x,0.,8.184,.43+.63*sin(j*pi/21)) for j,x in enumerate(np.linspace(156.,231.,22))]
        flourish=line('Signature • rule',path,n,gilt,place,sides=2)
        draw(flourish,5012.,10.)
    return i


def dim(material,early,late,strength=1.,recede=True):
    nt=material.node_tree
    output=nt.nodes['Material Output']
    link=output.inputs['Surface'].links[0].from_socket
    x,y=output.location
    mix=node(nt,'MixShader',x+28,y+17,'A memory')
    clear=node(nt,'BsdfTransparent',x-228,y+211,'Celestial')
    nt.links.new(clear.outputs[0],mix.inputs[1])
    nt.links.new(link,mix.inputs[2])
    output.location=(x+318,y)
    nt.links.new(mix.outputs[0],output.inputs['Surface'])
    keys=[(4960,0.),(early,0.),(late,strength)]
    if recede:
        keys.extend([(5027,strength),(5069,.61*strength),(5107,.33*strength)])
    for f,t in keys:
        key(mix.inputs[0],f,default_value=t)


def etch(whale):
    mat=whale.mat
    nt=mat.node_tree
    output=nt.nodes['Material Output']
    base=output.inputs[0].links[0].from_socket
    shape=node(nt,'LayerWeight',-186,1109,'Last light')
    shape.inputs[0].default_value=.5
    side=node(nt,'Math',39,1146,'A sliver')
    side.operation='POWER'
    nt.links.new(shape.outputs['Facing'],side.inputs[0])
    side.inputs[1].default_value=2.3
    tone=node(nt,'Math',246,1146,'Glow')
    tone.operation='MULTIPLY_ADD'
    nt.links.new(side.outputs[0],tone.inputs[0])
    tone.inputs[1].default_value=4.217
    tone.inputs[2].default_value=.221
    edge=node(nt,'Emission',464,977,'Constellation',Color=rgba('6acbff' if whale.adult else '89fff2'))
    nt.links.new(tone.outputs[0],edge.inputs[1])
    plus=node(nt,'AddShader',714,695,'Silver lining')
    nt.links.new(edge.outputs[0],plus.inputs[0])
    nt.links.new(base,plus.inputs[1])
    output.location=(987,571)
    nt.links.new(plus.outputs[0],output.inputs['Surface'])


def make_constellations(frame):
    atlas=Swimmer(True,1,frame.plane)
    purl=Swimmer(False,2,frame.plane)
    for w in (atlas,purl):
        etch(w)
    # Faint points, then the curves of their bodies, then the points once more.
    materials={m for w in (atlas,purl) for ob in w.root.children_recursive
               if getattr(ob.data,'materials',None) for m in ob.data.materials if m}
    for mat in materials:
        if mat in (atlas.mat,purl.mat):
            dim(mat,4975,4994,.726)
        elif mat in (*atlas.song,*purl.song,atlas.glow,atlas.beacons,purl.glow,purl.beacons):
            dim(mat,4970,4981)
        else:
            dim(mat,4976,4994,.846)
    return atlas,purl


def wanderer(w,f,sky):
    tt=f-4964.
    if w.adult:
        x,y,depth=travel(f,(4960,.172,.241,3.),(4977,.322,.213,4.),
                  (4997,.486,.184,6.73),(5022,.618,.214,9.83),(5048,.723,.204,13.712),
                  (5070,.797,.148,21.126),(5109,.929,.064,34.16))
        angle=act(f,(4961,.121),(4987,.169),(5011,.047),(5032,-.071),
                  (5045,.06),(5068,.286),(5106,.204))
        size=7.41
        phase=(tt-12.)*.071
        speed=.689
    else:
        x,y,depth=travel(f,(4960,.351,.337,-5.31),(4977,.536,.298,-4.63),
                  (4987,.621,.239,-4.13),(5001,.717,.179,-2.62),(5024,.797,.174,1.13),
                  (5047,.845,.143,7.43),(5071,.92,.081,16.62),(5109,1.067,.037,23.36))
        angle=act(f,(4962,.06),(4985,.459),(4993,.224),(5004,-.137),
                  (5018,-.264),(5036,.169),(5067,.271),(5106,.082))
        size=3.047
        phase=tt*.126+.389
        speed=.823
    base=sky.point(x,y,depth)
    bank=.194+.148*sin(phase*.74)
    return swim(w,f,base,(-.304+.217*sin(phase*.38),angle,pi-.091),size,phase,
                push=speed,bank=bank,spread=.38+.303*sin(phase*.811),twist=.167*cos(phase),
                eyes=blink(f,5012 if w.adult else 4997),look=(-.566,-.109),
                chime=.941+.574*sing(f,'last'))


def last_note(u,star):
    sky=SkyFrame('The stars  •  A moving horizon',93.,ref=5024)
    atlas,purl=make_constellations(sky)
    target=transform(star).translation.copy()
    trails={w.name:{} for w in (atlas,purl)}
    drop=light_ball('The last drop',.916,'a3ffff',11.2)
    points={}
    for f in u.frames:
        a=wanderer(atlas,f,sky)
        p=wanderer(purl,f,sky)
        if f>=4983:
            for w in (atlas,purl):
                trails[w.name][f]=fin_tip(w,1)
        if f==4984:
            source=p.mat@purl.landmark(3,side=1)
        if 4984<=f<=5000:
            q=(f-4984)/16.
            place=source.lerp(target,q)
            place+=sin(pi*q)*(sky.z*(.612+q*q*8.314)+sky.x*(.936+q*q*6.226))
            key(drop,f,location=place)
            points[f]=place
        elif f>5000:
            key(drop,f,location=target)
        glint=thump(f,5000,3.,6.)
        amount=.673*pulse(f,4983,4987,4998,5006)+.836*glint
        key(drop,f,scale=(.0001+amount,)*3,rotation_euler=(0.,f*.082,f*.116))
        weight=.0001+.992*smooth(4998,5001,f)+.56*glint+.128*land(f,5000,11.,8.)
        key(star,f,scale=(weight,)*3,rotation_euler=(0.,.065*land(f,5001,14.,9.),0.))
    wake('The final answer',points,11.,2.427,8.171,('a5fcff','ffda81'),seed=920,
         count=341,strands=2,dust=1.328,braid=1.012,drift=(.0,.0,-.0091))
    for w in (atlas,purl):
        wake(w.name+' • north',trails[w.name],21.,2.41 if w.adult else 1.87,3.716,
             ('9ee5ff','ffdfab'),seed=374 if w.adult else 653,
             count=614,strands=2,dust=1.213,braid=1.823,last=u.frames[-1])
