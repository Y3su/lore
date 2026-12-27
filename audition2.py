from pathlib import Path
import vox,json
folder=Path('auditions/direction')
folder.mkdir(exist_ok=True)
for key,txt,style in [
 ('whisper',"Don't move. I think somebody's outside.",'ASMR, whispering a secret directly into your ear, extremely breathy, barely audible, voiceless whisper'),
 ('shout',"GET DOWN! GET OUT OF THERE, NOW!",'Screaming at the top of his lungs, desperate, frantic, yelling a warning across a huge distance'),
 ('laugh',"Ha ha ha! Oh, you really had me there!",'Bursting into genuine uncontrollable laughter, laughing out loud, chuckling between words')
]:
 p=folder/(key+'.wav')
 if not p.exists():
    row=vox.generate(p,txt,style,Path('library/fablecast.wav'))
    row.update(style=style,text=txt)
    p.with_suffix('.json').write_text(json.dumps(row,indent=2))
    print(row,flush=True)
