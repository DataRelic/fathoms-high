"""Blender 5.2 background entry point. Each file holds a complete shot, including handles."""
import sys
import time
from pathlib import Path
import argparse
import json
import os
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent)]
from unit import *
from craft import samples_for


def shoot(take,options):
    started=time.perf_counter()
    path=ROOT/'scenes'/(take.name+'.blend')
    if options.build:
        unit=Unit(take,options.master_samples or take.stock.paths).build()
        if not options.scratch:
            unit.save()
    else:
        bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
        if scene().get('Take')!=take.name:
            raise ValueError('Wrong take in '+str(path))
    if not options.output:
        return
    s=scene()
    r=s.render
    optix()
    s.render.film_transparent=True
    r.use_persistent_data=True
    if options.size:
        r.resolution_x,r.resolution_y=options.size,round(options.size*5/11.)
        r.resolution_percentage=100
    if options.samples:
        samples_for(s.cycles,options.samples)
    if options.still:
        r.use_motion_blur=False
    stage.separate_foil()
    stage.separate_filaments()
    directory=ROOT/'work'/options.output/'plates'/take.name
    directory.mkdir(parents=True,exist_ok=True)
    if options.frames:
        frames=[int(f) for f in options.frames.split(',') if int(f) in take]
    elif options.strip:
        frames=take.strip(options.strip)
    else:
        frames=take.frames(options.step)
    frames=[f for f in frames if (options.start is None or f>=options.start) and
            (options.end is None or f<options.end)]
    print('STAGE',take.name,f'{len(frames)} exposures in {options.output}',flush=True)
    start=time.perf_counter()
    captured=0
    for f in frames:
        if (ROOT/'work'/'HOLD').exists():
            print('HOLD requested',flush=True)
            raise SystemExit(4)
        file=directory/f'{f:06}'
        plate=file.with_suffix('.exr')
        meta=file.with_suffix('.json')
        if options.resume and meta.exists() and plate.exists() and meta.stat().st_mtime_ns>=plate.stat().st_mtime_ns:
            prior=json.loads(meta.read_text())
            if (prior['width']!=r.resolution_x or prior['samples']!=s.cycles.samples
                    or prior['take']!=take.name or prior['frame']!=f):
                raise RuntimeError('Incompatible plate in resumed batch: '+str(plate))
            continue
        shutter=stage.shutter(f)
        bpy.context.view_layer.update()
        r.filepath=str(plate)
        bpy.ops.render.render(write_still=True)
        data=stage.camera_record(s.get('Hold exposure',f)/FPS,metadata(s))
        if shutter:
            data['shutter']=shutter
        data['take']=take.name
        data['frame']=f
        data['samples']=s.cycles.samples
        data['width']=r.resolution_x
        tmp=file.with_suffix('.tmp')
        tmp.write_text(json.dumps(data),encoding='utf-8')
        os.replace(tmp,meta)
        captured+=1
        now=time.perf_counter()
        print('CAPTURE',take.name,f,f'{(now-start)/captured:.3f}s/frame',flush=True)
    print('WRAP',take.name,captured,f'{time.perf_counter()-started:.1f}s',flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('takes')
    p.add_argument('--build',action='store_true')
    p.add_argument('--master-samples',type=int)
    p.add_argument('--scratch',action='store_true')
    p.add_argument('--output')
    p.add_argument('--size',type=int)
    p.add_argument('--samples',type=int)
    p.add_argument('--strip',type=int)
    p.add_argument('--step',type=int,default=1)
    p.add_argument('--frames')
    p.add_argument('--start',type=int)
    p.add_argument('--end',type=int)
    p.add_argument('--resume',action='store_true')
    p.add_argument('--still',action='store_true')
    options=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    for take in select(options.takes):
        shoot(take,options)
