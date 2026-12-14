"""Project the last high view and the first macro onto the same film gate.

Run inside Blender. Read through the Geometry Nodes carrier so the projected
fish include the spacing pass, the pose keys and their in-between values.
The incoming frame uses the individual splines engraved in the enamel.
"""
from pathlib import Path
import sys
import argparse
import numpy as np
import bpy

ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'source'),str(ROOT/'source/film')]
from editorial import select
from inlay import MINUTES, RIM, PIPE, PIPE_Y, LIGHT_Y


def open_shot(take,f,live):
    if live:
        from unit import Unit
        Unit(take,take.stock.paths).build()
    else:
        bpy.ops.wm.open_mainfile(filepath=str(ROOT/'scenes'/(take.name+'.blend')),
                                 load_ui=False,use_scripts=False)
    s=bpy.context.scene
    s.frame_set(f)
    return s


def photograph(s,o,co):
    """Pixel displacement from centre, Y up. Same units at every render size."""
    gate=s.camera.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),x=1232,y=560)
    m=np.array(gate@s.camera.matrix_world.inverted()@o.matrix_world)
    q=np.asarray(co)@m[:,:3].T+m[:,3]
    return (q[:,0]*616+1j*q[:,1]*280)/q[:,3]


def carrier(s,k):
    ob=s.objects[f'Bearing {k} • body']
    ob.modifiers[-1].show_viewport=False
    dg=bpy.context.evaluated_depsgraph_get()
    o=ob.evaluated_get(dg)
    v=np.empty((len(o.data.vertices),3),'f')
    o.data.vertices.foreach_get('co',v.ravel())
    return photograph(s,o,v[::3])


def badge(s):
    ob=s.objects['Pin • minutes']
    lines=np.array([[p.co[:3] for p in stroke.points] for stroke in ob.data.splines])
    lines=photograph(s,ob,lines.reshape(-1,3)).reshape(lines.shape[:2])
    pin=s.objects['Pin • keeper']
    angles=np.arange(MINUTES)*2.*np.pi/MINUTES
    def rim(r,y):
        points=np.column_stack((r*np.cos(angles),np.full_like(angles,y),r*np.sin(angles)))
        return np.mean(abs(photograph(s,pin,points)))
    centre=photograph(s,pin,[[0.,LIGHT_Y,0.]])[0]
    return centre,lines,rim(RIM,0.),rim(PIPE,PIPE_Y)


def principal(z,k):
    return np.angle(np.mean((z/abs(z))**k))/k


def report(live):
    a,b=select('49-50')
    centre,lines,outer,thread=badge(open_shot(b,b.first,live))
    assert len(lines)==MINUTES
    s=open_shot(a,a.end-1,live)
    marks=carrier(s,6)
    gold=carrier(s,4)
    silver=carrier(s,5)
    align=principal(lines[:,0],8)
    # Pair by angle, not distance. The indices run in opposite directions.
    def sector(x):
        return np.rint((np.angle(x)-align)*MINUTES/(2*np.pi)).astype(int)%MINUTES
    jobs=sector(marks)
    targets=sector(lines[:,0])
    assert len(set(targets))==MINUTES
    delta=[]
    for j,v in zip(targets,lines):
        p=marks[jobs==j]
        if not len(p):
            raise ValueError(f'Unoccupied mark {j}')
        diff=(np.mean(p)-np.mean(v))*np.exp(-1j*np.angle(v[0]))
        delta.append([j,len(p),v[0].real,v[0].imag,v[-1].real,v[-1].imag,diff.real,diff.imag])
    table=np.array(sorted(delta))
    out=ROOT/'work/analysis'
    out.mkdir(parents=True,exist_ok=True)
    dest=out/('bearings-live.csv' if live else 'bearings.csv')
    np.savetxt(dest,table,fmt=['%d','%d']+['%.4f']*6,header='index,number,x0,y0,x1,y1,radial,tangent',
               delimiter=',',comments='')
    print('GATE',round(abs(centre),4),'pixels to pin centre',len(marks),'fish')
    for label,observed,target in [('gold',gold,outer),('thread',silver,thread)]:
        print('RING',label,'%.3f / %.3f, difference %.3f px'%(abs(observed).mean(),target,
                                                                 abs(observed).mean()-target))
    print('BEATS',len(targets),'across',len(marks),'fish')
    for j,(label,k) in enumerate([('hour',0),('half',3),('minute',1)]):
        loc=table[:,0].astype(int)%6
        sel=table[loc==k if k!=1 else loc%3!=0]
        error=np.linalg.norm(sel[:,-2:],axis=1)
        print(f'{label} marks, centre error {np.median(error):.3f} median, {max(error):.3f} maximum')
    print('REGISTER',dest,flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--live',action='store_true')
    opts=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    report(opts.live)
