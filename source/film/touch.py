"""Contact on the bill and on the turning rostrum. Local X is along Purl's spine."""
import numpy as np
from mathutils.bvhtree import BVHTree
from craft import V,Euler
from movement import pulse,act


def nuzzle(w,f,k,free,angles):
    if f<2820 or f>3063:
        return free
    hold=pulse(f,2825.,2835.4,2861.4,2879.)+pulse(f,2956.,2967.7,3040.,3061.)
    load=act(f,(2833.,0.),(2838.,.81),(2844.,.626),(2855.,.593),(2862.,.31),
               (2866.,0.),(2965.,0.),(2972.,.779),(2979.,.534),(2994.,.589),
               (3017.,.417),(3028.,.496),(3033.,.735),(3038.,.491),(3046.,0.))
    w.press(f,load)
    # Centre of the spoon-shaped bill to the tangent of the closed tip.
    # The soft nose flattens by up to 14 mm in its own frame.
    offset=V((.00643-.0138*load,0.,-.022))
    orientation=Euler(angles).to_quaternion()
    resting=k.nose+orientation@(offset*.954)
    delta=orientation.inverted()@(free-resting)
    # Approach along the convex nose, outside its contact plane. The clearance
    # for the raised stripe goes to zero at rest. The blend is tangent there.
    margin=.157*(delta.y**2+delta.z**2)**.5
    delta.x=max(delta.x,margin)
    return resting+orientation@(delta*(1.-hold))


def vertices(points):
    xyz=np.empty((len(points),3),np.float32)
    points.foreach_get('co',xyz.ravel())
    return xyz


class Rostrum:
    """Glide on the triangulated cheek. Its first bone stays in the rest pose.
    Slide only along the adult's longitudinal axis so the animator still owns
    the two tangential directions, pressure and the timing of the approach.
    All calculations here are in model units until the last step.
    """
    def __init__(self,adult,calf):
        mesh=adult.hull.data
        xyz=vertices(mesh.vertices)
        triangles=np.empty((len(mesh.loop_triangles),3),np.int32)
        mesh.loop_triangles.foreach_get('vertices',triangles.ravel())
        faces=triangles[np.all(xyz[triangles,0]<.28,axis=1)]
        self.cheek=BVHTree.FromPolygons(xyz.tolist(),faces.tolist(),all_triangles=True)
        body,seam=calf.cushion
        tip=vertices(body.relative_key.data)
        forward=tip[:,0]<.163
        self.rest=np.vstack((tip[forward],vertices(seam.relative_key.data)))
        self.shift=np.vstack((vertices(body.data)[forward],vertices(seam.data)))-self.rest
        self.radius=np.zeros(len(self.rest))
        curve=calf.lip.data
        self.radius[forward.sum():]=[p.radius*curve.bevel_depth for p in curve.splines[0].points]

    def seat(self,frame,free,angles,size,load):
        local=frame.inverted()
        scale=frame.to_scale().x
        linear=np.array(local.to_3x3()@Euler(angles).to_matrix())*size
        points=(self.rest+load*self.shift)@linear.T+np.array(local@free)
        axis=V((1.,0.,0.))
        limit=1.
        for (x,y,z),radius in zip(points,self.radius):
            p,n,_,_=self.cheek.ray_cast(V((-.05,y,z)),axis,.35)
            if p is None:
                raise ValueError('Lost the cheek surface')
            # A bevelled ink stroke is slightly proud of the soft glaze.
            bound=p.x-x-radius*size/(scale*abs(n.x))
            if bound<limit:
                limit=bound
                self.hit=p
        return free+frame.to_quaternion()@V((scale*limit-.00053,0.,0.))
