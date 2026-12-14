"""Printed from the same hand as the end title. The envelope, its concertina
wings and the ticket are separately articulated, including the hinge of the seal.
Envelope coordinates are in paper widths. -Z leads in flight, -Y bears the seal.
"""
from atelier import *
from lettering import letters,credit,ACCENT,X0,X1,SLANT
from movement import smooth


WIDTH=.141
HALF=.318
SLATS=10
PITCH=.089


def stock():
    m=palette()
    m.vellum=material('Mail • vellum','ffe5b4',.586,.019,.071,
                       grain=(179.,.00048,.063,'ecd7ad'),sub=.041)
    m.face=material('Mail • card','ffefc2',.591,grain=(232,.00033,.087),sub=.018)
    m.blue_ink=material('Mail • Prussian blue','13425c',.612,.062,grain=(98,.00012,.027))
    m.red_ink=material('Mail • letterpress','b22924',.581,.072,grain=(82,.00013,.042))
    m.print=material('Mail • foil','c9852e',.287,.697,.311,grain=(118,.00021,.117,'fac254'))
    m.tint=material('Mail • guilloche','e7bd79',.521,.231,.13,grain=(120,.00016,.054))
    m.wax=material('Mail • sealing wax','bd2013',.389,.123,.402,
                     grain=(32,.0017,.22,'ff3821'),sub=.039)
    m.fold=material('Mail • fold','eda967',.594,.14,.077,grain=(172,.00026,.094))
    for name,code,emission in [('sun','fff3d2',.174),('sunset','ffca85',.112)]:
        setattr(m,name,material('Mail • '+name,code,.582,.064,.104,
                                grain=(117,.00042,.086),sub=.043,emit=emission))
    return m


def cut(name,path,y,thickness,ma,parent,rounding=.00073):
    return extrusion('Mail • '+name,path,thickness,ma,parent,(0,y,0),(pi/2.,0,0),rounding)


def postage(root,m):
    """Bevelled envelope, underfolds, slanted air-mail rule and a hinged top leaf."""
    box('Mail • back',(0.,.021,0.),(1.,.008,.636),m.vellum,root,.003)
    for s in (-1.,1.):
        box('Mail • gusset',(s*.496,0.,0.),(.008,.043,.632),m.vellum,root,.003)
        cut('side fold',[(s*.499,.313),(s*.499,-.318),(-s*.055,-.047)],-.019,.006,m.vellum,root)
        for j in range(8):
            z=-.302+j*.075
            path=[(s*.493,z),(s*.471,z+.012),(s*.471,z+.064),(s*.493,z+.052)]
            cut('border',path,-.0227,.0012,m.blue_ink if j%2 else m.red_ink,root,.00028)
    cut('bottom fold',[(-.5,-.317),(.5,-.317),(.464,-.266),(.043,.098),
        (-.043,.098),(-.465,-.265)],-.026,.006,m.face,root)
    for i in range(14):
        x=-.482+i*.069
        cut('border',[(x,-.311),(x+.046,-.311),(x+.059,-.289),(x+.013,-.289)],
            -.0294,.0012,m.blue_ink if i%2 else m.red_ink,root,.00032)
    # Letterpress on the reverse catches the sun when banking.
    line('Mail • reverse frame',[(-.452,.026,-.275),(.452,.026,-.275),(.452,.026,.275),
         (-.452,.026,.275)],.0027,m.print,root,closed=True)
    for j,w in enumerate((.343,.469,.387)):
        line('Mail • address',[(-w*.5,.026,.049-j*.061),(w*.5,.026,.049-j*.061)],
             .003,m.blue_ink,root)
    box('Mail • stamp',(-.35,.026,.176),(.149,.004,.154),m.blue_ink,root,.0014)
    flat_star('Mail • franking',(-.35,.029,.176),.067,.003,m.print,root,bevel=.0006)
    tab=pivot('Mail • flap hinge',(0.,.022,HALF),root)
    box('Mail • crease',(0.,-.026,0.),(.997,.055,.007),m.vellum,tab,.0027)
    cut('flap',[(-.5,.001),(.5,.001),(.492,-.034),(.045,-.387),
                (0.,-.396),(-.045,-.387),(-.492,-.034)],-.055,.007,m.face,tab,.0014)
    for s in (-1.,1.):
        line('Mail • flap rule',[(s*.457,-.059,-.027),(s*.075,-.059,-.327)],
             .0037,m.print,tab)
    for i in range(13):
        x=-.44+i*.069
        cut('border',[(x,-.005),(x+.046,-.005),(x+.034,-.0255),(x-.012,-.0255)],
            -.0591,.001,m.red_ink if i%2 else m.blue_ink,tab,.00026)
    seal=pivot('Mail • signet',(0.,-.064,-.292),tab)
    drip=[]
    for a in np.linspace(0.,tau,72,endpoint=False):
        r=.124+.0029*cos(5*a)+.0033*cos(7*a+.842)+.005*sin(3*a+.176)
        drip.append((r*cos(a),r*sin(a)))
    cut('wax',drip,0.,.024,m.wax,seal,.0039)
    rim('Mail • impression',(0,-.012,0),.094,.011,m.wax,seal,n=52)
    rim('Mail • gold dust',(0,-.015,0),.077,.0026,m.edge,seal,n=48)
    compass(seal,.081,m.signet,(0,-.014,0))
    return tab


