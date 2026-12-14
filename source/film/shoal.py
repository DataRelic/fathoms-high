"""The goldfins. Four articulated castings, instanced by a native Geometry Nodes rig.
A moving triad describes position, direction and bank without wrapping Euler angles.
"""
from types import SimpleNamespace
from atelier import *
from lightplay import shape_film, coverage
from swimmer import hermite

# All coordinates for a fish are relative to its centre. It swims along +X.
BOW=((-.328,.012,.018,.002),(-.282,.021,.033,.002),(-.151,.049,.078,.008),
     (-.035,.086,.111,.01),(.091,.097,.127,.009),(.181,.09,.116,.009),
     (.256,.068,.095,.006),(.313,.041,.058,-.003),(.349,.018,.029,-.013),
     (.356,.001,.002,-.019))
HINGE=(.063,.091,-.011)
PEDUNCLE=(-.323,0.,.002)


def metals():
    m=SimpleNamespace(
        top=material('Fin • vermilion','a8251c',.272,.458,.263,emit=.12,tint='f65313'),
        bronze=material('Fin • honey','ad521f',.315,.756,.271,emit=.087,tint='ff8529'),
        shell=material('Fin • fired gold','ffa62e',.273,.71,.3,emit=.19,tint='ffb23c'),
        crest=material('Fin • limoges','004568',.242,.459,.372,emit=.144,tint='0ad5f6'),
        belly=material('Fin • nacre','ffecac',.322,.384,.195,emit=.217,tint='ffe990'),
        edge=material('Fin • sunlit','ffe895',.218,.613,.412,emit=2.317,tint='ffd369'),
        onyx=material('Fin • ink','120f27',.188,.27,.4),
        glass=material('Fin • opal','ffe8b7',.246,.395,.368,emit=.216,tint='ffdf91'),
        saffron=material('Fin • persimmon','f8892b',.25,.371,.21,emit=.169,tint='ff9b35'),
        dark=material('Fin • bronze','6e241b',.28,.632,.17,emit=.148,tint='ff7722'),
        dot=emissive('Fin • star','fff9cb',4.774),
        cold=emissive('Fin • cool','68efff',2.63))
    # Keep the inlays luminous at a few pixels across. Near the lens the enamel
    # and partial reflections carry most of the colour.
    for mat,end in [(m.top,.57),(m.bronze,.579),(m.shell,1.87),(m.belly,1.976),
                    (m.glass,1.806),(m.saffron,1.217)]:
        tree=mat.node_tree
        if tree.nodes.get('Lantern'):
            continue
        power=tree.nodes['Principled BSDF'].inputs['Emission Strength']
        camera=node(tree,'CameraData',-681,-245)
        curve=node(tree,'MapRange',-402,-276,'Lantern')
        curve.interpolation_type='SMOOTHSTEP'
        for i,val in enumerate((2.6,16.,power.default_value,end),1):
            curve.inputs[i].default_value=val
        tree.links.new(camera.outputs['View Distance'],curve.inputs['Value'])
        tree.links.new(curve.outputs[0],power)
    return m


def face(x,t,s=1,offset=0.):
    b,r,z=hermite(x,BOW)
    return np.stack(np.broadcast_arrays(x,s*(b+offset)*np.cos(t),z+(r+offset)*np.sin(t)),axis=-1)


