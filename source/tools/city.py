"""Test actual tower, mill and bridge contact against the animated whales.
The town includes collection instances. Cache static belfry meshes in world space.
"""
import argparse
import sys
from pathlib import Path

sys.path[:0]=[str(Path(__file__).resolve().parent)]
from swimmers import ROOT,bodies,coords,select,V,np,bpy,BVHTree


def landmarks(dg,names):
    for item in dg.object_instances:
        ob=item.object
        if not ob.name.startswith(names) or ob.type!='MESH':
            continue
        mesh=ob.data
        xyz=np.empty((len(mesh.vertices),3),np.float32)
        xyz_shape=np.empty((len(mesh.loop_triangles),3),np.int32)
        mesh.vertices.foreach_get('co',xyz.ravel())
        mesh.loop_triangles.foreach_get('vertices',xyz_shape.ravel())
        mat=np.array(item.matrix_world)
        xyz=xyz@mat[:3,:3].T+mat[:3,3]
        yield (ob.name,xyz.min(0),xyz.max(0),xyz,xyz_shape)


def inspect(scene,f,standing):
    scene.frame_set(int(f),subframe=f-int(f))
    dg=bpy.context.evaluated_depsgraph_get()
    sea=[*bodies(scene,'Purl'),*bodies(scene,'Atlas')]
    if not standing:
        standing.extend(landmarks(dg,('Campanile •','Viaduct • ','House • ',
                                     'Town • ','Post • permanent way')))
    sites=[*standing]
    sites.extend(landmarks(dg,('Mill • ','Post • five lights','Post • bow',
                                'Post • rolled canopy','Post • gong')))
    bounds=np.asarray([(lo,hi) for _,lo,hi,*_ in sites])
    if not len(bounds):
        return
    for obj in sea:
        xyz,tri=coords(obj,dg,True)
        a,b=xyz.min(0),xyz.max(0)
        possible=np.all((b>=bounds[:,0,:]-3.)&(a<=bounds[:,1,:]+3.),axis=1)
        for i in np.flatnonzero(possible):
            name,blo,bhi,t,tt=sites[i]
            near=((xyz>=blo-3.)&(xyz<=bhi+3.)).all(1)
            if not near.any():
                continue
            tree=BVHTree.FromPolygons(t.tolist(),tt.tolist(),all_triangles=True)
            edges=tri[near[tri].any(1)]
            body=BVHTree.FromPolygons(xyz.tolist(),edges.tolist(),all_triangles=True)
            if body.overlap(tree):
                yield (0.,f,name,obj.name,str((blo+bhi)*.5))
            else:
                distances=[tree.find_nearest(V(v),3.)[-1] for v in xyz[near]]
                gap=min((d for d in distances if d is not None),default=3.)
                yield (gap,f,name,obj.name,str((blo+bhi)*.5))


def test(take,opt):
    if opt.live:
        sys.path.insert(0,str(ROOT/'source/film'))
        from unit import Unit
        Unit(take,take.stock.paths).build()
    else:
        bpy.ops.wm.open_mainfile(filepath=str(ROOT/'scenes'/(take.name+'.blend')),load_ui=False,use_scripts=False)
    near=[]
    static=[]
    ts=np.arange(max(take.first,opt.start),min(take.end,opt.end),opt.step)
    if len(ts) and ts[-1]<take.end-1 and take.end<=opt.end:
        ts=np.append(ts,take.end-1)
    for f in ts:
        near.extend(inspect(bpy.context.scene,f,static))
    print('STREET',take.name,len(ts),'poses, potential contacts',sum(g[0]==0. for g in near),flush=True)
    for d,f,other,who,where in sorted(near)[:6]:
        print('CLOSE',f'{d:.4f}',f,other,who,where,flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('takes')
    parser.add_argument('--step',type=float,default=1.)
    parser.add_argument('--start',type=int,default=0)
    parser.add_argument('--end',type=int,default=100000)
    parser.add_argument('--live',action='store_true')
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    if args.step<=0 or args.start>=args.end:
        parser.error('Invalid sample interval')
    for take in select(args.takes):
        test(take,args)
