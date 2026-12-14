"""GPU volume marcher, used for environment lighting and final deep-air compositing."""
from pathlib import Path
import sys
import time

import moderngl
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0,str(HERE.parent))
from atmosphere import light_directions, mood


def normalized(a):
    d = np.asarray(a,dtype=float)
    return d/np.linalg.norm(d)


def lens(pos,at,mm,roll=0.):
    direction = normalized(np.subtract(at,pos))
    x = normalized(np.cross(direction,[0.,0.,1.]))
    y = np.cross(x,direction)
    return dict(eye=tuple(pos),forward=tuple(direction),span=36./mm,
                rightward=tuple(x*np.cos(roll)+y*np.sin(roll)),upward=tuple(y*np.cos(roll)-x*np.sin(roll)))


class Sky:
    def __init__(self,w,h):
        self.width,self.height = w,h
        self.ctx = moderngl.create_standalone_context(require=430)
        side = 160
        self.texture = self.ctx.texture3d((side,)*3,4,dtype='f1')
        self.texture.bind_to_image(0,read=False,write=True)
        noise = self.ctx.compute_shader((HERE/'noise.glsl').read_text())
        noise['size']=side
        noise.run(side//4,side//4,side//4)
        self.ctx.memory_barrier()
        self.texture.filter=(moderngl.LINEAR,moderngl.LINEAR)
        self.sky = self.ctx.texture((w,h),4,dtype='f4')
        self.air = self.ctx.texture((w,h),4,dtype='f4')
        self.depth = self.ctx.texture((w,h),2,dtype='f4')
        self.program = self.ctx.compute_shader((HERE/'tide.glsl').read_text())
        self.sky.bind_to_image(0,read=True,write=True)
        self.air.bind_to_image(1,read=True,write=True)
        self.texture.use(0)
        self.depth.use(1)
        self.program['field']=0
        self.program['distanceImage']=1

    def read(self,tex):
        return np.frombuffer(tex.read(),dtype=np.float32).reshape(self.height,self.width,4)

    def render(self,camera,t,depth=None,sphere=False,samples=1,quality=1.,lift=0.,changes=None,
               music_depth=None,shutter=None):
        sun,moon = light_directions(t)
        params = dict(**camera,**mood(t),solar=sun,lunar=moon,clockTime=t,sphereMode=int(sphere),
                      quality=quality,cloudLift=lift,beaconAngle=0.,beaconPower=0.,
                      callPoint=(0.,0.,0.),callColor=(1.,.38,.054),callRange=0.,callPower=0.,
                      breach=(0.,0.,0.,0.),splash=0.,chorus=(0.,0.,0.,0.),crown=(0.,0.,0.,0.),
                      nautilus=(0.,0.,0.,0.))
        if changes:
            params.update(changes)
        for k,value in params.items():
            if k in self.program:
                self.program[k].value=value
        if depth is not None:
            z=np.zeros((self.height,self.width,2),dtype=np.float32)
            z[:,:,0]=depth
            if music_depth is not None:
                z[:,:,1]=music_depth
            self.depth.write(z.tobytes())
        if shutter and samples>1:
            a,b=shutter['early'],shutter['late']
            delta={k:np.subtract(b[k],a[k]) for k in camera}
            span=camera['span']
            # Direction plus parallax at the typical range of the first visible cloud.
            arc=(np.linalg.norm(delta['forward'])+.45*span*np.linalg.norm(delta['rightward'])
                 +.44*abs(delta['span'])+np.linalg.norm(delta['eye'])/32.)
            width=self.width*arc/span
            if samples>=5:
                samples=max(samples,min(40,int(np.ceil(width*1.32))))
        for j in range(samples):
            self.program['sampleIndex'].value=j
            t0=(j+.5)/samples-.5
            if shutter and samples>1:
                for k in camera:
                    v=camera[k]+t0*delta[k]
                    self.program[k].value=float(v) if k=='span' else tuple(v)
                self.program['clockTime'].value=t+t0*shutter['width']/24.
            # Keep the pixel sequence uncorrelated with the temporal stratum.
            offset=(((j+.5)*.754877666+.399)%1.-.5,((j+.5)*.569840296+.243)%1.-.5) if samples>1 else (0.,0.)
            self.program['offsetPixel'].value=offset
            self.program.run((self.width+7)//8,(self.height+7)//8,1)
            self.ctx.memory_barrier()
        sky = self.read(self.sky)*(1./samples)
        air = self.read(self.air)*(1./samples) if depth is not None else None
        self.music_transmission=sky[:,:,3]
        return sky[:,:,:3],air


if __name__=='__main__':
    from grade import process,save_still
    renderer=Sky(1232,560)
    print(renderer.ctx.info['GL_RENDERER'])
    for i,t in enumerate([2.,31.,67.,120.,148.,194.,159.]):
        start=time.perf_counter()
        c=lens((0.,-6.,4.5),(0,9,4.07),26.)
        if i==6:
            c=lens((0.,-4.,18.),(.2,15.,1.),19.)
        out,_=renderer.render(c,t,samples=2,quality=1.29)
        print(f'{t:.1f}',np.min(out),np.max(out),time.perf_counter()-start)
        save_still(ROOT/f'work/previews/sky{i}.png',process(out,0.))
