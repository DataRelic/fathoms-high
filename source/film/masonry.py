"""Batched and instanced solids. Material slots and local profiles remain editable."""
from atelier import *


class Pieces:
    """One native mesh per repeated piece of architecture. Material slots remain editable."""
    def __init__(self):
        self.verts=[]
        self.faces=[]
        self.palette=[]
        self.ids=[]
        self.smoothing=[]

    def insert(self,v,f,ma,smooth=False):
        k=len(self.verts)
        self.verts.extend(v)
        self.faces.extend([tuple(i+k for i in face) for face in f])
        if ma not in self.palette:
            self.palette.append(ma)
        self.ids.extend([self.palette.index(ma)]*len(f))
        self.smoothing.extend([smooth]*len(f))

    def block(self,loc,size,ma,angle=0):
        x,y,z=loc
        w,d,h=[s*.5 for s in size]
        c,s=cos(angle),sin(angle)
        corners=[(-w,-d),(w,-d),(w,d),(-w,d)]
        v=[(x+c*u-s*v,y+s*u+c*v,z+t) for t in (-h,h) for u,v in corners]
        self.insert(v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],ma)

    def profile(self,loc,rows,ma,n=14,axis='Z',smooth=False):
        x,y,z=loc
        v=[]
        for r,h in rows:
            for j in range(n):
                dx,dy,_=rpos(r,tau*j/n,0.)
                v.append((x+dx,y+dy,z+h) if axis=='Z' else (x+dx,y-h,z+dy))
        self.insert(v,quads(n,len(rows),caps=True),ma,smooth)

    def cylinder(self,pos,r,h,ma,n=12):
        self.profile(pos,[(r,-h*.5),(r,h*.5)],ma,n)

    def custom(self,section,y,width,ma):
        corners=list(section)
        n=len(corners)
        if sum(x*v-u*z for (x,z),(u,v) in zip(corners,corners[1:]+corners[:1]))>0:
            corners.reverse()
        self.insert([(x,y+d,z) for d in (-width*.5,width*.5) for x,z in corners],
                    quads(n,2,caps=True),ma)

    def bake(self,name,parent=None,loc=ZERO,bevel=0.,rot=ZERO):
        ob=mesh(name,self.verts,self.faces,self.palette,parent,loc,rot,False,
                material_indices=self.ids)
        ob.data.polygons.foreach_set('use_smooth',np.asarray(self.smoothing,dtype=bool))
        if bevel:
            edge_round(ob,bevel,2)
        return ob
