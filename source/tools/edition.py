"""Print the repository edition directly from the 16-bit originals.
The full-size local screening and its lossless archive stay in their own folders.
"""
from dataclasses import dataclass
import argparse
import hashlib
import os
import shutil
import subprocess
import json

from screen import ROOT,FPS,random_access,rec709,roll,transfer
from deliver import FILMS,Print
from editorial import select,TAKES,POST
from programme import HOUSE,FEATURE,FILE,assets
from contactbook import HERO
from projection import REPORT,check,format_check

CINEMA=ROOT/'cinema'
LIMIT=100*2**20
RUN=['ffmpeg','-hide_banner','-v','error','-nostdin','-y','-xerror']


@dataclass(frozen=True)
class Edition(Print):
    @property
    def movie(self):
        return CINEMA/(self.title+'.mp4')


FILM=Edition(**vars(FILMS['feature']))


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').digest()


def audio_bits(path):
    return subprocess.check_output([*RUN,'-i',path,'-map','0:a:0','-vn','-c:a','copy',
                                    '-f','hash','-hash','sha256','-'])


def keyframes(path):
    packets=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0',
        '-show_entries','packet=pts_time,flags','-of','json',path]))['packets']
    sync={round(float(p['pts_time'])*FPS) for p in packets if 'K' in p['flags']}
    missing={t.first for t in TAKES}-sync
    if missing:
        raise ValueError('Missing random access at '+str(sorted(missing)))


def project():
    film=FILM
    if film.prints()!=(1232,560):
        raise ValueError('Use the initial 1232 × 560 viewing prints for the repository edition')
    original=FILMS['feature'].movie
    format_check(original,film.frames)
    duration=film.frames/FPS
    REPORT.mkdir(parents=True,exist_ok=True)
    CINEMA.mkdir(exist_ok=True)
    tmp=film.movie.with_suffix('.incomplete.mp4')
    video=roll()
    profile=['-map','0:v:0','-vf',rec709(duration),'-c:v','libx264','-threads','12',
             '-preset','veryslow','-profile:v','high','-g','120','-b:v','3440k',
             '-x264-params','aq-mode=2:qcomp=0.65:aq-strength=0.92',
             *random_access(select(film.shot),film.start,film.end),
             '-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-color_range','tv',
             '-passlogfile',REPORT/'cinema']
    print('Measuring the shot budgets',flush=True)
    transfer(film.sequence,film.start,film.end,[*RUN,*video,*profile,'-pass','1','-an','-f','null','-'])
    print('Printing the film and transferring the original audio stream',flush=True)
    transfer(film.sequence,film.start,film.end,[*RUN,*video,'-i',original,*profile,'-pass','2','-map','1:a:0',
        '-c:a','copy','-metadata','title='+film.title,'-metadata','artist=Astra',
        '-metadata','comment=Fathoms High · Album edition · 24 fps','-movflags','+faststart',tmp])
    if tmp.stat().st_size>=LIMIT:
        raise ValueError('Album print exceeds single-file budget')
    format_check(tmp,film.frames)
    keyframes(tmp)
    if audio_bits(tmp)!=audio_bits(original):
        raise ValueError('Audio changed in transfer')
    os.replace(tmp,film.movie)
    print(film.movie,film.movie.stat().st_size,'bytes, 51 key shots, bit-identical AAC',flush=True)


def quality():
    REPORT.mkdir(parents=True,exist_ok=True)
    check('cinema',FILM)
    duration=FILM.frames/FPS
    graph=(f'[1:v]{rec709(duration)},settb=1/24,setpts=N[ref];[0:v]settb=1/24,setpts=N[print];'
           '[print][ref]libvmaf=log_fmt=json:log_path=cinema-metrics.json:n_threads=8[v]')
    transfer(FILM.sequence,FILM.start,FILM.end,[*RUN,'-i',FILM.movie,*roll(),'-filter_complex',graph,
                    '-map','[v]','-f','null','-'],cwd=REPORT)
    results=json.loads((REPORT/'cinema-metrics.json').read_text())
    if len(results['frames'])!=FILM.frames:
        raise ValueError('Incomplete reference comparison')
    weakest=min(results['frames'],key=lambda r:r['metrics']['vmaf'])['frameNum']
    print('VMAF',results['pooled_metrics']['vmaf'],'lowest frame',weakest,flush=True)


def inventory():
    """An explicit list keeps review files, drafts and local paths out of the book."""
    items={*assets(),FILE,'Artwork/Album.png','Artwork/Fathoms High.png',
           'Artwork/Playbill.svg','Artwork/Title.svg','Music/The Watch Call.pdf','Music/The Watch Call.mid'}
    for f in FILMS.values():
        items.add('Captions/'+f.title+'.en.vtt')
    for t in (*TAKES,*POST):
        for step in ('model','set','sky','print'):
            items.add(f'Book/{HERO[t.name]:06}-{step}.webp')
    return sorted(items)


def bind():
    CINEMA.mkdir(exist_ok=True)
    paths=inventory()
    for name in paths:
        if name==FEATURE+'.mp4':
            continue
        src,dst=HOUSE/name,CINEMA/name
        if not src.is_file() or not 0<src.stat().st_size<LIMIT:
            raise ValueError(src)
        dst.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(src,dst)
        if digest(src)!=digest(dst):
            raise ValueError('Transfer failed '+name)
    files={p.relative_to(CINEMA).as_posix() for p in CINEMA.rglob('*') if p.is_file()}
    extra=files-set(paths)-{'SHA256SUMS'}
    if extra:
        raise ValueError('Review unlisted files '+str(extra))
    format_check(FILM.movie,FILM.frames)
    if audio_bits(FILM.movie)!=audio_bits(FILMS['feature'].movie):
        raise ValueError('Print the updated film before binding')
    hashes=[digest(CINEMA/name).hex()+'  '+name for name in paths]
    (CINEMA/'SHA256SUMS').write_text('\n'.join(hashes)+'\n',encoding='utf8',newline='\n')
    print('Bound',len(paths),'files,',round(sum((CINEMA/p).stat().st_size for p in paths)/2**20,2),'MiB',flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('parts',nargs='*',metavar='PART',help='film, quality, bind. Runs all three by default.')
    opts=p.parse_args()
    if set(opts.parts)-{'film','quality','bind'}:
        p.error('Choose film, quality or bind')
    for part in opts.parts or ('film','quality','bind'):
        {'film':project,'quality':quality,'bind':bind}[part]()
