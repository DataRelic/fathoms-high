"""Measure how the cloth crowds the head and breast in Pip's last salute.
Read the evaluated geometry. Distances are signed radial estimates in Pip's
rest space, excluding the seam where the wing joins the shoulder socket.
"""
from pathlib import Path
import sys
import argparse
import bpy
from mathutils.bvhtree import BVHTree
import numpy as np
import csv

ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'source'),str(ROOT/'source/film')]
from editorial import select


def shell(pts,head):
    a,b,c,s=(.604,.568,.538,.085) if head else (.456,.43,.538,.22)
    x,y,z=pts.T/[ [a],[b],[c] ]
    taper=1.-s*z
    # Zero exactly where r = cos(phi)^.91 times the taper.
    squashed=(x*x+y*y)/np.maximum(.01,taper*taper)
    return (np.sqrt(z*z+squashed**(1/.91))-1)*c


def points(obj,inverse):
    mesh=obj.data
    v=np.empty((len(mesh.vertices),3),'f')
    mesh.vertices.foreach_get('co',v.ravel())
    m=np.array(inverse@obj.matrix_world)
    return v@m[:3,:3].T+m[:3,3]


def piece(o,inv):
    v=points(o,inv)
    data=o.data
    tri=np.empty((len(data.loop_triangles),3),np.int32)
    data.loop_triangles.foreach_get('vertices',tri.ravel())
    return v,tri


def tools(s):
    """Rest-space labels must follow the same vertices through the bend."""
    arms={s.objects['Pip • shoulder '+str(side)]:side for side in (-1,1)}
    wings={c:arm for arm in arms for c in arm.children
           if c.type=='MESH' and c.name.startswith('Wing •')}
    off=[m for c in wings for m in c.modifiers if m.type=='NODES' and m.show_viewport]
    try:
        for m in off:
            m.show_viewport=False
        dg=bpy.context.evaluated_depsgraph_get()
        active={c.name:points(c.evaluated_get(dg),arm.matrix_world.inverted())[:,2]<-.22
                for c,arm in wings.items()}
        brim={name:BVHTree.FromObject(s.objects['Cap • '+name],dg)
              for name in ('turnback','ribs','trim')}
    finally:
        for m in off:
            m.show_viewport=True
    return active,brim


def test(s,f,active,brim):
    s.frame_set(int(f),subframe=float(f-int(f)))
    dg=bpy.context.evaluated_depsgraph_get()
    base=s.objects['Pip • bib'].matrix_world.inverted()
    head=s.objects['Pip • head felt'].matrix_world.inverted()
    pieces={}
    data={'frame':f,'cap':.05,'capCrossings':0}
    for side in (-1,1):
        arm=s.objects['Pip • shoulder '+str(side)]
        vertices=[]
        edges=[]
        dist=[[],[]]
        offset=0
        for child in arm.children:
            if child.type!='MESH' or not child.name.startswith('Wing •'):
                continue
            ev=child.evaluated_get(dg)
            xyz,tri=piece(ev,base)
            exposed=active[child.name]
            if not exposed.any():
                continue
            dist[0].extend(shell(xyz[exposed],False))
            dist[1].extend(shell(points(ev,head)[exposed],True))
            vertices.append(xyz)
            edges.append(tri+offset)
            offset+=len(xyz)
        pieces[side]=np.vstack(vertices),np.vstack(edges)
        for label,values in zip(('bib','head'),dist):
            data[label+str(side)]=float(min(values))
            data[label+'Into'+str(side)]=int((np.asarray(values)<-.012).sum())
    l,r=(BVHTree.FromPolygons(v.tolist(),p.tolist(),all_triangles=True) for v,p in pieces.values())
    data['crossings']=len(l.overlap(r))
    if 4183<=f<=4252:
        for name,tree in brim.items():
            v,tri=pieces[-1]
            m=np.array(s.objects['Cap • '+name].matrix_world.inverted()@base.inverted())
            local=v@m[:3,:3].T+m[:3,3]
            near=local[(np.abs(local[:,2]-.05)<.16)&(np.linalg.norm(local[:,:2],axis=1)<.64)]
            if not len(near):
                continue
            hand=BVHTree.FromPolygons(local.tolist(),tri.tolist(),all_triangles=True)
            data['capCrossings']+=len(hand.overlap(tree))
            for point in near.tolist():
                value=tree.find_nearest(point,data['cap'])[3]
                if value is not None:
                    data['cap']=min(float(value),data['cap'])
    # The primaries have concave gaps between them. Search vertex to
    # triangle on both hands where the other wing comes within 50 mm.
    nearest=.05
    for side,other in ((-1,r),(1,l)):
        verts=pieces[side][0]
        target=pieces[-side][0]
        testable=(verts>=target.min(0)-nearest)&(verts<=target.max(0)+nearest)
        for point in verts[testable.all(axis=1)].tolist():
            result=other.find_nearest(point,nearest)[3]
            if result is not None:
                nearest=min(nearest,result)
    data['clearance']=nearest
    return data


def measure(opt,take):
    if opt.live:
        from unit import Unit
        Unit(take,take.stock.paths).build()
    else:
        bpy.ops.wm.open_mainfile(filepath=str(ROOT/'scenes'/(take.name+'.blend')),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    active,brim=tools(s)
    vals=[]
    for f in np.arange(take.first,take.end,opt.step):
        vals.append(test(s,float(f),active,brim))
    for measure in ['bib-1','bib1','head-1','head1','crossings','clearance','cap','capCrossings']:
        seq=np.array([v[measure] for v in vals])
        i=seq.argmax() if measure.lower().endswith('crossings') else seq.argmin()
        print(take.name,measure,vals[i]['frame'],round(vals[i][measure],5),flush=True)
    return vals


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('takes')
    parser.add_argument('--step',type=float,default=1.)
    parser.add_argument('--live',action='store_true')
    parser.add_argument('--tag',default='folding')
    opts=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    rows=[row for take in select(opts.takes) for row in measure(opts,take)]
    dest=ROOT/'work/analysis'/(opts.tag+'.csv')
    dest.parent.mkdir(parents=True,exist_ok=True)
    with dest.open('w',newline='') as fp:
        export=csv.DictWriter(fp,fieldnames=rows[0].keys())
        export.writeheader()
        export.writerows(rows)
