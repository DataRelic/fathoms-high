"""IX. A small present. The keeper braces for a second sneeze.
The same two marks used in the first encounter bring the gift safely to the hat.
"""
from performance import *
from atelier import compass
from lightplay import single_bubble, no_shadow, burst, wake, fin_tip, light_ball, sprinkle, coverage
from footwork import PAD
from gestures import flutters
from fold import Sleeves
import inlay
from reels.airborne import FINCH, FLUTTER, little, spine


def direct(u):
    return (once_more,present,keep_it,farewell)[u.no-44](u)


def goodbye(k,f):
    """Run to the end of the wave, turn, brace for the gust. Look at the gift
    only when it comes to rest. Both feet remain on the manual."""
    feet={side:planted(steps,f) for side,steps in PAD.items()}
    shift=act(f,(3912,.643),(3990,.413),(4042,.38),(4074,.529),(4106,.624),
               (4137,.521),(4153,.607),(4171,.477),(4192,.437),(4205,.468),
               (4232,.449),(4262,.525),(4292,.436),(4315,.484),(4361,.42),
               (4393,.57),(4422,.624),(4449,.459),(4488,.688),(4521,.445))
    root=feet[-1][0].lerp(feet[1][0],shift)
    yaw=act(f,(3911,-.091),(3984,.08),(4035,.29),(4071,.726),(4106,.979),
              (4141,1.017),(4188,.982),(4211,.889),(4268,.761),(4302,.747),
              (4354,.857),(4398,1.033),(4441,1.124),(4474,1.163),(4521,1.046))
    head=act(f,(3910,-.711,-.139,-.504),(3988,-.736,.078,-.147),(4036,-.544,.049,.136),
               (4079,-.443,-.117,.014),(4109,-.323,-.073,.024),(4125,-.182,-.16,.153),
               (4142,.107,-.132,.26),(4151,.041,-.243,.262),(4166,-.106,-.186,.225),
               (4175,-.067,-.136,.195),(4182,-.212,-.061,.123),(4196,-.068,.087,.202),
               (4203,.061,.041,.113),(4214,-.126,-.053,.13),(4222,-.195,-.103,.199),
               (4238,-.277,-.143,.175),(4258,-.37,-.178,.06),(4276,-.312,-.228,-.122),
               (4287,-.189,-.185,-.176),(4293,-.121,-.129,-.172),(4303,-.154,-.173,-.19),
               (4316,-.209,-.198,-.16),(4329,-.103,-.337,-.053),(4343,.081,-.318,.047),
               (4351,.098,-.316,.078),(4368,-.039,-.179,.08),(4384,-.199,-.134,.171),
               (4399,-.068,-.066,.214),(4416,-.134,-.164,.238),(4435,-.312,-.196,.209),
               (4456,-.478,-.156,.266),(4474,-.594,.059,.287),(4498,-.473,.096,.156),
               (4518,-.565,-.117,.028))
    little_bounce=land(f,4291.1,11.53,10.31)
    dip,tilt,turn=head
    head=(dip+.044*little_bounce,tilt+.036*little_bounce,turn-.021*little_bounce)
    look=act(f,(3910,-.817,.88),(3987,-.218,.94),(4042,.539,.651),(4093,.876,.658),
             (4114,.793,.28),(4134,.934,-.207),(4148,.884,.08),(4161,.94,.21),
             (4176,.941,.43),(4181,.873,.75),(4199,.951,.544),(4212,.899,.55),
             (4227,.829,.81),(4255,.732,.979),(4275,.387,1.02),(4288,.812,1.09),
             (4305,.924,.937),(4316,.617,.829),(4322,.928,.021),(4336,.929,-.063),
             (4358,.895,-.101),(4371,.831,.064),(4398,.947,.178),(4412,.883,.379),
             (4443,.836,.804),(4461,.623,.918),(4518,.844,.739))
    guard=pulse(f,4181,4196,4228,4262)
    afraid=thump(f,4200,18.,15.)
    shy=pulse(f,4323,4343,4353,4387)
    eyes=blink(f,3983,4048,4109,4143,4178,4291,4318,4395,4450,
               down=3.1,up=4.13,hold=1.38)
    eyes*=1.-pulse(f,4332,4341,4357,4369)
    peek=act(f,(4194,1.),(4200,0.),(4207,0.),(4213,.467),(4218,.617),(4229,1.))
    eyes=(eyes*peek,eyes*(1.-pulse(f,4195,4201,4218,4228)))
    lift=act(f,(3912,.814),(4065,.849),(4114,.557),(4146,.32),(4169,.657),(4185,.944),
             (4201,.399),(4223,.718),(4262,.943),(4291,.488),(4304,.996),(4322,.645),
             (4345,.128),(4378,.709),(4413,.688),(4463,.954),(4521,.749))
    worry=act(f,(3912,-.146),(4088,.08),(4137,.466),(4162,.097),(4195,.791),
              (4225,.638),(4257,.254),(4294,.197),(4312,.423),(4334,.627),
              (4352,.483),(4374,.409),(4401,.268),(4455,.021),(4522,-.089))
    bill=act(f,(3910,.202),(3992,.091),(4028,.184),(4076,.053),(4108,.079),(4133,.012),
             (4154,.071),(4176,.026),(4186,.161),(4199,.008),(4221,.063),(4256,.138),
             (4287,.05),(4296,.039),(4306,.158),(4326,.067),(4344,.0),(4355,.006),
             (4381,.104),(4399,.057),(4432,.149),(4476,.067),(4516,.172))
    lean=act(f,(3910,-.053,.018,.0),(4061,-.106,-.08,-.11),(4095,-.064,.017,-.08),
              (4137,.123,-.091,.024),(4176,.052,-.043,.019),(4199,-.133,-.091,-.081),
              (4221,-.082,-.071,-.084),(4269,-.143,-.067,-.138),(4297,-.07,-.066,-.044),
              (4318,-.019,-.04,-.015),(4347,.126,-.039,.049),(4387,.083,.046,.07),
              (4426,.029,.079,.053),(4459,-.091,.058,.073),(4519,-.069,.038,.091))
    hello=sin(.203*f)*(.481-.157*cos(.071*f))
    wave=pulse(f,4406,4434,4473,4512)
    hi=act(f,(3912,.861),(4063,.941),(4093,.516),(4138,.128),(4181,.19),
           (4191,.478),(4213,.16),(4268,.086),(4312,.157),(4343,.046),
           (4387,.167),(4411,.242),(4521,.19))
    arms=(hi+.612*hello*smooth(4107,4057,f))+wave*(.637+.19*sin(.221*(f-4433)))
    stretch=act(f,(4056,.047),(4129,-.019),(4151,.027),(4186,.064),(4200,-.107),(4214,-.081),
                (4243,.023),(4272,.061),(4292,-.018),(4306,.053),(4348,-.057),(4389,.026),
                (4459,.081),(4497,.03),(4520,.066))
    wing_fold=pulse(f,4314,4337,4371,4409)
    left=(-.18-.221*guard-1.096*wing_fold,arms+2.581*guard-.463*wing_fold,
          -.076*guard+.742*wing_fold-.085*wave)
    right=(.163-1.549*wave-1.174*wing_fold,-hi-.27*afraid+.566*wing_fold-.917*wave,
           -.728*wing_fold+.41*wave)
    mark=bird(k,f,root,yaw,head,eyes,look,worry,lift,bill,lean,
           bounce=-.039*afraid-.026*shy+.043*wave+.017*sin(f*.081),
           stretch=stretch,sway=-.018*guard+.059*wave,left=left,right=right,
           cap=(.06*guard-.091*little_bounce,.031*guard+.087*little_bounce,-.035*guard),
           cap_shift=(-.012*guard,.015*guard,-.036*guard+.006*little_bounce),
           fluff=(.391*land(f,4197,13.,9.)+.252*land(f,4291,10.,8.)-.253*shy,
                  -.192*guard-.212*little_bounce,.171*wave),steps=feet,gaze_drift=.72)
    if f<=4270:
        reach(k,f,-1,transform(k.hat)@V((-.457,-.409,.006)),guard,(-.184,-.113,.058))
    if 4299<=f<=4409:
        for s in (-1,1):
            h=wing_fold if s<0 else pulse(f,4310,4332,4377,4404)
            point=transform(k.body)@V((s*.018,-.564,.047 if s==-1 else -.137))
            reach(k,f,s,point,h,(s*.051,-.153,-.039))
    if f>=4410:
        shake=sin(.27*(f-4432))
        target=transform(k.body)@V((.796,-.744+.047*shake,.332+.279*shake))
        reach(k,f,1,target,wave,(.117,-.173,.048))
    return mark

