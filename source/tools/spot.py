"""Spot the stereo field from the native Blender negative. The camera is the
listener. Read the actual keyed head, moving wing tips, fins and instanced casts,
including any changes to their animation since the original staging.

Run in Blender in background mode, with an optional shot list after --.
"""
from pathlib import Path
import sys
import time
import os
import numpy as np
import bpy
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'source'))
from editorial import select
from railway import GONG

DEFAULT='2,6,9-19,25,27-49'
LOCATION=ROOT/'audio/paths'
POINTS={
    'pip':'Pip • head','cap':'Pin • keeper','bubble':'Bubble • stubborn',
    'pearl':'Bubble • once more','gift':'Gift • afloat',
    'call':'Note • an octave out','bass':'Note • round 1',
    'treble':'Note • round 2','high':'Note • round 3',
    'letter':'Special delivery','seal':'Mail • signet','ticket':'Ticket • admit one',
    'dot':'Dot • twitch','near_tip':'Mail • pleat +1 10','far_tip':'Mail • pleat -1 10',
}


def guides(flock):
    """World origin and tips of the local X and Z axes, before instancing."""
    key=flock.data.shape_keys
    blocks=key.key_blocks
    count=len(blocks[0].data)
    data=np.zeros((count,3),dtype=np.float32)
    work=np.empty_like(data)
    total=0.
    for b in blocks[1:]:
        if abs(b.value)<1.e-6:
            continue
        b.data.foreach_get('co',work.ravel())
        total+=b.value
        data+=work*b.value
    if abs(1.-total)>1.e-5:
        blocks[0].data.foreach_get('co',work.ravel())
        data+=work*(1.-total)
    m=np.array(flock.matrix_world)
    return (data@m[:3,:3].T+m[:3,3]).reshape(-1,3,3)


def unit(a):
    return a/np.maximum(1.e-7,np.linalg.norm(a,axis=1))[:,None]


def goldfins(cast):
    """The sweep of a fish's own hinge, independent of its whole-body roll.
    Axis length gives the scale of the mechanism and therefore its register.
    """
    body,tail,port,starboard=[guides(item) for item in cast]
    x=body[:,1]-body[:,0]
    z=body[:,2]-body[:,0]
    y=unit(np.cross(z,x))
    sweep=np.sum(y*unit(tail[:,1]-tail[:,0]),axis=-1)
    base=np.sum(y*unit(starboard[:,2]-starboard[:,0]),axis=-1)
    far=np.sum(y*unit(port[:,2]-port[:,0]),axis=-1)
    return np.column_stack((body[:,0],np.linalg.norm(x,axis=-1),sweep,far-base))


