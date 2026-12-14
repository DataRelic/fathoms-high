"""A directed school. Each goldfin has a place in a moving current and a measured
response to its neighbours. Solve in film time so motion is identical across cuts.
"""
from dataclasses import dataclass
from timing import Track, np
from shoal import School, unit, norm, coverage
from reels.airborne import DEEP, KEEL, FINCH
from mathutils import Euler


def curve(fn,ts):
    """Gather Hermite values on a two-dimensional set of shutter times."""
    values=np.asarray(ts)
    i=np.clip(np.searchsorted(fn.frames,values,side='right')-1,0,len(fn.frames)-2)
    t=np.asarray(fn.frames)
    dt=(t[i+1]-t[i])[...,None]
    u=np.clip((values-t[i])[...,None]/dt,0.,1.)
    return fn.y[i]+u*(fn.dy[i]*dt+u*((3.-2.*u)*(fn.y[i+1]-fn.y[i])
                                    +dt*((u-2.)*fn.dy[i]+(u-1.)*fn.dy[i+1])))


def corridor(a,b):
    """Soft exclusion surfaces for the two animals and the light station."""
    times=np.arange(a,b+1)
    mat=np.array([Euler(KEEL(f)).to_matrix() for f in times])
    n=len(times)
    stations=np.array([[1.48,0.,0.],[4.67,0.,0.],[9.134,0.,0.],[14.72,0.,-.25],
                       [20.48,0.,-.25],[25.51,0.,0.],[30.926,0.,0.],[35.827,0.,0.]])
    reach=np.array([2.417,4.883,5.973,6.117,6.114,5.716,4.427,3.534,1.427,5.72,4.8,2.919])
    body=curve(DEEP,times)[:,None,:]+stations@mat.transpose(0,2,1)
    young=curve(FINCH,times)[:,None,:]+np.array([.851,.037,-.03])
    tower=np.broadcast_to([[0.,0.,-.681],[0.,0.,-5.513],[0.,0.,5.23]],(n,3,3))
    return np.concatenate((body,young,tower),axis=1),reach


def obstacle_response(x,sizes,where,radii):
    delta=x[:,None,:]-where[None,:,:]
    dist=norm(delta)
    space=dist-radii[None,:,None]-sizes[:,None,None]*.518
    # The steering response starts before contact and is saturated at close range.
    return (unit(delta)*np.clip((1.46-space)/2.671,0.,1.)**2).sum(1)