ARRIVAL=Track((4095,*FINCH(4095)),(4100,*FINCH(4100)),(4108,8.983,-3.783,3.589),
    (4116,7.952,-2.279,2.909),(4127,6.994,-1.312,1.664),
    (4136,6.528,-1.246,1.228),(4148,6.451,-1.219,1.537),
    (4162,6.248,-1.309,1.752),(4174,6.157,-1.334,1.578),
    (4182,6.193,-1.317,1.806),(4194,6.176,-1.256,1.588),
    (4201,6.072,-1.276,1.417),(4209,6.123,-1.281,1.547),
    (4224,6.111,-1.298,1.597),(4243,6.087,-1.364,1.747),
    (4262,5.972,-1.412,1.819),(4281,5.872,-1.501,1.779),
    (4295,5.779,-1.461,1.667),(4314,5.738,-1.411,1.587),
    (4344,5.714,-1.396,1.468),(4373,5.998,-1.497,1.589),
    (4384,6.159,-1.481,1.671),(4396,6.217,-1.496,1.493),
    (4408,6.49,-1.581,1.589),(4419,6.95,-1.948,2.176),
    (4430,7.184,-2.832,2.476),(4441,7.869,-4.321,2.414),
    (4453,10.236,-5.422,3.25),(4465,13.895,-5.091,5.616),
    (4479,18.883,-2.428,9.286),(4493,24.979,2.746,14.138),
    (4507,32.839,10.619,20.143),(4519,40.84,18.147,24.439),
    (4533,51.879,26.718,27.514),free=True)


