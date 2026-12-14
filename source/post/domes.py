"""Make a new set of candidate lights with the current atmosphere.

The original Cycles lighting predates the travelling camera shader. Keep those
19 exhibits under assets/light unchanged when experimenting with the sky.
"""
import OpenEXR
from air import *

STOPS = (0,13,23,34,44,55,68,84,98,110,124,134,144,153,167,182,192,200,211)


def generate():
    sky = Sky(1536,768)
    store = ROOT/'work/light'
    store.mkdir(exist_ok=True,parents=True)
    for sec in STOPS:
        image,_ = sky.render(lens((0.,0.,1.),(0,1,1.),20),sec,sphere=True,samples=3,quality=2.65)
        header={'compression':OpenEXR.PIZ_COMPRESSION,'type':OpenEXR.scanlineimage}
        rgb=np.ascontiguousarray(image,dtype=np.float16)
        with OpenEXR.File(header,{'RGB':rgb}) as file:
            file.write(str(store/f'dome_{sec:03d}.exr'))
        print('Baked',sec,flush=True)


if __name__=='__main__':
    generate()