@dataclass(frozen=True)
class Eddy:
    name:str
    center:Track
    # Spread, depth and roll of the school in the moving frame.
    envelope:Track
    seed:int
    population:int
    span:float
    size:float
    start:int

    def solve(self,end):
        first=self.start
        times=np.arange(first,end+1)
        rng=np.random.default_rng(self.seed)
        n=self.population
        scales=self.size*rng.uniform(.618,1.218,n)
        # Stagger birth order. Independent harmonic phases keep fins from marching in lockstep.
        delay=self.span*rng.beta(1.61,1.98,size=n)
        offset=rng.normal(size=(n,2))
        offset/=np.maximum(1.,np.linalg.norm(offset,axis=1)[:,None]*.481)
        offset*=.318+.253*np.sin(np.pi*delay[:,None]/self.span)
        phase=rng.uniform(0.,6.28,n)
        speed=rng.uniform(.236,.441,n)
        # A larger fish pilots each school. Leave it a clean opening for the close-up.
        delay[0]=0.
        offset[0]=0.
        scales[0]=self.size*1.31
        phase[0]=1.737
        rank=np.column_stack((delay*.627,offset*np.array((2.71,1.722))))
        rank_diff=rank[:,None,:]-rank[None,:,:]
        distances=np.sum(rank_diff**2,axis=-1)
        neighbours=np.argsort(distances,axis=1)[:,1:1+min(24,n-1)]
        ticks=times[:,None]-delay[None,:]
        lead=curve(self.center,ticks)
        course=unit(curve(self.center,ticks+.741)-curve(self.center,ticks-.741))
        cross=unit(np.cross((0.,0.,1.),course))
        sky=np.cross(course,cross)
        level=curve(self.envelope,ticks)
        spin=level[...,2]+.263*np.sin(phase+.028*ticks)
        s,c=np.sin(spin),np.cos(spin)
        x=offset[None,:,0]*level[...,0]+.169*np.sin(phase+.056*ticks)
        z=offset[None,:,1]*level[...,1]+.228*np.sin(phase+.069*ticks+.61)
        desire=lead+(c*x-s*z)[...,None]*cross+(s*x+c*z)[...,None]*sky
        v=np.gradient(desire,axis=0)
        where,radii=corridor(first,end)
        pos=desire[0].copy()
        velocity=v[0].copy()
        clearance=.563*(scales[:,None]+scales[neighbours])[:,:,None]
        history=[pos.copy()]
        for j in range(1,len(times)):
            # Predict one wingbeat ahead. Match headings on long waves, keep a clear
            # space around the pins at short range. Speed changes take several frames.
            horizon=pos+velocity*1.51
            diff=horizon[:,None,:]-horizon[neighbours]
            length=norm(diff)
            near=np.clip(1.-length/3.187,0.,1.)**2
            match=velocity[neighbours]-velocity[:,None,:]
            align=np.sum(near*match,axis=1)/np.maximum(1.,near.sum(1))
            separate=(unit(diff)*np.clip(1.18-length/clearance,0.,1.091)**1.64).sum(1)
            avoid=obstacle_response(horizon,scales,where[min(j+1,len(times)-1)],radii)
            acceleration=.19*(desire[j]-pos-velocity)+.453*(v[j]-velocity)
            acceleration+=.186*align+.386*separate+.479*avoid
            velocity+=acceleration/np.maximum(1.,norm(acceleration)/.152)
            pos=pos+velocity
            # Two passes of pairwise, momentum-preserving spacing constraints.
            for _ in range(2):
                d=pos[:,None,:]-pos[neighbours]
                depth=np.maximum(0.,clearance*.741-norm(d))
                pos+=.479*np.sum(unit(d)*depth,axis=1)
            history.append(pos.copy())
        positions=np.array(history)
        if not np.isfinite(positions).all():
            raise ValueError(self.name)
        # Average the heading across a pectoral stroke, preserving the instantaneous positions.
        forward=unit(np.gradient(positions,axis=0))
        padded=np.pad(forward,((2,2),(0,0),(0,0)),mode='edge')
        heading=unit(sum(padded[i:i+len(times)]*w for i,w in enumerate((.093,.241,.332,.241,.093))))
        acc=np.gradient(heading,axis=0)
        bank=np.clip(-6.33*np.sum(acc*cross,axis=-1)+.429*np.sin(.149*ticks+phase*.06)
                     +.164*np.sin(.068*ticks+phase),-1.207,1.207)
        return positions,scales,phase+speed*times[:,None],heading,bank

    def stage(self,rig,first,last,step=2,leader=None):
        if last<=self.start or first>=self.center.frames[-1]:
            return
        frames=coverage(max(first,self.start),last,step)
        points,size,phase,heading,bank=self.solve(last+5)
        indices=np.array(frames)-self.start
        part=slice(None) if leader is None else slice(1,None)
        rig.assemble(self.name,frames,points[indices,part],size[part],phase[indices,part],
                     heading[indices,part],bank[indices,part])
        if leader is not None:
            leader.assemble(self.name+' • fore',frames,points[indices,:1],size[:1],phase[indices,:1],
                            heading[indices,:1],bank[indices,:1])
        return {f:points[f-self.start,0] for f in range(frames[0],frames[-1]+1)}


# Gold threads strike the surface during the horn's answer. Lead with a small school,
# then a second moving contrariwise, like two hands on a piano.
BRIGHT=Eddy('A scale in E flat',Track(
    (3470,30.,-38.,-42.),(3534,19.,-27.,-32.),(3578,12.,-20.4,-16.),
    (3594,6.11,-17.15,-6.48),(3608,.438,-15.342,4.79),(3621,-6.04,-15.56,12.63),
    (3637,-13.28,-16.7,18.26),(3646,-18.612,-17.224,19.838),
    (3664,-29.728,-18.821,20.939),(3685,-41.116,-20.674,23.672),
    (3706,-54.93,-22.114,22.797),(3728,-69.725,-21.553,20.072),
    (3750,-82.931,-23.499,16.961),(3768,-94.384,-26.989,14.366),
    (3794,-118.476,-33.032,8.223),(3821,-141.418,-48.119,8.981),
    (3851,-147.87,-76.619,16.459),(3872,-140.33,-94.781,30.682),
    (3893,-122.187,-106.811,45.614),(3911,-96.324,-103.883,53.712),
    (3949,-54.924,-80.21,70.619),
    (4006,-13.248,-41.442,113.72),(4151,30.,32.,166.),free=True),
    Track((3517,2.46,1.273,-.387),(3608,3.016,.777,.76),(3644,2.233,.826,1.483),
          (3672,2.481,1.264,.069),(3701,3.686,1.12,-1.162),(3729,2.171,1.49,-2.139),
          (3769,4.311,1.873,-3.8),(3822,3.574,2.066,-4.232),(3873,3.274,1.47,-6.021),
          (3937,6.831,2.617,-7.323),(4047,10.13,4.42,-8.93)),
    1488,172,36.83,.69,3558)
