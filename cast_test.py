import vox,json
from pathlib import Path
D=Path('auditions/cast')
D.mkdir(exist_ok=True)
voices={'luna':'preset-af_heart','finn':'fablecast'}
sentence="Wait! Come back! I need you here!"
control="Full chest voice, shouting across a crowded street to stop someone, desperate, loud and urgent, powerful stressed vowels, keep the speaker's own register and accent"
cases=[
 ('project','WAIT! COME BACK! I NEED YOU HERE!',control,222),
 ('neutral',sentence,'Natural conversational delivery, clear and calm',142),
 ('laugh',"Ha ha ha! Wait! Come back! I need you here!",'Bursting into genuine uncontrollable laughter, laughing out loud, chuckling between words',1919344435),
 ('whisper',sentence,'ASMR, whispering a secret directly into your ear, extremely breathy, barely audible, voiceless whisper',857),
]
if __name__=='__main__':
 for name,text,direction,seed in cases:
    for who,anchor in voices.items():
        p=D/(who+'-'+name+'.wav')
        if p.exists():continue
        stats=vox.generate(p,text,direction,Path('library')/(anchor+'.wav'),seed)
        stats.update(ref=anchor,seed=seed,direction=direction,text=text)
        p.with_suffix('.json').write_text(json.dumps(stats,indent=2))
        print(p,stats['seconds'],stats['elapsed'],flush=True)