def unroll(f):
    a,b,c=FLUTTER(f)
    return (a+tau,b,c-tau)


BALANCE=Track((4087,*unroll(4087)),(4098,*unroll(4098)),(4105,*unroll(4105)),
    (4118,.04,-.68,-.584),(4129,.42,-.421,-.197),(4137,.32,.03,-.011),
    (4149,.143,.159,.139),(4163,-.138,-.079,.171),(4171,-.059,-.014,.182),
    (4181,.084,.279,.173),(4192,-.107,-.053,.107),(4201,-.042,-.247,.132),
    (4208,.063,.068,.12),(4222,.124,.163,.123),(4241,.23,.177,.146),
    (4261,.213,.206,.131),(4281,.151,.083,.064),(4298,.107,.002,.079),
    (4319,-.064,-.156,.121),(4341,-.189,-.196,.11),(4367,-.121,-.122,.133),
    (4381,.023,-.013,.163),(4396,.138,-.326,.183),(4408,.051,.027,.211),
    (4421,.261,.367,.594),(4432,.639,.082,1.311),(4442,.917,-.016,2.327),
    (4457,.264,.443,3.243),(4477,-.294,.526,3.808),(4496,-.176,.481,3.963),
    (4518,.214,.314,3.862),(4533,.134,.166,3.742))


def visitor(w,f):
    if f<=4100:
        return little(w,f)
    xyz=ARRIVAL(f)
    roll,pitch,yaw=BALANCE(f)
    u=roll-tau,pitch,yaw+tau
    phase=3.8+(f-2836)*.0586+.13*sin((f-2836)*.0586)+23.032
    phase+=act(f,(4099,0.),(4123,1.893),(4151,2.947),(4173,3.31),(4187,4.816),
               (4202,6.036),(4252,6.188),(4373,6.651),(4423,9.184),(4472,13.672),(4534,17.451))
    force=act(f,(4099,.836),(4118,.91),(4138,1.17),(4163,.513),(4182,.731),
               (4203,1.08),(4217,.474),(4257,.238),(4344,.347),(4389,.651),(4431,.981),
               (4464,1.106),(4518,.732))
    wide=act(f,(4099,.297),(4118,.714),(4132,.954),(4146,.273),(4162,-.34),(4182,.06),
             (4201,.448),(4211,-.361),(4230,.079),(4273,.284),(4312,.126),(4347,.342),
             (4381,.117),(4399,.672),(4423,-.433),(4443,.57),(4472,.743),(4519,.187))
    gaze=act(f,(4099,-.948,-.381),(4125,-.873,-.24),(4137,-.753,.427),(4155,-.638,-.17),
             (4173,-.868,-.149),(4182,-.781,-.401),(4214,-.384,.932),
             (4231,-.641,.836),(4254,-.762,.838),(4291,-.927,.32),
             (4312,-.794,.095),(4323,-.894,-.022),(4351,-.771,.12),(4388,-.847,.34),
             (4419,-.93,-.571),(4439,-.41,-.547),(4451,-.213,.473),(4477,-.849,.361))
    eye=blink(f,4118,4139,4166,4227,4294,4371,4411,4457,4499,down=3.41,up=4.681,hold=1.481)
    eye*=1.-pulse(f,4182,4189,4203,4212)
    eye*=1.-pulse(f,4324,4336,4356,4367)
    light=.241+.159*sin(.084*f)**2+.761*sing(f,'nuzzle')+.81*pulse(f,4185,4201,4212,4225)
    light+=.877*thump(f,4290.913,12.4,46.7)+.627*smooth(4399,4453,f)
    return swim(w,f,xyz,u,.954,phase,force,1.07*sin(u[0]),wide,
                .383*sin(.087*f),eye,gaze,light,steering=spine(w,f,BALANCE,7.26))

