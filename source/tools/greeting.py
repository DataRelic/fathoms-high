"""Measure the bill and the two glazed surfaces in Purl's moving frame.
The rib of the smile is proud of the body. Both count, including during release.
"""
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
import argparse
import sys
import csv
sys.path.insert(0,str(Path(__file__).resolve().parent))
from handling import geometry,select,ROOT


def view(ob,frame):
    mesh=bpy.context.evaluated_depsgraph_get()
    obj=ob.evaluated_get(mesh)
    p,t=geometry(obj)
    m=np.array(frame@obj.matrix_world)
    return p@m[:3,:3].T+m[:3,3],t


def print_contact(scene,f):
    scene.frame_set(int(f),subframe=f-int(f))
    ref=scene.objects['Purl • riding the swell']
    inv=ref.matrix_world.inverted()
    unit=ref.matrix_world.to_scale().x
    jaws=[ob for ob in scene.objects if ob.name.startswith(('Bill • maxilla','Bill • mandible','Bill • smile'))]
    bill=np.vstack([view(o,inv)[0] for o in jaws])
    forward=bill[:,0].max()
    point=bill[bill[:,0].argmax()]
    result=dict(f=f,nose=forward,y=point[1],z=point[2])
    for name in ['body','smile']:
        shape,tri=view(scene.objects['Purl • '+name],inv)
        a=shape[tri,0].min(1)<.149
        tree=BVHTree.FromPolygons(shape.tolist(),tri[a].tolist(),all_triangles=True)
        best=1.e6
        for p in bill[bill[:,0]>forward-.046]:
            q,n,ix,d=tree.find_nearest(Vector(p))
            if n.dot(Vector(p)-q)<0:
                d=-d
            if d<best:
                best=d
                copy=p
        result[name]=best*unit
        result[name+'_y']=copy[1]
        result[name+'_z']=copy[2]
    return result


def read_glide(scene,f):
    scene.frame_set(int(f),subframe=f-int(f))
    reach=scene.objects['Atlas • riding the swell'].matrix_world
    child=scene.objects['Purl • riding the swell'].matrix_world
    relative=reach.inverted()@child
    unit=reach.to_scale().x
    transform=np.array(relative)
    nose=relative@Vector((0.,0.,-.021))
    result=dict(f=f,nose=nose.x*unit,y=nose.y*unit,z=nose.z*unit)
    sources=[]
    for part in ('body','smile'):
        p,_=view(scene.objects['Purl • '+part],child.inverted())
        p=p[p[:,0]<.18]
        sources.append(p@transform[:3,:3].T+transform[:3,3])
    for part in ('body','smile'):
        p,t=view(scene.objects['Atlas • '+part],reach.inverted())
        forward=t[p[t,0].min(1)<.21]
        tree=BVHTree.FromPolygons(p.tolist(),forward.tolist(),all_triangles=True)
        best=1.e6
        for src,points in zip(('body','smile'),sources):
            for q in points:
                close,n,ix,d=tree.find_nearest(q,.033+max(.0,best))
                if close is None:
                    continue
                if n.dot(Vector(q)-close)<0:
                    d=-d
                if d<best:
                    best=d
                    which=src
                    contact=close
        result[part]=best*unit
        result[part+'_src']=which
        for k,v in zip('xyz',contact):
            result[part+'_'+k]=v
    return result


def measure(scene,shot,step):
    if scene:
        bpy.ops.wm.open_mainfile(filepath=str(scene),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    glide=int(shot.name[:2])==39
    first,end=(3452,3513) if glide else (max(shot.first,2827),min(shot.end,3056))
    fields=[]
    for f in np.arange(first,end,step):
        if 2877<f<2951:
            continue
        fields.append((read_glide if glide else print_contact)(s,float(f)))
    print(shot.name,len(fields),'readings in metres',flush=True)
    for name in ('body','smile'):
        sample=min(fields,key=lambda d:d[name])
        print(name,'min',sample[name],'at',sample['f'],'of',sum(row[name]<0. for row in fields),
              'contacts',flush=True)
    return fields


def save(fields,tag):
    where=ROOT/'work'/'analysis'
    where.mkdir(exist_ok=True,parents=True)
    with (where/(tag+'.csv')).open('w',newline='') as fp:
        out=csv.DictWriter(fp,fieldnames=fields[0].keys())
        out.writeheader()
        out.writerows(fields)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--step',type=float,default=1.)
    p.add_argument('--tag',default='meeting')
    p.add_argument('--live',action='store_true',help='Evaluate the shooting script directly')
    p.add_argument('--glide',action='store_true',help='Measure Purl against Atlas')
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    data=[]
    for shot in select('39' if args.glide else '32-33'):
        src=ROOT/'scenes'/(shot.name+'.blend')
        if args.live:
            sys.path.insert(0,str(ROOT/'source/film'))
            from unit import Unit
            Unit(shot).build()
            src=None
        data.extend(measure(src,shot,args.step))
    save(data,args.tag)
