"""Perform the foot and pad geometry in isolation. Measure clearances between
the two webbed soles, penetration through the keys and sliding while planted.
Run with Blender -b --factory-startup -P source/tools/feet.py -- 8,14,26
"""
import sys
from pathlib import Path
sys.path[:0]=[str(Path(__file__).resolve().parents[1]/n) for n in ('film','')]
from mathutils.bvhtree import BVHTree
from keeper import Keeper
from performance import *
from editorial import select
from reels import watch,visitor,signal,brass,hush,answer,flight,promise,watch_again


def pose(no):
    return next((fn for numbers,fn in [
        (range(2,7),watch.on_duty),(range(7,10),watch.at_the_edge),
        ((12,13),visitor.manners),((14,),visitor.pirouette),
        ((15,16),visitor.knockback),((17,18),signal.listening),
        ((20,),signal.resolve),((21,22),signal.press),
        ((25,26,27),brass.showman),(range(29,33),hush.solace),
        (range(33,39),answer.listen_hard),((40,),flight.cheer),
        (range(43,50),promise.goodbye),((50,51),watch_again.late)] if no in numbers),None)


def prepare(keeper):
    mesh=next(o.data for o in keeper.feet[-1].children if o.name.startswith('Foot • three toes'))
    points=np.empty((len(mesh.vertices),3),dtype=np.float32)
    mesh.vertices.foreach_get('co',points.ravel())
    mesh.calc_loop_triangles()
    faces=[tuple(loop.vertices) for loop in mesh.loop_triangles]
    return points,faces


def report(shot,rig,points,faces,verbose=False):
    no=int(shot.name[:2])
    act=pose(no)
    if act is None:
        return
    below=[0,None,None]
    slide=[0,None,None]
    collisions=[]
    previous={}
    for f in shot.frames():
        act(rig,f)
        keys=pedal_notes(f)
        for side in (-1,1):
            m=np.asarray(transform(rig.feet[side]))
            xyz=points@m[:3,:3].T+m[:3,3]
            if side<0:
                other=xyz
            x,y,z=xyz.T
            base=np.zeros_like(z)
            for j,(px,py,pz) in enumerate(KEYS):
                include=(abs(x-px)<.206)&(abs(y-py)<.641)
                base[include]=pz-.061*keys[j]
            radius=np.hypot(x-STOP[0],y-STOP[1])
            rim=radius<.309
            base[rim]=np.maximum(base[rim],STOP[2]-.075)
            cap=radius<.269
            z0=STOP[2]-.093*stop_depth(f)
            base[cap]=z0+np.interp(radius[cap],[0.,.097,.183,.208,.228,.26,.269],
                                     [.085,.084,.078,.073,.063,.028,-.012])
            clearance=z-base
            d=clearance.min()
            if d<below[0]:
                below=d,f,side
            if verbose and d<-.004:
                i=clearance.argmin()
                print('CLIP',f,side,'min',round(float(d),4),'ankle',m[:3,3].round(3),
                      'toe',xyz[i].round(3),'under',round(float(base[i]),4))
            active=clearance<.004
            if side in previous:
                prev,ground=previous[side]
                contact=ground&active
                if contact.any():
                    dist=np.linalg.norm(xyz[contact,:2]-prev[contact,:2],axis=-1)
                    if dist.mean()>slide[0]:
                        slide=dist.mean(),f,side
            previous[side]=(xyz,active)
        if np.all(xyz.max(0)>other.min(0)) and np.all(other.max(0)>xyz.min(0)):
            a=BVHTree.FromPolygons(other.tolist(),faces,all_triangles=True)
            b=BVHTree.FromPolygons(xyz.tolist(),faces,all_triangles=True)
            if a.overlap(b):
                collisions.append(f)
                if verbose:
                    print('BOOT',f,xyz.mean(0).round(3),other.mean(0).round(3))
    print(shot.name,'under %.4f at %s/%s'%tuple(below),
          'slide %.4f at %s/%s'%tuple(slide),'overlap',','.join(map(str,collisions)),flush=True)


if __name__=='__main__':
    reset()
    rig=Keeper(detail=.47)
    v,f=prepare(rig)
    for shot in select(sys.argv[sys.argv.index('--')+1]):
        report(shot,rig,v,f,'--verbose' in sys.argv)
