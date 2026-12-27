"""Export the actual audition clips and compare to both voice references."""
import json,shutil
from pathlib import Path
from scipy.signal import resample_poly
import numpy as np,soundfile as sf
import consistency,performance
from cast_test import voices,D
def main():
    anchors={who:consistency.vector(Path('library')/(base+'.wav')) for who,base in voices.items()}
    rows=[]
    both=[]
    for who,other in [('finn','luna'),('luna','finn')]:
        clips=[]
        for case,delivery in [('neutral','natural'),('whisper','whisper'),('laugh','laugh'),('project','shout'),('call','shout')]:
            variant={'whisper':'soft-trial','laugh':'amused-trial'}.get(case,case) if who=='luna' else case
            raw=D/(who+'-'+variant+'.wav')
            if not raw.exists():continue
            seed=json.loads(raw.with_suffix('.json').read_text())['seed']
            x,s=sf.read(raw)
            audio=resample_poly(performance.finish(x,s,delivery,seed),24000,s)
            out=D/(who+'-'+case+'-finished.wav')
            sf.write(out,audio,24000)
            v=consistency.vector(out)
            own=float(v@anchors[who]);second=float(v@anchors[other])
            row=dict(source=raw.name,character=who,delivery=case,original=round(own,3),other=round(second,3),peak_db=round(20*np.log10(np.max(abs(audio))),2))
            print(row,flush=True)
            rows.append(row)
            if case=='project':continue
            shutil.copyfile(out,'library/cast'+who+delivery+'.wav')
            clips.extend([audio,np.zeros(14000)])
        if len(clips)==8:
            both.extend(clips)
            sf.write(D/(who+'-reel.wav'),np.concatenate(clips),24000)
    if len(both)==16:sf.write(D/'both.wav',np.concatenate(both),24000)
    (D/'measurements.json').write_text(json.dumps(rows,indent=2))
if __name__=='__main__':main()
