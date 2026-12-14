"""Check the invitation against the mouse and the mail window, in the paper frame.
Use the exact keyframed position of each rigid panel and the evaluated body mesh.
Run in Blender with an optional range of take numbers after --.
"""
from pathlib import Path
import sys
from collections import defaultdict
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import numpy as np

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'source'))
from editorial import select


def geometry(ob):
    obj=ob.to_mesh()
    try:
        co=np.empty(3*len(obj.vertices),dtype=np.float32)
        obj.vertices.foreach_get('co',co)
        triangles=np.empty(3*len(obj.loop_triangles),dtype=np.int32)
        obj.loop_triangles.foreach_get('vertices',triangles)
        return co.reshape(-1,3),triangles.reshape(-1,3)
    finally:
        ob.to_mesh_clear()


def check(shot):
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/'scenes'/(shot.name+'.blend')),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    letter=s.objects['Special delivery']
    cache={}
    hits=defaultdict(list)
    panels=tuple(ob for ob in letter.children_recursive if ob.type=='MESH' and
                 ob.name.startswith(('Mail • back','Mail • side fold','Mail • bottom fold',
                    'Mail • flap','Mail • wing','Mail • gusset','Mail • wax')))
    for f in range(shot.first,min(shot.end,6531)):
        s.frame_set(f)
        dg=bpy.context.evaluated_depsgraph_get()
        ref=letter.matrix_world.inverted()
        def surface(ob,mat):
            if ob.name not in cache:
                cache[ob.name]=geometry(ob)
            verts,tris=cache[ob.name]
            m=np.array(ref@mat)
            co=verts@m[:3,:3].T+m[:3,3]
            return co,tris,co.min(0),co.max(0)
        allplates={}
        for actor in panels:
            ob=actor.evaluated_get(dg)
            allplates[ob.name]=surface(ob,ob.matrix_world)
        part={}
        for it in dg.object_instances:
            ob=it.object
            if ob.type!='MESH' or not ob.name.startswith(('Dot •','Post •')):
                continue
            if (it.matrix_world.translation-letter.matrix_world.translation).length>2.45:
                continue
            if not ob.name.startswith('Dot') and not it.is_instance:
                continue
            co,tris,lo,hi=surface(ob,it.matrix_world)
            if lo[1]>.193 or hi[1]<-.182 or lo[2]>.43 or hi[2]<-.45:
                continue
            tree=None
            for name,(p,t,a,b) in allplates.items():
                if np.any(lo>b) or np.any(hi<a):
                    continue
                if tree is None:
                    tree=BVHTree.FromPolygons(co,tris,all_triangles=True)
                if name not in part:
                    part[name]=BVHTree.FromPolygons(p,t,all_triangles=True)
                if len(part[name].overlap(tree)):
                    hits[(ob.name.split('.')[0],name.split('.')[0])].append(f)
    print(shot.name,len(panels),'panels against',len(cache)-len(panels),'sets',flush=True)
    for objects,nums in sorted(hits.items()):
        print(*objects,'at',min(nums),max(nums),len(set(nums)),'frames',flush=True)


def opening(shot):
    """Check the inside of the actual envelope every quarter frame as the card
    clears the mouth. Exclude ink and trim laid into the paper, and the crease
    which attaches the flap to the back.
    """
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/'scenes'/(shot.name+'.blend')),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    root=s.objects['Special delivery']
    panels=[ob for ob in root.children_recursive if ob.type=='MESH' and ob.name.startswith('Mail • ')]
    parts=('ticket','wax','flap','bottom fold','side fold','gusset','back','crease','wing')
    meshes={}
    for ob in panels:
        name=ob.name[7:].split('.')[0]
        if name in parts:
            meshes[ob]=(name,*geometry(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())))
    if {v[0] for v in meshes.values()}!=set(parts):
        raise ValueError(sorted(v[0] for v in meshes.values()))
    hits=defaultdict(list)
    for j in range(4*6790,4*6874):
        s.frame_set(j//4,subframe=(j%4)/4)
        inv=root.matrix_world.inverted()
        geometry_cache={}
        for ob,(name,v,t) in meshes.items():
            m=np.array(inv@ob.matrix_world)
            p=v@m[:3,:3].T+m[:3,3]
            geometry_cache[ob.name]=(name,p,t,p.min(0),p.max(0))
        trees={}
        def surface(label):
            if label not in trees:
                _,p,t,*_=geometry_cache[label]
                trees[label]=BVHTree.FromPolygons(p,t,all_triangles=True)
            return trees[label]
        for actor,(first,_,_,lo,hi) in geometry_cache.items():
            if first not in ('wax','ticket','flap'):
                continue
            for other,(second,_,_,a,b) in geometry_cache.items():
                if actor==other or second=='ticket' or np.any(lo>b) or np.any(hi<a):
                    continue
                if first!='ticket' and second in ('flap','crease','wax'):
                    continue
                if surface(actor).overlap(surface(other)):
                    hits[first,second].append(j/4)
    for pair,when in sorted(hits.items()):
        print(*pair,min(when),max(when),len(when),'subframes',flush=True)
    print(shot.name,len(meshes),'paper panels',len(hits),'unexpected contacts',flush=True)
    if hits:
        raise RuntimeError('Paper interpenetration')


if __name__=='__main__':
    for take in select(sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else '91-93'):
        if take.name.startswith('95'):
            opening(take)
        elif take.name[:2] in ('91','92','93'):
            check(take)
        else:
            raise ValueError('Choose the carriage or ticket take')