def fuselage(m,detail):
    n,k=(44,46) if detail else (20,23)
    a,t=np.meshgrid(np.linspace(0,1,k),np.arange(n)*tau/n,indexing='ij')
    x=-.328+.684*(1.-(1.-a)**1.44)
    pts=face(x,t)
    p=np.sin(t[:-1]+pi/n)
    choices=[m.bronze,m.shell,m.belly,m.top]
    palette=np.select([p>.64,p>.23,p<-.24],[3,0,2],1)
    mesh('Goldfin • shell',pts.reshape(-1,3).tolist(),quads(n,k,caps=True),choices,
         material_indices=[*palette.ravel(),1,1])
    for s in (-1,1):
        rot=(pi/2.,0.,0.)
        eye=(.22,.0819*s,.031)
        ball('Goldfin • eye bezel',eye,(.054,.015,.054),m.dark,n=28 if detail else 14)
        ball('Goldfin • iris',(.22,.089*s,.031),(.047,.015,.047),m.crest,n=28 if detail else 16)
        ball('Goldfin • eye',(.226,.097*s,.032),(.034,.014,.034),m.onyx,n=36 if detail else 14)
        ball('Goldfin • lamp',(.24,.11*s,.05),.0114,m.dot,n=12 if detail else 8)
        ball('Goldfin • mote',(.21,.11*s,.037),.0051,m.cold,n=10 if detail else 6)
        torus('Goldfin • ring',(.22,.095*s,.031),.0475,.0036,m.edge,rot=rot,n=34 if detail else 17,sides=5)
        x=np.linspace(.277,.354,11)
        smile=face(x,-.246+.331*np.cos(np.linspace(0.,pi,11)),s,.0012)
        smile[-1]=(.357,0.,-.0195)
        line('Goldfin • smile',smile,.0024,m.dark,sides=1)
        t=np.linspace(-.973,1.194,22 if detail else 11)
        line('Goldfin • operculum',face(.165-.046*np.cos(t*1.44),t,s,.0019),.0031,m.dark,sides=1)
        line('Goldfin • gill',face(.152-.049*np.cos(t*1.44),t,s,.0023),.0043,m.edge,sides=1)
        socket=(HINGE[0],HINGE[1]*s,HINGE[2])
        ball('Goldfin • pivot',socket,(.034,.02,.034),m.dark,n=16)
        ball('Goldfin • bearing',(.063,.112*s,-.011),(.025,.009,.025),m.crest,n=16)
        flat_star('Goldfin • rose',(.063,.122*s,-.011),.0191,.0031,m.edge,rot=rot,arms=8,indent=.437,bevel=0.)
        x=np.linspace(-.304,.108,27 if detail else 12)
        line('Goldfin • bright line',face(x,.354+.152*np.sin(9.*x),s,.0024),.0041,m.edge,sides=1)
        if detail:
            scales=[]
            fleck=[]
            for row in range(3):
                for col in range(6):
                    x=.039-.037*col-.016*(row%2)
                    a=.428+row*.298+.065*np.sin(col*.742)
                    pts=face(x-.022*np.cos(t*1.123),a+.141*t+.132*np.sin(9*x),s,.0016)
                    scales.append([(*pt,.318+.782*np.sin(j*pi/(len(pts)-1))) for j,pt in enumerate(pts)])
                    if (col+row)%2:
                        fleck.append((*face(x-.007,a+.092*np.sin(9*x),s,.0027),.0027))
            strokes('Goldfin • scales',scales,.00122,m.shell,sides=1)
            flecks('Goldfin • seed pearls',fleck,m.edge,n=7,m=3)
        x=np.linspace(-.256,-.014,6)
        for i,p in enumerate(face(x,-.073,s,.002)):
            ball('Goldfin • window',p,.0041+.0011*i,m.cold if i%3==2 else m.dot,n=8)
    # The dorsal is a high swept pennant, with a short second pennant aft.
    for j,(x0,width,height) in enumerate([(.087,.251,.081),(-.164,.116,.04),(-.059,.189,-.049)]):
        x=x0-width*np.linspace(0.,1.,17)
        b,h,z=hermite(x,BOW)
        t=np.linspace(0.,1.,len(x))
        root=z+np.sign(height)*h*.932
        lip=z+np.sign(height)*h+height*(np.sin(t*pi)**.84)*(.78+.22*np.cos(t*6.))
        crown=list(zip(x-.087*t,np.zeros_like(x),lip))
        base=list(zip(x,np.zeros_like(x),root))
        mesh('Goldfin • sail',base+crown,[(i,i+1,18+i,17+i) for i in range(16)],m.saffron)
        line('Goldfin • backstay',crown,.0027,m.edge,sides=1)


def membrane(name,sections,m,detail):
    """Pleated foil between a pair of quadratic rails with a rolled leading edge."""
    n,k=(13,22) if detail else (7,12)
    u,v=np.meshgrid(np.linspace(0.,1.,k),np.linspace(0.,1.,n),indexing='ij')
    rails=hermite(u,sections)
    a=np.stack(rails[:3],axis=-1)
    b=np.stack(rails[3:],axis=-1)
    xyz=a+(b-a)*v[:,:,None]
    arch=.018*(np.sin(v*pi)**.82)*np.sin(.18+u*2.78)
    scallop=.0029*np.cos(v*6*pi)*np.sin(u*pi)
    xyz[:,:,2]+=arch+scallop
    idx=np.where((u[:-1,:-1]<.238)|(v[:-1,:-1]<.15),1,0)
    mesh(name+' • leaf',xyz.reshape(-1,3).tolist(),quads(n,k,cyclic=False),
         [m.glass,m.saffron],material_indices=idx.ravel())
    line(name+' • rolled rim',xyz[:,0],.0048,m.edge,sides=1)
    line(name+' • back edge',xyz[:,-1],.0023,m.bronze,sides=1)
    rays=[]
    for j in range(1,n-1,2):
        bank=xyz[:,j].copy()
        bank[:,2]+=.0008
        rays.append([(*p,.47+.578*(1.-i/(k-1))) for i,p in enumerate(bank)])
    strokes(name+' • ribs',rays,.00192,m.edge,sides=1)
    if detail:
        for i in range(2,6):
            p=xyz[k-4,i*2]
            ball(name+' • eyelet',tuple(p),.0041+.0027*sin(i*.841),m.bronze,n=8)