class Afterlight:
    """A moving reflection on each cornea. Both reflections close with the lids."""
    def __init__(self,k):
        self.images={}
        mat=emissive('Gift • glimmer','a2ffff',2.96)
        for s,(lid,bead,_) in k.eyes.items():
            image=no_shadow(compass(bead,.0263,mat,name='Gift • in the eye'))
            lid.cover((image,))
            self.images[s]=image

    def play(self,f):
        for s,ob in self.images.items():
            intensity=act(f,(4200,.0001),(4228,.47),(4259,.728),(4285,.896),
                       (4292,1.176),(4307,1.072),(4317,.86),(4331,.618),(4343,.0001))
            x=.029-.027*smooth(4220,4278,f)+.011*smooth(4288,4316,f)+s*.009
            z=.018+.014*sin(.089*(f-4214))-.024*smooth(4292,4317,f)
            y=-.053*sqrt(max(0.,1.-(x/.089)**2-(z/.105)**2))-.00137
            key(ob,f,location=(x,y,z),scale=(intensity,)*3,
                rotation_euler=(-z*5.1,.02*(f-4293),x*7.16))


class North:
    """A light seated in the enamel of the compass. Attached to the real cap transform."""
    def __init__(self,k):
        with collection('Gift  •  A little piece of the night'):
            mat=emissive('Pin • north','b4ffff',1.)
            self.star=compass(k.pin,inlay.LIGHT,mat,(0.,inlay.LIGHT_Y,0.),name='Pin • true north')
            side=material('Pin • cobalt facet','41bfce',.198,.392,.476,emit=1.,tint='92eaff')
            self.star.data.materials.append(side)
            for poly in self.star.data.polygons:
                poly.material_index=poly.index%2
            self.heat=mat.node_tree.nodes['Light'].inputs['Strength']
            self.shade=side.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
            self.light=light('Pin • a star close to home',(0.,-.143,.012),'84f9ff',1.,.107,
                             kind='POINT',parent=k.pin)
            self.light.visible_glossy=False
            self.ray=light_ball('Pin • fire',.129,'d7ffff',6.,k.pin)
            self.ray.location=(0.,-.052,0.)
    def turn(self,f):
        warmth=smooth(4290,4294,f)
        twinkle=sing(f,'pin farewell goodnight last',1.8,9.,.414)
        glint=thump(f,4292,4.,12.)+.67*thump(f,4303,4.,14.)
        heat=warmth*(4.313+2.612*sin(.086*f)**2+11.67*twinkle+14.*glint)
        key(self.star,f,scale=(max(.0001,warmth),)*3)
        key(self.heat,f,default_value=heat)
        key(self.shade,f,default_value=.367*heat)
        key(self.ray,f,scale=(max(.0001,.69*glint+.182*twinkle),)*3,
            rotation_euler=(.081,.37+.061*(f-4291),-.143))
        key(self.light.data,f,energy=warmth*(.217+.641*glint+.236*twinkle))


def detached(w,f,whale):
    """Follow the constellation under the glaze and gather at the blowhole."""
    gem=whale.mat@w.landmark(3)
    source=whale.spout
    u=smooth(4186,4202,f)
    trace=gem.lerp(source,u)+whale.mat.to_3x3()@V((0.,-.166,.216))*sin(pi*u)
    return trace,gem


def on_nose(f,p):
    r,stretch=flutters(f)
    return p.spout+p.mat.to_3x3()@V((-.156*r,-.108*r,r*(.917+.67*stretch)))


