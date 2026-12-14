"""Measure a camera or moving point against actual evaluated scenery, including linked instances.
Run with Blender -b --factory-startup -P source/tools/passage.py -- 28 --probes "Note • an octave out".
"""
import sys
import argparse
from pathlib import Path
import bpy
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
sys.path.append(str(Path(__file__).resolve().parents[1]))
from editorial import select

ROOT=Path(__file__).resolve().parents[2]


def shape(ob):
    tmp=ob.to_mesh()
    try:
        return BVHTree.FromPolygons([v.co for v in tmp.vertices],
                                   [tuple(t.vertices) for t in tmp.loop_triangles],all_triangles=True)
    finally:
        ob.to_mesh_clear()


def report(shot,probes,threshold,step):
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/'scenes'/(shot.name+'.blend')),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    occupants=[s.camera]+[s.objects[p] for p in probes]
    moving_parts={ob.name for actor in occupants[1:] for ob in actor.children_recursive}
    solid={}
    minima={p.name:(float('inf'),0,'') for p in occupants}
    for f in range(s.frame_start,s.frame_end+1,step):
        s.frame_set(f)
        dg=bpy.context.evaluated_depsgraph_get()
        positions={ob.name:ob.matrix_world.translation.copy() for ob in occupants}
        for it in dg.object_instances:
            ob=it.object
            if ob.type not in ('MESH','CURVE') or not ob.visible_camera:
                continue
            if ob.name in moving_parts:
                continue
            if ob.name.startswith(('Note •','Call •','Chorus •','Singing fin ','Bell • note','Bell • foam')):
                continue
            vertices=ob.bound_box
            a,b=V(vertices[0]),V(vertices[6])
            m=it.matrix_world
            c=m@((a+b)*.5)
            bound=max(m.to_scale())*(a-b).length*.5
            if all((pt-c).length>bound+threshold for pt in positions.values()):
                continue
            inv=m.inverted_safe()
            factor=min(m.to_scale())
            tree=None
            for key,p in positions.items():
                q=inv@p
                d2=sum(max(0.,a[i]-q[i],q[i]-b[i])**2 for i in range(3))
                if d2*factor**2>threshold**2:
                    continue
                if tree is None:
                    ident=ob.original.name
                    if ident not in solid:
                        tree=shape(ob)
                        if not ob.modifiers and not getattr(ob.data,'shape_keys',None):
                            solid[ident]=tree
                    else:
                        tree=solid[ident]
                hit,_,_,_=tree.find_nearest(q)
                if hit is None:
                    continue
                dist=(m@hit-p).length
                if dist<.12:
                    print('CONTACT',key,f,ob.name,round(dist,5),flush=True)
                if dist<minima[key][0]:
                    minima[key]=dist,f,ob.name
    for k,(clearance,f,other) in minima.items():
        if other:
            print('NEAREST',k,f,round(clearance,4),other)
        else:
            print('CLEAR',k,'>',threshold)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('takes')
    p.add_argument('--probes',nargs='*',default=[])
    p.add_argument('--range',type=float,default=1.2)
    p.add_argument('--step',type=int,default=1)
    options=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    for shot in select(options.takes):
        report(shot,options.probes,options.range,options.step)
