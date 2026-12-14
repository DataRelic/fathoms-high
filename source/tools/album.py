"""The four concert versions on a single sleeve. Build local 24-bit FLACs.
The carriage solo is reseated with the ensemble for listening away from the film.
"""
from pathlib import Path
import json
import struct
import sys
import subprocess
import os

import cv2
from screen import ROOT,inspect
from pen import sleeve
from programme import HOUSE,Plates,still

sys.path.insert(0,str(ROOT/'source/sound'))
from room import Room,sf,SR,freq,note,np
from record import write_master
from delivery import ORIGIN,END
from railway import PLATFORM
from rail import gong

AUDIO=ROOT/'audio'
POST='Special Delivery'
TRACKS={
    'Fathoms High':AUDIO/'Fathoms High - score.wav',
    POST:AUDIO/POST/'Special Delivery - concert.wav',
    'Wingbeat':AUDIO/'Studies/Wingbeat - score.wav',
    'Pavilion':AUDIO/'Studies/Pavilion - score.wav',
}


def solo():
    # Two striking bells live on the actual carriage. The album plays them
    # on the stationary stage instead of retaining rail noise and Doppler.
    group=Room(ORIGIN,END,9022)
    for strike in PLATFORM:
        tone=gong(group.rng,freq(note(strike.pitch)))
        group.put(strike.at,tone,-30.72,.27*strike.end,.347,label='tram')
    bells=group.render(1.817)
    score,sr=sf.read(AUDIO/POST/(POST+' - score.wav'),dtype='float32')
    if sr!=SR or bells.shape!=score.shape:
        raise ValueError('The carriage is out of time')
    write_master(score+bells,TRACKS[POST],target=-17.4)


def index_recording(path):
    """Give even the quiet tail a direct seek point in local media players.

    The native FLAC muxer writes the cover and tags without a seek table.
    RFC 9639 §8.5 offsets start at the first audio frame, after all tags.
    """
    data=path.read_bytes()
    if data[:8]!=b'fLaC\x00\x00\x00\x22':
        raise ValueError('Unexpected FLAC stream information')
    cursor=42
    while True:
        code=data[cursor]
        if code&127==3:
            raise ValueError('Duplicate FLAC seek table')
        cursor+=4+int.from_bytes(data[cursor+1:cursor+4],'big')
        if code&128:
            break
    packets=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','a:0',
            '-show_entries','packet=pts,pos,duration','-of','json',path]))['packets']
    table=bytearray()
    first=0
    for row in packets:
        start,pos,count=(int(row[k]) for k in ('pts','pos','duration'))
        if (start!=first or (start==0 and pos!=cursor) or count<=0 or
                data[pos:pos+2] not in (b'\xff\xf8',b'\xff\xf9')):
            raise ValueError('Unexpected audio packet '+str(row))
        table.extend(struct.pack('>QQH',start,pos-cursor,count))
        first+=count
    if first!=sf.info(path).frames:
        raise ValueError('Incomplete FLAC index')
    header=b'\x03'+len(table).to_bytes(3,'big')
    path.write_bytes(data[:42]+header+table+data[42:])


def lossless(source,path,image,title,index):
    tmp=path.with_suffix('.tmp.flac')
    meta={'title':title,'artist':'Astra','composer':'Astra','album_artist':'Astra',
          'album':'Fathoms High (Original Music)','genre':'Soundtrack','track':f'{index}/{len(TRACKS)}'}
    args=['ffmpeg','-loglevel','error','-hide_banner','-y','-i',source,'-i',image,
          '-map','0:a:0','-map','1:v:0','-map_metadata','-1','-c:a','flac','-compression_level','8',
          '-c:v','mjpeg','-pix_fmt','yuvj444p','-q:v','1','-disposition:v','attached_pic',
          '-metadata:s:v','title=Fathoms High','-metadata:s:v','comment=Cover (front)']
    for k,v in meta.items():
        args+=['-metadata',f'{k}={v}']
    subprocess.run([*args,tmp],check=True)
    index_recording(tmp)
    streams=inspect(tmp)
    if (not streams['video']['disposition']['attached_pic'] or
            int(streams['audio']['bits_per_raw_sample'])!=24):
        raise ValueError('Missing art or bit depth')
    # Integer round trip including the final tail, before replacing a previous master.
    with sf.SoundFile(source) as pcm, sf.SoundFile(tmp) as decoded:
        if (pcm.samplerate,pcm.channels,decoded.samplerate,decoded.channels,pcm.frames)!=(SR,2,SR,2,decoded.frames):
            raise ValueError('Rate, length or channel mismatch')
        for block in pcm.blocks(blocksize=SR,dtype='int32'):
            if not np.array_equal(block,decoded.read(len(block),dtype='int32')):
                raise ValueError('Lossy transfer '+title)
        for sample in (pcm.frames-9000,pcm.frames//2,0):
            pcm.seek(sample)
            decoded.seek(sample)
            if not np.array_equal(pcm.read(8192,dtype='int32'),decoded.read(8192,dtype='int32')):
                raise ValueError('Seek changed the recording '+title)
    os.replace(tmp,path)
    print('Verified',title,path.stat().st_size,'bytes',flush=True)


def album(plates=Plates()):
    solo()
    covers=HOUSE/'Artwork'
    covers.mkdir(exist_ok=True,parents=True)
    music=HOUSE/'Music'
    music.mkdir(exist_ok=True,parents=True)
    image=covers/'Album.png'
    portrait=still(plates.feature,7001,cv2.IMREAD_UNCHANGED)
    if not cv2.imwrite(str(image),sleeve(portrait)):
        raise IOError(image)
    for index,(title,path) in enumerate(TRACKS.items(),1):
        lossless(path,music/(title+'.flac'),image,title,index)


if __name__=='__main__':
    album()