class Parcel:
    """The little stubborn bubble from the first visit, in the same glass."""
    def __init__(self,u):
        self.starting,self.ending=u.frames[0],u.frames[-1]
        self.w=u.purl
        with collection('Gift  •  Under glass'):
            self.bubble=single_bubble('Bubble • once more')
            self.token=pivot('Gift • afloat')
            brass=material('Gift • bezel','fdb642',.217,.694,.217,emit=.447)
            lapis=emissive('Gift • answering note','b5ffff',5.38)
            self.power=lapis.node_tree.nodes['Light'].inputs['Strength']
            compass(self.token,.108,brass,name='Gift • chased edge')
            compass(self.token,.093,lapis,(0.,-.006,0.),name='Gift • little north')
            ivory=emissive('Gift • candle','fff4ba',5.)
            self.glint=no_shadow(ball('Gift • pearl',(0.,-.028,0.),.012,ivory,self.token,n=18))
            self.light=light('Gift • reflection',ZERO,'81edff',1.,.147,kind='POINT')
            self.light.visible_glossy=False
        self.path={}
        if u.no==45:
            begin=on_nose(4219,visitor(u.purl,4219))
            target=goodbye(u.pip,4291).pin
            self.crossing=Track((4219,*begin),(4226,begin.x-.066,begin.y-.16,begin.z+.203),
                (4237,6.513,-1.677,2.437),(4251,6.142,-1.841,2.296),
                (4264,5.746,-1.818,2.256),(4276,5.492,-1.816,2.458),
                (4282,target.x+.327,target.y-.197,target.z+.278),
                (4288,target.x+.131,target.y-.099,target.z+.042),
                (4291,*target),free=True)

    def play(self,f,p,k):
        trace,gem=detached(self.w,f,p)
        if f<=4219:
            center=trace.lerp(on_nose(f,p),smooth(4198,4204,f))
        elif f<4291:
            center=V(self.crossing(f))
        else:
            center=k.pin
        r,stretch=flutters(f)
        key(self.bubble,f,location=center,rotation_euler=(.017*sin(f*.176),.17*cos(.143*f),
            .139+.714*smooth(4242,4296,f)),scale=(r,r/(1.+stretch),r*(1.+stretch)))
        chime=sing(f,'nuzzle spark',2.6,11.,.71)
        size=act(f,(4180,.0001),(4189,.375),(4198,.296),(4204,.536),(4219,1.03),
            (4231,.929),(4254,.969),(4271,.914),(4285,.667),(4291,.562),(4294,.0001))
        twirl=.079*(f-4200)+.69*sin(.1*(f-4200))-.48*thump(f,4283,11.,8.)
        twirl+=(tau-twirl)*smooth(4274,4291,f)
        yaw=act(f,(4194,.064),(4226,.071),(4241,.474),(4251,.181),(4286,.915),(4294,1.036))
        angle=(.243*cos(.111*f),twirl,yaw)
        key(self.token,f,location=center,rotation_euler=angle,scale=(size,)*3)
        key(self.power,f,default_value=4.921+chime*4.712+6.327*thump(f,4291,6.,5.))
        key(self.light,f,location=center+V((.023,-.111,.036)))
        key(self.light.data,f,energy=size*(.817+1.14*chime+.59*thump(f,4288,10.,10.)))
        if 4181<=f<=4291:
            self.path[f]=center.copy()
        return center,gem

    def thread(self):
        with collection('Gift  •  Filaments'):
            if len(self.path)>2:
                wake('Gift • fine as silk',self.path,14.12,.263,3.124,('9df9ff','ffebae'),
                    1032,self.starting,self.ending,drift=(.0011,.0007,-.002),count=len(self.path)*2,
                    strands=1,step=1,spacing=.667,braid=2.24,dust=.719)


