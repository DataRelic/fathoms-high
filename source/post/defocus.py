"""Reconstruct defocused coverage at the junction of the lens and the air.

Cycles denoises radiance. Opacity and the path-length moment can still be noisy at
the exit pupil, particularly when looking through a second, out-of-focus window.
Fit a local affine model to the denoised luminance, in premultiplied space. Keep
hard edges and hair silhouettes whenever the matte itself contains more structure.
The two box averages follow the guided filter of He, Sun and Tang (ECCV 2010).
"""
import cv2
import numpy as np


def transition(low,high,x):
    fraction=np.clip((x-low)/(high-low),0.,1.)
    return fraction*fraction*(3.-2.*fraction)


def circle(meta,width):
    if meta['fstop']<=0:
        return 0.
    lens=meta['lens']
    return width*lens*lens/(meta['sensor']*meta['fstop']*max(1.,meta['focus']*1000.-lens))


def coverage(rgba,mist,meta):
    h,w=mist.shape
    a=np.clip(rgba[:,:,3],0.,1.)
    z=a-(1.-mist.astype('float32'))
    # Radius in pixels in the screening print. The box kernel grows with resolution.
    diameter=circle(meta,1232.)
    if diameter<7. or a.max()<.0001 or (a.min()>.9999 and mist.max()<.031):
        return a,z
    amount=float(transition(7.,16.,diameter))
    r=max(1,round(min(3.2,diameter*.154)*w/1232.))
    def mean(x):
        return cv2.blur(x,(2*r+1,2*r+1))
    guide=np.log1p(9.*np.maximum(0.,cv2.cvtColor(rgba,cv2.COLOR_RGB2GRAY)))
    mu=mean(guide)
    den=mean(guide*guide)-mu*mu+.0041
    def estimate(x):
        avg=mean(x)
        slope=(mean(x*guide)-mu*avg)/den
        fitted=mean(slope)*guide+mean(avg-slope*mu)
        return avg,fitted,mean(x*x)-avg*avg
    a0,afit,avar=estimate(a)
    weight=amount*(1.-transition(.037**2,.083**2,avar))
    weight=cv2.erode(weight,np.ones((2*r+1,2*r+1),np.uint8))
    weight*=1.-transition(.087,.188,np.abs(afit-a))
    alpha=np.clip(a+weight*np.clip(afit-a,-.055,.055),0.,1.)
    # Protect an all-clear or fully occluded sample outside a blur disc.
    alpha=np.where((a==0.)&(a0<.014),0.,alpha)
    alpha=np.where((a==1.)&(a0>.986),1.,alpha)
    m0,mfit,mvar=estimate(z)
    depth_gate=1.-transition(.41**2,.691**2,mvar/(m0*m0+.00001))
    avg_range=m0*meta['depth']/np.maximum(.001,a0)
    distant=transition(8.,21.,avg_range)
    blend=amount*depth_gate*distant
    # A change of opacity alone must not move a near surface in depth.
    scaled=z*alpha/np.maximum(.00001,a)
    return alpha,scaled*(1.-blend)+mfit*blend


def atmosphere(field,alpha,d,meta):
    """Normalize the defocused aerial plate over the far surfaces it illuminates.
    A foreground silhouette is never part of the averaging footprint.
    """
    width=d.shape[1]
    size=circle(meta,width)
    if size<3.1 or d.max()<8.:
        return field
    near=max(4.,meta['focus']*1.26)
    far=max(8.,meta['focus']*2.47)
    strength=float(transition(3.1,12.,size))*transition(near,far,d)
    mask=strength*alpha
    if mask.max()<.01:
        return field
    radius=min(size*.191,32.*width/1232.)
    def blur(x):
        return cv2.GaussianBlur(x,(0,0),radius,sigmaY=radius*meta['ratio'])
    weight=blur(mask)
    smooth=blur(field*mask[:,:,None])/np.maximum(.0001,weight)[:,:,None]
    return field+(smooth-field)*(strength*transition(.005,.081,weight))[:,:,None]
