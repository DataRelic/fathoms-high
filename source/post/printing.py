"""Apply the print to a range of plates and write individually replaceable RGB frames."""
from pathlib import Path
import argparse
from hashlib import sha256
import json
import sys
import os
import time

from finish import Finish,ROOT,np,cv2
from editorial import select,at


def frame_paths(directory,takes):
    for take in takes:
        paths=sorted((directory/'plates'/take.name).glob('*.json'))
        for rec in paths:
            if int(rec.stem) in take:
                yield rec.with_suffix('.exr')


def print_frame(path,destination,finish,bits):
    out=finish(path)
    data=np.rint(out*((1<<bits)-1)).astype(np.uint16 if bits==16 else np.uint8)
    save_rgb(destination,data)


def save_rgb(path,rgb):
    tmp=path.with_suffix('.tmp.png')
    path.parent.mkdir(exist_ok=True,parents=True)
    if not cv2.imwrite(str(tmp),rgb[:,:,::-1],[cv2.IMWRITE_PNG_COMPRESSION,1]):
        raise OSError(f'Error writing {tmp}')
    os.replace(tmp,path)


def signature(options):
    """An old print cannot witness a new look or a different sky budget."""
    here=Path(__file__).parent
    inputs=['printing.py','finish.py','defocus.py','grade.py','air.py','tide.glsl','noise.glsl','../atmosphere.py']
    value=sha256()
    for name in inputs:
        value.update((here/name).read_bytes())
    return dict(paths=options.samples,step=options.quality,bits=options.bits,look=value.hexdigest())


def develop(options):
    directory=ROOT/'work'/options.set
    dest=directory/'frames'
    selected=select(options.takes)
    finish=Finish(options.quality,options.samples)
    started=time.perf_counter()
    count=0
    settings=signature(options)
    records=directory/'prints'
    records.mkdir(exist_ok=True,parents=True)
    frames=[] if not options.frames else [int(f) for f in options.frames.split(',')]
    for path in frame_paths(directory,selected):
        f=int(path.stem)
        if frames and f not in frames or options.start is not None and f<options.start or options.end is not None and f>=options.end:
            continue
        out=dest/(path.stem+'.png')
        rec=records/(path.stem+'.json')
        status=dict(**settings,record=path.with_suffix('.json').stat().st_mtime_ns,
                    negative=path.stat().st_mtime_ns)
        if not options.again and out.exists() and rec.exists() and json.loads(rec.read_text())==status:
            continue
        print_frame(path,out,finish,options.bits)
        tmp=rec.with_suffix('.tmp')
        tmp.write_text(json.dumps(status))
        os.replace(tmp,rec)
        count+=1
        if (count-1)%20==0:
            print('PRINT',f,count,round((time.perf_counter()-started)/count,3),flush=True)
    print('WRAP',count,'frames',round(time.perf_counter()-started,1),'s',flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('set')
    p.add_argument('takes',nargs='?',default='all')
    p.add_argument('--quality',type=float,default=2.95)
    p.add_argument('--samples',type=int,default=5)
    p.add_argument('--bits',type=int,choices=(8,16),default=16)
    p.add_argument('--again',action='store_true')
    p.add_argument('--start',type=int)
    p.add_argument('--end',type=int)
    p.add_argument('--frames')
    develop(p.parse_args())