def wing(m,s,detail):
    membrane('Goldfin • wing '+str(s),[
        (0.,.014,0.,.019,-.037,0.,-.009),
        (.131,.018,.071*s,.032,-.091,.04*s,-.012),
        (.39,-.029,.181*s,.043,-.216,.119*s,-.017),
        (.62,-.119,.271*s,.061,-.273,.176*s,.006),
        (.807,-.23,.316*s,.093,-.314,.238*s,.038),
        (1.,-.383,.332*s,.123,-.382,.331*s,.12)],m,detail)


def tail(m,detail):
    for s in (-1,1):
        reach=.277 if s<0 else .21
        depth=.206 if s<0 else .155
        t=np.linspace(0.,1.,18 if detail else 10)
        tip=-.069*t-.068*np.sin(t*2.73)
        root=-.005-reach*(t**1.329)
        high=s*(.011+depth*np.sin(1.568*t)**1.29)
        low=s*depth*(t**2.896)
        k=len(t)
        a=np.stack((root,-.023*np.sin(pi*t),high),axis=-1)
        b=np.stack((tip*(1.-t)-t*reach,.017*np.sin(pi*t),low),axis=-1)
        pts=np.stack((a,.561*a+.439*b,b),axis=1)
        pts[:,1,1]+=.013*np.sin(t*pi)
        idx=np.zeros((k-1,2),int)
        idx[:,0]=1
        idx[-3:,:]=2
        mesh('Goldfin • scissor',pts.reshape(-1,3).tolist(),quads(3,k,cyclic=False),
             [m.saffron,m.bronze,m.glass],material_indices=idx.ravel())
        line('Goldfin • tail rim',a,.0041,m.edge,sides=1)
        line('Goldfin • tail vane',pts[:,1],.0028,m.edge,sides=1)
        line('Goldfin • tail wire',b,.0029,m.bronze,sides=1)
    ball('Goldfin • swivel',ZERO,(.036,.026,.025),m.bronze,n=18)
    torus('Goldfin • tail ring',ZERO,.025,.0047,m.edge,rot=(0.,pi/2,0.),n=17,sides=5)


def original(detail):
    m=metals()
    with collection('Goldfin  •  Body',False) as body:
        fuselage(m,detail)
    with collection('Goldfin  •  Tail',False) as aft:
        tail(m,detail)
    with collection('Goldfin  •  Port',False) as port:
        wing(m,-1,detail)
    with collection('Goldfin  •  Starboard',False) as starboard:
        wing(m,1,detail)
    return (body,aft,port,starboard)


def instance_rig():
    """Every three loose points encode one scaled local frame. The sampled points
    roll and bend in 3-D, leaving mesh topology and instance IDs constant."""
    tree=bpy.data.node_groups.new('The goldfins  •  Moving frames','GeometryNodeTree')
    tree.interface.new_socket(name='Tracks',in_out='INPUT',socket_type='NodeSocketGeometry')
    socket=tree.interface.new_socket(name='Casting',in_out='INPUT',socket_type='NodeSocketCollection')
    tree.interface.new_socket(name='Swimmers',in_out='OUTPUT',socket_type='NodeSocketGeometry')
    def make(kind,x,y,label):
        ob=tree.nodes.new(kind)
        ob.location=(x,y)
        ob.label=label
        ob.width=165.
        return ob
    link=tree.links.new
    entry=make('NodeGroupInput',-1340,524,'Three marks per casting')
    index=make('GeometryNodeInputIndex',-1340,144,'Sample')
    pos=make('GeometryNodeInputPosition',-1340,-201,'Position')
    # Select the origins, then read the forward and up vectors of each swimmer.
    mask=make('ShaderNodeMath',-1062,842,'Triplets')
    mask.operation='MODULO'
    link(index.outputs[0],mask.inputs[0])
    mask.inputs[1].default_value=3.
    ok=make('ShaderNodeMath',-573,837,'First point')
    ok.operation='LESS_THAN'
    ok.inputs[1].default_value=.5
    link(mask.outputs[0],ok.inputs[0])
    vectors=[]
    for i,y in enumerate((301,-215)):
        calc=make('ShaderNodeMath',-1085,y,'Offset '+str(1+i))
        calc.operation='ADD'
        link(index.outputs[0],calc.inputs[0])
        calc.inputs[1].default_value=1.+i
        read=make('GeometryNodeSampleIndex',-858,y,'Bow' if i==0 else 'Dorsal')
        read.data_type='FLOAT_VECTOR'
        link(entry.outputs[0],read.inputs['Geometry'])
        link(calc.outputs[0],read.inputs['Index'])
        link(pos.outputs[0],read.inputs['Value'])
        vector=make('ShaderNodeVectorMath',-604,y,'Direction' if i==0 else 'Bank')
        vector.operation='SUBTRACT'
        link(read.outputs[0],vector.inputs[0])
        link(pos.outputs[0],vector.inputs[1])
        vectors.append(vector.outputs[0])
    x=make('FunctionNodeAlignRotationToVector',-347,204,'Heading')
    x.axis='X'
    z=make('FunctionNodeAlignRotationToVector',-99,183,'Roll')
    z.axis='Z'
    z.pivot_axis='X'
    link(vectors[0],x.inputs['Vector'])
    link(x.outputs[0],z.inputs[0])
    link(vectors[1],z.inputs['Vector'])
    size=make('ShaderNodeVectorMath',-325,484,'Length')
    size.operation='LENGTH'
    link(vectors[0],size.inputs[0])
    original=make('GeometryNodeCollectionInfo',-77,726,'Original')
    link(entry.outputs[1],original.inputs[0])
    copies=make('GeometryNodeInstanceOnPoints',210,521,'Silver and brass')
    link(entry.outputs[0],copies.inputs['Points'])
    link(original.outputs[0],copies.inputs['Instance'])
    link(ok.outputs[0],copies.inputs['Selection'])
    link(z.outputs[0],copies.inputs['Rotation'])
    link(size.outputs[1],copies.inputs['Scale'])
    output=make('NodeGroupOutput',493,521,'Shoal')
    link(copies.outputs[0],output.inputs[0])
    return tree,socket.identifier


