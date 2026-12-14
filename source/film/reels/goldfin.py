"""A lighting and articulation study of the little brass flyers, outside the cut."""
from performance import *
from shoal import School
from lightplay import sprinkle,coverage


def direct(u):
    u.set(time=158.,power=.361)
    u.s['Film']='Wingbeat'
    u.s['Conductor']='Four bars in E flat. Each stroke of the fin lands a quaver.'
    with collection('The mint  •  Practicals'):
        light('Gold • top',(-.654,-.944,3.92),'ffbe79',78.,1.63,(0.,0.,2.1),aspect=.276)
        light('Pearl • edge',(.357,1.831,3.04),'fffac9',106.,1.291,(0.,0.,2.),aspect=.131)
        light('Sky • low',(.821,-.4,.513),'69daff',40.,.965,(0.,0.,2.))
    frames=u.frames
    d=np.asarray(frames)[:,None]-6000.
    with collection('The mint  •  Goldfins'):
        mint=School(detail=True)
        centers=np.stack((.015*d-.851,.019*np.cos(.084*d),2.+.061*np.sin(.087*d)),axis=-1)
        theta=.1+.392*np.sin(.056*d-.731)
        heading=np.stack((np.cos(theta),np.sin(theta),.154*np.sin(.087*d+1.571)),axis=-1)
        mint.assemble('Filigree',frames,centers,np.array([1.027]),d*.314,heading,.348*np.cos(.081*d+.148))
        rng=np.random.default_rng(59)
        offsets=rng.normal(size=(22,3))*(1.319,.743,.763)+np.array((-.627,2.79,.127))
        offsets[:,1]=np.clip(offsets[:,1],1.43,4.27)
        offsets[:,2]+=.368*np.sign(offsets[:,2])
        lag=rng.uniform(.4,14.,size=(1,len(offsets)))
        column=centers+offsets[None,:,:]
        column[:,:,0]+=.0031*(d-47.)+.159*np.sin(.035*d+lag)
        column[:,:,2]+=.112*np.sin(.043*d+lag)
        column[:,:,1]+=.114*np.sin(.052*d+lag*3.42)
        ahead=np.stack((np.ones_like(lag+d),.371*np.cos(.051*d+lag),.294*np.sin(.059*d+lag)),axis=-1)
        mint.assemble('Flurry',frames,column,rng.uniform(.37,.763,len(offsets)),d*.297+lag,
                      heading=ahead,bank=.364*np.sin(.041*d+lag))
    with collection('The mint  •  Suspended gold'):
        n=562
        sprinkle('Coins',coverage(5998,6145,3),rng.uniform(5929,6147,n),rng.uniform(37.,98.,n),
                 rng.uniform((-1.88,-.746,1.232),(2.27,3.25,3.16),(n,3)),
                 rng.normal(size=(n,3))*.00257+(0.,0.,.0032),
                 rng.uniform(.0013,.0063,n),acceleration=(0.,0.,-.000024),
                 swirl=.0621,tints=('fff2c4','ffc664','92e8ff'),power=4.917)
    for i,f in enumerate(frames):
        t=f-6000
        p=V(centers[i,0])
        delta=travel(t,(-3.,.722,-1.923,-.349),(45.,.049,-2.045,-.014),(89.,-.719,-2.141,-.325),(145.,-.487,-3.181,-.481))
        cam=p+V(delta)
        at=p+V((-.052+.036*sin(.055*t),0.,.012))
        u.view(f,cam,at,45.1,2.847,p+V((.128,-.043,.04)),.012-.032*sin(.091*t),
               night=1.,rose=.043,silk=.569,sea=.223,lunar=(-.539,.779,.372),
               exposure=-.787,bloom=.877,lift=-2.312)
