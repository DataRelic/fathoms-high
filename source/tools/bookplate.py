"""Two-colour linework and spot colours for the engraved piano part."""
from math import cos,sin,pi
import re
from reportlab.graphics.shapes import Drawing,Group,Path,Ellipse,Polygon
from reportlab.graphics import renderSVG
from reportlab.lib.colors import HexColor

INK=HexColor('#172b3a')
LAPIS=HexColor('#165479')
SEA=HexColor('#2b8897')
SURF=HexColor('#acd7d1')
SNOW=HexColor('#fffbec')
GILT=HexColor('#bc7c24')
CORN=HexColor('#ffd56b')
BEAK=HexColor('#e76939')
BRICK=HexColor('#a33829')
BLUSH=HexColor('#edaa74')
SLATE=HexColor('#354d59')


class Stamp(Drawing):
    def __init__(self):
        super().__init__(124,106)
        g=Group()
        g.translate(0,106)
        g.scale(1,-1)
        self.add(g,name='colour')

    def dot(self,x,y,rx,ry=None,col=INK,line=None,w=1.):
        self.colour.add(Ellipse(x,y,rx,ry if ry else rx,
                            fillColor=col,strokeColor=line,strokeWidth=w))

    def line(self,fill,stroke,w,*points):
        p=Path(strokeWidth=w,strokeColor=stroke,fillColor=fill,
               strokeLineCap=1,strokeLineJoin=1)
        p.moveTo(*points[0])
        for t in points[1:]:
            if len(t)==6:
                p.curveTo(*t)
            elif len(t)==2:
                p.lineTo(*t)
            else:
                raise ValueError(t)
        if fill:
            p.closePath()
        self.colour.add(p)

    def star(self,x,y,r,colour=CORN):
        pts=[]
        for i in range(16):
            d=r*(1.,.247,.65,.247)[i%4]
            pts.extend([x+d*cos(i*pi/8),y+d*sin(i*pi/8)])
        self.colour.add(Polygon(pts,strokeColor=None,fillColor=colour))

    def svg(self,tag):
        raw=renderSVG.drawToString(self)
        text=re.sub(r'<(title|desc)>\.\.\.</\1>', '',raw[raw.index('<svg '):])
        return (text.replace('<svg ','<svg aria-hidden="true" ',1)
                    .replace('id="clip"','id="'+tag+'-clip"').replace('#clip)','#'+tag+'-clip)'))


def keeper():
    s=Stamp()
    # Perch, toe webs and a heavy coat.
    s.line(None,GILT,1.39,(15,99),(34,101,63,101,92,99))
    for x,y in [(63,96),(43,99)]:
        s.line(BEAK,INK,1.7,(x-6,y-10),(x-10,y-5,x-9,y-1,x-7,y),
               (x-5,y+1,x+11,y+1,x+14,y-1),(x+8,y-8,x+2,y-8,x-1,y-9))
        for dx in (0,5):
            s.line(None,BRICK,.98,(x+dx-1,y-5),(x+dx+3,y-.4))
    s.line(INK,INK,1.8,(31,46),(17,63,21,84,37,89),
           (63,96,79,83,74,60),(67,44))
    s.line(SNOW,INK,1.5,(53,59),(37,67,40,89,56,89),
           (72,89,77,75,71,62))
    s.line(INK,INK,1.9,(36,57),(23,55,6,82,9,86),
           (14,91,48,75,48,64))
    for i in range(4):
        s.line(None,SLATE,.94,(15+4*i,83-2*i),(18+4*i,77,23+4*i,72,25+4*i,68))
    s.dot(51,44,31,26,INK,INK,1.5)
    s.line(SNOW,INK,1.7,(45,30),(56,25,65,37,70,37),
           (73,36,76,34,79,38),(86,51,77,67,65,67),
           (38,68,28,44,45,30))
    s.dot(53,52,6,3,BLUSH)
    for x,y in ((50,51),(55,53),(52,54)):
        s.dot(x,y,.88,col=SNOW)
    s.dot(65,44.4,5.9,7,CORN,INK,1.48)
    s.dot(65.7,44.1,4.74,6,INK)
    s.dot(67.1,41.2,1.82,col=SNOW)
    s.dot(64.3,44.2,.69,col=SNOW)
    s.line(None,INK,1.69,(58,32.8),(61,31.6,65,32.4,67,35.1))
    # The black mouth stays open a hair between the two plates.
    s.line(INK,INK,1.6,(77,43),(89,39,99,45,104,52),(82,61),(74,55))
    s.line(BEAK,INK,1.82,(78,42),(87,34,99,41,105,51),(88,48,83,50,77,51))
    s.line(CORN,None,0,(78,42),(82,39,85,39,88,39),(85,41,84,46,84,49.2),(78,50))
    s.line(BRICK,INK,1.58,(78,53),(85,52,96,54,100,56),
           (89,64,81,64,78,53))
    s.dot(77,50,2.83,4.03,CORN,INK,1.55)
    # Stocking cap, raised rib, embroidery and a compass pin.
    s.line(BRICK,INK,1.83,(16,35),(15,13,43,4,59,9),
           (70,12,77,18,79,25),(42,25))
    for i in range(7):
        x=25+i*6
        s.line(None,BEAK,1.,(x,27-1.4*i),(x,19,x+3,14,x+9,11+(i-2)**2*.23))
    for i in range(8):
        s.dot(24+6.5*cos(pi*i/4),15+6.5*sin(pi*i/4),4.8,col=INK)
    s.dot(24,15,9.7,col=BRICK)
    for x,y in ((21,9),(19,12),(25,10),(26,14),(20,16)):
        s.line(None,BEAK,1.3,(x,y),(x-1,y+2))
    s.line(BRICK,INK,2.,(18,42),(9,39,12,30,17,27),
           (30,19,62,14,79,19),(86,21,85,30,80,32),
           (54,26,31,35,18,42))
    for i in range(18):
        u=i/17
        x=17+64*u
        y=31-20*u+11.5*u*u
        s.line(None,BEAK,1.18,(x-1.3,y-1.7),(x+.62,y+5))
    s.dot(68,24,7,7,GILT,INK,1.58)
    s.dot(68,24,5.73,col=INK)
    s.star(68,24,5.85)
    for x,y,z in [(107,38,3.7),(117,28,2.63),(111,17,1.49)]:
        s.dot(x,y,z,col=None,line=SEA,w=1.64)
    return s


