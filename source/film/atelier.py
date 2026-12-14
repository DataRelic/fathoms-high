"""The metal shop. Common glazes, wood, lenses, instrument hardware and joinery."""
from craft import *
import inlay
from types import SimpleNamespace


def rpos(r,a,z):
    """Zero degrees is the front edge of the stage, positive sweeps to the right."""
    return (r*sin(a),-r*cos(a),z)


def turned(name,r,a,z,parent=None,scale=1.):
    return pivot(name,rpos(r,a,z),parent,(0,0,a),scale)


def oval(name,pos,rx,ry,width,mat,parent=None,rot=ZERO,n=56):
    return line(name,[(rx*sin(tau*i/n),ry*cos(tau*i/n),0.) for i in range(n)],width,mat,parent,
                closed=True,loc=pos,rot=rot)


def tube_arc(name,pos,r,start,end,width,mat,parent=None,rot=ZERO,n=64):
    return line(name,[rpos(r,a,0.) for a in np.linspace(start,end,n)],width,mat,parent,loc=pos,rot=rot)


def moulding(name,rows,mat,parent=None,n=96,loc=ZERO):
    return lathe(name,rows,mat,parent,loc,n=n,subdiv=1)


def disc(name,loc,r,h,mat,parent,edge=.012,n=48):
    return cylinder(name,loc,r,h,mat,parent,min(edge,h*.46,r*.34),(pi/2,0,0),n)


def rim(name,loc,r,h,mat,parent,n=64):
    return torus(name,loc,r,h,mat,parent,(pi/2,0,0),n=n)


def extrusion(name,path,thick,mat,parent=None,loc=ZERO,rot=ZERO,bevel=0.):
    """A cut-out on a local XY plane with a Z axis axle."""
    n=len(path)
    path=list(path)
    if sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(path,path[1:]+path[:1]))<0:
        path.reverse()
    v=[(x,y,z) for z in (-thick*.5,thick*.5) for x,y in path]
    return mesh(name,v,quads(n,2,caps=True),mat,parent,loc,rot,False,bevel=bevel)


def flat_star(name,loc,r,h,mat,parent=None,rot=(pi/2,0,0),arms=8,indent=.285,bevel=.003):
    path=[]
    for j in range(arms*2):
        a=j*pi/arms
        k = r*(indent if j%2 else .67 if j%4 and arms%4==0 else 1.)
        path.append((k*sin(a),k*cos(a)))
    return extrusion(name,path,h,mat,parent,loc,rot,bevel)


def compass(parent, radius, mat, loc=ZERO, rot=ZERO, name='North star'):
    """Eight chased points. Cut the face into facets to catch the moving key."""
    pts = []
    for i in range(16):
        angle = i*pi/8
        r = radius*inlay.arm(i)
        pts.append((sin(angle)*r,0,cos(angle)*r))
    pts.extend([(0,-.24*radius,0),(0,.03*radius,0)])
    faces = [(j,(j+1)%16,16) for j in range(16)]+[((j+1)%16,j,17) for j in range(16)]
    return mesh(name,pts,faces,mat,parent,loc,rot,False)


def strip_mesh(name,paths,mat,parent=None,width=.01,n=8):
    """Rounded tube with a transported cross section, suitable for deforming tubes."""
    verts=[]
    faces=[]
    for points in paths:
        p=np.asarray(points,dtype=float)
        tangent=np.gradient(p[:,:3],axis=0)
        tangent/=np.maximum(1e-8,np.linalg.norm(tangent,axis=1,keepdims=True))
        normal=V(tangent[0]).orthogonal().normalized()
        first=len(verts)
        for j,d in enumerate(tangent):
            dv=V(d)
            normal=normal-dv*normal.dot(dv)
            normal.normalize()
            cross=dv.cross(normal)
            r=width*(p[j,3] if p.shape[1]>3 else 1.)
            verts.extend([tuple(V(p[j,:3])+r*(normal*cos(tau*i/n)+cross*sin(tau*i/n))) for i in range(n)])
        faces.extend(tuple(first+i for i in f) for f in quads(n,len(p),caps=True))
    return mesh(name,verts,faces,mat,parent)


