"""Local shot runner. One Blender process per take, one overlapping printing pass.
Native edits survive a re-render. Only --build regenerates a scene from its shooting script.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import shutil
import subprocess
import sys
import time

from blender_install import BLENDER, GPU
from editorial import select

ROOT=Path(__file__).resolve().parents[1]
WORK=ROOT/'work'


def check_path(name):
    if not name or not name.replace('-','').replace('_','').isalnum():
        raise ValueError('Use one directory name under work for each batch.')
    return name


def command(args):
    subprocess.run([str(i) for i in args],cwd=ROOT,check=True,stdout=sys.stdout,stderr=sys.stderr,
                   creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))


def headroom():
    space=shutil.disk_usage(WORK).free/2**30
    print(f'Cache space {space:.2f} GiB',flush=True)
    if space<4.:
        raise RuntimeError('Insufficient room to expose a full shot')
    if (WORK/'HOLD').exists():
        raise InterruptedError('Workstation hold')
    if shutil.which('nvidia-smi'):
        args=['nvidia-smi','--query-gpu=name,utilization.gpu,memory.free,temperature.gpu,power.draw',
              '--format=csv,noheader,nounits']
        output=subprocess.check_output(args,text=True,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        print('GPU   name, busy %, free MiB, °C, W  ',output.strip(),flush=True)
        for row in output.splitlines():
            name,load,free,temp,power=row.split(', ')
            if GPU in name.casefold() and (int(free)<3800 or int(temp)>84):
                raise RuntimeError('GPU needs headroom before another take')


def photograph(take,opt):
    headroom()
    args=[BLENDER,'-b','--factory-startup','-t',opt.threads,'--python-exit-code','1',
          '-P',ROOT/'source/film/shoot.py','--',take.name,'--master-samples',opt.master_samples or take.stock.paths]
    if opt.build:
        args.append('--build')
    if opt.scratch:
        args.append('--scratch')
    if not opt.scenes_only:
        args.extend(['--output',opt.output,'--step',opt.step])
        for name in ('size','samples','strip','frames','start','end'):
            v=getattr(opt,name)
            if v is not None:
                args.extend(['--'+name,v])
        for name in ('still','resume'):
            if getattr(opt,name):
                args.append('--'+name)
    command(args)


def develop(take,opt):
    args=[sys.executable,'-u',ROOT/'source/post/printing.py',opt.output,take.name,
          '--quality',opt.air_quality or take.stock.air_quality,
          '--samples',opt.air_samples or take.stock.air_samples,'--bits',opt.bits]
    # Development and verification must use the same exposures as the camera,
    # even when a proof strip shares a batch with other takes of this shot.
    args.extend(['--frames',','.join(map(str,target_frames(take,opt)))])
    if opt.reprint:
        args.append('--again')
    command(args)


def target_frames(take,opt):
    if opt.frames:
        frames=[int(f) for f in opt.frames.split(',') if int(f) in take]
    elif opt.strip:
        frames=take.strip(opt.strip)
    else:
        frames=take.frames(opt.step)
    return [f for f in frames if (opt.start is None or f>=opt.start) and (opt.end is None or f<opt.end)]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('takes',help='Take number, interval, reel, or a comma-separated combination')
    p.add_argument('--output',type=check_path,default='release')
    p.add_argument('--build',action='store_true',help='Regenerate the selected Blender files')
    p.add_argument('--scratch',action='store_true',help='Run the script without saving a new native scene')
    p.add_argument('--master-samples',type=int,help='Override the per-shot path budget when rebuilding')
    p.add_argument('--threads',type=int,default=16)
    p.add_argument('--size',type=int,help='Override width at 11:5. Default is the native 1232.')
    p.add_argument('--samples',type=int,help='Override the samples stored in the native scene')
    p.add_argument('--step',type=int,default=1)
    p.add_argument('--strip',type=int,help='Evenly spaced exposures including both ends of each shot')
    p.add_argument('--frames')
    p.add_argument('--start',type=int)
    p.add_argument('--end',type=int)
    p.add_argument('--air-quality',type=float)
    p.add_argument('--air-samples',type=int)
    p.add_argument('--bits',type=int,choices=(8,16),default=16,help='Bit depth of RGB prints')
    p.add_argument('--still',action='store_true',help='No motion blur for staging tests')
    p.add_argument('--resume',action='store_true',help='Skip completed plates from an interrupted exposure')
    p.add_argument('--reprint',action='store_true',help='Recompute even if the print is up to date')
    mode=p.add_mutually_exclusive_group()
    mode.add_argument('--scenes-only',action='store_true')
    mode.add_argument('--plates-only',action='store_true')
    mode.add_argument('--grade-only',action='store_true')
    opt=p.parse_args()
    if opt.scenes_only:
        opt.build=True
    if opt.scratch:
        if opt.scenes_only:
            p.error('A scratch render does not save scenes.')
        opt.build=True
    if (any(n is not None and n<1 for n in (opt.step,opt.samples,opt.strip,opt.air_samples,opt.master_samples))
            or opt.air_quality is not None and not .8<=opt.air_quality<=6.):
        p.error('Invalid sample count, step or air quality')
    if opt.size is not None and (opt.size<88 or opt.size%22):
        p.error('Width must be at least 88 and a multiple of 22 to preserve the 11:5 picture and even height.')
    if opt.resume and opt.build:
        p.error('Resume uses the original native scenes. Regenerate a take separately to replace it.')
    if opt.grade_only and opt.build:
        p.error('Printing only uses the completed plates.')
    WORK.mkdir(parents=True,exist_ok=True)
    t0=time.perf_counter()
    prior=None
    shots=select(opt.takes)
    with ThreadPoolExecutor(1) as lab:
        for take in shots:
            frames=target_frames(take,opt)
            if not frames:
                continue
            print('TAKE',take.name,len(frames),'frames',flush=True)
            if not opt.grade_only:
                photograph(take,opt)
            if prior:
                prior.result()
            if not (opt.plates_only or opt.scenes_only):
                prior=lab.submit(develop,take,opt)
        if prior:
            prior.result()
    if not (opt.plates_only or opt.scenes_only):
        for take in shots:
            for f in target_frames(take,opt):
                path=WORK/opt.output/'frames'/f'{f:06}.png'
                if not path.exists():
                    raise FileNotFoundError(f'Missing print for {take.name}: {path}')
    print('BATCH COMPLETE',opt.takes,round(time.perf_counter()-t0,2),'s',flush=True)


if __name__=='__main__':
    main()
