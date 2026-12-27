import studio as s
import json,sys
from pathlib import Path
import numpy as np
import soundfile as sf

def verify(folder):
    manifest=json.loads((folder/'scene.json').read_text())
    mix,sr=sf.read(folder/'mix.wav')
    stems=[sf.read(folder/f)[0] for f in manifest['tracks'].values()]
    assert np.max(abs(sum(stems)-mix))<.0002
    lines=manifest['lines']
    assert len(lines)==len((folder/'captions.srt').read_text(encoding='utf8').strip().split('\n\n'))
    for l in lines:
        a=sf.info(folder/l['audio'])
        assert abs(l['end']-l['start']-a.duration)<.0001
        assert l['mouth'] and all(l['start']-.001<=c['start']<=c['end']<=l['end']+.001 for c in l['mouth'])
    print('Verified',folder,len(stems),'tracks',len(lines),'clips',sum(len(l['mouth']) for l in lines),'mouth cues',len(mix)/sr,'seconds')

if __name__=='__main__':
    project=s.initial()
    for i,l in enumerate(project['lines']):
        l['start']=sum(x['duration']+.63 for x in project['lines'][:i])
        l['end']=l['start']+l['duration']+.04
    project['lines'][1]['start']=3.5
    project['lines'][2]['start']=6.74
    out=Path(s.export(project)['folder'])
    verify(out)
    project['lines'][1]['end']=4
    try:s.export(project)
    except ValueError as e:assert 'Overrun' in str(e)
    else:raise AssertionError('Overrun not detected')
    for mode in ('preview','full'):
        path=Path('auditions')/mode
        samples,sr=sf.read(path/'scene.wav')
        print(mode,'clipped',sum(abs(samples)>=.9999),'RMS',round(10*np.log10(np.mean(samples**2)),2),'dBFS')
    print('Overrun correctly blocked')
