from pathlib import Path
import vox,json
folder=Path('auditions/direction')
for key,txt,style in [
 ('shout2',"Get down! Get out of there, now!",'Furious, roaring at the top of his lungs, an explosive yell, voice cracking with strain'),
 ('laugh2',"Oh, you really had me there!",'Laughs out loud for two seconds, then speaks through a fit of breathless giggles, very amused'),
 ('whisper2',"Don't move. I think somebody's outside.",'Terrified ASMR whisper, no vocal cord vibration, only air, leaning right up to the microphone, hushed urgent whispers')
]:
 p=folder/(key+'.wav')
 if not p.exists():
    row=vox.generate(p,txt,style,Path('library/fablecast.wav'),seed=151)
    row.update(style=style,text=txt)
    p.with_suffix('.json').write_text(json.dumps(row,indent=2))
    print(row,flush=True)
