from pathlib import Path
import json
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly
from performance import finish

d=Path('auditions/direction')
def audio(path):
    x,s=sf.read(path)
    return resample_poly(x,24000,s) if s!=24000 else x
def trial(key):
    return Path('library')/(json.loads((d/('test-'+key+'.json')).read_text())['id']+'.wav')
def join(xs):
    return np.concatenate([np.concatenate([x,np.zeros(14400)]) for x in xs])
clips={'whisper':audio(d/'whisper-mix.wav'),'shout':audio(trial('shout')),'laugh':audio(trial('laugh'))}
for k,x in clips.items():
    assert np.max(abs(x))<.99
    sf.write('library/finn'+k+'.wav',x,24000)
    print(k,len(x)/24000,round(20*np.log10(np.max(abs(x))),1),'dBFS peak')
sf.write(d/'Finn.wav',join(clips.values()),24000)
sf.write(d/'Before-and-after.wav',join([audio(d/'whisper.wav'),clips['whisper'],audio(d/'shout.wav'),clips['shout'],audio(d/'laugh2.wav'),clips['laugh']]),24000)
