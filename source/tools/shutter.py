"""Re-measure the shutter for finished EXRs, without disturbing an approved camera or grade.
For example, blender -b -P source/tools/shutter.py -- release 27-28.
"""
from pathlib import Path
import sys
import os
import json
import argparse
sys.path[:0]=[str(Path(__file__).resolve().parents[1]/'film'),str(Path(__file__).resolve().parents[1])]
import bpy
import numpy as np
import stage
from editorial import select


def measure(directory,shot,force=False):
    base=directory/'plates'/shot.name
    records=sorted(base.glob('*.json'))
    if not records:
        raise RuntimeError('No approved frames for '+shot.name)
    path=stage.ROOT/'scenes'/(shot.name+'.blend')
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    count=0
    for file in records:
        data=json.loads(file.read_text(encoding='utf-8'))
        if 'shutter' in data and not force:
            continue
        f=int(file.stem)
        if f not in shot or data['frame']!=f or data['take']!=shot.name:
            raise RuntimeError('Cut has changed at '+str(file))
        shutter=stage.shutter(f)
        axes=stage.lens_axes()
        for name,value in axes.items():
            if not np.allclose(value,data['camera'][name],rtol=1.e-6,atol=1.e-5):
                raise RuntimeError(f'Camera has changed in {shot.name} at {f}, channel {name}')
        if shutter is not None:
            data['shutter']=shutter
            tmp=file.with_suffix('.tmp')
            tmp.write_text(json.dumps(data),encoding='utf-8')
            os.replace(tmp,file)
            count+=1
    print('GATE',shot.name,count,flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('set')
    p.add_argument('takes')
    p.add_argument('--force',action='store_true')
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    for shot in select(args.takes):
        measure(stage.ROOT/'work'/args.set,shot,args.force)
