"""Photograph the native models with one material in Blender Workbench.

Open a saved scene in an isolated process. Lift the clear watch crystal, turn
off the photographic lens and keep the actual camera, pose and geometry.
The inspection overrides live in memory and are never written to the scene.
"""
from pathlib import Path
import argparse
import json
import sys
import bpy

sys.path.insert(0,str(Path(__file__).resolve().parent))
from contactbook import ROOT,HERO
from editorial import select


def photograph(take,place):
    file=ROOT/'scenes'/(take.name+'.blend')
    f=HERO[take.name]
    bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    if s.get('Take')!=take.name or (s.frame_start,s.frame_end)!=(take.first,take.end-1):
        raise ValueError('Scene or duration mismatch '+str(file))
    s.frame_set(f)
    bpy.context.view_layer.update()
    # Keep an inventory for the person picking the scene up later.
    assets=bpy.utils.blend_paths(absolute=True,packed=False)
    missing=[p for p in assets if p and not Path(p).exists()]
    if missing:
        raise FileNotFoundError(str(missing))
    stats={'frame':f,'name':take.name,'scene':file.stat().st_mtime_ns,
           'cast':len(s.objects),'materials':len(bpy.data.materials),
           'lights':len(bpy.data.lights),'cameras':len(bpy.data.cameras),
           'lens':float(s.camera.data.lens),'samples':int(s.cycles.samples),
           'keys':len(bpy.data.actions),'camera':[list(r) for r in s.camera.matrix_world]}
    r=s.render
    r.engine='BLENDER_WORKBENCH'
    r.use_compositing=False
    r.use_sequencer=False
    r.use_motion_blur=False
    r.film_transparent=True
    r.resolution_x=1232
    r.resolution_y=560
    r.resolution_percentage=100
    r.image_settings.media_type='IMAGE'
    r.image_settings.file_format='PNG'
    r.image_settings.color_mode='RGBA'
    r.image_settings.color_depth='8'
    s.view_settings.view_transform='Standard'
    s.view_settings.look='None'
    s.view_settings.exposure=0.
    s.camera.data.dof.use_dof=False
    s.display.render_aa='16'
    shade=s.display.shading
    shade.light='STUDIO'
    shade.studio_light='paint.sl'
    shade.color_type='SINGLE'
    shade.single_color=(.588,.737,.77)
    shade.show_cavity=True
    shade.cavity_type='BOTH'
    shade.cavity_ridge_factor=1.31
    shade.cavity_valley_factor=1.65
    shade.show_shadows=True
    shade.show_specular_highlight=True
    for ob in s.objects:
        if not ob.visible_camera or any(slot.material and slot.material.name=='Pressure • crystal'
                                         for slot in ob.material_slots):
            ob.hide_render=True
            # A render dependency graph evaluates animated visibility once
            # more. Hold these exclusions through that evaluation too.
            if ob.animation_data and ob.animation_data.action:
                ob.keyframe_insert(data_path='hide_render',frame=f)
    r.filepath=str(place/f'{f:06}.png')
    bpy.ops.render.render(write_still=True)
    (place/f'{f:06}.json').write_text(json.dumps(stats,indent=2),encoding='utf8')
    print('MODEL',take.name,f,stats['cast'],'objects',flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('takes',nargs='?',default='1-51,postal')
    o=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    place=ROOT/'work/plaster'
    place.mkdir(exist_ok=True,parents=True)
    for t in select(o.takes):
        photograph(t,place)