def tracks(scene):
    cam=scene.camera
    tracked={name:scene.objects[label] for name,label in POINTS.items() if label in scene.objects}
    figures={name:scene.objects[name+' • swimming'] for name in ('Purl','Atlas')
             if name+' • swimming' in scene.objects}
    leaders=sorted((o for o in scene.objects if o.name.startswith('A scale in E flat')
                    and o.name.endswith(' • body') and 'Fish' in o),key=lambda o:-o.name.count('fore'))
    cast=[[scene.objects[o.name.removesuffix('body')+part]
           for part in ('body','tail','port','starboard')] for o in leaders]
    shoals=[o for o in scene.objects if o.name.startswith('Bearing ') and o.name.endswith(' • body')]
    passage=[o for o in scene.objects if 'Scale • m' in o]
    bridges=sorted((o for o in scene.objects if o.name.startswith('Viaduct • ') and o.type=='EMPTY'),
                   key=lambda o:o.name)
    post=[o for o in scene.objects if o.name.startswith('Post • mail coach')]
    letters=sorted((o for o in scene.objects if o.name.startswith('Air post ')),key=lambda o:o.name)
    waves=[o for o in scene.objects if o.type=='EMPTY' and o.name.endswith(' • crest')
           and o.name.startswith(('Signal ','Chorus • ','Bell • note '))]
    jets=[o for o in scene.objects if o.type=='EMPTY' and o.name.startswith('Tongue ')]
    for f in range(scene.frame_start,scene.frame_end+1):
        scene.frame_set(f)
        m=cam.matrix_world
        rot=m.to_3x3().normalized()
        rec=dict(frame=f,eye=tuple(m.translation),right=tuple(rot.col[0]),up=tuple(rot.col[1]),
                 front=tuple(-rot.col[2]),span=.5*cam.data.sensor_width/cam.data.lens)
        for name,object_ in tracked.items():
            rec[name]=tuple(object_.matrix_world.translation)
        if 'letter' in tracked:
            envelope=tracked['letter'].matrix_world.inverted()
            # The paper flaps in its own frame even as it banks through the shot.
            rec['pleat']=(envelope@tracked['near_tip'].matrix_world.translation).y
        for o in jets:
            rec['jet_'+o.name.split()[-1]]=tuple(o.matrix_world.translation)
        for o in waves:
            x=o.matrix_world
            name=o.name.split(' • crest')[0]
            label=name.split()[0].lower()+'_'+name.split()[-1]
            rec[label]=(*tuple(x.translation),*tuple(x.to_3x3().col[2].normalized()),x.to_scale()[0])
        for name,arm in figures.items():
            prefix=name.lower()
            space=arm.matrix_world
            rec[prefix]=tuple(space.translation)
            for index,label in ((10,'tail'),(14,'port'),(18,'starboard')):
                end=arm.pose.bones['Rib %02d'%index].tail
                rec[prefix+'_'+label]=tuple(space@end)
        if cast:
            swimmers=np.concatenate([goldfins(group) for group in cast])
            rec['fish']=swimmers[:,:3]
            rec['action']=swimmers[:,3:]
        if shoals:
            # The rose is a distant diffuse source. Spot a surviving guide point
            # in each coil, then the centroid and extent of each of the choirs.
            arc=[]
            for group in shoals:
                pts=guides(group)[:,0]
                arc.append(pts[::max(1,len(pts)//18)])
            rec['glitter']=np.concatenate(arc)
        if passage:
            rec['pod']=[tuple(o.matrix_world.translation) for o in passage]
            rec['size']=[o['Scale • m'] for o in passage]
        if bridges:
            rec['viaduct']=[tuple(o.matrix_world.translation) for o in bridges]
        if letters:
            rec['airmail']=[tuple(o.matrix_world.translation) for o in letters]
        for o in post:
            line=o.parent.parent.name.split()[-1].replace('–','_')
            rec['post_'+line]=tuple(o.matrix_world @ Vector((0.,0.,1.32)))
            if line=='00_01':
                for end in (-1,1):
                    rec[f'gong_{end}']=tuple(o.matrix_world @ Vector((end*GONG,0.,1.995)))
        yield rec


def record(take):
    start=time.perf_counter()
    path=ROOT/'scenes'/(take.name+'.blend')
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    scene=bpy.context.scene
    if scene.get('Take')!=take.name:
        raise RuntimeError('Wrong scene for '+take.name)
    rows=list(tracks(scene))
    if len(rows)!=take.duration:
        raise ValueError('The frame range has changed')
    data={k:np.asarray([r[k] for r in rows],dtype=np.float32) for k in rows[0]}
    if any(not np.isfinite(v).all() for v in data.values()):
        raise ValueError('Invalid coordinates in '+take.name)
    tmp=LOCATION/(take.name+'.tmp.npz')
    np.savez_compressed(tmp,**data)
    os.replace(tmp,LOCATION/(take.name+'.npz'))
    print('SPOT',take.name,len(rows),'frames',round(time.perf_counter()-start,2),'s',
          ' '.join(list(data)[6:]),flush=True)


if __name__=='__main__':
    options=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    LOCATION.mkdir(parents=True,exist_ok=True)
    for shot in select(options[0] if options else DEFAULT):
        record(shot)
