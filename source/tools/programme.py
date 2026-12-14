"""Print the house programme. No external fonts, code, server or download.
The pictures are embedded so moving the screening folder preserves every link.
"""
from base64 import b64encode
from dataclasses import dataclass
from html import escape
from pathlib import Path
from urllib.parse import quote
import json
import re

import cv2
from screen import ROOT
from pen import lettering,playbill,sleeve,star


HOUSE=ROOT/'screening'
FILE="Whistler's Reach.html"
FEATURE='Fathoms High'
TRIANGLE='<svg viewBox="0 0 18 18" aria-hidden="true"><path d="M3 1L17 9L3 17Z"/></svg>'


def icon(lines):
    return ('<svg viewBox="0 0 24 24" aria-hidden="true" stroke="currentColor" stroke-width="1.55" '
            'stroke-linecap="round" stroke-linejoin="round" fill="none">'+lines+'</svg>')


ARROW=icon('<path d="M6 18L18 6M6 6H18V18"/>')
BANK=icon('<path d="M2 11v3m4.9-8v13M12 3v18m5-13v9m5-6v3"/>')
NOTE=icon('<ellipse cx="5.25" cy="18.5" rx="3" ry="2.1" transform="rotate(-14 5.25 18.5)"/>'
          '<ellipse cx="17.2" cy="16" rx="3" ry="2.1" transform="rotate(-14 17.2 16)"/>'
          '<path d="M8.18 18.25V5.8L20.14 3.3V16M8.18 9.7L20.14 7.2"/>')
KEYS=icon('<rect x="2" y="4" width="20" height="16" rx="1.4"/><path d="M7 4v16M12 4v16M17 4v16"/>'
          '<path stroke-width="2.9" d="M7 5v7M12 5v7"/>')
FADERS=icon('<path d="M4 3v7m0 5v6M12 3v2m0 5v11M20 3v10m0 5v3"/>'
            '<rect x="1.4" y="10" width="5.2" height="5" rx="1.5"/>'
            '<rect x="9.4" y="5" width="5.2" height="5" rx="1.5"/>'
            '<rect x="17.4" y="13" width="5.2" height="5" rx="1.5"/>')
LISTEN=icon('<path fill="currentColor" stroke="none" d="M6 3L21 12L6 21Z"/>')
ORBIT=icon('<circle cx="12" cy="12" r="6.9"/><circle cx="20" cy="5" r="1.9"/>'
           '<path d="M17.2 5.9C13.9 6.4 7.1 10.4 4 13.4C.8 16.6 1.4 19 5.1 18.5'
           'C11.5 17.4 22.3 11.1 22.2 8.1"/>')
PART=icon('<path d="M12 6C9 3 5 3 2 4v15c3-1 7-1 10 2 3-3 7-3 10-2V4c-3-1-7-1-10 2v15"/>'
          '<path d="M5 8q2-.25 4 .8M5 12q2-.25 4 .8M15 8.8q2-1 4-.8M15 12.8q2-1 4-.8"/>')


@dataclass(frozen=True)
class Plates:
    feature: str='picture'
    mail: str='picture'
    fish: str='picture'
    aurora: str='pavilion'


@dataclass(frozen=True)
class Short:
    title: str
    desk: str
    frame: int
    duration: str
    text: str

    @property
    def file(self):
        return 'Extras/'+self.title+'.mp4'

    def item(self,plates):
        cover=photo(getattr(plates,self.desk),self.frame,660,90)
        return f"""<a href="{quote(self.file)}" class="short" data-screen="{escape(self.title)}">
<span class="shot"><img src="{cover}" alt="" width="660" height="300">
<span class="clock">{TRIANGLE}{self.duration}</span></span>
<div><h3>{escape(self.title)}</h3><p>{escape(self.text)}</p></div></a>"""


@dataclass(frozen=True)
class Entry:
    title: str
    graphic: str
    text: str
    audio: bool=False

    @property
    def file(self):
        return 'Music/'+self.title+'.flac' if self.audio else 'Extras/'+self.title+'.html'

    def item(self):
        action=f' data-screen="{escape(self.title)} · Score" data-audio' if self.audio else ''
        return (f'<a href="{quote(self.file)}" class="sound"{action}>{self.graphic}'
                f'<span><b>{escape(self.title)}</b><small>{escape(self.text)}</small></span>'
                f'{LISTEN if self.audio else ARROW}</a>')


