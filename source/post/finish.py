"""Apply atmosphere, lens and print to one shot or a whole reel of multipart Cycles frames."""
import argparse
import json
from dataclasses import dataclass
import cv2
import OpenEXR

from air import Sky,ROOT,Path,np,time
from grade import process, save_still
from defocus import atmosphere,circle,coverage


@dataclass(frozen=True)
class Foil:
    """Visible samples of tiny, bright, opaque surfaces in front of the town.

    Divide the denoised colour between the two layers in the proportion
    measured by the original camera samples. The shares sum to the beauty
    even where only a single ray found a fin. Depth moments are additive.
    """
    alpha: np.ndarray
    moment: np.ndarray
    share: np.ndarray

    @classmethod
    def read(cls,layers):
        if 'Stage.Foil' not in layers:
            return None
        raw=layers['Stage.Foil'].astype('float32')
        if not raw[:,:,3].any():
            return None
        sample=layers['Stage.Noisy Image'][:,:,:3].astype('float32')
        share=np.clip(raw[:,:,:3]/np.maximum(1.e-7,sample),0.,1.)
        return cls(raw[:,:,3],layers['Stage.FoilDistance.X'].astype('float32'),share)


def plate(path):
    with OpenEXR.File(str(path)) as f:
        layers={k:v.pixels for part in f.parts for k,v in part.channels.items()}
        rgb=layers['Stage.Combined'].astype('float32')
        mist=layers['Stage.Mist.Z']
        glass=layers.get('Stage.ThinGlass')
        music=layers.get('Stage.Music')
        foil=Foil.read(layers)
        distances=None
        if music is not None:
            music=music.astype('float32')
            distances=layers['Stage.MusicDistance.X'].astype('float32')/np.maximum(music[:,:,3],1.e-7)
    meta=json.loads(path.with_suffix('.json').read_text())
    return rgb,mist,meta,music,distances,glass,foil


def blur_far(sky,meta):
    if meta['fstop']<=0:
        return sky
    # Circle of confusion at infinity. A focal pull is also a pull on the volume plate.
    h,w = sky.shape[:2]
    size = circle(meta,w)
    r = .5*size
    if r<.64:
        return sky
    if r<2.6:
        return cv2.GaussianBlur(sky,(0,0),r*.49,sigmaY=r*.49*meta['ratio'])
    scale=max(1,round(r/7.))
    thumb = cv2.resize(sky,(w//scale,h//scale),interpolation=cv2.INTER_AREA) if scale>1 else sky
    r/=scale
    a=int(np.ceil(r+.5))
    b=int(np.ceil(r*meta['ratio']+.5))
    u,v=np.mgrid[-b:b+1,-a:a+1]
    dist = np.sqrt((u/meta['ratio'])**2+v**2)
    aperture=np.clip(r+.48-dist,0.,1.).astype(np.float32)
    aperture *= 1.+.21*np.clip((dist-r+.89)/.93,0.,1.)
    aperture/=aperture.sum()
    soft=cv2.filter2D(thumb,-1,aperture)
    return cv2.resize(soft,(w,h),interpolation=cv2.INTER_CUBIC) if scale>1 else soft


class Finish:
    def __init__(self,quality=2.8,samples=4):
        self.sky = None
        self.samples=samples
        self.quality=quality

    def composite(self,path,overrides=None):
        rgba,mist,meta,music,distances,glass,foil=plate(path)
        if overrides:
            meta.update(overrides)
        h,w=mist.shape
        if self.sky is None or self.sky.width!=w or self.sky.height!=h:
            self.sky=Sky(w,h)
        def scatter(distance):
            return self.sky.render(meta['camera'],meta['t'],depth=distance,samples=self.samples,
                                   quality=self.quality,lift=meta.get('lift',0.),changes=meta.get('weather'),
                                   music_depth=distances,shutter=meta.get('shutter'))
        total,moment=coverage(rgba,mist,meta)
        alpha=total
        solids=rgba[:,:,:3]
        if foil is not None:
            # The two depths can be on opposite sides of a cloud bank. Carry
            # both through the same shutter and optical transfer function.
            near=np.minimum(total,foil.alpha)
            reach=np.divide(foil.moment,foil.alpha,out=np.full_like(near,meta['focus']),
                            where=foil.alpha>0.)
            foreground=scatter(reach)[1]
            emission=solids*foil.share
            solids=solids-emission
            alpha=total-near
            moment=moment-foil.moment/meta['depth']
        distance=meta['depth']*np.clip(moment/np.maximum(.00001,alpha),0.,1.)
        # Filtered opacity and Mist represent the same path coverage. At the very thinnest
        # edge the half-float alpha loses precision, so fall back to the focal distance.
        distance[alpha<.018]=meta['focus']
        if glass is not None:
            z=glass[:,:,0].astype('float32')/np.maximum(1.e-7,glass[:,:,3].astype('float32'))
            layer=np.clip(glass[:,:,3].astype('float32')*3.62,0.,1.)
            distance=np.where(layer>.018,z,distance)
        sky,aerial=scatter(distance)
        sky=blur_far(sky,meta)
        aerial=atmosphere(aerial,alpha,distance,meta)
        light=(1.-total[:,:,None])*sky+alpha[:,:,None]*aerial[:,:,:3]
        light+=solids*aerial[:,:,3:4]
        if foil is not None:
            light+=emission*foreground[:,:,3:4]+near[:,:,None]*foreground[:,:,:3]
        if music is not None:
            photons=music[:,:,:3]*self.sky.music_transmission[:,:,None]
            light+=cv2.GaussianBlur(photons,(0,0),.694*w/1232.)
        if not np.isfinite(light).all():
            raise ValueError(f'Nonfinite plate {path}')
        return light,meta

    def __call__(self,path,overrides=None):
        light,meta=self.composite(path,overrides)
        print_rgb=process(light,meta.get('exposure',0.),meta.get('bloom',1.),meta.get('sat',1.105),
                          grain=meta.get('grain',.49),seed=round(meta['t']*24)+13)
        if 'fade' in meta:
            print_rgb*=meta['fade']
        return print_rgb


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('files',nargs='+')
    p.add_argument('--quality',type=float,default=2.8)
    p.add_argument('--samples',type=int,default=4)
    opt=p.parse_args()
    finish=Finish(opt.quality,opt.samples)
    for stem in opt.files:
        path=Path(stem)
        if not path.parent.name:
            path=ROOT/'work/previews'/path
        before=time.perf_counter()
        save_still(path.with_suffix('.png'),finish(path.with_suffix('.exr')))
        print(path.name,round(time.perf_counter()-before,3))
