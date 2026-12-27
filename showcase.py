"""Assemble the local audition into a three-voice, portable scene."""
from studio import initial,export,file,uid,Path,sf,json,resample_poly
from validate import verify
import shutil
project=initial()
project['cast']['reffablecast']='Finn'
project['title']='The Lighthouse · Finn'
folder=Path('auditions/acting')
for i,l in enumerate(project['lines']):
    l['gap']=.32
    t=l['takes'][0].copy()
    if i in [1,8]:
        t.update(json.loads((folder/('opening.json' if i==1 else 'retake.json')).read_text(encoding='utf-8-sig')))
        t['direction']='Nervous laugh, then frightened and urgent' if i==1 else 'Quiet and sad, with a breath and a pause after No'
    else:
        t['id']=uid()
        if i in [4,6]:
            x,sr=sf.read(folder/('quiet.wav' if i==4 else 'angry.wav'))
            sf.write(file(t['id']),resample_poly(x,24000,sr),24000)
            t['text']='You knew? And you never told me?'
            t['direction']='Hushed disbelief' if i==4 else 'Angry accusation'
        else:
            shutil.copyfile('auditions/full/'+str(i)+'.wav',file(t['id']))
    if i in [1,4,6,8]:
        t.update(voice='reffablecast',mode='vox')
    else:t['mode']='full'
    t['duration']=sf.info(file(t['id'])).duration
    l['takes'].append(t)
    l.update(t)
out=Path(export(project)['folder'])
verify(out)
Path('auditions/Showcase.json').write_text(json.dumps(project,indent=2))
print(out)
