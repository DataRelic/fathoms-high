"""Shared lighting, EXR plates, and matching Cycles camera records."""
from pathlib import Path
import sys
import json
from math import radians
import bpy
from craft import *
sys.path.insert(0,str(ROOT/'source'))
from atmosphere import mood, light_directions
from tide import FPS,frame

DEPTH=480.


def world(t, power=.54, lights=True):
    w = scene().world
    w.use_nodes = True
    tree = w.node_tree
    sky=node(tree,'TexEnvironment',-585,435,'Incident radiance')
    paths=list((ROOT/'assets/light').glob('dome_*.exr'))
    path=min(paths,key=lambda p:abs(int(p.stem.split('_')[1])-t))
    sky.image = bpy.data.images.load(str(path),check_existing=True)
    sky.image.pack()
    b=tree.nodes['Background']
    tree.links.new(sky.outputs['Color'],b.inputs[0])
    b.inputs['Strength'].default_value=power
    w.cycles.sampling_method='AUTOMATIC'
    s=scene()
    w.mist_settings.start=0.
    w.mist_settings.depth=DEPTH
    w.mist_settings.falloff='LINEAR'
    if lights:
        sun,moon=light_directions(t)
        props=mood(t)
        night,rose=props['night'],props['rose']
        light('West • apricot',(sun[0]-.28,sun[1],.438),'ffb65f',2.79*(1.-night)+rose*1.43,
              .102,ZERO,'SUN')
        light('East • blue rim',(moon[0],moon[1],.561),'96d8ff',.52+night*1.81,
              .13,ZERO,'SUN')
        light('Zenith • cold',(-.48,-.82,.963),'74b4ff',.42+.3*night,
              .57,ZERO,'SUN')


def portrait(at,level=1.,warm=1.,cool=1.):
    v=V(at)
    light('Port • lamp',v+V((-2.55,-2.7,2.8)),'ffba71',337*level*warm,2.68,v)
    light('North • fill',v+V((2.5,-1.8,2.4)),'78c2ff',129*level*cool,3.56,v)
    light('Edge • gilt',v+V((-1.95,2.52,2.35)),'ff962e',372*level*warm,1.79,v)
    light('Edge • ice',v+V((2.34,2.8,2.25)),'62dfff',396*level*cool,2.46,v)


def film_settings(*args,**kw):
    s = configure(*args,**kw)
    r=s.render
    r.film_transparent=True
    r.image_settings.media_type='MULTI_LAYER_IMAGE'
    r.image_settings.color_mode='RGBA'
    r.image_settings.color_depth='16'
    r.image_settings.exr_codec='PIZ'
    s.view_layers[0].name='Stage'
    s.view_layers[0].use_pass_mist=True
    return s


def lens_axes():
    c=scene().camera
    m=c.matrix_world.to_3x3().normalized()
    return dict(eye=list(c.matrix_world.translation),forward=list(m@V((0,0,-1))),
                rightward=list(m@V((1,0,0))),upward=list(m@V((0,1,0))),
                span=c.data.sensor_width/c.data.lens)


def shutter(f):
    """Sample the native camera at both ends of the Cycles shutter, then set the exposure."""
    s=scene()
    width=s.render.motion_blur_shutter if s.render.use_motion_blur else 0.
    record=None
    if width>0.:
        opening=f-width*.5
        closing=f+width*.5
        s.frame_set(int(np.floor(opening)),subframe=opening%1.)
        early=lens_axes()
        s.frame_set(int(np.floor(closing)),subframe=closing%1.)
        record=dict(width=width,early=early,late=lens_axes())
    s.frame_set(f)
    return record


def camera_record(t,extra=None):
    c=scene().camera
    r=c.data
    meta={
        't':t,
        'camera':lens_axes(),
        'focus':r.dof.focus_distance,'lens':r.lens,'sensor':r.sensor_width,
        'fstop':r.dof.aperture_fstop if r.dof.use_dof else 0.,
        'ratio':r.dof.aperture_ratio,'depth':scene().world.mist_settings.depth
    }
    if extra:
        meta.update(extra)
    return meta


def render_plate(path,t,extra=None):
    bpy.context.view_layer.update()
    path=Path(path)
    path.parent.mkdir(exist_ok=True,parents=True)
    settings=scene().render
    settings.filepath=str(path.with_suffix('.exr'))
    bpy.ops.render.render(write_still=True)
    path.with_suffix('.json').write_text(json.dumps(camera_record(t,extra)))


