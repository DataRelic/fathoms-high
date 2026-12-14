"""Small modelling vocabulary for the miniature sets. Dimensions are in studio metres.
Object coordinates are local to the supplied parent. The stage is Z up, audience at -Y.
"""
from contextlib import contextmanager
from math import cos, sin, radians, pi, tau, sqrt, atan2
from pathlib import Path
import bpy
from mathutils import Vector, Quaternion, Euler
import numpy as np
from blender_install import GPU

ROOT = Path(__file__).resolve().parents[2]
V = Vector
D = pi / 180
ZERO = (0, 0, 0)
ONE = (1, 1, 1)
_bucket = None


def scene():
    return bpy.context.scene


def samples_for(c,samples):
    c.samples = samples
    c.use_adaptive_sampling = samples > 12
    c.adaptive_min_samples = 32 if samples>=350 else 8
    c.adaptive_threshold = .018 if samples<98 else .013 if samples<350 else .008


def configure(samples=32, percent=100, blur=.38, denoise=True, exr=True):
    s = scene()
    r = s.render
    r.engine = 'CYCLES'
    r.resolution_x, r.resolution_y, r.resolution_percentage = 1232, 560, percent
    r.fps = 24
    r.fps_base = 1.0
    r.use_persistent_data = True
    r.use_motion_blur = bool(blur)
    r.motion_blur_shutter = blur
    r.hair_type = 'STRIP'
    c = s.cycles
    c.device = 'GPU'
    samples_for(c,samples)
    c.use_denoising = denoise
    c.denoiser = 'OPENIMAGEDENOISE'
    c.denoising_use_gpu = True
    c.denoising_prefilter = 'ACCURATE'
    c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    c.use_animated_seed = False
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces = 5, 2, 3
    c.volume_bounces, c.transmission_bounces, c.transparent_max_bounces = 1, 4, 12
    c.caustics_reflective = c.caustics_refractive = False
    c.blur_glossy = .65
    c.sample_clamp_indirect = 5
    c.filter_width = 1.45
    s.view_settings.view_transform = 'AgX'
    s.view_settings.look = 'AgX - Medium High Contrast'
    r.image_settings.file_format = 'OPEN_EXR' if exr else 'PNG'
    r.image_settings.color_mode = 'RGB'
    r.image_settings.color_depth = '16' if exr else '8'
    if exr:
        r.image_settings.exr_codec = 'PIZ'
    else:
        r.image_settings.compression = 12
    return s


def optix():
    p = bpy.context.preferences.addons['cycles'].preferences
    p.compute_device_type = 'OPTIX'
    p.refresh_devices()
    for dev in p.devices:
        dev.use = dev.type == 'OPTIX' and GPU in dev.name.casefold()
    if not any(dev.use for dev in p.devices):
        raise RuntimeError("No matching OptiX device. Check the GPU settings and FATHOMS_GPU.")
    scene().cycles.device = 'GPU'


def reset():
    global _bucket
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    _bucket = scene().collection
    scene().world = bpy.data.worlds.new('Horizon')
    scene().world.use_nodes = True


@contextmanager
def collection(name, linked=True):
    global _bucket
    old = _bucket
    c = bpy.data.collections.new(name)
    if linked:
        old.children.link(c)
    _bucket = c
    try:
        yield c
    finally:
        _bucket = old


def new(name, data=None, loc=ZERO, parent=None, rot=ZERO, scale=ONE):
    ob = bpy.data.objects.new(name, data)
    _bucket.objects.link(ob)
    if parent is not None:
        ob.parent = parent
    ob.location = loc
    if isinstance(rot, Quaternion):
        ob.rotation_mode = 'QUATERNION'
        ob.rotation_quaternion = rot
    else:
        ob.rotation_euler = rot
    ob.scale = scale if hasattr(scale, '__len__') else (scale,)*3
    if data is None:
        ob.empty_display_size = .12
    return ob


def pivot(name, loc=ZERO, parent=None, rot=ZERO, scale=ONE):
    return new(name, None, loc, parent, rot, scale)


