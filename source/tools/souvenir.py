"""Blender side of open_sets. Preserve the shot's animation, camera and UI."""
from pathlib import Path
import json
import sys

import bpy

sys.path.insert(0,str(Path(__file__).resolve().parent))
from contactbook import ROOT,NOTES,HERO
from assembly import verify,mixdown,local_folders
from editorial import select


def pack_light_paths(image):
    """Replace the full contents of the old path fields, including unused bytes.

    Blender stores both paths in fixed-size arrays. A shorter assignment leaves
    the end of the old name in the file after the new string's terminator.
    """
    path='//Light/'+image.name
    image.filepath_raw='/'*len(image.filepath_raw.encode('utf8'))
    image.filepath_raw=path
    for item in image.packed_files:
        item.filepath='/'*len(item.filepath.encode('utf8'))
        item.filepath=path


def prepare(take,folder,target,cues):
    title,note=NOTES[int(take.name[:2])]
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/'scenes'/(take.name+'.blend')),load_ui=True,use_scripts=False)
    bpy.context.preferences.filepaths.save_version=0
    scene=bpy.context.scene
    if scene['Take']!=take.name:
        raise ValueError('Different camera negative')
    for image in bpy.data.images:
        if image.packed_files:
            pack_light_paths(image)
    local_folders()
    scene.render.filepath='//Renders/'+take.name+'/######'
    scene.render.use_sequencer=False
    scene.render.ffmpeg.audio_mixrate=48000
    scene.render.ffmpeg.audio_channels='STEREO'
    scene.use_audio=True
    scene.use_audio_scrub=True
    scene.audio_volume=1.
    scene.sync_mode='AUDIO_SYNC'
    scene['Camera book']=note
    scene['Listen']='Space plays the shot. The Video Sequencer holds the score and the separate sound effects.'
    scene['Picture']='The camera shows the working set. The moving sky and photographic finish were added after Cycles.'
    editor=scene.sequence_editor or scene.sequence_editor_create()
    if len(editor.strips):
        raise ValueError('Source already has an edit')
    # The sound strip stores a second path separate from its packed Sound.
    # Start from the staging folder so both references use the same location.
    bpy.ops.wm.save_as_mainfile(filepath=str(folder/'Stage.blend'),compress=True,relative_remap=False)
    for i,(name,gain) in enumerate(cues):
        index=len(cues)-i
        editor.channels[index].name=name
        path='//Sound/'+name+'.wav'
        strip=editor.strips.new_sound(name,path,index,take.first)
        verify(strip,take.first,take.end)
        strip.sound.pack()
        strip.volume=10.**(gain/20.)
        strip.color_tag='COLOR_04' if not i else 'COLOR_%02d'%(5+i%4)
        strip.show_waveform=True
        strip.select=False
    scene.frame_set(HERO[take.name])
    bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,relative_remap=False)


def check(take,folder,target,cues):
    bpy.ops.wm.open_mainfile(filepath=str(target),load_ui=True,use_scripts=False)
    scene=bpy.context.scene
    references={p.replace(chr(92),'/') for p in bpy.utils.blend_paths(packed=False)}
    expected={'//Sound/'+name+'.wav' for name,_ in cues}
    if references!=expected or any((target.parent/p[2:]).exists() for p in references):
        raise ValueError('Test must play from packed sounds alone '+str(references))
    if any(not p.startswith('//') for p in bpy.utils.blend_paths(packed=True)):
        raise ValueError('Absolute asset path')
    if scene.render.use_sequencer or not scene.camera or scene.frame_current!=HERO[take.name]:
        raise ValueError('Camera state changed')
    if (scene.frame_start,scene.frame_end)!=(take.first,take.end-1):
        raise ValueError('Incorrect footage length')
    for name,gain in cues:
        strip=scene.sequence_editor.strips[name]
        verify(strip,take.first,take.end)
        if not strip.sound.packed_file:
            raise ValueError('Missing sound '+name)
    mixdown(scene,folder)


if __name__=='__main__':
    take,=select(sys.argv[-1])
    folder=ROOT/'work/open-sets'/take.name
    target=folder/'packed'/(NOTES[int(take.name[:2])][0]+'.blend')
    cues=json.loads((folder/'sound.json').read_text(encoding='utf8'))
    prepare(take,folder,target,cues)
    check(take,folder,target,cues)
