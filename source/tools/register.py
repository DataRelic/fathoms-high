"""Reopen native shots and replay the camera against the recorded exposures.

In Blender, pass -- 1-51,90-97 to check all published angles. --scenes can
point to frames rebuilt from a clean project. This reads the stage but never
saves it, and needs only the small lens records, not the multi-layer EXRs.
"""
import argparse
import json
from math import isclose
from pathlib import Path
import sys

import bpy

ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'source/film'),str(ROOT/'source')]
import stage
from editorial import FPS,select
from unit import metadata


def differences(actual,recorded,path=''):
    if isinstance(recorded,dict) and isinstance(actual,dict):
        for key in sorted(actual.keys()|recorded.keys()):
            yield from differences(actual.get(key),recorded.get(key),path+'.'+key)
    elif isinstance(recorded,list) and isinstance(actual,(tuple,list)) and len(recorded)==len(actual):
        for i,(a,b) in enumerate(zip(actual,recorded)):
            yield from differences(a,b,path+f'[{i}]')
    elif isinstance(actual,(float,int)) and isinstance(recorded,(float,int)):
        # Single-precision transforms can differ by a few ulps after a reload.
        if not isclose(actual,recorded,rel_tol=8.e-7,abs_tol=1.2e-6):
            yield path,actual,recorded
    elif actual!=recorded:
        yield path,actual,recorded


def check(take,opt):
    file=opt.scenes/(take.name+'.blend')
    bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    if ((s['Take'],s.frame_start,s.frame_end,s.render.fps,s.render.fps_base)!=
            (take.name,take.first,take.end-1,FPS,1.)):
        raise ValueError('Wrong film time in '+str(file))
    if bpy.utils.blend_paths(packed=False):
        raise ValueError('Unpacked dependency in '+str(file))
    frames=take.frames() if opt.strip is None else take.strip(opt.strip)
    changed=[]
    for f in frames:
        raw=ROOT/'work'/opt.stock/'plates'/take.name/f'{f:06}.json'
        record=json.loads(raw.read_text(encoding='utf8'))
        sweep=stage.shutter(f)
        bpy.context.view_layer.update()
        now=stage.camera_record(s.get('Hold exposure',f)/FPS,metadata(s))
        if sweep:
            now['shutter']=sweep
        now.update(take=s.get('Take'),frame=s.frame_current,samples=s.cycles.samples,width=s.render.resolution_x)
        errors=list(differences(now,record))
        if errors:
            changed.append((f,errors))
    print('EXAMINED',take.name,len(frames),'different',len(changed),str(changed[:1])[:350],flush=True)
    return len(frames),changed


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('takes')
    parser.add_argument('--strip',type=int,help='Check this many frames per take')
    parser.add_argument('--stock',default='picture')
    parser.add_argument('--scenes',type=Path,default=ROOT/'scenes')
    opt=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    if opt.strip is not None and opt.strip<1:
        parser.error('The strip needs at least one frame.')
    total=0
    changed={}
    for take in select(opt.takes):
        n,errors=check(take,opt)
        total+=n
        if errors:
            changed[take.name]=errors
    print('Camera exposures',total,'Changed shots',list(changed),flush=True)
    if changed:
        raise ValueError('Lens or exposure settings differ from the render log.')


if __name__=='__main__':
    main()
