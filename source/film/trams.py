"""The sky post. A shared, fully geared clockwork carriage for the Listening Isles."""
from atelier import *
from masonry import Pieces
from sorting import arch, glazing, sorting_room, transom
from railway import (RAIL, RADIUS, WHEELBASE, GAUGE, CRANK, GONG, RUNS,
                     OPENING, OVERHEAD, PLATFORM, Journey, strike)


def track(root,length,m):
    sleepers=Pieces()
    half=length*.5
    for x in np.linspace(-half+.707,half-.707,1+round((length-1.414)/.426)):
        sleepers.block((x,0,.302),(.141,1.481,.033),m.wood[2])
        for y in (-.642,.642):
            sleepers.cylinder((x,y,.322),.026,.028,m.brass,8)
    for d in (-1,1):
        for h,z,w,ma in [(.017,.318,.113,m.bronze),(.022,.332,.046,m.black),
                         (.012,RAIL-.006,.076,m.nickel)]:
            sleepers.block((0,d*GAUGE/2,z),(length+1.58,w,h),ma)
        sleepers.block((d*(half+.648),0,.461),(.166,1.479,.327),m.teal)
        for y in (-.528,.528):
            sleepers.block((d*(half+.476),y,.48),(.217,.236,.192),m.bronze)
    sleepers.bake('Post • permanent way',root,bevel=.003)


