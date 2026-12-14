"""Projection-room contact sheets. Keeps the frame index outside the picture wherever possible."""
import argparse
from pathlib import Path
import math
import sys

import cv2
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from editorial import select, at, STUDIES
ROOT=Path(__file__).resolve().parents[2]


def sheet(files,columns,width=473,annotate=True):
    height=round(width*5/11)
    bottom=19 if annotate else 0
    rows=math.ceil(len(files)/columns)
    w,h=(width+3),(height+bottom+3)
    page=np.full((h*rows,w*columns,3),14,dtype='uint8')
    for i,(f,file) in enumerate(files):
        row,col=divmod(i,columns)
        if isinstance(file,Path):
            frame=cv2.imread(str(file))
        else:
            frame=file
        assert frame is not None, (i,f)
        image=cv2.resize(frame,(width,height),interpolation=cv2.INTER_AREA)
        x,y=w*col,h*row
        page[y:y+height,x:x+width]=image
        if annotate:
            t=next((study for study in STUDIES if f in study),None) or at(f)
            cv2.putText(page,f'{t.name}   /   {f:04d}    {f//1440}:{(f//24)%60:02d}+{f%24:02d}',
                (x+1,y+height+14),cv2.FONT_HERSHEY_SIMPLEX,.417,(185,181,167),1,cv2.LINE_AA)
    return page


def images(name,takes,samples,step,frames,start,end):
    source=ROOT/'work'/name/'frames'
    if frames:
        return [(f,source/f'{f:06}.png') for f in map(int,frames.split(','))]
    data=[]
    for t in select(takes):
        if samples:
            chosen=t.strip(samples)
        else:
            chosen=range(t.first,t.end,step)
        for f in chosen:
            p=source/f'{f:06}.png'
            if p.exists() and (start is None or f>=start) and (end is None or f<end):
                data.append((f,p))
    return data


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('name')
    p.add_argument('takes',nargs='?',default='all')
    p.add_argument('--samples',type=int)
    p.add_argument('--step',type=int,default=1)
    p.add_argument('--start',type=int)
    p.add_argument('--end',type=int)
    p.add_argument('--frames')
    p.add_argument('--columns',type=int,default=3)
    p.add_argument('--width',type=int,default=440)
    p.add_argument('--out',default='sheet')
    p.add_argument('--clean',action='store_true')
    o=p.parse_args()
    pairs=images(o.name,o.takes,o.samples,o.step,o.frames,o.start,o.end)
    if not pairs:
        raise ValueError('No frames for this selection')
    dest=ROOT/'work/previews'/(o.out+'.png')
    dest.parent.mkdir(exist_ok=True,parents=True)
    cv2.imwrite(str(dest),sheet(pairs,o.columns,o.width,not o.clean))
    print(len(pairs),'frames',pairs[0][0],pairs[-1][0])