def flecks(name,points,mat,parent=None,n=8,m=4,aspect=ONE):
    """Batched small elliptical forms with weights in the fourth column."""
    verts,faces=[],[]
    template=[(aspect[0]*cos(b)*sin(j*tau/n),-aspect[1]*cos(b)*cos(j*tau/n),aspect[2]*sin(b))
              for b in np.linspace(-pi/2+.001,pi/2-.001,m+1) for j in range(n)]
    span=(m+1)*n
    points=np.asarray(points)
    v=points[:,None,:3]+np.asarray(template)[None,:,:]*points[:,None,3:]
    pattern=quads(n,m+1)
    q=np.asarray(pattern)[None,:,:]+(np.arange(len(points))*span)[:,None,None]
    return mesh(name,v.reshape(-1,3).tolist(),q.reshape(-1,4).tolist(),mat,parent)


def grained(name,a,b):
    mat=material(name,a,.48,coat=.12,grain=(4.3,.018,.5,b))
    nt=mat.node_tree
    if not nt.nodes.get('Cut'):
        p = nt.nodes['Principled BSDF']
        n=nt.nodes['Surface']
        n.inputs['Distortion'].default_value=2.1
        n.inputs['Detail'].default_value=6.4
        n.inputs['Roughness'].default_value=.543
        coord=node(nt,'TexCoord',-1630,86,'Coordinates')
        factor=node(nt,'VectorMath',-1350,120,'Cut')
        factor.operation='MULTIPLY'
        factor.inputs[1].default_value=(.671,12.6,2.73)
        nt.links.new(coord.outputs['Generated'],factor.inputs[0])
        nt.links.new(factor.outputs[0],n.inputs['Vector'])
        varnish=node(nt,'TexNoise',-824,-309,'Varnish',Scale=72.,Detail=3.,Roughness=.61)
        varnished=ramp(nt,varnish.outputs[0],[(.23,(.26,)*3),(.78,(.63,)*3)],-469,-358)
        nt.links.new(varnished,p.inputs['Roughness'])
    return mat


def metal(name,a,b,shininess=.29,wear=.25):
    mat=material(name,a,shininess,.772,.196,grain=(8.3,.0026,1.,b))
    nt=mat.node_tree
    if not nt.nodes.get('Tooling'):
        p=nt.nodes['Principled BSDF']
        varnish=node(nt,'TexNoise',-922,-423,'Tooling',Scale=104.,Detail=3.,Roughness=.73)
        sheen=ramp(nt,varnish.outputs[0],[(.2,(shininess-.106,)*3),(.702,(shininess+.085,)*3)],
                   -532,-394)
        nt.links.new(sheen,p.inputs['Roughness'])
        n=nt.nodes['Surface']
        n.inputs['Detail'].default_value=5.
        c=next(k for k in nt.nodes if k.type=='VALTORGB')
        stop=c.color_ramp.elements.new(.418)
        stop.color=rgba(a)
        c.color_ramp.elements[-1].position=.879-wear*.5
        p.inputs['Coat Roughness'].default_value=.283
        p.inputs['Anisotropic'].default_value=.137
    return mat