def partners(u):
    """Catchlights remain on the same side of the two faces across four lens changes."""
    wide=u.no==47
    u.set(tower='wide' if wide else 'deck',pip=1.231,calf=3,power=.376,
          portrait=((5.446,-1.428,1.523),.819,.817,1.1))
    u.s.cycles.transparent_max_bounces=34
    with collection('Gift  •  The lamps below'):
        light('Turquoise • edge',(7.848,1.867,3.736),'6ff5ff',113.,2.391,(6.84,-1.214,1.683))
        light('Apricot • face',(5.851,-4.74,2.514),'ffddab',21.,1.518,(4.764,-1.198,1.415))
        dawn=light('Dawn • lifted from the keys',ZERO,'ffaf6d',1.,.277,kind='POINT')
        dawn.visible_glossy=False
        sea=light('Light • at the crest',ZERO,'68e6ff',3.,.237,kind='POINT')
        sea.visible_glossy=False
    parcel=Parcel(u) if u.no<=45 else None
    cuffs=Sleeves(u.pip)
    compass_light=North(u.pip) if u.no>=45 else None
    if u.no in (45,46):
        with collection('Gift  •  In his eyes'):
            reflection=Afterlight(u.pip)
        destination=goodbye(u.pip,4291).pin
    for f in u.frames:
        u.play(f,lamp=.024 if not wide else .177)
        k=goodbye(u.pip,f)
        cuffs.play(f)
        p=visitor(u.purl,f)
        if parcel is not None:
            center,gem=parcel.play(f,p,k)
        else:
            center=k.pin
            gem=p.mat@u.purl.landmark(3)
        if compass_light is not None:
            compass_light.turn(f)
        if u.no in (45,46):
            reflection.play(f)
        warm=pulse(f,4126,4166,4183,4211)+pulse(f,4287,4344,4369,4411)
        key(dawn,f,location=k.nose+V((-.031,-.411,.094)))
        key(dawn.data,f,energy=1.109+2.713*warm)
        key(sea,f,location=gem+V((-.079,-.171,.104)))
        key(sea.data,f,energy=.251+2.671*thump(f,4187,13.,16.)+2.741*thump(f,4291,19.,31.))
        yield f,k,p,center,gem
    if parcel is not None:
        parcel.thread()
    if u.no in (45,46):
        with collection('Gift  •  A single drop'):
            burst('Gift • the smallest pop',4290.5,destination,(.734,-.542,.276),
                  u.frames[0],u.frames[-1],1674,.164,114,.035,.00152,
                  1.216,29.,2.496,tints=('d4ffff','66f3fc','ffe187'),power=6.411)

def once_more(u):
    for f,k,p,c,gem in partners(u):
        pos=travel(f,(4095,5.168,-9.524,1.118),(4108,5.718,-10.329,1.301),
                   (4126,6.094,-10.423,1.395),(4145,5.998,-9.39,1.284),
                   (4173,5.856,-8.101,1.174),(4206,6.047,-7.62,1.264))
        at=travel(f,(4095,6.8,-2.121,2.453),(4108,6.716,-1.886,2.361),
                  (4127,6.332,-1.414,1.488),(4143,5.982,-1.387,1.265),
                  (4166,5.829,-1.294,1.532),(4183,5.861,-1.327,1.671),
                  (4205,5.943,-1.318,1.509))
        mm=act(f,(4096,21.716),(4108,22.965),(4129,34.416),
               (4151,39.176),(4181,41.619),(4206,40.326))
        focus=k.eye.lerp(p.eye,.576*smooth(4105,4137,f))
        roll=act(f,(4097,-.043),(4125,.061),(4141,.013),(4168,-.028),(4205,-.007))
        u.view(f,pos,at,mm,2.517,focus,roll,exposure=-.216,bloom=.853,
               silk=.246,night=.951,rose=.147,lunar=(.594,.81,.321),callPoint=gem,callRange=.384,
               callPower=.013+.151*thump(f,4186,11.,17.),callColor=(.51,.77,1.34))


def present(u):
    for f,k,p,c,gem in partners(u):
        # Pass in front of Purl as the bubble slips astern. By the time it
        # touches the cap, the lens sees the little brooch almost square on.
        pos=travel(f,(4196,6.569,-6.648,2.351),(4213,6.571,-6.271,2.27),
                   (4228,6.463,-5.662,2.136),(4246,6.482,-4.843,1.992),
                   (4261,6.371,-4.067,2.08),(4275,6.125,-3.47,2.187),
                   (4290,5.98,-2.947,2.194),(4307,5.847,-2.657,2.074))
        at=V(travel(f,(4196,5.873,-1.324,1.694),(4214,5.865,-1.372,1.74),
                    (4229,5.78,-1.471,1.939),(4244,5.553,-1.578,2.037),
                    (4262,5.326,-1.586,2.051),(4273,5.204,-1.544,2.067),
                    (4287,5.113,-1.423,2.003),(4306,5.029,-1.374,1.927)))
        track=smooth(4273,4297,f)
        flying=act(f,(4203,0.),(4236,.118),(4255,.242),(4268,.49),
                   (4276,.651),(4289,.222),(4294,0.))
        at=at.lerp(c,flying).lerp(k.pin+V((-.052,-.014,-.031)),.851*track)
        at.z+=.068*thump(f,4276.4,13.,11.)+.104*thump(f,4231.2,10.,18.)
        mm=act(f,(4197,39.472),(4216,39.73),(4243,40.968),(4276,45.664),(4305,64.173))
        roll=act(f,(4196,.037),(4218,.009),(4245,-.038),(4279,.026),(4305,.012))
        focus=p.eye.lerp(c,smooth(4201,4222,f))
        u.view(f,pos,at,mm,3.342-.721*track,focus,roll,bloom=.893,exposure=-.276,
               silk=.246,night=.951,rose=.147,lunar=(.594,.81,.321),callPoint=c,callRange=.157,
               callPower=.049+.213*thump(f,4291,3.,9.),callColor=(.443,1.037,1.624))