def instance(name, group, loc=ZERO, parent=None, rot=ZERO, scale=ONE):
    ob = pivot(name, loc, parent, rot, scale)
    ob.instance_type = 'COLLECTION'
    ob.instance_collection = group
    return ob


def color(c):
    """Hex swatch to scene-linear, or linear triple unchanged."""
    if isinstance(c, str):
        v = bytes.fromhex(c.lstrip('#'))
        return tuple(x/3294.6 if x <= 10 else ((x/255+.055)/1.055)**2.4 for x in v)
    return tuple(c[:3])


def rgba(c):
    return (*color(c), 1.)


def node(nt, kind, x=0, y=0, name=None, **values):
    n = nt.nodes.new('ShaderNode'+kind)
    n.location = x, y
    if name:
        n.label = n.name = name
    for k, v in values.items():
        n.inputs[k.replace('_', ' ')].default_value = v
    return n


def ramp(nt, source, stops, x=-400, y=0, mode='EASE', name=None):
    r = node(nt, 'ValToRGB', x, y, name)
    r.color_ramp.interpolation = mode
    els = r.color_ramp.elements
    els.remove(els[1])
    for i, (p, c) in enumerate(stops):
        e = els.new(p) if i else els[0]
        e.position, e.color = p, rgba(c)
    nt.links.new(source, r.inputs[0])
    return r.outputs[0]


def material(name, col, rough=.46, metal=0., coat=0., sheen=0., emit=0., tint=None,
             grain=None, spec=.45, sub=0., transmission=0.):
    """Grain = (noise scale, bump distance, contrast[, second swatch])."""
    existing = bpy.data.materials.get(name)
    if existing:
        return existing
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.diffuse_color = rgba(col)
    nt = mat.node_tree
    p = nt.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = rgba(col)
    for k, v in [('Roughness', rough), ('Metallic', metal), ('Coat Weight', coat),
                 ('Sheen Weight', sheen), ('Specular IOR Level', spec),
                 ('Subsurface Weight', sub), ('Transmission Weight', transmission)]:
        p.inputs[k].default_value = v
    if sub:
        p.inputs['Subsurface Scale'].default_value = .028
    if emit:
        p.inputs['Emission Color'].default_value = rgba(tint or col)
        p.inputs['Emission Strength'].default_value = emit
    if grain:
        scale, depth, contrast = grain[:3]
        n = node(nt, 'TexNoise', -825, 215, 'Surface', Scale=scale, Detail=3., Roughness=.66)
        if contrast:
            lo, hi = [tuple(v*(1.+k*contrast) for v in color(col)) for k in (-1,1)]
            if len(grain)>3:
                lo, hi = col, grain[3]
            out = ramp(nt, n.outputs[0], [(.24,lo), (.76,hi)], -470, 295)
            nt.links.new(out, p.inputs['Base Color'])
        if depth:
            b = node(nt, 'Bump', -400, -60, Strength=.58, Distance=depth)
            nt.links.new(n.outputs[0], b.inputs['Height'])
            nt.links.new(b.outputs[0], p.inputs['Normal'])
    return mat


def emissive(name, col, intensity=1.):
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.remove(nt.nodes['Principled BSDF'])
    em = node(nt, 'Emission', -110, 300, 'Light', Color=rgba(col), Strength=intensity)
    nt.links.new(em.outputs[0], nt.nodes['Material Output'].inputs[0])
    mat.diffuse_color = rgba(col)
    mat.cycles.emission_sampling = 'NONE'
    return mat


def mesh(name, vertices, faces, mat, parent=None, loc=ZERO, rot=ZERO, smooth=True,
         bevel=0., subdiv=0, material_indices=None):
    data = bpy.data.meshes.new(name)
    data.from_pydata(vertices, [], faces)
    data.update()
    if mat:
        for m in (mat if isinstance(mat, (list,tuple)) else (mat,)):
            data.materials.append(m)
    if material_indices is not None:
        data.polygons.foreach_set('material_index', np.asarray(material_indices, dtype=np.int32))
    if smooth:
        data.polygons.foreach_set('use_smooth', np.ones(len(data.polygons), dtype=bool))
    ob = new(name, data, loc, parent, rot)
    if bevel:
        edge_round(ob, bevel)
    if subdiv:
        mod = ob.modifiers.new('Soft silhouette','SUBSURF')
        mod.levels = mod.render_levels = subdiv
    return ob


