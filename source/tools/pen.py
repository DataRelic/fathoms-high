"""One nib for the native end credit, the printed ticket and the screening programme."""
import sys
from pathlib import Path
import numpy as np
import cv2
import cairo

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'source/film'))
from lettering import letters,credit,ACCENT,SLANT


def path(xy):
    line=cv2.approxPolyDP(np.ascontiguousarray(xy,np.float32),.116,closed=True).reshape(-1,2)
    return 'M'+' '.join(f'{x:.2f},{y:.2f}' for x,y in line)+'Z'


def outline(stroke):
    xy=stroke[:,:2]
    nib=stroke[:,2:]+.51
    v=np.gradient(xy,axis=0)
    tangent=v/np.maximum(np.linalg.norm(v,axis=1,keepdims=True),1.e-11)
    normal=tangent[:,::-1]*[-1,1]
    def tip(i):
        t=np.linspace(0.,np.pi,8)[1:-1,None]
        return xy[i]+nib[i]*(normal[i]*np.cos(t)+tangent[i]*np.sin(t))*(-1. if i==0 else 1.)
    return np.concatenate([xy+normal*nib,tip(-1),(xy-normal*nib)[::-1],tip(0)])


def star_points(x=0.,y=0.,radius=13.):
    a=np.arange(16)*np.pi/8
    r=radius*np.tile([1.,.239,.591,.239],4)
    return np.column_stack([x+r*np.cos(a),y+r*np.sin(a)])


def compass(x=0.,y=0.,radius=13.):
    return path(star_points(x,y,radius))


def artwork(stacked):
    # Preserve the optical join of the two swashes. Each stroke is its own
    # shape, so the crossing of two strokes always carries ink.
    origin=np.array([15.,123.]) if stacked else np.array([12.,119.])
    shift=np.array([-424.,121.]) if stacked else np.zeros(2)
    right=False
    for label,points in letters():
        right=right or label.startswith('H ')
        yield origin+outline(points)*[1.,-1.]+(shift if right else 0.)
    x,y=ACCENT
    yield origin+star_points(x+SLANT*y,-y,13.14)+shift


def mark(stacked=False,byline=False):
    if byline and not stacked:
        raise ValueError('The byline goes under the two-line mark')
    paths=list(artwork(stacked))
    w,h=(514,298) if stacked else (900,172)
    if byline:
        h+=47
        for p in credit():
            v=p*[15.3,-15.3]+[w/2.,h-5.]
            for a,b in zip(v[:-1],v[1:]):
                stroke=np.column_stack([[a,b],[.48,.48]])
                paths.append(outline(stroke))
    return w,h,paths


def lettering(stacked=False,colour='currentColor',byline=False):
    w,h,paths=mark(stacked,byline)
    graphic=''.join('<path d="'+path(d)+'"/>' for d in paths)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" aria-hidden="true" viewBox="0 0 {w} {h}" '
            f'fill="{colour}">{graphic}</svg>')


def playbill(plate):
    # Resolve the curves against a supersampled matte, at the same size
    # on every print. Only rasterise the small region occupied by type.
    return imprint(plate,mark(True,True),.757,.483,.34)


def sleeve(plate):
    h=plate.shape[0]
    x=round(h*162/560.)
    return imprint(plate[:,x:x+h],mark(False,False),.5,.804,.846)


def imprint(plate,art,cx,cy,width):
    h,w=plate.shape[:2]
    tw,th,curves=art
    factor=w*width/tw
    softness=h/560.
    sw,sh=round(tw*factor),round(th*factor)
    # The winding rule keeps self-crossing strokes solid at the two h loops.
    matte=cairo.ImageSurface(cairo.FORMAT_A8,sw*4,sh*4)
    tip=cairo.Context(matte)
    tip.scale(factor*4.,factor*4.)
    for shape in curves:
        tip.move_to(*shape[0])
        for pt in shape[1:]:
            tip.line_to(*pt)
        tip.close_path()
        tip.fill()
    matte.flush()
    ink=np.frombuffer(matte.get_data(),np.uint8).reshape(sh*4,sw*4)
    mask=np.zeros((h,w),np.float32)
    x=round(w*cx-sw/2)
    y=round(h*cy-sh/2)
    mask[y:y+sh,x:x+sw]=cv2.resize(ink,(sw,sh),interpolation=cv2.INTER_AREA)/255.
    shadow=np.roll(cv2.GaussianBlur(mask,(0,0),2.9*softness),round(2.4*softness),axis=0)
    base=plate.astype('float32')/np.iinfo(plate.dtype).max
    paper=base*(1.-np.clip(shadow*.83,0.,.91)[:,:,None])
    blend=paper+(np.array([204.,243.,255.])/255.-paper)*mask[:,:,None]
    return np.rint(blend*np.iinfo(plate.dtype).max).astype(plate.dtype)


def star(size=24):
    return (f'<svg width="{size}" height="{size}" viewBox="-16 -16 32 32" aria-hidden="true" '
            f'fill="currentColor"><path d="{compass(radius=15.)}"/></svg>')
