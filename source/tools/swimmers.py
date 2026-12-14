"""Clearance of the two character meshes after rig evaluation, in metres.
Negative values are penetration. The first rings of both noses are included densely.
"""
import argparse
import sys
from pathlib import Path
import bpy
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
import numpy as np
sys.path.append(str(Path(__file__).resolve().parents[1]))
from editorial import select

ROOT=Path(__file__).resolve().parents[2]


def bodies(scene,name):
    return [o for o in scene.objects if o.name.startswith(tuple(name+' • '+n for n in
             ('body','flipper','fluke','dorsal')))]


def coords(ob,dg,faces=False):
    o=ob.evaluated_get(dg)
    m=o.data
    xyz=np.empty((len(m.vertices),3),np.float32)
    m.vertices.foreach_get('co',xyz.ravel())
    mw=np.array(o.matrix_world)
    xyz=xyz@mw[:3,:3].T+mw[:3,3]
    if faces:
        tri=np.empty((len(m.loop_triangles),3),np.int32)
        m.loop_triangles.foreach_get('vertices',tri.ravel())
        return xyz,tri
    return xyz


def tower_clearance(scene,step):
    """Enclose gallery, crown, flag and vane with a conservative stepped hull."""
    hull=((6.01,2.22),(3.24,5.92),(2.21,8.54))
    best={name:(999.,0,'') for name in ('Purl','Atlas')}
    for f in range(scene.frame_start,scene.frame_end+1,step):
        scene.frame_set(f)
        dg=bpy.context.evaluated_depsgraph_get()
        for name in best:
            for o in bodies(scene,name):
                xyz=coords(o,dg)
                r=np.hypot(xyz[:,0],xyz[:,1])
                for radius,top in hull:
                    dx=r-radius
                    dz=xyz[:,2]-top
                    d=np.hypot(dx.clip(0),dz.clip(0))+np.minimum(0,np.maximum(dx,dz))
                    clearance=d.min()
                    if clearance<best[name][0]:
                        best[name]=clearance,f,o.name
    for name,(d,f,part) in best.items():
        print('TOWER',name,round(float(d),4),f,part,flush=True)


def test(scene,f,dense):
    scene.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get()
    purl=bodies(scene,'Purl')
    pieces=[]
    for o in purl:
        xyz=coords(o,dg)
        if o.name.endswith('body') and dense:
            pieces.append(np.concatenate((xyz[:1800:3],xyz[1800::29])))
        else:
            pieces.append(xyz[::13 if dense else 31])
    pts=np.concatenate(pieces)
    low,high=np.min(pts,axis=0),np.max(pts,axis=0)
    best=(12.,'-',V())
    for o in bodies(scene,'Atlas'):
        xyz,faces=coords(o,dg,True)
        clip=np.minimum(np.maximum(xyz-high,low-xyz),26.)
        near=clip.max(1)<max(1.4,best[0]+1.)
        if not near.any():
            continue
        faces=faces[np.any(near[faces],axis=1)]
        tree=BVHTree.FromPolygons(xyz.tolist(),faces.tolist(),all_triangles=True)
        for point in pts:
            co,n,idx,d=tree.find_nearest(point,max(.74,best[0]+.33))
            if co is None:
                continue
            if (V(point)-co).dot(n)<0.:
                d=-d
            if d<best[0]:
                best=(d,o.name,co)
    return best


def check(take,opt):
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/'scenes'/(take.name+'.blend')),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    if opt.tower:
        tower_clearance(s,opt.step)
    worst=12.
    for f in range(max(take.first,opt.start),min(take.end,opt.end),opt.step):
        d,name,where=test(s,f,opt.dense)
        if d<1.8 or f%10==0:
            print('FIT',f,f'{d:.4f}',name,'at',*(round(i,2) for i in where),flush=True)
        if d<worst:
            worst=d
            frame=f
    if worst<12.:
        print('NEAREST',take.name,frame,round(worst,4))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('takes')
    p.add_argument('--step',type=int,default=1)
    p.add_argument('--start',type=int,default=0)
    p.add_argument('--end',type=int,default=10000)
    p.add_argument('--dense',action='store_true')
    p.add_argument('--tower',action='store_true')
    opt=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    for take in select(opt.takes):
        check(take,opt)
