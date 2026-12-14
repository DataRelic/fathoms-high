"""Scene-linear optics, AgX print and dithering with the Blender 5.2 colour configuration."""
from functools import lru_cache
import cv2
import PyOpenColorIO as ocio
from PIL import Image
import numpy as np
from blender_install import OCIO

cv2.setNumThreads(4)


@lru_cache(None)
def process_ocio(look):
    cfg = ocio.Config.CreateFromFile(str(OCIO))
    ops = ocio.GroupTransform()
    ops.appendTransform(ocio.LookTransform(src='Linear Rec.709',dst='Linear Rec.709',looks=look))
    ops.appendTransform(ocio.DisplayViewTransform(src='Linear Rec.709',display='sRGB',view='AgX'))
    return cfg.getProcessor(ops).getDefaultCPUProcessor()


def falloff(x,y):
    return 1.-.254*(x*x+.56*y*y)-.049*(x**4+y**4)


@lru_cache(8)
def vignette(h,w):
    x = np.linspace(-1.,1.,w,dtype=np.float32)
    y = np.linspace(-1.,1.,h,dtype=np.float32)
    return falloff(x[None,:],y[:,None])[:,:,None]


def bloom(rgb):
    h,w = rgb.shape[:2]
    mx = rgb.max(axis=2,keepdims=True)
    flux = rgb*np.clip((mx-.48)/(mx+.38),0.,1.)
    flux = np.minimum(flux,24.)
    glow = np.zeros_like(rgb)
    for j,power in enumerate((.067,.081,.078,.069,.047,.024)):
        size = (max(1,round(1232/2**(1+j))),max(1,round(560/2**(1+j))))
        flux=cv2.resize(flux,size,interpolation=cv2.INTER_AREA)
        blur=cv2.GaussianBlur(flux,(0,0),1.149,sigmaY=1.282)
        glow+=cv2.resize(blur,(w,h),interpolation=cv2.INTER_LINEAR)*power
    # The horizontal trace is confined to hot glints.
    hot=rgb*np.clip((mx-2.7)/(mx+.8),0.,1.)
    hot=cv2.resize(np.minimum(12.,hot),(308,280),interpolation=cv2.INTER_AREA)
    smear=cv2.GaussianBlur(hot,(0,0),13.,sigmaY=.97)
    glow+=cv2.resize(smear,(w,h))*(np.array([.086,.108,.128],dtype='float32'))
    return glow


def process(linear,exposure=0.,glow=1.,sat=1.105,look='AgX - Medium High Contrast',grain=0.,seed=681):
    h,w = linear.shape[:2]
    base = np.ascontiguousarray(np.maximum(0.,linear),dtype=np.float32)
    base *= float(2.**exposure)
    if glow>0:
        base += glow*bloom(base)
    base *= vignette(h,w)
    process_ocio(look).applyRGB(base)
    lum = cv2.cvtColor(base,cv2.COLOR_RGB2GRAY)[:,:,None]
    base = lum+(base-lum)*sat
    if grain>0:
        rng = np.random.default_rng(seed)
        base += rng.standard_normal((h,w,1),dtype=np.float32)*grain/255.
    return np.clip(base,0.,1.)


def save_still(path,rgb):
    path.parent.mkdir(exist_ok=True,parents=True)
    Image.fromarray(np.rint(rgb*255.).astype('uint8')).save(path,compress_level=2)
