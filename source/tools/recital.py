"""A portable two-hand practice score. A single four-channel recording keeps
both independent stereo hands on the same clock, even while changing tempo.
"""
from base64 import b64encode
from io import BytesIO
from pathlib import Path
import argparse
import json
import re
import shutil

import numpy as np
import soundfile as sf

from backstage import house_style,HOUSE
from pen import lettering,star
from bookplate import keeper,visitor
from engrave import score,print_music
from part import print_part
from keepsake import session,NAME,OUT,BARS,LENGTH,strokes,SR,ROOT


def data(b):
    return b64encode(b).decode('ascii')


def recording():
    # The surround pair carries only the left hand. Channels 1 and 2 are
    # the right. The player sums them to an ordinary stereo listening pair.
    r,l,total=(sf.read(OUT/(name+'.wav'),dtype='int32')[0] for name in ('Right','Left',NAME))
    if np.max(np.abs((r.astype(np.int64)+l)-total))>512 or len(r)!=round(LENGTH*SR):
        raise ValueError('The hands must add up to the performance')
    # 16-bit, losslessly packed, with TPDF dither just before quantization.
    bus=np.column_stack((r,l)).astype(np.float64)/65536.
    rng=np.random.default_rng(903)
    for channel in bus.T:
        channel+=rng.random(len(channel))-rng.random(len(channel))
    pcm=np.rint(bus).astype('int16')
    c=BytesIO()
    sf.write(c,pcm,SR,format='FLAC',subtype='PCM_16')
    if not np.array_equal(pcm,sf.read(BytesIO(c.getvalue()),dtype='int16')[0]):
        raise ValueError('Bad multichannel packing')
    return data(c.getvalue())


def print_player(path,tape=True):
    here=path.parent.resolve()==HOUSE/'Extras'
    if tape:
        session()
    xml=score(4)
    systems=print_music(xml)
    pocket=print_music(score(2),1110,10)
    (OUT/(NAME+'.mei')).write_text(xml,encoding='utf-8')
    (OUT/(NAME+'.svg')).write_text(systems,encoding='utf-8')
    music=HOUSE/'Music' if here else OUT
    pdf=music/(NAME+'.pdf')
    midi=OUT/(NAME+'.mid')
    print_part(systems,pdf)
    if here:
        shutil.copyfile(midi,music/midi.name)
    cues=[dict(id=s.label,start=round(s.start,5),stop=round(s.stop,5),hand=s.hand,
               bar=s.bar) for s in strokes()]
    source=Path(__file__).with_suffix('.html').read_text(encoding='utf-8')
    fields=dict(WIDE=systems,SMALL=pocket,PIP=keeper().svg('pip'),PURL=visitor().svg('purl'),
                WORDMARK=lettering(False),STAR=star(15),
                RECORD=recording(),MIDI=data(midi.read_bytes()),PDF=data(pdf.read_bytes()),
                CUES=json.dumps(dict(keys=cues,bars=BARS.tolist(),duration=LENGTH),separators=(',',':')))
    page=re.sub(r'\[\[([A-Z]+)\]\]',lambda m:fields[m[1]],source)
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(house_style(page,NAME,path),encoding='utf-8')
    print('Recital copy',len(page),'characters',path,flush=True)


if __name__=='__main__':
    cmd=argparse.ArgumentParser()
    cmd.add_argument('--out',type=Path,default=HOUSE/'Extras'/(NAME+'.html'))
    cmd.add_argument('--from-tape',action='store_true',help='Use the recorded hand stems')
    args=cmd.parse_args()
    print_player(args.out,not args.from_tape)
