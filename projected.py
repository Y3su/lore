from cast_test import D,voices,vox,json,Path
import soundfile as sf
from scipy.signal import resample_poly
import numpy as np
def mono16(path):
    x,s=sf.read(path)
    return resample_poly(x,16000,s)
def anchor(who,base):
    original=mono16(Path('library')/(base+'.wav'))
    force=mono16(D/(who+'-project.wav'))
    result=D/(who+'-anchor.wav')
    sf.write(result,np.concatenate([original[:int(2.6*16000)],np.zeros(4000),force]),16000)
    return result
direction='A sudden piercing desperate SHOUT, calling out at full volume across a roaring crowd. Forceful open vowels, pushing hard from the chest, breathless with urgency'
if __name__=='__main__':
    for who,base in voices.items():
        file=D/(who+'-call.wav')
        if file.exists():continue
        ref=anchor(who,base)
        stats=vox.generate(file,'WAIT!!! COME BACK!!! I NEED YOU HERE!!!',direction,ref,222)
        stats.update(ref=ref.name,seed=222,direction=direction)
        file.with_suffix('.json').write_text(json.dumps(stats,indent=2))
        print(stats,flush=True)