def text_line(root,string,z,scale,ink):
    paths=credit(string)
    p=pivot('Ticket • '+string,(0.,-.005,z),root,scale=(scale,.19*scale,scale))
    for j,path in enumerate(paths):
        line('Ticket • pen '+str(j+1),[(x,0,y) for x,y in path],.076,ink,p,sides=2)
    return p


def admission(root,m):
    p=pivot('Ticket • admit one',(0,0,-.094),root)
    # The half-round cuts and the stub remain part of the physical card.
    corners=[(-.45,-.193),(.45,-.193)]
    for d in (1.,-1.):
        corners+=[(d*(.45-.038*cos(a)),d*.038*sin(a)) for a in np.linspace(-pi/2,pi/2,24)]
        if d==1.:
            corners+=[(.45,.193),(-.45,.193)]
    cut('ticket',corners,0.,.007,m.face,p,.0011)
    box('Ticket • counterfoil',(.368,-.0034,0),(.064,.0011,.323),m.red_ink,p,.00045)
    for w,h,r in ((.417,.171,.0027),(.408,.162,.0012)):
        for s in (-1,1):
            line('Ticket • engraving',[(-w,-.0046,s*.05),(-w,-.0046,s*h),(w,-.0046,s*h),
                 (w,-.0046,s*.05)],r,m.print,p,sides=2)
    for i in range(20):
        z=(i-9.5)*.018
        box('Ticket • perforation',(.321,-.0038,z),(.0027,.0014,.009),m.red_ink,p,.00039)
    for i in range(5):
        flat_star('Ticket • mark',(.368,-.005,(i-2)*.057),.023,.0016,m.face,p,bevel=.00036)
    center=pivot('Ticket • stage',(-.036,0.,0.),p)
    lace=[]
    for s in (-1,1):
        for h in (-.123,.123):
            line('Ticket • rule',[(s*x,-.004,h) for x in np.linspace(.172,.31,8)],.00135,m.red_ink,center)
            for j in (-1,1):
                lace.append([(s*(.176+.127*t),-.00367,h+j*.008*sin(t*6*pi)) for t in np.linspace(0.,1.,91)])
            for x in (.156,.321):
                path=[(s*x-.006,h),(s*x,h+.007),(s*x+.006,h),(s*x,h-.007)]
                cut('lozenge',path,-.00434,.00117,m.print,center,.00025)
        for j in range(4):
            loop=[]
            for a in np.linspace(0.,tau,185):
                r=.027+.0041*cos(12.*a+.5*j*pi)+.0021*j
                loop.append((s*.322+r*cos(a),-.00378,r*sin(a)))
            lace.append(loop)
        flat_star('Ticket • star',(s*.322,-.005,.0),.025,.0016,m.red_ink,center,bevel=.00028)
    for sign in (-1.,1.):
        for n in (0.,pi):
            lace.append([(-.399+.704*t,-.00368,sign*(.18+.0045*cos(t*46.*pi+n)))
                         for t in np.linspace(0.,1.,370)])
    strokes('Ticket • guilloche',lace,.000858,m.tint,center,sides=1)
    cx=(X0+X1)*.5
    unit=.572/(X1-X0)
    panel=pivot('Ticket • Fathoms High',(0,-.0057,-.019),center,scale=(unit,unit*.335,unit))
    for letter,path in letters():
        line('Title • '+letter,[(x-cx,0.,y,r+.19) for x,y,r in path],1.,m.blue_ink,panel,sides=3)
    x,y=ACCENT
    flat_star('Ticket • light',(x+SLANT*y-cx,-3.,y),12.13,2.31,m.red_ink,panel,bevel=.24)
    text_line(center,'ADMIT ONE',.11,.0256,m.red_ink)
    text_line(center,'A FILM BY ASTRA',-.133,.01698,m.blue_ink)
    return p


