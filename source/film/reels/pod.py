"""Passage of the great families. Deformed collection instances share performances,
but every body follows its own current. Positions and attitude in global metres.
"""
from dataclasses import dataclass
from functools import lru_cache
from performance import *
from swimmer import Swimmer
from lightplay import fin_tip,coverage,shape_film,light_thread,no_shadow,normalize_rows
from reels.migration import ATLAS_SIZE,RANGE,CREST,chase,above


# Longitudes, widths and altitudes. The innermost current is the youngest.
# Radius, altitude, families, nominal scale, forward speed, radial displacement, phase.
CURRENTS=(
    (51.,25.7,11,3.93,.467,3.1,.319),
    (78.,34.6,12,5.28,.584,4.6,.447),
    (103.,42.7,12,6.83,.735,5.8,.183),
    (131.,39.6,13,8.13,.827,4.4,.614),
    (162.,58.3,14,9.18,1.053,4.7,.175),
    (197.,42.5,15,10.15,1.141,6.8,.336),
    (236.,37.7,18,11.02,1.267,7.3,.289),
    (278.,57.4,19,11.85,1.37,8.5,.527),
    (329.,36.4,23,12.71,1.56,9.8,.9))
DATES=np.arange(4482,4865)
# Three shades of ultramarine, celadon, periwinkle, mulberry, rose, and dawn.
GLAZES=(('121845','294ba2','83efff'),('081f35','236875','87e9cb'),
        ('1a1648','4b4396','a591f7'),('301438','6d336e','eb9be4'),
        ('081743','19668e','39c5ed'),('272155','5653ad','f2b3d6'),
        ('0c2843','136fa3','63e6ee'),('402745','995265','ffd7b9'))


@dataclass
class Dancer:
    name:str
    cast:int
    size:float
    loc:np.ndarray
    rot:np.ndarray
    near:float


def derivative(loc,wave):
    direction=np.gradient(loc,axis=0)
    horizontal=np.hypot(direction[:,0],direction[:,1])
    yaw=np.unwrap(np.arctan2(direction[:,1],direction[:,0]))+pi
    pitch=np.arctan2(direction[:,2],horizontal)+.033*np.sin(wave*1.57)
    roll=.116+.23*np.sin(wave*.419)+.061*np.cos(wave*2.42)
    return np.stack([roll,pitch,yaw],axis=-1)


