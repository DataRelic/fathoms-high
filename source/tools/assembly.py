"""Cut graded RGB sequences against the stereo session in Blender's native editor.
Use from Blender with -P source/tools/assembly.py -- all --set picture.
Reopening with --check tests the saved edit, a frame from each strip and the mixdown.
"""
from pathlib import Path
import argparse
import json
import os
import sys
import struct
import time
import bpy

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'source'))
from editorial import select,programme,FPS

FILES={'Fathoms High':'00_Fathoms_High.blend','Special Delivery':'89_Special_Delivery.blend'}
COLOR={'watch':3,'visitor':4,'signal':2,'works':2,'bridge':8,'reply':6,'promise':9,'tideway':5}


def parse():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('cut',choices=('all','postal'))
    p.add_argument('--set',default='picture',dest='stock')
    p.add_argument('--out',type=Path)
    p.add_argument('--check',action='store_true')
    p.add_argument('--test-frames',help='Comma separated frame numbers for spot checks')
    opt=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    title,shots=programme(select(opt.cut))
    folder=ROOT/'audio'
    if opt.cut=='postal':
        folder/=title
    opt.title=title
    opt.shots=shots
    opt.picture=ROOT/'work'/opt.stock/'frames'
    opt.audio=folder
    opt.mix=json.loads((folder/'foley'/'mix.json').read_text(encoding='utf8'))
    opt.out=ROOT/opt.out if opt.out else ROOT/'scenes'/FILES[title]
    opt.start,opt.end=shots[0].first,shots[-1].end
    return opt


def picture_size(folder,first,end):
    dims=None
    for f in range(first,end):
        filename=folder/f'{f:06}.png'
        with filename.open('rb') as fp:
            header=fp.read(26)
        if not header.startswith(b'\x89PNG\r\n\x1a\n'):
            raise ValueError('Not a PNG '+str(filename))
        w,h,bits,mode=struct.unpack('>IIBB',header[16:26])
        if dims and dims!=(w,h):
            raise ValueError('Resolution change at '+str(filename))
        if w*5!=h*11 or mode!=2:
            raise ValueError('Expected 11:5 RGB print at '+str(filename))
        dims=w,h
    return dims


def audio_layers(opt):
    mix=opt.mix
    yield 'Score',opt.audio/mix['song'],0.
    for name,db in mix['fx'].items():
        yield name,opt.audio/'foley'/(name+'.wav'),db


def verify(strip,start,end):
    if (strip.left_handle,strip.right_handle)!=(start,end) or strip.duration!=end-start:
        raise ValueError(f'Wrong strip length for {strip.name} at {strip.left_handle}..{strip.right_handle}')


def local_folders():
    """Remove the host's home directory from file browser screen layouts."""
    for screen in bpy.data.screens:
        for area in screen.areas:
            for space in area.spaces:
                if space.type=='FILE_BROWSER' and space.params:
                    space.params.directory=b'/'*256
                    space.params.directory=b'//'


def workspace(s):
    win=bpy.context.window
    for area in bpy.context.screen.areas:
        if area.type=='SEQUENCE_EDITOR':
            space=area.spaces.active
            region=next(r for r in area.regions if r.type=='WINDOW')
            with bpy.context.temp_override(window=win,area=area,region=region):
                if space.view_type=='SEQUENCER':
                    space.show_seconds=False
                    space.show_markers=True
                    space.show_region_channels=True
                    space.show_region_ui=False
                    bpy.ops.sequencer.view_all()
                if space.view_type=='PREVIEW':
                    space.show_gizmo=False
                    space.show_overlays=False
        if area.type=='PROPERTIES':
            area.spaces.active.context='OUTPUT'


