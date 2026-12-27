import consistency
from cast_test import D,voices
import soundfile as sf
from scipy.signal import resample_poly
import numpy as np
from performance import finish
from pathlib import Path
import json
anchors=[consistency.vector(Path('library')/(v+'.wav')) for v in voices.values()]
for trial,acting in [('power','shout'),('soft','whisper'),('amused','laugh')]:
    p=D/('luna-'+trial+'-trial.wav')
    if not p.exists():continue
    x,s=sf.read(p)
    seed=json.loads(p.with_suffix('.json').read_text())['seed']
    y=resample_poly(finish(x,s,acting,seed),24000,s)
    out=p.with_name(p.stem+'-finished.wav')
    sf.write(out,y,24000)
    print(trial,[(round(float(consistency.vector(path)@anchors[0]),3),round(float(consistency.vector(path)@anchors[1]),3)) for path in [p,out]])