def coach(m):
    """Sunburst windows, swept roof, chased mail panels and a cat's-eye lamp at each end."""
    hull=Pieces()
    for l,w,z,h,ma in [(2.933,.847,.366,.232,m.black),(3.108,1.383,.514,.093,m.bronze),
                    (3.116,1.407,.561,.035,m.edge),(3.01,1.332,.772,.407,m.red),
                    (3.056,1.381,.962,.039,m.brass),(3.089,1.419,.989,.023,m.edge),
                    (3.025,1.369,1.586,.062,m.red),
                    (3.072,1.413,1.624,.042,m.brass),(3.189,1.571,1.672,.078,m.blue),
                    (3.249,1.643,1.713,.032,m.edge)]:
        hull.block((0,0,z),(l,w,h),ma)
    for d in (-1,1):
        for j in range(5):
            x=(j-2)*.564
            transom(hull,m,d,j)
            if j!=2:
                hull.block((x,d*.662,.762),(.497,.023,.284),m.edge)
                hull.block((x,d*.678,.762),(.462,.019,.245),m.coral)
                hull.block((x,d*.687,.762),(.418,.022,.204),m.red)
            for u in (-.245,.245):
                hull.cylinder((x+u,d*.708,.969),.013,.013,m.edge)
        for x in (-1.459,1.459):
            hull.cylinder((x,d*.638,1.291),.051,.598,m.bronze)
            hull.cylinder((x,d*.647,1.303),.054,.461,m.brass)
            hull.cylinder((x,d*.643,.762),.064,.403,m.edge)
        for x in (-.947,.947):
            hull.block((x,d*.661,.459),(.921,.128,.044),m.teal)
        for x in (-1.405,1.405):
            hull.block((x,d*.53,.407),(.172,.13,.193),m.blue)
        badge=pivot('Post • seal',(0,d*.678,.756),rot=(0,0,pi if d>0 else 0))
        disc('Post • mail slot',ZERO,.221,.069,m.blue,badge,n=36)
        rim('Post • guilloché',(0,-.038,0),.208,.016,m.edge,badge,n=32)
        box('Post • letter',(0,-.044,0),(.271,.02,.171),m.bone,badge,.009)
        line('Post • fold',[(-.13,-.058,.076),(0,-.058,-.022),(.13,-.058,.076)],
             .009,m.brass,badge)
        disc('Post • wax',(0,-.061,-.016),.046,.019,m.red,badge,n=24)
        compass(badge,.039,m.edge,(0,-.075,-.016))
    hull.bake('Post • five lights and vermilion coachwork',bevel=.007)
    glazing(m)
    sorting_room(m)

    for d in (-1,1):
        end=pivot('Post • end cab',(d*1.471,0,0),rot=(0,0,d*pi/2))
        glass=Pieces()
        glass.block((0,.017,1.29),(1.324,.052,.607),m.teal)
        for x in (-.298,.298):
            for y,r,b,c,ma in [(-.009,.277,1.003,1.395,m.brass),
                               (-.036,.248,1.035,1.383,m.bone),
                               (-.056,.219,1.061,1.382,m.homes[1])]:
                glass.custom(arch(x,r,b,c),y,.027,ma)
            glass.block((x,-.071,1.373),(.464,.021,.026),m.teal)
        for x in (-.408,.408):
            glass.block((x,-.048,.741),(.276,.032,.21),m.coral)
            for g in range(4):
                glass.block((x,-.067,.662+.051*g),(.225,.031,.021),m.brass)
            disc('Post • shank',(x,-.116,.458),.066,.202,m.bronze,end,n=20)
            disc('Post • buffer',(x,-.198,.458),.095,.053,m.black,end,n=24)
        glass.bake('Post • end glazing and vents',end,bevel=.006)
        disc('Post • lamp hood',(0,-.087,.777),.213,.141,m.blue,end,n=32)
        rim('Post • reflector',(0,-.174,.777),.17,.036,m.edge,end,n=36)
        ball('Post • bullseye',(0,-.171,.777),(.137,.071,.137),m.core,end,n=28)
        for u in (-1,1):
            line('Post • grab iron',[(u*.583,-.024,z) if z==.718 or z==1.417
                                     else (u*.583,-.121,z) for z in (.718,.788,1.347,1.417)],
                 .021,m.edge,end,smooth=True)
    # The roof is a rolled sheet, deepest above the centre aisle.
    roof=Pieces()
    def deck(x):
        return 1.734+.148*(1-(x/.826)**2)
    section=[(-.825,1.719),(.825,1.719)]+[(x,deck(x)) for x in np.linspace(.825,-.825,33)]
    roof.custom(section,0.,3.252,m.tile)
    roof.bake('Post • rolled canopy',bevel=.009,rot=(0,0,pi/2))
    for x in (-1.576,-1.064,-.643,.643,1.064,1.576):
        line('Post • roof rib',[(x,y,deck(y)) for y in np.linspace(-.816,.816,25)],
             .019,m.brass, sides=2)
    for x in (-GONG,GONG):
        cylinder('Post • campanile',(x,0,1.915),.069,.115,m.bronze,bevel=.009,n=24)
        moulding('Post • gong',[(.146,-.004),(.169,-.003),(.171,.009),(.149,.016),
                 (.147,.061),(.131,.081),(.096,.107),(.061,.119),(.043,.121)],
                 m.edge,n=36,loc=(x,0,1.943))
        cylinder('Post • gong cap',(x,0,2.061),.037,.044,m.bronze,bevel=.009,n=20)
        cylinder('Post • rocker',(x,-.249,1.873),.043,.089,m.teal,bevel=.009,n=24)
    moulding('Post • winding boss',[(.213,1.857),(.212,1.904),(.15,1.925),(.147,1.967),
                                   (.108,1.985),(.108,2.02)],m.brass,n=32)


def wheels(m):
    disc('Post • live axle',ZERO,.047,GAUGE+.093,m.black,None,n=24)
    for d in (-1,1):
        tyre=d*GAUGE*.5
        disc('Post • tyre',(0,tyre,0),RADIUS,.082,m.black,None,.006,n=48)
        disc('Post • wheel disc',(0,tyre+d*.043,0),RADIUS-.021,.031,m.coral,None,n=44)
        rim('Post • coach line',(0,tyre+d*.059,0),.194,.013,m.edge,None,n=48)
        for i in range(4):
            box('Post • spoke',(0,tyre+d*.061,0),(.027,.022,.385),m.brass,bevel=.006,rot=(0,pi*i/4,0))
        disc('Post • bearing',(0,tyre+d*.078,0),.079,.052,m.bronze,None,n=28)
        disc('Post • cap',(0,tyre+d*.109,0),.061,.036,m.edge,None,n=26)
        # Cranks are quartered, so the opposite rod is at mid stroke at dead centre.
        disc('Post • pin',(CRANK if d>0 else 0,tyre+d*.108,CRANK if d<0 else 0),
             .033,.112,m.nickel,None,n=22)


