"""Attach the film mix to the timing sheet and save scene notes inside Blender."""
import bpy,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
def attach(sc,film):
    mix=root/'audio'/('Tangent.wav' if film=='tangent' else 'Braking.wav')
    if mix.is_file():
        editor=sc.sequence_editor_create()
        old=editor.strips.get('INERTIA • stereo')
        if old:editor.strips.remove(old)
        layer=editor.strips.new_sound('INERTIA • stereo',str(mix),channel=1,frame_start=0)
        layer.show_waveform=True
        sc.render.use_sequencer=False
        sc.render.ffmpeg.audio_mixrate=48000
        sc.sync_mode='FRAME_DROP'
        sc.use_audio=True
        print('Audio strip',layer.name,layer.left_handle,layer.right_handle,flush=True)
        assert layer.left_handle==0 and layer.right_handle==576
    for doc in [root/'deliverables'/'Credits.txt',*sorted((root/film).glob('*.md'))]:
        if doc.exists():
            text=bpy.data.texts.get(doc.name) or bpy.data.texts.new(doc.name)
            text.clear()
            text.write(doc.read_text(encoding='utf8'))
            text.use_fake_user=True
            text.use_module=False
if __name__=='__main__':
    mode,film,dest=sys.argv[sys.argv.index('--')+1:]
    sc=bpy.context.scene
    save=Path(dest).resolve()
    save.parent.mkdir(parents=True,exist_ok=True)
    if mode=='pack':
        attach(sc,film)
        bpy.ops.file.pack_all()
        assert all(s.packed_file for s in bpy.data.sounds if s.users)
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(save),copy=True,compress=True,relative_remap=True)
    elif mode=='verify':
        print('Packed sounds',[(s.name,s.packed_file.size) for s in bpy.data.sounds if s.users])
        assert len(sc.sequence_editor.strips)==1
        assert not sc.render.use_sequencer
        result=bpy.ops.sound.mixdown(filepath=str(save),check_existing=False,container='WAV',
                                      codec='PCM',channels='STEREO',format='S24',mixrate=48000)
        assert result=={'FINISHED'}
