"""Blender background diagnostic. Test the keeper's motion against the dial casing."""
import sys
from pathlib import Path
sys.path[:0]=[str(Path(__file__).resolve().parents[1]/'film'),str(Path(__file__).resolve().parents[1]),str(Path(__file__).resolve().parent)]
from unit import *
from instruments import crystal_depth,CRYSTAL_RADIUS
from swimmers import coords,BVHTree


def shell(ob):
    if ob.type!='MESH':
        return
    v=np.empty((len(ob.data.vertices),3),dtype=np.float32)
    ob.data.vertices.foreach_get('co',v.ravel())
    return v[::max(1,len(v)//1000)]


def instrument_clearance(x,y,z):
    """Signed lower bound to the shell, the sleeve, and the curved watch glass."""
    radius=np.hypot(x,z)
    def cylinder(rad,front,back):
        a=radius-rad
        b=np.maximum(-y-front,y-back)
        return np.hypot(np.maximum(a,0.),np.maximum(b,0.))+np.minimum(np.maximum(a,b),0.)
    rim=cylinder(.835,.288,.226)
    sleeve=cylinder(.675,.305,.161)
    # Vertical distance divided by the maximum surface gradient magnitude.
    top=(-y-crystal_depth(np.minimum(radius,CRYSTAL_RADIUS)))/np.hypot(1.,2.*.082/CRYSTAL_RADIUS)
    glass=np.maximum(np.maximum(radius-CRYSTAL_RADIUS,top),y)
    return np.minimum(np.minimum(rim,sleeve),glass)


def sweep(dial,near):
    """A conservative cylinder can flag the empty space between the curved
    seat and the rolled bezel. Check those poses against the finished meshes.
    """
    tests=0
    tight=(float('inf'),)
    s=scene()
    parts=[p for p in dial.children_recursive if p.type=='MESH']
    for tick,props in sorted(near.items()):
        s.frame_set(tick//4,subframe=tick%4*.25)
        dg=bpy.context.evaluated_depsgraph_get()
        for ob in props:
            vertices,faces=coords(ob,dg,True)
            low,high=vertices.min(0)-.06,vertices.max(0)+.06
            body=BVHTree.FromPolygons(vertices.tolist(),faces.tolist(),all_triangles=True)
            for other in parts:
                points,indices=coords(other,dg,True)
                if np.any((points.min(0)>high)|(points.max(0)<low)):
                    continue
                tests+=1
                metal=BVHTree.FromPolygons(points.tolist(),indices.tolist(),all_triangles=True)
                if body.overlap(metal):
                    raise ValueError(f'{ob.name} intersects {other.name} at {tick/4}')
                # Vertex to surface in both directions. This is a sample of
                # the gap. The test above uses all triangle intersections.
                for pts,tree in ((vertices,metal),(points,body)):
                    gap=min((d for p in pts if (d:=tree.find_nearest(V(p),.06)[-1]) is not None),default=.06)
                    tight=min(tight,(gap,tick/4,ob.name,other.name))
    if near:
        print('MESH',len(near),'poses',tests,'pairs, closest sample',tight,flush=True)


def report(first=0,last=6000,step=1):
    groups={}
    for obj in bpy.data.objects['Pip • mark'].children_recursive:
        group=obj.name.split(' • ')[0]
        if group not in ('Bill','Cap','Pip','Eyes','Eye','Wing','Foot'):
            continue
        v=shell(obj)
        if v is not None and len(v):
            groups[obj]=v
    dial=bpy.data.objects['Engine • regulator']
    print('frame  clearance  part')
    closest={}
    near={}
    value=None
    for f in range(max(first,scene().frame_start),min(last,scene().frame_end+1),step):
        scene().frame_set(f)
        inverse=dial.matrix_world.inverted()
        dist=1000.
        who=''
        for obj,v in groups.items():
            M=np.asarray(inverse@obj.matrix_world)
            x,y,z=(v@M[:3,:3].T+M[:3,3]).T
            d=instrument_clearance(x,y,z)
            m=np.min(d)
            if m<.02:
                for tick in range(4*f-4,4*f+5):
                    if 4*scene().frame_start<=tick<=4*scene().frame_end:
                        near.setdefault(tick,set()).add(obj)
            group=obj.name.split(' • ')[0]
            if m<closest.get(group,[1000.])[0]:
                closest[group]=[m,f,obj.name]
            if m<dist:
                dist=m
                who=obj.name
        if f%5==0 or dist<.01 and (value is None or abs(value-dist)>.04):
            print('%5d  %7.4f   %s'%(f,dist,who))
            value=dist
    print('WORST')
    for m,f,obj in closest.values():
        print('%5d  %7.4f   %s'%(f,m,obj))
    sweep(dial,near)


if __name__=='__main__':
    for shot in select(sys.argv[sys.argv.index('--')+1]):
        print(shot.name)
        bpy.ops.wm.open_mainfile(filepath=str(ROOT/'scenes'/(shot.name+'.blend')),load_ui=False,use_scripts=False)
        report()