def keep_it(u):
    for f,k,p,c,gem in partners(u):
        pos=travel(f,(4298,6.173,-4.026,1.897),(4316,6.061,-4.231,1.804),
                   (4343,5.746,-4.669,1.616),(4368,5.598,-4.924,1.387),
                   (4389,5.518,-5.287,1.284),(4408,5.504,-5.647,1.219))
        at=travel(f,(4298,4.894,-1.323,1.782),(4310,4.861,-1.291,1.752),
                  (4322,4.82,-1.281,1.549),(4345,4.856,-1.354,1.19),(4359,4.91,-1.347,1.184),
                  (4389,5.401,-1.362,1.362),(4408,5.647,-1.387,1.513))
        mm=act(f,(4297,51.13),(4314,48.564),(4337,37.411),(4359,36.741),
               (4384,38.693),(4408,37.281))
        focus=k.pin.lerp(k.eye,smooth(4299,4313,f))
        roll=act(f,(4299,.018),(4323,.004),(4346,-.025),(4408,.019))
        u.view(f,pos,at,mm,1.426,focus,roll,exposure=-.198,bloom=.913,
               silk=.246,night=.951,rose=.147,lunar=(.594,.81,.321),callPoint=c,callRange=.153,
               callPower=.057+.223*thump(f,4303,4.,13.),callColor=(.361,.997,1.327))


def farewell(u):
    paths={s:{} for s in (-1,1)}
    for f,k,p,c,gem in partners(u):
        if f>=4422:
            for s in paths:
                paths[s][f]=fin_tip(u.purl,s)
        pos=travel(f,(4399,5.559,-8.571,1.446),(4419,6.078,-9.117,1.267),
                   (4431,6.375,-10.142,1.324),(4446,5.785,-11.293,1.459),
                   (4464,4.114,-11.612,1.847),(4483,1.616,-11.854,2.658),
                   (4500,-.471,-12.269,3.715),(4520,-2.617,-13.286,4.872))
        at=travel(f,(4399,5.793,-1.297,1.489),(4419,6.066,-1.377,1.812),
                  (4431,6.267,-1.692,1.872),(4446,6.78,-2.006,1.991),
                  (4464,8.163,-1.456,2.573),(4481,10.518,-1.173,4.284),
                  (4501,12.968,.157,6.448),(4521,14.742,1.656,8.664))
        roll=act(f,(4401,.018),(4429,-.079),(4451,.036),(4479,.076),(4521,-.058))
        mm=act(f,(4401,36.552),(4424,31.671),(4441,22.688),(4468,19.482),
               (4491,22.041),(4521,23.845))
        focus=k.eye.lerp(p.eye,.5*pulse(f,4414,4444,4457,4493))
        u.view(f,pos,at,mm,2.327,focus,roll,bloom=.876,exposure=-.226,
               silk=.241+.578*smooth(4433,4517,f),night=.951-.162*smooth(4463,4521,f),
               rose=.154+.284*smooth(4467,4519,f),lunar=(.731,.681,.36),
               callPoint=p.nose,callRange=1.873,callPower=.094,callColor=(.467,.731,1.391))
    with collection('Farewell  •  Two notes'):
        for s,path in paths.items():
            wake('Up and away '+str(s),path,33.,1.094,6.291,('fff2a4','99faff'),
                 seed=1411+s,first=u.frames[0],last=u.frames[-1],drift=(.006,.004,-.009),
                 count=len(path)*6,strands=2,braid=1.713,dust=1.83)