def family(rng,i,j):
    radius,altitude,count,size,speed,width,phase=CURRENTS[i]
    q=DATES-4786
    a=phase+(j+rng.uniform(-.152,.152))*tau/count+q*(speed/radius)
    w=rng.uniform(-pi,pi)+q*rng.uniform(.021,.043)
    v=.62+.452*rng.random()
    large=size*v
    r=radius+width*np.sin(2.384*a+i*1.47)+.248*width*np.sin(w*.4)
    z=altitude+4.283*np.sin(3.*a+i)+5.632*np.sin(w*.67)+1.137*np.sin(w*1.53)
    nx=r*np.cos(a)
    ny=r*np.sin(a)
    pos=np.column_stack((nx,ny,z))
    cast=(i+3*j+(j//5))%8
    yield Dancer(f'Course {i+1:02}.{j+1:02} • adult',cast,large,pos,derivative(pos,w),0.)
    # Young in the updraft. Stay above the parent's pectorals as they roll.
    n=rng.choice((0,0,0,1,1,1,2))
    s=rng.choice((-1,1))
    for k in range(n):
        little=large*rng.uniform(.204,.448)
        b=a-(.53+1.127*k+.271*np.sin(w+.138*k))*large/r
        rr=r+(1.-2.*k)*s*large*(.773+.213*np.cos(.87*w))
        h=z+large*(1.55+.77*k+.18*np.sin(w*1.283-.19))+.285*np.cos(2.741*w)
        kid=np.column_stack((rr*np.cos(b),rr*np.sin(b),h))
        yield Dancer(f'Course {i+1:02}.{j+1:02} • calf {k+1}',
                     8+(cast+k*2)%5,little,kid,derivative(kid,1.497*w+k),0.)


def centres(pos,scale):
    # Three swept spheres enclose head, flippers, and the curved end of the spine.
    velocity=normalize_rows(np.gradient(pos,axis=0))
    centers=pos[:,None,:]-velocity[:,None,:]*scale*np.array([.573,1.912,3.373])[None,:,None]
    return centers,scale*np.array([.923,1.597,1.239])


def clear(body,hull):
    points,radii=body
    other,widths=hull
    d=(points[:,:,None,:]-other[:,None,:,:])
    gap=np.sqrt(np.sum(d*d,axis=3))-radii[None,:,None]-widths[None,None,:]
    return gap.min()


def sight(eye,mark,start,end,room,depth):
    """An extended viewing cone leaves clear water around each lead silhouette."""
    active=(DATES>=start)&(DATES<end)
    eye=eye[active,None,:]
    offset=mark[active,None,:]-eye
    length=np.linalg.norm(offset,axis=2)
    unit=offset/length[:,:,None]
    def blocked(hull):
        centers,radii=hull
        d=centers[active]-eye
        along=np.einsum('ijk,ijk->ij',d,unit)
        gap=np.linalg.norm(d-along[:,:,None]*unit,axis=2)-radii
        return ((along>0.)&(along<length+depth)&(gap<room*(.69+.31*along/length))).any()
    return blocked


@lru_cache(None)
def company():
    # Test the whole rehearsal once. A ring moves as one, so selected families
    # and turn phases are identical on the two sides of the lens change.
    big=np.array([RANGE(f) for f in DATES])
    calf=np.array([CREST(f) for f in DATES])
    eye=np.array([(chase(f) if f<4683 else above(f))[0] for f in DATES])
    family_hulls=[centres(big,ATLAS_SIZE),centres(calf,.954)]
    leading=sight(eye,calf,4518,4704,3.15,144.)
    following=sight(eye,big,4555,4714,8.1,20.)
    rng=np.random.default_rng(74113)
    out=[]
    for i,row in enumerate(CURRENTS):
        for j in range(row[2]):
            for actor in family(rng,i,j):
                hull=centres(actor.loc,actor.size)
                camera=clear(hull,(eye[:,None,:],np.array([.71])))
                actor.near=camera
                if camera<1.86 or any(clear(hull,h)<.29 for h in family_hulls):
                    continue
                if leading(hull) or following(hull):
                    continue
                out.append(actor)
    return out


def original(index,frames,detail=0):
    # The skeleton enters the view layer while the rest pose is edited.
    # Unlink the source collection when it is ready to be instanced.
    name='Tide • voice '+str(index+1)
    with collection(name) as cast:
        whale=Swimmer(adult=index<8,detail=detail,name=name,
               livery=GLAZES[index%8],seed=817+index*41)
        trajectories={s:[] for s in (-1,1)}
        rng=np.random.default_rng(index*143+41)
        phase=rng.random()*tau
        rate=rng.uniform(.043,.074)*(1. if index<8 else 1.47)
        for f in frames:
            u=(f-4482)*rate+phase
            bright=sing(f,'farewell',3.16,13.,.519,mode=index%4)
            chime=.371+.231*sin(.083*f+phase)**2+.916*bright
            whale.pose(u,.768+.127*cos(u*.49),.183+.144*sin(u*.211),
                       .293+.309*cos(u*.926),.13*sin(u*1.37),
                       blink(f,4529+index*6,4648+index*7,4784+index*4,down=5.,up=6.2),
                       (-.672,.118+.237*sin(u)),chime,f)
            for i,ma in enumerate(whale.song):
                key(ma.node_tree.nodes['Light'].inputs['Strength'],f,
                    default_value=5.212+3.12*sin(.081*f-i*.937+phase)**2+13.*bright)
            for s in (-1,1):
                trajectories[s].append(tuple(fin_tip(whale,s)))
    scene().collection.children.unlink(cast)
    return cast,np.stack((trajectories[-1],trajectories[1]),axis=1)


def rotate_many(angles,v):
    # XYZ Euler transforms over the two world-space marks of each fin.
    x,y,z=np.moveaxis(v,-1,0)
    for axis in range(3):
        a=angles[:,axis,None]
        c,s=np.cos(a),np.sin(a)
        if axis==0:
            y,z=c*y-s*z,s*y+c*z
        if axis==1:
            x,z=c*x+s*z,-s*x+c*z
        if axis==2:
            x,y=c*x-s*y,s*x+c*y
    return np.stack((x,y,z),axis=2)


def resonance(frames):
    """Light propagates through the schools from the bell. Sample in world
    coordinates, including on instanced skins that share a deformation rig.
    """
    grp=bpy.data.node_groups.new('Migration • the great bell','ShaderNodeTree')
    grp.interface.new_socket(name='Radius',in_out='INPUT',socket_type='NodeSocketFloat')
    grp.interface.new_socket(name='Response',in_out='OUTPUT',socket_type='NodeSocketFloat')
    wave=grp.nodes.new('NodeGroupInput')
    out=grp.nodes.new('NodeGroupOutput')
    wave.location=(-967,-44)
    out.location=(143,170)
    pos=node(grp,'NewGeometry',-1194,357,'Position')
    flat=node(grp,'VectorMath',-952,357,'In plan')
    flat.operation='MULTIPLY'
    grp.links.new(pos.outputs['Position'],flat.inputs[0])
    flat.inputs[1].default_value=(1.,1.,0.)
    length=node(grp,'VectorMath',-751,357,'Radius')
    length.operation='LENGTH'
    grp.links.new(flat.outputs[0],length.inputs[0])
    sub=node(grp,'Math',-561,274,'Swell')
    sub.operation='SUBTRACT'
    grp.links.new(wave.outputs[0],sub.inputs[0])
    grp.links.new(length.outputs['Value'],sub.inputs[1])
    absolute=node(grp,'Math',-368,253,'Leading and trailing edges')
    absolute.operation='ABSOLUTE'
    grp.links.new(sub.outputs[0],absolute.inputs[0])
    pulse=node(grp,'MapRange',-129,251,'Decay')
    pulse.interpolation_type='SMOOTHSTEP'
    for sock,value in zip(list(pulse.inputs)[1:5],(0.,61.17,1.,0.)):
        sock.default_value=value
    grp.links.new(absolute.outputs[0],pulse.inputs[0])
    grp.links.new(pulse.outputs[0],out.inputs[0])
    for mat in bpy.data.materials:
        if not mat.name.startswith('Tide • voice') or not mat.name.endswith((' • lights',' • cold stars')):
            continue
        nt=mat.node_tree
        end=nt.nodes['Material Output']
        existing=end.inputs['Surface'].links[0].from_socket
        g=nt.nodes.new('ShaderNodeGroup')
        g.location=(-573,-161)
        g.node_tree=grp
        for f in frames:
            key(g.inputs[0],f,default_value=(f-4808.)*146./24.-9.)
        cold=mat.name.endswith('cold stars')
        mult=node(nt,'Math',-352,-151,'Bell')
        mult.operation='MULTIPLY'
        nt.links.new(g.outputs[0],mult.inputs[0])
        mult.inputs[1].default_value=127. if cold else 164.
        extra=node(nt,'Emission',-117,-91,'Answer',Color=rgba('79fbff' if cold else 'ffdc69'))
        nt.links.new(mult.outputs[0],extra.inputs['Strength'])
        add=node(nt,'AddShader',164,292,'The common chord')
        end.location=(387,267)
        nt.links.new(existing,add.inputs[0])
        nt.links.new(extra.outputs[0],add.inputs[1])
        nt.links.new(add.outputs[0],end.inputs['Surface'])


def rides(u):
    group=company()
    print('PASSAGE',len(group),'swimmers, closest approach',round(min(s.near for s in group),3),flush=True)
    lo=u.frames[0]-32
    hi=u.frames[-1]
    frames=list(range(lo,hi+1))
    window=slice(lo-DATES[0],hi-DATES[0]+1)
    cast=[original(i,frames,1 if i in (1,4,6,8,10) else 0) for i in range(13)]
    if u.no==49:
        resonance(u.frames)
    wake_lines=[[],[],[]]
    with collection('Migration  •  In company'):
        for who in group:
            original_group,tips=cast[who.cast]
            ob=instance(who.name,original_group,scale=who.size)
            ob['Scale • m']=who.size
            # Sample in integer frames at the same interval as the hero paths.
            for f in u.frames:
                j=f-DATES[0]
                key(ob,f,location=who.loc[j],rotation_euler=who.rot[j])
            if who.size>2.19:
                xyz=who.loc[window,None,:]+who.size*rotate_many(who.rot[window],tips)
                wake_lines[who.cast%3].append((xyz,who.size))
    with collection('Migration  •  Celestial currents'):
        for j,group in enumerate(wake_lines):
            silk(u,group,j,lo)


def silk(u,tracks,index,lo):
    """One tapered double wake per swimmer. Advect each mark for just over a second."""
    if not tracks:
        return
    # Time, paths, coordinates.
    source=np.stack([v for v,_ in tracks],axis=1).reshape((-1,len(tracks)*2,3))
    scale=np.repeat([size for v,size in tracks],2)
    count=source.shape[1]
    lifetime=31
    ages=np.arange(0,lifetime+1,2)
    k=np.arange(count*len(ages)*4).reshape(-1,len(ages),4)
    a,b=k[:,:-1],k[:,1:]
    faces=np.stack((a,np.roll(a,-1,axis=2),np.roll(b,-1,axis=2),b),axis=3).reshape(-1,4)
    widths=scale[:,None]*(1.-ages[None,:]/lifetime)**1.56*.0047
    light=light_thread('Tide • threads '+str(index),('98f7ff','ffe49c','ffbda5')[index],3.84)
    frames=coverage(u.frames[0],u.frames[-1],3)
    def coordinates(f):
        centers=source[f-lo-ages].swapaxes(0,1).copy()
        centers[:,:,2]-=.0087*ages[None,:]
        delta=normalize_rows(np.gradient(centers,axis=1))
        axis=normalize_rows(np.cross(delta,(0.,0.,1.)))
        up=np.cross(axis,delta)
        basis=np.stack((axis,up,-axis,-up),axis=2)
        return (centers[:,:,None,:]+basis*widths[:,:,None,None]).reshape(-1,3)
    ob=no_shadow(mesh('Current • '+str(index+1),coordinates(frames[0]).tolist(),faces.tolist(),light))
    shape_film(ob,frames,coordinates)
