"""Five unbound pages. A self-contained, spoiler-free sampler for the journal."""
from base64 import b64encode
from pathlib import Path
import json
import cv2
from camera_book import ROOT,PAGES,PICTURE,card,picture,webp,lettering,star,select
from screen import encode

DESK=ROOT/'work/previews/leaves'
STILLS=('model','set','sky')
PROOF=ROOT/'journal/Five pages.html'


def data(kind,content):
    return 'data:'+kind+';base64,'+b64encode(content).decode('ascii')


def page(t):
    row=card(t)
    f=row['frame']
    def small(frame):
        rgb=cv2.resize(frame,(968,440),interpolation=cv2.INTER_AREA)
        return data('image/webp',webp(rgb,94))
    stills={name:small(picture(PAGES/f'{f:06}-{name}.webp')) for name in STILLS}
    image=small(picture(PICTURE/'frames'/f'{f:06}.png'))
    clip=DESK/(t.name+'.mp4')
    encode('picture',t.name,clip,ROOT/'audio/Fathoms High - soundtrack.wav',
           crf=17.,title=row['slug'],width=726)
    return dict(row,image=image,video=data('video/mp4',clip.read_bytes()),stills=stills,source=None,plate=None)


def bind():
    rows=[page(t) for t in select('2,4,10,13,23')]
    template=Path(__file__).with_name('camera_book.html').read_text(encoding='utf8')
    text=template.replace('@@INK@@',lettering()).replace('@@COMPASS@@',star(20))
    text=text.replace('@@HOUSE@@','../README.md').replace('@@FRAMES@@',json.dumps(rows,ensure_ascii=False,separators=(',',':')))
    PROOF.parent.mkdir(exist_ok=True,parents=True)
    PROOF.write_text(text,encoding='utf8')
    print('Five pages',PROOF.stat().st_size,'bytes')


if __name__=='__main__':
    bind()