def separate_foil():
    """Sample first-surface radiance and coverage for the inlay.

    These are opaque solids, often smaller than a pixel. Their light must
    traverse the air in front of them even where a second, deeper surface
    contributes to the same pixel. Leave the beauty and reflections intact.
    """
    foils=[m for m in bpy.data.materials if m.get('Illuminated inlay')]
    if not foils:
        return
    layer=scene().view_layers['Stage']
    foil=layer.aovs.add()
    foil.name='Foil'
    foil.type='COLOR'
    reach=layer.aovs.add()
    reach.name='FoilDistance'
    reach.type='VALUE'
    for m in foils:
        nt=m.node_tree
        lamp=nt.nodes['Light']
        out=node(nt,'OutputAOV',384,35,'Cast light')
        out.aov_name=foil.name
        flux=node(nt,'VectorMath',128,-27,'Reflected colour')
        flux.operation='SCALE'
        flux.inputs[0].default_value=lamp.inputs['Color'].default_value[:3]
        nt.links.new(lamp.inputs['Strength'].links[0].from_socket,flux.inputs['Scale'])
        nt.links.new(flux.outputs[0],out.inputs['Color'])
        cam=node(nt,'CameraData',127,-301,'Lens')
        dist=node(nt,'OutputAOV',388,-329,'Surface distance')
        dist.aov_name=reach.name
        nt.links.new(cam.outputs['View Distance'],dist.inputs['Value'])
    print('FOIL',len(foils),'castings',flush=True)


def separate_filaments():
    """Expose the unassociated radiance of music in a custom AOV, before atmospheric extinction.
    The film lies over the opaque scene, so its light cannot inherit the town's depth.
    The normal shader in the saved scene includes these filaments and all their reflections.
    """
    glass=[m for m in bpy.data.materials if m.get('Thin glass')]
    if glass:
        # The air ends on the first soap film or watch crystal. Reflections can
        # stochastically return the far wall in Mist even over an opaque backing.
        layer=scene().view_layers['Stage'].aovs.add()
        layer.name='ThinGlass'
        layer.type='COLOR'
        for m in glass:
            nt=m.node_tree
            cam=node(nt,'CameraData',-176,956,'Lens')
            out=node(nt,'OutputAOV',133,945,'Surface distance')
            out.aov_name=layer.name
            nt.links.new(cam.outputs['View Distance'],out.inputs['Color'])
    mats=[m for m in bpy.data.materials if m.get('Filament')]
    if not mats:
        return
    paths=scene().cycles.samples
    minimum=scene().get('Filament samples',72) if paths>=350 else 48
    scene().cycles.adaptive_min_samples=min(minimum,paths)
    layer=scene().view_layers['Stage']
    light_pass=layer.aovs.add()
    light_pass.name='Music'
    light_pass.type='COLOR'
    depth_pass=layer.aovs.add()
    depth_pass.name='MusicDistance'
    depth_pass.type='VALUE'
    for m in mats:
        nt=m.node_tree
        power=nt.nodes['Brightness'].outputs[0]
        tint=nt.nodes['Light'].inputs['Color'].default_value
        flux=node(nt,'VectorMath',-56,761,'Flux')
        flux.operation='SCALE'
        flux.inputs[0].default_value=tint[:3]
        nt.links.new(power,flux.inputs['Scale'])
        out=node(nt,'OutputAOV',218,731,'Music on air')
        out.aov_name='Music'
        nt.links.new(flux.outputs[0],out.inputs['Color'])
        view=node(nt,'CameraData',-38,994,'Lens')
        distance=node(nt,'OutputAOV',218,991,'Light distance')
        distance.aov_name='MusicDistance'
        nt.links.new(view.outputs['View Distance'],distance.inputs['Value'])
        split=node(nt,'MixShader',425,313,'Camera split')
        path=node(nt,'LightPath',162,-68,'Path')
        nt.links.new(path.outputs['Is Camera Ray'],split.inputs[0])
        nt.links.new(nt.nodes['Photons'].outputs[0],split.inputs[1])
        nt.links.new(nt.nodes['Clear'].outputs[0],split.inputs[2])
        nt.links.new(split.outputs[0],nt.nodes['Material Output'].inputs[0])
    print('MUSIC',len(mats),'types of light',flush=True)