def fluting(root,m,s):
    hinges=[]
    x=.447*s
    parent=root
    def chord(t):
        return .214-.085*t-.078*t*t+.018*sin(pi*t)
    def lead(t):
        return .009+.086*sin(pi*t)-.074*t
    for j in range(SLATS):
        pos=(x,.029,.0) if not j else (s*PITCH,0.,0.)
        hinge=pivot(f'Mail • pleat {s:+} {j+1:02}',pos,parent)
        t0=j/SLATS
        t1=(j+1)/SLATS
        w=s*PITCH
        rib0,rib1=chord(t0),chord(t1)
        hi0,hi1=lead(t0)+rib0,lead(t1)+rib1
        lo0,lo1=hi0-2.*rib0,hi1-2.*rib1
        cut('wing',[(0.,hi0),(w,hi1),(w,lo1),(.56*w,.44*lo0+.56*lo1-.026),(0.,lo0)],
            0.,.0036,m.sun if j%2 else m.sunset,hinge,.00074)
        for y in (-.002,.002):
            for z,wide in ((.014,.0032),(.038,.0018)):
                line('Mail • gold edging',[(.001*s,y,hi0-z),(w-.001*s,y,hi1-z)],wide,m.print,hinge,sides=1)
            line('Mail • flight feather',[(.07*w,y,lo0+.037),(.56*w,y,.44*lo0+.56*lo1+.013),
                 (.93*w,y,lo1+.037)],.0028,m.red_ink,hinge,sides=1)
        if j%2==0 and j<7:
            flat_star('Mail • inlay',(.5*w,-.002,.5*(hi0+hi1)-.093),.032,.0027,m.print,hinge,bevel=.0003)
        hinges.append(hinge)
        parent=hinge
    return hinges


class Letter:
    def __init__(self,ticket=True,signal=None):
        m=stock()
        m.signet=signal or m.edge
        self.root=pivot('Special delivery',scale=WIDTH)
        self.root.rotation_mode='QUATERNION'
        self.hinge=postage(self.root,m)
        self.ticket=admission(self.root,m) if ticket else None
        self.wings={s:fluting(self.root,m,s) for s in (-1,1)}

    def pose(self,f,pos,q,open_wing=0.,beat=0.,unseal=0.,ticket=0.,flutter=0.):
        q=q.copy()
        if self.root.rotation_quaternion.dot(q)<0.:
            q.negate()
        key(self.root,f,location=pos,rotation_quaternion=q)
        key(self.hinge,f,rotation_euler=(-pi*unseal,0.,0.))
        if self.ticket is not None:
            rise=smooth(.857,1.,ticket)
            key(self.ticket,f,location=(0.,-.48*rise,-.094+ticket*.738),
                rotation_euler=(.064*flutter*rise,-.035*flutter*rise,-.041*flutter*rise))
        for s,hinges in self.wings.items():
            last=0.
            for j,h in enumerate(hinges):
                t=j/(SLATS-1)
                opened=smooth(.198*t,.842+.158*t,open_wing)
                pleat=1.527*(1.-opened)+.198*opened
                a=(1 if not j%2 else -1)*pleat
                a-=opened*(.884*sin(beat-1.27*t)+.134*cos(beat*2.-.497*t)+.109*t)
                key(h,f,rotation_euler=(0.,0.,s*(a-last)))
                last=a
