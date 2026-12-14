"""Local 24 fps projection. Audio boundaries use the identical conductor exposure numbers."""
from pathlib import Path
import sys
import argparse
import os
import json
import subprocess

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'source'))
from editorial import select, programme, FPS


def roll():
    """A bounded roll. Disjoint films share the frame-number space on disk."""
    return ['-f','image2pipe','-framerate',str(FPS),'-c:v','png','-i','pipe:0']


def transfer(folder,first,end,command,*,cwd=None):
    """Supply only the requested PNGs, in order, with a real EOF at the cut.
    FFmpeg's numbered image reader can probe ahead into an unrelated sequence
    and report missing files in the gap. The only stdout here is a short hash.
    """
    if end<=first:
        raise ValueError('No frames selected')
    with subprocess.Popen(command,cwd=cwd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,
                          creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0)) as p:
        try:
            with p.stdin as pipe:
                for f in range(first,end):
                    pipe.write((folder/f'{f:06}.png').read_bytes())
        except BrokenPipeError as exc:
            raise RuntimeError(f'FFmpeg closed the stream at {f}') from exc
        data=p.stdout.read()
        if p.wait():
            raise subprocess.CalledProcessError(p.returncode,command)
    return data.decode().strip()


def inspect(path):
    data=subprocess.check_output(['ffprobe','-v','error','-print_format','json','-show_streams',str(path)])
    streams=json.loads(data)['streams']
    return {s['codec_type']:s for s in streams}


def rec709(duration,fade_out=0.,width=None):
    """The exact feed to the delivery encoder, also used to inspect the recovered print."""
    if width is not None and (width<88 or width%22):
        raise ValueError('An 11:5 video needs an even width divisible by 22')
    size=f'w={width}:h={width*5//11}:' if width else ''
    video='scale='+size+'out_color_matrix=bt709:in_range=full:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p'
    if fade_out:
        video+=f',fade=out:st={duration-fade_out:.8f}:d={fade_out:.8f}'
    # The PNG decoder does not supply primaries or a transfer characteristic.
    return video+',setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709'


def random_access(chosen,first,end):
    """Give the camera book a seekable frame at the start of each shot."""
    times=[(t.first-first)/FPS for t in chosen if first<t.first<end]
    if not times:
        return []
    return ['-force_key_frames',','.join(f'{x:.8f}' for x in times),'-forced-idr','1']


def encode(name,takes,destination,audio=None,crf=14.,preset='slow',fade_out=0.,first=None,end=None,
           audio_first=None,title=None,width=None):
    chosen=select(takes)
    production,reel=programme(chosen)
    first=chosen[0].first if first is None else first
    end=chosen[-1].end if end is None else end
    if first<chosen[0].first or end>chosen[-1].end or first>=end:
        raise ValueError('Outside selected sequence')
    audio_zero=reel[0].first if audio_first is None else audio_first
    if first<audio_zero:
        raise ValueError('Audio begins after the picture')
    n=end-first
    span=n/FPS
    directory=ROOT/'work'/name/'frames'
    for f in range(first,end):
        path=directory/f'{f:06}.png'
        if not path.is_file():
            raise FileNotFoundError(path)
    destination=Path(destination)
    destination.parent.mkdir(exist_ok=True,parents=True)
    part=destination.with_suffix('.incomplete.mp4')
    command=['ffmpeg','-v','warning','-hide_banner','-y','-xerror','-nostdin',*roll()]
    if audio:
        source=inspect(audio)['audio']
        if int(source['sample_rate'])!=48000 or int(source['channels'])!=2:
            raise ValueError('Mix must be a stereo 48 kHz stream')
        if round(float(source['duration'])*48000)<(end-audio_zero)*2000:
            raise ValueError('Audio ends before the picture')
        command.extend(['-i',str(audio)])
    video=rec709(span,fade_out,width)
    command.extend(['-map','0:v:0','-vf',video,'-c:v','libx264','-preset',preset,'-crf',str(crf),
            *random_access(chosen,first,end),
            '-profile:v','high','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709',
            '-color_range','tv','-g','144','-threads','12','-metadata','title='+(title or production),
            '-metadata','artist=Astra','-metadata','comment=Private screening print · 24 fps'])
    if audio:
        sound=f'atrim=start_sample={(first-audio_zero)*2000}:end_sample={(end-audio_zero)*2000},asetpts=PTS-STARTPTS'
        if fade_out:
            sound+=f',afade=out:st={span-fade_out:.9f}:d={fade_out:.9f}'
        command.extend(['-map','1:a:0','-af',sound,'-c:a','aac','-b:a','320k','-ac','2','-ar','48000'])
    command.extend(['-movflags','+faststart','-t',f'{span:.9f}',str(part)])
    transfer(directory,first,end,command)
    streams=inspect(part)
    v=streams['video']
    assert int(v['nb_frames'])==n and v['r_frame_rate']=='24/1', v
    if any(v.get(k)!='bt709' for k in ('color_space','color_transfer','color_primaries')) or v.get('color_range')!='tv':
        raise ValueError('Missing Rec.709 or range metadata')
    if audio:
        a=streams['audio']
        assert a['channels']==2 and int(a['sample_rate'])==48000, a
        assert abs(float(a['duration'])-span)<.023, a['duration']
    os.replace(part,destination)
    print(destination,f"{n} frames, {v['width']} x {v['height']}, {span:.4f} s")


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('set')
    p.add_argument('takes')
    p.add_argument('file',type=Path)
    p.add_argument('--audio',type=Path)
    p.add_argument('--title')
    p.add_argument('--crf',type=float,default=14.)
    p.add_argument('--preset',default='slow')
    p.add_argument('--fade',type=float,default=0.)
    p.add_argument('--start',type=int)
    p.add_argument('--end',type=int)
    o=p.parse_args()
    encode(o.set,o.takes,o.file,o.audio,o.crf,o.preset,o.fade,o.start,o.end,title=o.title)