def tie(m):
    box('Post • connecting rod',ZERO,(WHEELBASE,.041,.052),m.brass,bevel=.012)
    for d in (-1,1):
        disc('Post • big end',(d*WHEELBASE*.5,0,0),.056,.046,m.edge,None,n=22)
        disc('Post • cotter',(d*WHEELBASE*.5,0,0),.037,.062,m.nickel,None,n=22)


def winder(m):
    cylinder('Post • key shaft',(0,0,.124),.06,.381,m.edge,bevel=.009,n=24)
    for d in (-1,1):
        rim('Post • bow',(d*.213,0,.404),.218,.049,m.edge,None,n=48)
    disc('Post • pinion',(0,0,.377),.113,.112,m.brass,None,n=32)
    for d in (-1,1):
        disc('Post • sapphire',(0,d*.066,.377),.084,.045,m.teal,None,n=24)
        compass(None,.074,m.edge,(0,d*.092,.377),(0,0,pi if d>0 else 0))


def striker(m):
    cylinder('Post • rocker pin',ZERO,.023,.082,m.edge,rot=(0,pi/2,0),n=18)
    cylinder('Post • beater',(0,0,.0545),.011,.109,m.brass,n=12)
    ball('Post • hammer',(0,0,.109),.032,m.black,n=21)


def stock(m):
    blocks=[]
    for label,build in [('Saloon',coach),('Wheelset',wheels),('Side rod',tie),('Key',winder),
                        ('Mallet',striker)]:
        with collection('Post • '+label,False) as block:
            build(m)
            blocks.append(block)
    return blocks


class Shuttle(Journey):
    def __init__(self,root,length,run,blocks,signals=()):
        super().__init__(length,run)
        self.bridge=root
        self.signals=signals
        self.hammers={}
        self.frame=pivot('Post • undercarriage',(0,0,RAIL),root)
        self.car=instance('Post • mail coach',blocks[0],ZERO,self.frame)
        self.axles=[instance('Post • driver',blocks[1],(d*WHEELBASE*.5,0,RADIUS),self.frame) for d in (-1,1)]
        self.rods=[instance('Post • coupling',blocks[2],ZERO,self.frame) for d in (-1,1)]
        self.key=instance('Post • wound spring',blocks[3],(0,0,1.989),self.car)
        if signals:
            for end in (-1,1):
                self.hammers[end]=instance('Post • striker',blocks[4],(end*GONG,-.249,1.909),self.car)

    def play(self,f):
        x=self.distance(f)
        theta=x/RADIUS
        key(self.frame,f,location=(x,0,RAIL))
        key(self.car,f,location=(0,0,.004*sin(x*8.11)),rotation_euler=(.007*sin(theta*.563),.003*cos(x*3),0))
        key(self.key,f,rotation_euler=(0,0,.12-theta/7.5))
        for end,hammer in self.hammers.items():
            key(hammer,f,rotation_euler=(-.69*strike(f,self.signals,end),0.,0.))
        for axle in self.axles:
            key(axle,f,rotation_euler=(0,theta,0))
        for i,rod in enumerate(self.rods):
            phase=theta+i*pi/2
            key(rod,f,location=(CRANK*sin(phase),(2*i-1)*(GAUGE/2+.145),RADIUS+CRANK*cos(phase)))


class Transit:
    def __init__(self):
        self.blocks=None
        self.lines={}

    def add(self,a,b,root,length,m):
        link=a,b
        if link not in RUNS:
            return
        if self.blocks is None:
            self.blocks=stock(m)
        track(root,length,m)
        signals=OPENING+OVERHEAD+PLATFORM if link==(0,1) else ()
        self.lines[link]=Shuttle(root,length,RUNS[link],self.blocks,signals)

    def play(self,f):
        for car in self.lines.values():
            car.play(f)