def assemble(opt):
    width,height=picture_size(opt.picture,opt.start,opt.end)
    bpy.ops.wm.read_factory_settings(app_template='Video_Editing')
    bpy.context.preferences.filepaths.save_version=0
    s=bpy.context.scene
    s.name=opt.title
    s.world=None
    r=s.render
    r.resolution_x=width
    r.resolution_y=height
    r.resolution_percentage=100
    r.fps=FPS
    r.fps_base=1.
    r.use_sequencer=True
    r.use_compositing=False
    r.image_settings.media_type='IMAGE'
    r.image_settings.file_format='PNG'
    r.image_settings.color_mode='RGB'
    r.image_settings.color_depth='16'
    r.image_settings.compression=17
    r.dither_intensity=0.
    r.ffmpeg.audio_mixrate=48000
    r.ffmpeg.audio_channels='STEREO'
    r.filepath='//../work/output/'+opt.title+'/######'
    s.sync_mode='AUDIO_SYNC'
    s.use_audio=True
    s.use_audio_scrub=False
    s.audio_volume=1.
    s.frame_start=opt.start
    s.frame_end=opt.end-1
    s.sequencer_colorspace_settings.name='sRGB'
    s.view_settings.view_transform='Standard'
    s.view_settings.look='None'
    s.view_settings.exposure=0.
    s.view_settings.gamma=1.
    s['Screening print']=opt.title+'   •   Astra'
    s['Source']='Graded RGB plates, edited on their global exposure numbers. The scene files for each shot live beside this edit.'
    s['Mix']='Volumes include the mastering trim. The score, each effects group and each picture strip can be edited separately.'
    local_folders()
    # Establish a project root first. Each sound strip stores its own path
    # alongside the Sound ID, and the two must agree when the edit moves.
    opt.out.parent.mkdir(parents=True,exist_ok=True)
    stage=opt.out.with_suffix('.staging.blend')
    bpy.ops.wm.save_as_mainfile(filepath=str(stage),compress=True,relative_remap=False)
    timeline=s.sequence_editor_create()
    timeline.use_prefetch=True
    strips=timeline.strips
    audio=list(audio_layers(opt))
    top=len(audio)+1
    timeline.channels[top].name='Picture'
    for j,take in enumerate(opt.shots):
        caption=take.name.replace('_','  ',1).replace('_',' ').title()
        start=take.first
        p=opt.picture/f'{start:06}.png'
        im=strips.new_image(caption,bpy.path.relpath(str(p)),top,start,fit_method='ORIGINAL')
        # StripElement stores a fixed-size name. Initialise unused bytes too
        # so the saved roll can't contain fragments of the host environment.
        field=im.elements[0].bl_rna.properties['filename'].length_max
        for f in range(start+1,take.end):
            im.elements.append(' '*(field-1))
            im.elements[-1].filename=f'{f:06}.png'
        im.use_float=True
        im.colorspace_settings.name='sRGB'
        im.blend_type='REPLACE'
        im.color_tag='COLOR_%02d'%COLOR.get(take.page,j%7+1)
        im.select=False
        verify(im,start,take.end)
        s.timeline_markers.new(caption,frame=start)
    master=opt.mix['final_gain_db']
    for j,(name,path,db) in enumerate(audio):
        c=top-j-1
        timeline.channels[c].name=name
        tone=strips.new_sound(name,bpy.path.relpath(str(path)),c,opt.start)
        tone.volume=10.**((db+master)/20.)
        tone.show_waveform=True
        tone.color_tag='COLOR_04' if j==0 else 'COLOR_%02d'%(5+j%4)
        tone.select=False
        verify(tone,opt.start,opt.end)
    timeline.active_strip=strips[0]
    s.frame_set(opt.start)
    workspace(s)
    bpy.ops.wm.save_as_mainfile(filepath=str(stage),compress=True,relative_remap=False)
    os.replace(stage,opt.out)
    print('EDIT',opt.title,len(opt.shots),'shots,',top-1,'stereo channels',opt.out,flush=True)


def mixdown(s,folder):
    # In 5.2 the WAV operator returns as soon as the background job is queued.
    # Keep its evaluated scene alive until Audaspace has sealed the RIFF header.
    s.frame_set(s.frame_start)
    bpy.context.evaluated_depsgraph_get().update()
    tmp=folder/f'Editor.{os.getpid()}.wav'
    expected=(s.frame_end-s.frame_start+1)*2000*8
    result=bpy.ops.sound.mixdown(filepath=str(tmp),container='WAV',codec='PCM',
                  channels='STEREO',format='F32',mixrate=48000,accuracy=256)
    if 'FINISHED' not in result:
        raise RuntimeError('Mixdown failed')
    limit=time.monotonic()+150.
    while time.monotonic()<limit:
        if tmp.is_file() and tmp.stat().st_size>=expected:
            with tmp.open('rb') as fp:
                header=fp.read(12)
            if header.startswith(b'RIFF') and int.from_bytes(header[4:8],'little')+8==tmp.stat().st_size:
                os.replace(tmp,folder/'Editor.wav')
                return
        time.sleep(.067)
    raise TimeoutError('No finished mixdown at '+str(tmp))


def check(opt):
    bpy.ops.wm.open_mainfile(filepath=str(opt.out),load_ui=False,use_scripts=False)
    for path in bpy.utils.blend_paths(packed=True):
        if path and not path.startswith('//'):
            raise ValueError('Non-portable edit path '+path)
    s=bpy.context.scene
    timeline=s.sequence_editor
    picture=sorted((o for o in timeline.strips if o.type=='IMAGE'),key=lambda o:o.left_handle)
    for strip,take in zip(picture,opt.shots,strict=True):
        verify(strip,take.first,take.end)
        if not strip.directory.startswith('//'):
            raise ValueError('Absolute path '+strip.directory)
        folder=Path(bpy.path.abspath(strip.directory))
        if not folder.samefile(opt.picture):
            raise ValueError('Unexpected folder '+str(folder))
        for f,element in zip(range(take.first,take.end),strip.elements,strict=True):
            image=folder/element.filename
            if image.name!=f'{f:06}.png' or not image.is_file():
                raise ValueError('Invalid source '+str(image))
    for name,file,db in audio_layers(opt):
        track=timeline.strips[name]
        verify(track,opt.start,opt.end)
        path=track.sound.filepath
        if not path.startswith('//') or not Path(bpy.path.abspath(path)).samefile(file):
            raise ValueError('Invalid sound source '+str(path))
    folder=ROOT/'work'/opt.stock/'conform'/opt.title
    folder.mkdir(exist_ok=True,parents=True)
    frames=[(shot.first+shot.end-1)//2 for shot in opt.shots]
    if opt.test_frames:
        frames=[int(n) for n in opt.test_frames.split(',')]
    for f in frames:
        s.frame_set(f)
        s.render.filepath=str(folder/f'{f:06}.png')
        bpy.ops.render.render(write_still=True)
    mixdown(s,folder)
    print('CONFORM',len(picture),'shots and',len(frames),'examined frames',folder,flush=True)


if __name__=='__main__':
    o=parse()
    check(o) if o.check else assemble(o)