SHORTS=(Short('Special Delivery','mail',6478,'0:30','Dot has a letter for you.'),
        Short('Wingbeat','fish',6082,'0:06','A flying fish in brass and enamel.'),
        Short('Pavilion','aurora',4354,'0:09','A harp plays the northern lights.'))
ROOM=(Entry('Fathoms High',NOTE,'Original score · 3:33',True),
      Entry('Special Delivery',BANK,'Original score · 0:30',True),
      Entry('Wingbeat',BANK,'Music box variation · 0:06',True),
      Entry('Pavilion',NOTE,'Harp variation · 0:09',True),
      Entry('The Wind Chest',KEYS,'Play the lighthouse with sixteen keys.'),
      Entry('Small Steps',FADERS,'Isolate Pip’s footsteps or the orchestra.'),
      Entry('Bless You!',ORBIT,'Circle a sneeze and play the bubbles.'),
      Entry('The Watch Call',PART,'Follow the piano part or print the music.'))


def still(batch,f,flags=cv2.IMREAD_COLOR):
    path=ROOT/'work'/batch/'frames'/f'{f:06}.png'
    if not path.exists():
        raise FileNotFoundError(path)
    img=cv2.imread(str(path),flags)
    if img is None or img.shape[1]*5!=img.shape[0]*11:
        raise ValueError('Invalid print '+str(path))
    return img


def photo(batch,f,width,quality):
    img=still(batch,f)
    if img.shape[1]<width:
        raise ValueError('Insufficient resolution')
    img=cv2.resize(img,(width,width*5//11),interpolation=cv2.INTER_AREA)
    return embedded(img,quality)


def embedded(img,quality):
    ok,webp=cv2.imencode('.webp',img,[cv2.IMWRITE_WEBP_QUALITY,quality])
    if not ok:
        raise IOError('Cover image')
    return 'data:image/webp;base64,'+b64encode(webp).decode('ascii')


def html(plates,captions):
    source=Path(__file__).with_name('programme.html').read_text(encoding='utf8')
    fields=dict(PLATE=photo(plates.feature,7000,1232,97),LOGO=lettering(True,byline=True),
                ICON=b64encode((ROOT/'assets/icon.svg').read_bytes()).decode('ascii'),
                SLEEVE=embedded(sleeve(still(plates.feature,7001)),94),
                FILM=quote(FEATURE+'.mp4'),TRIANGLE=TRIANGLE,ARROW=ARROW,STAR=star(28),
                SHORTS='\n'.join(s.item(plates) for s in SHORTS),MUSIC='\n'.join(e.item() for e in ROOM),
                CAPTIONS=json.dumps(captions,separators=(',',':'),ensure_ascii=False).replace('<','\\u003c'))
    return re.sub(r'\[\[([A-Z]+)\]\]',lambda m:fields[m[1]],source)


def assets():
    yield FEATURE+'.mp4'
    yield 'Camera Book.html'
    yield 'From the Pit.html'
    yield 'Artwork/A visitor.svg'
    yield 'Book/000153-model.webp'
    yield 'Book/000153-print.webp'
    for obj in SHORTS+ROOM:
        yield obj.file


def print_art(plates=Plates(),directory=HOUSE/'Artwork'):
    directory.mkdir(parents=True,exist_ok=True)
    poster=playbill(still(plates.feature,7000,cv2.IMREAD_UNCHANGED))
    if not cv2.imwrite(str(directory/'Fathoms High.png'),poster):
        raise IOError('Poster export failed')
    for name,stacked in [('Title',False),('Playbill',True)]:
        paths=lettering(stacked,'#fff3cc',byline=stacked)
        paths=paths.replace('aria-hidden="true"','role="img" aria-label="Fathoms High"')
        (directory/(name+'.svg')).write_text(paths,encoding='utf8')
    print('Playbill',poster.shape,poster.dtype,flush=True)


def generate(captions,plates=Plates(),output=HOUSE):
    for name in assets():
        if not (output/name).is_file():
            raise FileNotFoundError(output/name)
    print_art(plates,output/'Artwork')
    doc=html(plates,captions)
    (output/FILE).write_text(doc,encoding='utf8')
    print(output/FILE,len(doc),'characters',flush=True)
