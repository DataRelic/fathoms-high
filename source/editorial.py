"""The cut. First frame is inclusive, last is exclusive. All exposures are global."""
from dataclasses import dataclass
from bisect import bisect_right
from tide import frame, FRAMES, FPS
import delivery

# Slug, first bar (b+f/6 selects an eighth), and the page of the shooting script.
CUTS = [
    ('01_pressure',1,'watch'),
    ('02_last_light',2,'watch'),
    ('03_webbed',5,'watch'),
    ('04_on_duty',6+4/6,'watch'),
    ('05_pedals',8+1/6,'watch'),
    ('06_the_call',9+1/6,'watch'),
    ('07_listen',11,'watch'),
    ('08_double_take',14,'watch'),
    ('09_the_bank',15,'visitor'),
    ('10_breach',17,'visitor'),
    ('11_purl',19,'visitor'),
    ('12_an_introduction',21,'visitor'),
    ('13_copycat',23,'visitor'),
    ('14_round_and_round',25,'visitor'),
    ('15_the_tickle',29,'visitor'),
    ('16_hat_trick',31+3/6,'visitor'),
    ('17_was_that_you',33,'signal'),
    ('18_no_one',35,'signal'),
    ('19_lonely',37,'signal'),
    ('20_compass',40,'signal'),
    ('21_something_bigger',41,'signal'),
    ('22_full_steam',43,'signal'),
    ('23_the_works',44+3/6,'engine'),
    ('24_bellows',47,'engine'),
    ('25_open',49,'brass'),
    ('26_play',52,'brass'),
    ('27_the_instrument',54,'brass'),
    ('28_over_the_roofs',59,'brass'),
    ('29_dark',65,'hush'),
    ('30_a_different_way',67,'hush'),
    ('31_whisper',69,'hush'),
    ('32_together',70,'hush'),
    ('33_one_note',73,'answer'),
    ('34_what_was_that',74+3/6,'answer'),
    ('35_the_eye',75,'answer'),
    ('36_atlas',77,'answer'),
    ('37_look',79,'answer'),
    ('38_a_leap',80,'answer'),
    ('39_found',81,'flight'),
    ('40_return',84,'flight'),
    ('41_slipstream',86,'flight'),
    ('42_two_in_the_current',89,'flight'),
    ('43_head_over_heels',93,'flight'),
    ('44_once_more',97,'promise'),
    ('45_a_gift',99,'promise'),
    ('46_keep_it',101,'promise'),
    ('47_farewell',103,'promise'),
    ('48_the_returning_tide',105,'tideway'),
    ('49_together_again',109,'tideway'),
    ('50_one_last_watch',113,'tideway'),
    ('51_fathoms_high',115,'tideway'),
]


@dataclass(frozen=True)
class Stock:
    paths: int
    air_samples: int
    air_quality: float


# Optical work needs more rays on the characters. Fast moves and wide vistas
# need finer steps in the volume. The sky also adapts to travel during the shutter.
PORTRAIT=Stock(424,8,3.91)
WIDE=Stock(364,11,4.39)
MACRO=Stock(482,8,3.88)
STANDARD=Stock(368,8,3.81)
STOCK={
    **dict.fromkeys((2,6,9,10,14,18,25,27,28,29,36,39,40,41,42,43,47),WIDE),
    **dict.fromkeys((4,7,8,11,12,13,15,16,17,21,26,30,31,33,34,37,38,44,46,51),PORTRAIT),
    **dict.fromkeys((1,3,5,19,20,22,23,24,32,35,45,50),MACRO),
    27:Stock(452,11,4.58),28:Stock(516,12,4.6),
    48:Stock(386,11,4.67),49:Stock(404,13,5.1),
    90:PORTRAIT,91:WIDE,92:PORTRAIT,93:PORTRAIT,94:WIDE,95:MACRO,
    96:Stock(653,13,4.51),97:WIDE
}


@dataclass(frozen=True)
class Take:
    name: str
    page: str
    first: int
    end: int

    @property
    def stock(self):
        return STOCK.get(int(self.name[:2]),STANDARD)

    @property
    def duration(self):
        return self.end-self.first

    def __contains__(self,f):
        return self.first<=f<self.end

    def frames(self,step=1,handles=0):
        a=self.first-handles
        b=self.end-1+handles
        frames=list(range(a,b+1,step))
        if frames[-1]!=b:
            frames.append(b)
        return frames

    def strip(self,n):
        if n==1:
            return [int((self.first+self.end-1)*.5)]
        return [round(self.first+i*(self.duration-1)/(n-1)) for i in range(n)]


EDGES=[round(frame(b)) for _,b,_ in CUTS]+[FRAMES]
TAKES=tuple(Take(name,page,EDGES[j],EDGES[j+1]) for j,(name,b,page) in enumerate(CUTS))
# Camera tests use the production lab and are outside the cut. Their frames have
# unique numbers so they never overwrite a film exposure, even in the same batch.
POST_MARKS=[delivery.STARTS[b-1] for _,b in delivery.CUTS]+[delivery.END]
POST=tuple(Take(name,'postal',POST_MARKS[i],POST_MARKS[i+1])
           for i,(name,b) in enumerate(delivery.CUTS))
STILLS=Take('96_playbill','playbill',7000,7005)
ORBIT=Take('97_bless_you','orbit',7100,7197)
STUDIES=(Take('90_goldfin','goldfin',6000,6144),*POST,STILLS,ORBIT)
PROGRAMMES={'Fathoms High':TAKES,'Wingbeat':(STUDIES[0],),'Special Delivery':POST}
assert EDGES[0]==0 and all(t.duration>0 for t in TAKES)
assert len(set(t.name for t in TAKES))==len(TAKES)


def programme(shots):
    """A contiguous edit belongs to exactly one of the three musical clocks."""
    if not shots:
        raise ValueError('Empty sequence')
    for title,reel in PROGRAMMES.items():
        if shots[0] in reel:
            start=reel.index(shots[0])
            if tuple(shots)==reel[start:start+len(shots)]:
                return title,reel
    raise ValueError('Select consecutive shots within a single piece')


def at(f):
    if not 0<=f<FRAMES:
        raise ValueError(f'Exposure {f} is outside the cut')
    return TAKES[bisect_right(EDGES,f)-1]


def select(which='all'):
    wanted=set()
    for slug in which.split(','):
        if slug=='all':
            return TAKES
        if '-' in slug and all(part.isdigit() for part in slug.split('-')):
            a,b=map(int,slug.split('-'))
            found=[t for t in (*TAKES,*STUDIES) if a<=int(t.name[:2])<=b]
            if not found:
                raise ValueError('Unknown take range '+slug)
            wanted.update(found)
        else:
            found=[t for t in (*TAKES,*STUDIES) if t.name==slug or t.page==slug or
                   (slug.isdigit() and int(t.name[:2])==int(slug))]
            if not found:
                raise ValueError('Unknown take '+slug)
            wanted.update(found)
    return tuple(t for t in (*TAKES,*STUDIES) if t in wanted)


if __name__=='__main__':
    for t in TAKES:
        print(f'{t.name:27} {t.page:10} {t.first:4} to {t.end-1:4}   {t.duration/FPS:5.2f}s')
