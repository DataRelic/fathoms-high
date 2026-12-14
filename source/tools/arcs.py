"""Compare successive projected poses of the face and extremities.
Run in Blender, e.g. -- 17 --trace bill 1387 1395. Numbers are in projection pixels.
Flag changes in velocity that reverse in one frame. Inspect these rather than smoothing
blindly. A watch key, a landed heel or an intentional take can also make a sharp corner.
"""
import sys
from pathlib import Path
import argparse
import bpy
from mathutils import Vector as V
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'source'),str(ROOT/'source/film')]
from editorial import select

ZERO=(0.,0.,0.)
POINTS={'head':('Pip • head',ZERO),'bill':('Pip • head',(0,-.928,-.176)),
        'eye':('Pip • head',(-.29,-.487,.046)),'pin':('Pin • keeper',ZERO),
        'pom':('Cap • bobble',(-.04,.006,.073)),
        'purl':('Purl • riding the swell',ZERO),'atlas':('Atlas • riding the swell',ZERO),
        'light':('Note • an octave out',ZERO),'nose':('Dot • twitch',ZERO)}
for s in (-1,1):
    POINTS.update({f'wing{s}':(f'Pip • shoulder {s}',(.097*s,.11,-.618)),
                   f'toe{s}':(f'Foot • {s}',(.02*s,-.261,0.)),
                   f'glint{s}':(f'Purl • eye {s}',ZERO),
                   f'iris{s}':(f'Atlas • eye {s}',ZERO),
                   f'paw{s}':(f'Dot • hand {s}',ZERO)})


def tracks(s,frames):
    points={k:(s.objects[name],V(pt)) for k,(name,pt) in POINTS.items() if name in s.objects}
    if not points:
        return {}
    samples={k:[] for k in points}
    for f in frames:
        s.frame_set(f)
        cam=s.camera
        view=cam.matrix_world.normalized().inverted()
        scale=1232.*cam.data.lens/cam.data.sensor_width
        for k,(ob,pt) in points.items():
            x,y,z=view@(ob.matrix_world@pt)
            inv=scale/max(-z,.001)
            samples[k].append((616+x*inv,280-y*inv,-z))
    return {k:np.array(arr) for k,arr in samples.items()}


def corners(a):
    valid=((a[:,0]>-52.)&(a[:,0]<1284.)&(a[:,1]>-52.)&(a[:,1]<612.)&(a[:,2]>.05))
    pos=a[:,:2]
    vel=np.diff(pos,axis=0)
    change=np.linalg.norm(np.diff(vel,axis=0),axis=1)
    for i in range(3,len(vel)-3):
        if not valid[i-2:i+4].all():
            continue
        v=vel[i]
        before=.5*(3*vel[i-1]-vel[i-2])
        after=.5*(3*vel[i+1]-vel[i+2])
        err=np.linalg.norm(v-.5*(before+after))
        ref=np.median(np.r_[change[max(0,i-5):i-1],change[i+1:i+5]])
        dev=err/(ref+np.linalg.norm(v)*.038+.719)
        if err>.771:
            yield i,err,dev


def run(take,opt):
    if opt.build:
        from unit import Unit
        scene=Unit(take,take.stock.paths).build().s
    else:
        bpy.ops.wm.open_mainfile(filepath=str(ROOT/'scenes'/(take.name+'.blend')),load_ui=False,use_scripts=False)
        scene=bpy.context.scene
    data=tracks(scene,take.frames())
    findings=[]
    for name,arc in data.items():
        for i,err,dev in corners(arc):
            if dev>opt.limit:
                findings.append((dev,int(i+take.first),err,name))
    used=[]
    for dev,f,err,name in sorted(findings,reverse=True):
        if all(abs(f-k)>1 for k in used):
            print(f'ARC {take.name[:2]} {f} {name}   {err:.2f}px   {dev:.2f}',flush=True)
            used.append(f)
    if opt.trace:
        k,a,b=opt.trace
        for j in range(int(a)-take.first,int(b)+1-take.first):
            pos=data[k]
            print(f'{take.first+j}  {k}  pos {pos[j,:2].round(2)}   delta {(pos[j,:2]-pos[j-1,:2]).round(2)}',flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('takes')
    p.add_argument('--build',action='store_true')
    p.add_argument('--limit',type=float,default=3.68)
    p.add_argument('--trace',nargs=3,metavar=('POINT','START','END'))
    opt=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    for t in select(opt.takes):
        run(t,opt)