def norm(a):
    return np.linalg.norm(a,axis=-1,keepdims=True)


def unit(a):
    return a/np.maximum(1.e-9,norm(a))


def parts(x,y,t):
    return x*np.cos(t)+y*np.sin(t),y*np.cos(t)-x*np.sin(t)


class School:
    def __init__(self,detail=False,cast=None):
        self.tree,self.id=instance_rig()
        self.casts=original(detail) if cast is None else cast

    def assemble(self,name,frames,centers,scales,phase,heading=None,bank=None,up=None,flicker=None):
        frames=list(frames)
        centers=np.array(centers)
        count=centers.shape[1]
        assert centers.shape==(len(frames),count,3)
        v=np.gradient(centers,frames,axis=0)
        if heading is None:
            heading=v
        x=unit(np.asarray(heading))
        up=np.array([0.,0.,1.]) if up is None else np.asarray(up)
        y=unit(np.cross(up,x))
        z=np.cross(x,y)
        if bank is None:
            acc=np.gradient(v,frames,axis=0)
            bank=np.clip((acc*y).sum(-1)/np.maximum(.001,norm(v)[:,:,0])*-4.75,-1.219,1.219)
        y,z=parts(y,z,np.asarray(bank)[...,None])
        size=np.asarray(scales)[...,None]
        ph=np.asarray(phase)[...,None]
        speed=1. if flicker is None else np.asarray(flicker)[...,None]
        x,y=parts(x,y,speed*.061*np.sin(ph-.809))
        scaled=centers
        body=(scaled,x,z)
        tx,_=parts(x,y,.437*np.sin(ph-2.256)*speed)
        tail=(centers+size*(PEDUNCLE[0]*x+PEDUNCLE[2]*z),tx,z)
        fins=[]
        for s in (-1,1):
            joint=centers+size*(HINGE[0]*x+s*HINGE[1]*y+HINGE[2]*z)
            sweep=s*(.076+.095*np.sin(ph*.42+.72))+.036*np.sin(ph-.437)
            a,b=parts(x,y,sweep)
            _,c=parts(b,z,s*(.124+.157*np.sin(ph*.52+s*.37)))
            fins.append((joint,a,c))
        for cast,(o,a,b),piece in zip(self.casts,(body,tail,*fins),('body','tail','port','starboard')):
            raw=np.stack((o,o+a*size,o+b*size),axis=2).reshape(len(frames),-1,3)
            if not np.isfinite(raw).all():
                raise ValueError('Non-finite fish coordinates')
            data=dict(zip(frames,raw))
            points=mesh(name+' • '+piece,raw[0].tolist(),[],None,smooth=False)
            shape_film(points,frames,data.__getitem__)
            mod=points.modifiers.new('School of '+str(count),'NODES')
            mod.node_group=self.tree
            getattr(mod.properties.inputs,self.id).value=cast
            points['Fish']=count
