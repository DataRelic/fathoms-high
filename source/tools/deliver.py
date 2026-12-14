"""Local printing press. Only consumes completed RGB frames and sound sessions.
'all' builds the portable theatre. 'masters' additionally preserves both full edits
as seekable lossless 16-bit RGB with 24-bit PCM in the separate masters folder.
"""
from dataclasses import dataclass
from pathlib import Path
import argparse
import os
import shutil
import struct
import subprocess
import sys

from screen import ROOT,encode,FPS,inspect,roll,transfer
from editorial import select
from programme import HOUSE,FEATURE,generate,Plates
from captions import export


AUDIO=ROOT/'audio'
ARCHIVE=ROOT/'masters'
TOOLS=Path(__file__).parent


@dataclass(frozen=True)
class Print:
    title: str
    shot: str
    audio: Path
    batch: str='picture'
    fade: float=0.

    @property
    def movie(self):
        path=HOUSE if self.title==FEATURE else HOUSE/'Extras'
        return path/(self.title+'.mp4')

    @property
    def master(self):
        return ARCHIVE/(self.title+'.mkv')

    @property
    def sequence(self):
        return ROOT/'work'/self.batch/'frames'

    @property
    def start(self):
        return select(self.shot)[0].first

    @property
    def end(self):
        return select(self.shot)[-1].end

    @property
    def frames(self):
        return self.end-self.start

    def prints(self):
        """Reject a mixed proof and master roll before launching the encoder."""
        dims=None
        for f in range(self.start,self.end):
            path=self.sequence/f'{f:06}.png'
            with path.open('rb') as src:
                header=src.read(26)
            if header[:8]!=b'\x89PNG\r\n\x1a\n':
                raise ValueError(path)
            w,h,bits,mode=struct.unpack('>IIBB',header[16:26])
            if bits!=16 or mode!=2 or w*5!=h*11 or w%22 or (dims and dims!=(w,h)):
                raise ValueError(f'Invalid print {path}, expected 16-bit 11:5 RGB')
            dims=w,h
        return dims

    def screening(self):
        self.prints()
        encode(self.batch,self.shot,self.movie,audio=self.audio,preset='slower',crf=12.,
               audio_first=self.start,fade_out=self.fade,title=self.title)

    def archive(self):
        if self.fade:
            raise ValueError('Only archive a completed edit')
        import soundfile as sf
        w,h=self.prints()
        audio=sf.info(self.audio)
        if (audio.frames,audio.channels,audio.samplerate,audio.subtype)!=(self.frames*2000,2,48000,'PCM_24'):
            raise ValueError(self.audio)
        ARCHIVE.mkdir(parents=True,exist_ok=True)
        free=shutil.disk_usage(ARCHIVE).free
        # Retain workstation headroom even if every pixel compressed poorly.
        if free<w*h*6*self.frames+audio.frames*6+14*2**30:
            raise RuntimeError('Not enough room for a second lossless copy')
        tmp=self.master.with_suffix('.incomplete.mkv')
        args=['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-y','-xerror',*roll(),
              '-i',self.audio,'-map','0:v:0','-map','1:a:0','-map_metadata','-1','-c:v','ffv1',
              '-level','3','-g','1','-coder','1','-context','1','-slices','16','-slicecrc','1',
              '-threads','10','-vf','format=gbrp16le,setparams=range=pc:color_primaries=bt709:color_trc=iec61966-2-1:colorspace=gbr',
              '-pix_fmt','gbrp16le','-colorspace','rgb','-color_range','pc',
              '-color_primaries','bt709','-color_trc','iec61966-2-1','-c:a','pcm_s24le',
              '-metadata','title='+self.title,'-metadata','artist=Astra',
              '-metadata','comment=Original 16-bit sRGB print and stereo master',tmp]
        print('Lossless transfer',self.title,flush=True)
        transfer(self.sequence,self.start,self.end,args)
        v=inspect(tmp)['video']
        if (v.get('color_space'),v.get('color_range'),v.get('color_primaries'),v.get('color_transfer'),
                v.get('pix_fmt'))!=('gbr','pc','bt709','iec61966-2-1','gbrp16le'):
            raise ValueError('Missing sRGB or 16-bit metadata on archive')
        # Compare hashes of canonical packed RGB and PCM, decoded by independent demuxers.
        def digest(inputs,output):
            return subprocess.check_output(['ffmpeg','-hide_banner','-loglevel','error','-xerror',
                    '-nostdin',*inputs,*output,'-f','hash','-hash','sha256','-'],text=True).strip()
        rgb=['-map','0:v:0','-pix_fmt','rgb48le','-c:v','rawvideo','-fps_mode','passthrough']
        pcm=['-map','0:a:0','-c:a','pcm_s24le']
        expected=transfer(self.sequence,self.start,self.end,
                ['ffmpeg','-hide_banner','-loglevel','error','-xerror','-nostdin',*roll(),
                 *rgb,'-f','hash','-hash','sha256','-'])
        if digest(['-i',tmp],rgb)!=expected:
            raise ValueError('Lossless pictures differ')
        if digest(['-i',tmp],pcm)!=digest(['-i',self.audio],pcm):
            raise ValueError('Lossless sound differs')
        os.replace(tmp,self.master)
        print('Verified every pixel and PCM sample',self.master,self.master.stat().st_size,flush=True)


FILMS={
    'feature':Print(FEATURE,'all',AUDIO/'Fathoms High - soundtrack.wav'),
    'postal':Print('Special Delivery','postal',AUDIO/'Special Delivery/Special Delivery - soundtrack.wav'),
    'wingbeat':Print('Wingbeat','90',AUDIO/'Studies/Wingbeat - soundtrack.wav'),
    'pavilion':Print('Pavilion','46-47',AUDIO/'Studies/Pavilion - score.wav','pavilion',.32),
}


def music_room():
    extras=HOUSE/'Extras'
    for script,output in [('foleyroom','Small Steps'),('windchest','The Wind Chest'),('bless','Bless You!')]:
        subprocess.run([sys.executable,TOOLS/(script+'.py'),'picture','--width','1232',
                        '--out',extras/(output+'.html')],cwd=ROOT,check=True)
    subprocess.run([sys.executable,TOOLS/'recital.py'],cwd=ROOT,check=True)
    subprocess.run([sys.executable,TOOLS/'album.py'],cwd=ROOT,check=True)
    subprocess.run([sys.executable,TOOLS/'pit.py'],cwd=ROOT,check=True)


def book():
    """Gather the inspection renders as well as the two versions of the book."""
    from studio import BLENDER,command,headroom
    headroom()
    command([BLENDER,'-b','--factory-startup','-t','12','--python-exit-code','1',
             '-P',TOOLS/'plaster.py','--','1-51,postal'])
    command([sys.executable,TOOLS/'camera_book.py','--house'])


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('parts',nargs='+',choices=['all',*FILMS,'music','book','programme','masters','feature-master','postal-master'])
    options=p.parse_args()
    parts=set(options.parts)
    if 'all' in parts:
        parts.update([*FILMS,'music','book','programme'])
    for label,project in FILMS.items():
        if label in parts:
            project.screening()
    if 'music' in parts:
        music_room()
    if 'book' in parts:
        book()
    if 'programme' in parts:
        generate(export(HOUSE/'Captions'),Plates())
    for key in ('feature','postal'):
        if 'masters' in parts or key+'-master' in parts:
            FILMS[key].archive()


if __name__=='__main__':
    main()
