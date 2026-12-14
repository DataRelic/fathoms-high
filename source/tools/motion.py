"""Review whole shots at 24 fps. Use optical flow to separate colour and shape
changes from camera motion. Mark unusual events for projection, never modify them.
"""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import sys
import argparse
import csv
import numpy as np
import cv2

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'source'))
from editorial import select

W,H=418,190
GRID=np.stack(np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32)),axis=-1)
cv2.setNumThreads(1)


def read_image(path):
    picture=cv2.imread(str(path),cv2.IMREAD_COLOR)
    if picture is None:
        raise ValueError(f'Unreadable print at {path}')
    h,w=picture.shape[:2]
    if w*5!=h*11:
        raise ValueError(f'Wrong aspect ratio on {path}')
    return cv2.resize(picture,(W,H),interpolation=cv2.INTER_AREA)


def correspond(solver,a,b):
    flow=solver.calc(a,b,None)
    p=GRID+flow
    same=cv2.remap(b,p,None,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    ok=(p[:,:,0]>=1)&(p[:,:,0]<W-2)&(p[:,:,1]>=1)&(p[:,:,1]<H-2)
    delta=np.where(ok,cv2.subtract(a,same,dtype=cv2.CV_32F),0.)
    return delta,flow


def section(path,take):
    solver=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST)
    before=None
    now=None
    rows=[]
    for f in range(take.first,take.end+1):
        if f!=take.end:
            rgb=read_image(path/f'{f:06}.png')
            new=cv2.cvtColor(rgb,cv2.COLOR_BGR2GRAY)
        else:
            new=None
        if now is not None:
            delta=0.
            travel=0.
            missed=0.
            blink=0.
            x=y=0
            if before is not None:
                delta=cv2.absdiff(now,before).mean()
                d,m=correspond(solver,now,before)
                travel=np.sqrt(np.mean(m*m,axis=2)).mean()*2**.5/W
                missed=abs(d).mean()
                if new is not None:
                    e,_=correspond(solver,now,new)
                    # A one-frame change in the same direction in both temporal
                    # neighbours. Average over 26x26 source pixels to reject noise.
                    cost=np.where(d*e>0.,np.minimum(abs(d),abs(e)),0.)
                    hotspot=cv2.blur(cost,(9,9))
                    _,blink,_,(x,y)=cv2.minMaxLoc(hotspot)
            row=dict(frame=f-1,take=take.name,mean=now.mean(),contrast=now.std(),
                     white=100.*(now>=250).mean(),black=100.*(now<=2).mean(),
                     change=delta,travel=100.*travel,residual=missed,blink=blink,
                     x=x/W,y=y/H)
            rows.append({k:round(float(i),5) if isinstance(i,(float,np.floating)) else i for k,i in row.items()})
        before,now=now,new
    return rows


def run(name,takes,workers):
    database=ROOT/'work'/name
    film=database/'frames'
    data=database/'analysis'
    data.mkdir(exist_ok=True,parents=True)
    total=[]
    with ThreadPoolExecutor(workers) as pool:
        shots=select(takes)
        for t,rows in zip(shots,pool.map(lambda take:section(film,take),shots)):
            with (data/(t.name+'.csv')).open('w',newline='') as fp:
                out=csv.DictWriter(fp,fieldnames=rows[0].keys())
                out.writeheader()
                out.writerows(rows)
            label=max(rows,key=lambda r:r['blink'])
            print(f"{t.name:26}  {label['frame']:04}  {label['blink']:5.1f} near "
                  f"({label['x']:.2f},{label['y']:.2f})",flush=True)
            total.extend(rows)
    print('Exposures',len(total))
    print('Identical pairs within shots',[i['frame'] for i in total if not i['change'] and i['frame']!=select(i['take'])[0].first])
    for key in ('blink','residual','travel','white'):
        top=sorted(total,key=lambda r:r[key],reverse=True)
        print(key,' '.join(f"{r['frame']} ({r[key]:.2f})" for r in top[:9]))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('set')
    p.add_argument('takes',nargs='?',default='all')
    p.add_argument('--jobs',type=int,default=5)
    a=p.parse_args()
    run(a.set,a.takes,a.jobs)
