"""Construction of an independently editable shot and its scene-referred render metadata."""
import json
from importlib import import_module
from performance import *
from keeper import Keeper
from lighthouse import Beacon
from swimmer import Swimmer
from harbour import Harbour
import stage
from editorial import POST,select
import delivery

WEATHER=('beaconAngle','beaconPower','callPoint','callColor','callRange','callPower',
         'solar','lunar','night','silk','sea','rose','breach','splash','chorus','crown','nautilus')
LENS=('exposure','bloom','grain','sat','lift','fade')


def metadata(s):
    c=s.camera
    meta={k:c[k] for k in LENS if k in c}
    w={k:list(c[k]) if hasattr(c[k],'to_list') else c[k] for k in WEATHER if k in c}
    if w:
        meta['weather']=w
    return meta


class Unit:
    def __init__(self,take,samples=80):
        reset()
        self.take=take
        self.no=int(take.name[:2])
        s=self.s=stage.film_settings(samples=samples,blur=.386)
        s.name=take.name
        s.frame_start,s.frame_end=take.first,take.end-1
        s.render.filepath='//../work/plates/'+take.name+'/######'
        s.render.film_transparent=False
        s.render.use_file_extension=True
        self.mid=round(.5*(take.first+take.end-1))
        self.tower=self.pip=self.purl=self.atlas=self.town=None
        self.dot=None
        self.frames=take.frames(handles=2)
        self.name=take.name[3:].replace('_',' ').title()
        postal=take in POST
        s['Film']='Special Delivery' if postal else 'Fathoms High'
        s['Take']=take.name
        s['Conductor']='24 frames per second. First bar at frame '+str(delivery.ORIGIN if postal else 0)+'.'
        with collection('00  •  '+self.name):
            self.cam=camera((0,-4,1),(0,0,1),name=take.name+' • Scope')
        bars=delivery.STARTS if postal else STARTS
        for i,f in enumerate(bars[:-1]):
            if f in take:
                s.timeline_markers.new(f'{i+1:03}   /   6·8',frame=f)
        for note in CUES:
            if note.tag and round(note.start) in take:
                s.timeline_markers.new(f'{note.tag} · {note.pitch}',frame=round(note.start))
        s.render.use_motion_blur=True
        self.wide=False
        self.cameraframes=set()

    def set(self,tower=None,city=None,pip=0.,calf=-1,mother=-1,portrait=None,power=.54,suns=True,time=None):
        with collection('Light  •  Horizon'):
            stage.world(self.mid/FPS if time is None else time,power,suns)
        if tower:
            self.wide=tower=='wide'
            with collection('Station  •  Whistler’s Reach'):
                self.tower=Beacon(base=self.wide,machine=tower!='deck')
        if city is not None:
            with collection('Town  •  The Listening Isles'):
                self.town=Harbour(None if city=='all' else city)
            if self.no in (2,27,28):
                from postmistress import dispatch
                self.dot=dispatch(self.town.rail.lines[0,1].car,.027)
        if pip:
            with collection('Cast  •  Pip'):
                self.pip=Keeper(detail=pip)
        if calf>=0:
            with collection('Cast  •  Purl'):
                self.purl=Swimmer(detail=calf)
        if mother>=0:
            with collection('Cast  •  Atlas'):
                self.atlas=Swimmer(adult=True,detail=mother)
        if portrait is not None:
            with collection('Light  •  Footlights'):
                stage.portrait(*portrait)

    def play(self,f,radius=0.,lamp=None):
        if self.town is not None:
            self.town.wave(f,radius)
        if self.dot is not None:
            from postmistress import lookout
            lookout(self.dot,f)
        if self.tower is not None:
            machine(self.tower,f)
            if self.wide or lamp is not None:
                power=.61 if lamp is None else lamp
                channel(self.cam,f,beaconAngle=rotor(f),beaconPower=power)

    def view(self,f,pos,at,mm=50.,stop=1.28,focus=None,roll=0.,**kw):
        cam=self.cam
        cam.location=pos
        aim(cam,at,roll)
        key(cam,f,location=pos,rotation_quaternion=cam.rotation_quaternion.copy())
        dof=cam.data.dof
        dof.use_dof=bool(stop)
        focal=focus if focus is not None else at
        # In focus means in the plane perpendicular to the lens axis.
        dist=(V(focal)-V(pos)).dot((V(at)-V(pos)).normalized()) if hasattr(focal,'__len__') else float(focal)
        key(cam.data,f,lens=mm)
        key(dof,f,focus_distance=max(.036,dist),aperture_fstop=stop or 8.)
        if kw:
            channel(cam,f,**kw)
        self.cameraframes.add(f)

    def setup_viewport(self):
        s=self.s
        s.frame_set(self.mid)
        bpy.context.view_layer.update()
        for scr in bpy.data.screens:
            for area in scr.areas:
                if area.type=='VIEW_3D':
                    space=area.spaces.active
                    space.region_3d.view_perspective='CAMERA'
                    space.region_3d.view_camera_zoom=7.3
                    space.overlay.show_overlays=False
                    space.shading.color_type='MATERIAL'
                    space.clip_start=.01
                    space.clip_end=3500.
                    space.shading.show_cavity=True
        for window in bpy.context.window_manager.windows:
            for area in window.screen.areas:
                if area.type=='DOPESHEET_EDITOR':
                    with bpy.context.temp_override(window=window,area=area):
                        try:
                            bpy.ops.action.view_all()
                        except RuntimeError:
                            pass

    def build(self):
        print('BLOCKING',self.take.name,flush=True)
        script=import_module('reels.'+self.take.page)
        script.direct(self)
        missing=set(self.frames)-self.cameraframes
        if missing:
            raise RuntimeError('Unexposed camera handles: '+str(sorted(missing)))
        self.setup_viewport()
        print('READY',self.take.name,len(bpy.data.objects),'objects',flush=True)
        return self

    def save(self):
        path=ROOT/'scenes'/(self.take.name+'.blend')
        path.parent.mkdir(exist_ok=True,parents=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=False)
        return path