def edge_round(ob, size, segments=3):
    m = ob.modifiers.new('Roundover','BEVEL')
    m.width, m.segments = size, segments
    m.harden_normals = True
    n = ob.modifiers.new('Face normals', 'WEIGHTED_NORMAL')
    n.keep_sharp = True
    return ob


def box(name, pos, dims, mat, parent=None, bevel=0., rot=ZERO):
    a,b,c = (v*.5 for v in dims)
    return mesh(name, [(-a,-b,-c), (a,-b,-c), (a,b,-c), (-a,b,-c),
                       (-a,-b,c), (a,-b,c), (a,b,c), (-a,b,c)],
                [(3,2,1,0), (4,5,6,7), (0,1,5,4), (1,2,6,5), (2,3,7,6), (3,0,4,7)],
                mat, parent, pos, rot, False, bevel)


def quads(n, m, cyclic=True, caps=False, flip=False, loop=False):
    """n points per ring, m rings."""
    f = []
    for i in range(m if loop else m-1):
        a, b = i*n, ((i+1)%m)*n
        for j in range(n if cyclic else n-1):
            k = (j+1)%n
            f.append((a+j,a+k,b+k,b+j))
    if caps:
        f.extend([tuple(reversed(range(n))), tuple(range((m-1)*n,m*n))])
    return [tuple(reversed(q)) for q in f] if flip else f


def lathe(name, profile, mat, parent=None, loc=ZERO, rot=ZERO, n=64, caps=True, loop=False,
          rings=None, **kw):
    """Ascending (radius, height) pairs, optionally (radius, height, y radius, dx, dy)."""
    v = []
    for row in profile:
        r,z,ry,dx,dy = row if len(row)==5 else (row[0],row[1],row[0],0,0)
        v.extend((dx+r*cos(j*tau/n),dy+ry*sin(j*tau/n),z) for j in range(n))
    faces = quads(n, len(profile), caps=caps, loop=loop)
    mi = None
    if rings is not None:
        mi = [k for k in rings for _ in range(n)]
        if caps:
            mi += [rings[0], rings[-1]]
    return mesh(name, v, faces, mat, parent, loc, rot, material_indices=mi, **kw)


def cylinder(name, pos, r, h, mat, parent=None, bevel=0., rot=ZERO, n=48):
    return lathe(name, [(r,-h*.5),(r,h*.5)],mat,parent,pos,rot,n,bevel=bevel,smooth=bool(bevel))


def bar(name, a, b, r, mat, parent=None, bevel=0., n=20):
    delta = V(b)-V(a)
    return cylinder(name, (V(a)+V(b))*.5, r, delta.length, mat, parent, bevel,
                    delta.to_track_quat('Z','Y'), n)


def torus(name, pos, major, minor, mat, parent=None, rot=ZERO, n=64, sides=10):
    profile = [(major+minor*cos(tau*j/sides),minor*sin(tau*j/sides)) for j in range(sides)]
    return lathe(name, profile, mat, parent, pos, rot, n, False, True)


def ball(name, pos, radii, mat, parent=None, rot=ZERO, n=36, m=None):
    m = m or n//2
    if not hasattr(radii,'__len__'):
        radii = (radii,)*3
    a,b,c = radii
    profile = [(a*cos(t),c*sin(t),b*cos(t),0,0)
               for t in np.linspace(-pi*.5+.001,pi*.5-.001,m+1)]
    return lathe(name,profile,mat,parent,pos,rot,n)


