"""Print the local camera book beside the editable shots.

The section on the left of the travelling comparison comes from a Workbench
model, the actual Cycles plate, or the separately exposed atmosphere. The other
side is the colour print in the native edit. All paths are relative to the book.
"""
import argparse
import shutil
from base64 import b64encode
from bisect import bisect_right
from pathlib import Path
import sys
import json
from urllib.parse import quote
import cv2
import numpy as np

from contactbook import HERO, ROOT, NOTES
from editorial import TAKES,POST,select
from pen import lettering,star
import tide,delivery
sys.path.insert(0,str(ROOT/'source/post'))
from finish import plate,blur_far
from air import Sky
from grade import process
from programme import HOUSE,FILE

PLACE=ROOT/'scenes'
MODELS=ROOT/'work/plaster'
FRONT=PLACE/'Camera Book.html'
PAGES=PLACE/'Book'
PICTURE=ROOT/'work/picture'


def load(path):
    return json.loads(path.read_text(encoding='utf8'))


def webp(image,quality=94):
    ok,x=cv2.imencode('.webp',image,[cv2.IMWRITE_WEBP_QUALITY,quality])
    if not ok:
        raise ValueError('WebP encoding failed')
    return x.tobytes()


def picture(file,flag=cv2.IMREAD_COLOR):
    a=cv2.imread(str(file),flag)
    if a is None:
        raise FileNotFoundError(file)
    return a


def path_for(t,frame):
    return PICTURE/'plates'/t.name/f'{frame:06}.exr'


def colophon(t):
    f=HERO[t.name]
    photo=path_for(t,f)
    record=load(photo.with_suffix('.json'))
    body=load(MODELS/f'{f:06}.json')
    scene=PLACE/(t.name+'.blend')
    if body['scene']!=scene.stat().st_mtime_ns:
        raise RuntimeError('Re-photograph changed model '+t.name)
    if (body['frame']!=record['frame'] or body['name']!=record['take'] or
            abs(body['lens']-record['lens'])>.0005 or body['samples']!=record['samples']):
        raise ValueError('Different plate and model '+t.name)
    m=np.array(body['camera'])
    camera=record['camera']
    if (np.linalg.norm(m[:3,3]-camera['eye'])>.001 or
            np.linalg.norm(m[:3,2]+camera['forward'])>.0002):
        raise ValueError('Different cameras at '+str(f))
    return record,body


def backdrop(h,w):
    x,y=np.meshgrid(np.linspace(-1,1,w),np.linspace(-1,1,h))
    light=(.25+.75*np.exp(-(.937*x-.223)**2-(.963*y+.743)**2))[:,:,None]
    return np.float32([17.,18.,24.]+light*[45.,64.,72.])


def inspect(t,sky):
    f=HERO[t.name]
    info,native=colophon(t)
    model=picture(MODELS/f'{f:06}.png',cv2.IMREAD_UNCHANGED).astype('float32')
    h,w=model.shape[:2]
    background=backdrop(h,w)
    a=model[:,:,3:4]/255.
    solid=np.rint(a*model[:,:,2::-1]+(1.-a)*background).astype(np.uint8)
    rgba,_,_,_,_,_,_=plate(path_for(t,f))
    sky_rgb,_=sky.render(info['camera'],info['t'],depth=np.full((h,w),info['depth'],dtype=np.float32),
                          samples=t.stock.air_samples,quality=t.stock.air_quality,lift=info.get('lift',0.),
                          changes=info.get('weather'),shutter=info.get('shutter'))
    def display(rgb,glow):
        im=process(rgb,info['exposure'],glow,info.get('sat',1.105))
        return np.rint(im*255).astype(np.uint8)
    atmosphere=display(blur_far(sky_rgb,info),info.get('bloom',1.))
    if rgba.shape[:2]!=(h,w):
        rgba=cv2.resize(rgba,(w,h),interpolation=cv2.INTER_AREA)
    # A dim, neutral cyc marks transparent parts of the original camera plate.
    linear=rgba[:,:,:3]+(1.-rgba[:,:,3:4])*np.power(background/320.,2.2)
    elements=display(linear,0.)
    for tag,frame in (('model',solid),('set',elements),('sky',atmosphere)):
        (PAGES/f'{f:06}-{tag}.webp').write_bytes(webp(frame[:,:,::-1],96))
    print('BOOK',t.name,f,native['cast'],flush=True)