def palette():
    return SimpleNamespace(
        brass=metal('Metal • marine brass','da8e3b','996236',.267),
        edge=metal('Metal • turned edge','ffca69','ba7b2c',.226),
        bronze=metal('Metal • dark bronze','673a26','301f1e',.38),
        old=metal('Metal • verdigris','bc613b','23716a',.394,.393),
        nickel=metal('Metal • nickel','adbdc1','677677',.287),
        copper=metal('Metal • warm copper','c55f35','7a392b',.314),
        teal=material('Paint • petroleum','17515a',.341,.33,.25,grain=(22,.006,.41,'193340')),
        blue=material('Paint • midnight','0d263a',.341,.34,.29,grain=(33,.003,.25)),
        black=material('Metal • blued steel','152436',.364,.67,.15,grain=(47,.003,.41)),
        coral=material('Paint • oxide','ae2d22',.404,.21,.23,grain=(34,.007,.35,'dd4526')),
        red=material('Paint • vermilion','d82616',.237,.216,.425,grain=(77,.002,.133)),
        bone=material('Paint • double cream','ffe7b4',.427,.1,.14,grain=(78,.007,.25)),
        cork=material('Cord • hemp','a06b41',.83,sheen=.12,grain=(120,.027,.48)),
        wood=[grained('Timber • plank '+str(i),a,b) for i,(a,b) in enumerate([
            ('592b21','aa5c38'),('68301d','c17840'),('703620','9d5333'),
            ('59251c','a4512d'),('5b2c1d','935332')])],
        warm=emissive('Light • barley','ffd079',4.51),
        core=emissive('Light • tungsten','fff0b6',16.5),
        dim=emissive('Light • resin','ff8834',1.54),
        amber=emissive('Light • amber glass','ff9b36',3.24),
        blue_light=emissive('Light • teal','4cf5fc',3.04),
        window=material('Glass • porthole','114163',.19,.3,.591,emit=.185,tint='20adc9'),
        tile=material('Roof • petrol','176066',.41,.57,.17,grain=(16,.011,1.,'273344')),
        sea=material('Roof • surf','2e827e',.39,.46,.17,grain=(21,.009,.48)),
    )


def rivets(name,r,z,count,mat,parent,size=.024,offset=0.,axis='Z'):
    pts=[]
    for j in range(count):
        x,y,_=rpos(r,tau*j/count+offset,0)
        pts.append((x,y,z,size) if axis=='Z' else (x,z,y,size))
    return flecks(name,pts,mat,parent,10,5)


def port(parent,m,r=.25,lit=True):
    disc('Port • seal',(0,-.035,0),r,.107,m.bronze,parent,n=36)
    disc('Port • glazed',(0,-.097,0),r*.82,.032,m.amber if lit else m.window,parent,n=40)
    rim('Port • brass',(0,-.093,0),r*.929,r*.112,m.brass,parent,n=48)
    rim('Port • inside',(0,-.116,0),r*.818,r*.025,m.edge,parent,n=48)
    for angle in (0.,pi*.5):
        box('Port • bar',(0,-.129,0),(r*.076,.034,r*1.61),m.bronze,parent,.009,(0,angle,0))
    rivets('Port • screws',r*.951,-.128,8,m.edge,parent,r*.035,axis='Y')


def lamp(parent,m,loc,scale=1.,lit=True):
    ob=pivot('Hurricane lamp',loc,parent,scale=scale)
    cage=[(.16,0),(.191,.021),(.195,.048),(.169,.116),(.121,.163),(.127,.189)]
    moulding('Lamp • base',cage,m.teal,ob,n=40)
    lathe('Lamp • chimney',[(.075,.123),(.122,.172),(.13,.215),(.11,.454),(.088,.533),(.06,.55)],
          m.warm if lit else m.window,ob,n=32,subdiv=1)
    torus('Lamp • wick',(0,0,.156),.127,.023,m.brass,ob,n=40)
    moulding('Lamp • vent',[(.107,.473),(.171,.493),(.17,.521),(.095,.567),(.093,.643),
              (.049,.664)],m.teal,ob,n=32)
    torus('Lamp • vent lip',(0,0,.5),.159,.016,m.edge,ob,n=40)
    for i in range(4):
        a=tau*i/4+pi/4
        line('Lamp • stay',[rpos(r,a,z) for r,z in [(.129,.105),(.16,.27),(.137,.482),(.084,.526)]],
             .01,m.bronze,ob,smooth=True,sides=1)
    oval('Lamp • bail',(0,0,.671),.132,.16,.014,m.brass,ob,(pi/2,0,0),n=32)
    return ob