def strokes(name, paths, width, mat, parent=None, smooth=False, closed=False, sides=2, res=6,
            loc=ZERO, rot=ZERO):
    """Multiple lines share a curve datablock. Optional fourth component is radius factor."""
    data = bpy.data.curves.new(name,'CURVE')
    data.dimensions = '3D'
    data.resolution_u = res
    data.bevel_depth = width
    data.bevel_resolution = sides
    data.use_fill_caps = not closed
    if mat is not None:
        data.materials.append(mat)
    for line in paths:
        spline = data.splines.new('BEZIER' if smooth else 'POLY')
        spline.use_cyclic_u = closed
        if smooth:
            spline.bezier_points.add(len(line)-1)
            for pt, co in zip(spline.bezier_points,line):
                pt.co = co[:3]
                pt.handle_left_type = pt.handle_right_type = 'AUTO'
                if len(co)>3:
                    pt.radius = co[3]
        else:
            spline.points.add(len(line)-1)
            points = np.asarray(line,dtype=np.float32)
            coords = np.ones((len(line),4),dtype=np.float32)
            coords[:,:3] = points[:,:3]
            spline.points.foreach_set('co',coords.ravel())
            if points.shape[1]>3:
                spline.points.foreach_set('radius',points[:,3].copy())
    return new(name, data, loc, parent, rot)


def line(name, path, width, mat, parent=None, **kw):
    return strokes(name,[path],width,mat,parent,**kw)


def fibers(name, coords, radii, mat, parent=None):
    """Native editable Blender hair curves, one (strands x knots x 3) array."""
    coords = np.array(coords,dtype=np.float32)
    n, m = coords.shape[:2]
    data = bpy.data.hair_curves.new(name)
    data.add_curves([m]*n)
    data.position_data.foreach_set('vector',coords.ravel())
    attr = data.attributes.new('radius','FLOAT','POINT')
    attr.data.foreach_set('value',np.asarray(np.broadcast_to(radii,(n,m)),dtype=np.float32).ravel())
    data.materials.append(mat)
    ob = new(name,data,parent=parent)
    ob.visible_diffuse = ob.visible_glossy = False
    return ob


def aim(ob, at, roll=0.):
    q = (V(at)-ob.location).to_track_quat('-Z','Y')
    if roll:
        q = q @ Quaternion((0,0,1), roll)
    if ob.rotation_mode == 'QUATERNION':
        if q.dot(ob.rotation_quaternion)<0:
            q.negate()
        ob.rotation_quaternion = q
    else:
        ob.rotation_euler = q.to_euler('XYZ', ob.rotation_euler)


def camera(pos, at, lens=50., stop=2.4, focus=None, roll=0., name='Scope'):
    data = bpy.data.cameras.new(name)
    data.sensor_width = 36
    data.sensor_fit = 'HORIZONTAL'
    data.lens, data.clip_start, data.clip_end = lens, .012, 3500
    data.dof.use_dof = bool(stop)
    data.dof.aperture_fstop = stop or 8
    data.dof.aperture_blades = 9
    data.dof.aperture_ratio = 1.18
    cam = new(name,data,pos)
    cam.rotation_mode = 'QUATERNION'
    aim(cam,at,roll)
    data.dof.focus_distance = (V(focus if focus is not None else at)-V(pos)).length
    data.passepartout_alpha = 1.
    scene().camera = cam
    return cam


def light(name, pos, col, power, size, at=None, kind='AREA', parent=None, aspect=1.):
    data = bpy.data.lights.new(name, kind)
    data.color, data.energy = color(col), power
    ob = new(name,data,pos,parent)
    if kind=='AREA':
        data.shape = 'DISK' if aspect==1 else 'RECTANGLE'
        data.size = size
        if aspect!=1:
            data.size_y = size*aspect
    elif kind=='SUN':
        data.angle = size
    else:
        data.shadow_soft_size = size
    if at is not None:
        aim(ob,at)
    return ob


def key(owner, frame, **channels):
    for prop, value in channels.items():
        setattr(owner, prop, value)
        owner.keyframe_insert(data_path=prop, frame=frame)