def card(t):
    f=HERO[t.name]
    info,native=colophon(t)
    movie,base,bars=('Fathoms High.mp4',0,tide.STARTS) if t in TAKES else (
        'Extras/Special Delivery.mp4',delivery.ORIGIN,delivery.STARTS)
    fpath=PICTURE/'frames'/f'{f:06}.png'
    thumb=cv2.resize(picture(fpath),(264,120),interpolation=cv2.INTER_AREA)
    still='data:image/webp;base64,'+b64encode(webp(thumb,87)).decode()
    def lens(x):
        return load(path_for(t,x).with_suffix('.json'))['lens']
    for tag in ('model','set','sky'):
        item=PAGES/f'{f:06}-{tag}.webp'
        if not item.is_file():
            raise FileNotFoundError(item)
        if picture(item).shape!=(560,1232,3):
            raise ValueError(item)
    title,note=NOTES[int(t.name[:2])]
    return dict(no=t.name[:2],name=t.name,slug=title,note=note,frame=f,
                reel=0 if t in TAKES else 1,first=t.first,end=t.end,start=(t.first-base)/24,
                stop=(t.end-base)/24,tc=(f-base)/24,thumb=still,video='../screening/'+quote(movie),
                objects=native['cast'],materials=native['materials'],layers=native['keys'],
                source='../source/film/reels/'+t.page+'.py',image='../'+fpath.relative_to(ROOT).as_posix(),
                lens=round(info['lens'],1),lensIn=round(lens(t.first),2),lensOut=round(lens(t.end-1),2),
                bar=bisect_right(bars,f),focus=round(info['focus'],3),samples=info['samples'],
                iris=round(info['fstop'],2),plate='../'+path_for(t,f).relative_to(ROOT).as_posix())


def portable(row,place):
    """Make the same comparison travel with a screening folder.
    Print stock is 16-bit in the edit. Preserve the high byte of each channel
    losslessly for an sRGB web gallery, with no links back into the workshop.
    """
    code=f"{row['frame']:06}"
    folder=place/'Book'
    folder.mkdir(parents=True,exist_ok=True)
    for layer in ('model','set','sky'):
        original=PAGES/f'{code}-{layer}.webp'
        shutil.copyfile(original,folder/original.name)
    rgb=picture(PICTURE/'frames'/f'{code}.png')
    image=folder/f'{code}-print.webp'
    image.write_bytes(webp(rgb,101))
    if not np.array_equal(picture(image),rgb):
        raise ValueError('Lossless still did not round-trip '+str(image))
    return dict(row,image='Book/'+image.name,video=row['video'].removeprefix('../screening/'),
                source=None,plate=None)


def publish(shots,path,edition=None):
    rows=[card(t) for t in shots]
    template=Path(__file__).with_name('camera_book.html').read_text(encoding='utf8')
    page=template.replace('@@INK@@',lettering()).replace('@@COMPASS@@',star(20))
    def bind(file,data,prefix):
        out=page.replace('@@HOUSE@@',prefix+quote(FILE))
        out=out.replace('@@FRAMES@@',json.dumps(data,ensure_ascii=False,separators=(',',':')))
        if '@@' in out:
            raise ValueError('Incomplete camera book')
        file.write_text(out,encoding='utf8')
        print(file,len(data),'shots',flush=True)
    bind(path,rows,'../screening/')
    if edition:
        gallery=[portable(row,edition) for row in rows]
        bind(edition/FRONT.name,gallery,'')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--takes',default='1-51,postal')
    ap.add_argument('--print-only',action='store_true')
    ap.add_argument('--out',type=Path)
    ap.add_argument('--house',action='store_true',help='Also bind an independent gallery for the theatre')
    opts=ap.parse_args()
    shots=select(opts.takes)
    if opts.house and shots!=(*TAKES,*POST):
        ap.error('The gallery needs both complete films.')
    if opts.out and opts.out.resolve().parent!=PLACE.resolve():
        ap.error('The book uses relative media references from the scenes directory.')
    if not opts.print_only:
        PAGES.mkdir(parents=True,exist_ok=True)
        sky=Sky(1232,560)
        for take in shots:
            inspect(take,sky)
    if opts.out or shots==(*TAKES,*POST):
        publish(shots,opts.out or FRONT,HOUSE if opts.house else None)
