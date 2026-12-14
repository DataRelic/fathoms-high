"""Check the viewing copy locally. Decode the resulting MP4, measure
every image against the encoder input, and correlate stereo with the printed mix.
"""
from fractions import Fraction
import argparse
import json
import subprocess

import numpy as np
import soundfile as sf
from scipy.signal import correlate
import soxr
import pyloudnorm as pyln
from deliver import FILMS
from screen import ROOT,inspect,rec709,FPS,roll,transfer


RATE=48000
REPORT=ROOT/'work'/'inspection'


def require(truth,detail):
    if not truth:
        raise ValueError(detail)


def format_check(path,n):
    info=inspect(path)
    video,audio=info['video'],info['audio']
    for key,expected in dict(width=1232,height=560,codec_name='h264',color_space='bt709',color_range='tv',
                             color_primaries='bt709',color_transfer='bt709',pix_fmt='yuv420p',
                             r_frame_rate='24/1',avg_frame_rate='24/1',nb_frames=str(n)).items():
        require(video.get(key)==expected,(path.name,key,video.get(key),expected))
    require((audio['codec_name'],audio['sample_rate'],audio['channels'])==('aac','48000',2),audio)
    require(int(audio['bit_rate'])>200000,'Audio data rate')
    require(abs(float(audio['duration'])-n/FPS)<.001,'Audio clock')
    frames=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0',
            '-show_entries','packet=pts,duration','-of','json',path]))['packets']
    tick=Fraction(video['time_base'])
    order=sorted((Fraction(int(pkt['pts']))*tick*FPS,Fraction(int(pkt['duration']))*tick*FPS) for pkt in frames)
    require(order==[(i,1) for i in range(n)],'Inconsistent presentation timestamps')
    return dict(frames=n,frame_rate=FPS,audio_kbit_s=round(int(audio['bit_rate'])/1000,1))


def projection(key,film):
    target=REPORT/(key+'-psnr.txt')
    duration=film.frames/FPS
    graph=(f'[1:v]{rec709(duration,film.fade)}[ref];[0:v][ref]'
           f'psnr=stats_file={target.name}:stats_version=2:shortest=1[out]')
    transfer(film.sequence,film.start,film.end,
          ['ffmpeg','-v','error','-xerror','-nostdin','-y','-i',film.movie,*roll(),
           '-filter_complex',graph,'-map','[out]','-f','null','-'],cwd=REPORT)
    rows=[dict(pair.split(':',1) for pair in line.split())
          for line in target.read_text().splitlines() if line.startswith('n:')]
    require(len(rows)==film.frames,('decoded picture count',len(rows),film.frames))
    luma=np.array([float(row['psnr_y']) for row in rows])
    lowest=film.start+int(np.argmin(luma))
    return dict(worst_y_db=float(luma.min()),worst_frame=lowest,median_y_db=round(float(np.median(luma)),2))


def power(x):
    return np.mean(x*x,dtype=np.float64)


def sound(film):
    decoded=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-xerror','-nostdin',
        '-i',film.movie,'-vn','-map','0:a:0','-c:a','pcm_f32le','-f','f32le','-']),'<f4').reshape(-1,2)
    n=film.frames*(RATE//FPS)
    require(n<=len(decoded)<n+1024,('AAC tail',len(decoded)-n))
    x=decoded[:n]
    require(np.isfinite(x).all(),'non-finite sample')
    master,sr=sf.read(film.audio,dtype='float32',always_2d=True)
    require(sr==RATE and len(master)==n,'mix length')
    if film.fade:
        m=round(film.fade*RATE)
        master[-m:]*=np.linspace(1.,0.,m,endpoint=False)[:,None]
    meter=pyln.Meter(RATE)
    peaks=[]
    for i in range(0,len(x),RATE*5):
        high=soxr.resample(x[max(0,i-384):i+RATE*5+384],RATE,RATE*4)
        peaks.append(np.max(np.abs(high)))
    delay=[]
    margin=4096
    # In each third of the reel use the highest-energy one-second excerpt.
    for start,end in zip(np.linspace(0,n,4,dtype=int)[:-1],np.linspace(0,n,4,dtype=int)[1:]):
        p=max(range(start+margin,end-RATE-margin,RATE//4),key=lambda i:power(master[i:i+RATE]))
        for ch in range(2):
            sync=correlate(x[p-margin:p+RATE+margin,ch],master[p:p+RATE,ch],mode='valid',method='fft')
            delay.append(int(sync.argmax())-margin)
    require(max(map(abs,delay))<=1,('channel delays in samples',delay))
    snr=[round(10*np.log10(power(master[:,ch])/power(master[:,ch]-x[:,ch])),2) for ch in range(2)]
    return dict(delay_samples=delay,dbtp=round(float(20*np.log10(max(peaks))),3),
                lufs=round(float(meter.integrated_loudness(x)),2),snr_db=[float(i) for i in snr],
                stereo_correlation=round(float(np.corrcoef(x.T)[0,1]),4))


def check(name,film):
    result=format_check(film.movie,film.frames)
    result.update(sound(film))
    result.update(projection(name,film))
    print(name,json.dumps(result),flush=True)
    (REPORT/(name+'.json')).write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('films',nargs='*',metavar='FILM',help='One or more of '+', '.join(FILMS)+'. Checks all by default.')
    args=p.parse_args()
    if set(args.films)-FILMS.keys():
        p.error('Unknown film, choose from '+', '.join(FILMS))
    REPORT.mkdir(parents=True,exist_ok=True)
    for key in args.films or FILMS:
        check(key,FILMS[key])