def visitor():
    s=Stamp()
    s.line(LAPIS,INK,1.92,(40,44),(37,31,48,20,57,18),
           (56,25,54,31,62,38))
    s.line(SURF,INK,1.58,(37,68),(54,65,79,75,79,84),
           (71,90,49,83,37,68))
    # Fork and peduncle form one inked silhouette.
    s.line(LAPIS,INK,2.,(14,54),(31,23,61,26,83,44),
           (96,54,100,54,105,45),(93,39,95,26,101,19),
           (106,28,111,28,110,37),(114,28,120,27,122,27),
           (122,38,118,44,112,46),(106,74,73,90,42,83),
           (20,78,5,68,14,54))
    s.line(SEA,None,0,(14,57),(24,39,34,40,49,47),(72,53,81,73,111,47),
           (87,85,49,86,28,74),(15,67))
    s.line(SURF,None,0,(12.71,62.3),(43,57,49,83,88,73),
           (67,89,20,84,12.71,62.3))
    s.line(None,INK,1.96,(13,62),(22,67,36,64,41,59))
    s.dot(44.16,60,3.4,1.94,col=BLUSH)
    s.dot(34,52.3,3.7,4.39,col=INK)
    s.dot(35,50.5,1.63,col=SNOW)
    for i in range(2):
        s.line(None,SEA,1.,(19+4*i,69),(29+4*i,73,36+4*i,72,41+5*i,72))
    s.line(SEA,INK,1.87,(54,63),(52,71,60,90,82,93),
           (85,83,74,70,63,66))
    s.line(None,SURF,1.8,(59,71),(60,81,71,86,77,89))
    s.line(None,SEA,1.41,(47,34),(62,32,78,43,86,49))
    # The same four lights as in the film.
    chain=[(48,44),(63,51),(73,46),(84,56)]
    s.line(None,GILT,.95,*chain)
    for i,(x,y) in enumerate(chain):
        s.star(x,y,(5.73,4.3,3.2,6.1)[i],CORN)
        s.dot(x,y,1.07,col=SNOW)
    for x,y in ((42,37),(56,39),(59,54),(71,56),(77,50),(79,61),(86,60),(95,57)):
        s.dot(x,y,.87,col=SNOW)
    for x,y,r in ((12,43,2.75),(6,34,1.6),(22,30,4.63),(15,20,2.21),(29,11,1.4)):
        s.dot(x,y,r,col=None,line=SEA,w=1.55)
    return s
