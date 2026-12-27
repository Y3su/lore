import time
t0=time.perf_counter()
from pathlib import Path
import sys,json,psutil
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

scene=[
("bf_emma","At midnight, the lighthouse went dark for the first time in a hundred years."),
("am_michael","Wait. Do you hear that? Someone's knocking on the glass."),
("af_heart","That's impossible. We're sixty feet above the ocean."),
("bf_emma","Then a tiny hand wiped the fog from the other side."),
("am_michael","You knew?"),
("af_heart","I thought you left. I've been waiting here every night."),
("am_michael","You knew! And you never told me?"),
("af_heart","If I told you, would you have opened the window?"),
("am_michael","No. But I would have left the light on."),
("bf_emma","Outside, the moon blinked.")]

def engine(mode):
    name={'preview':'kokoro-v1.0.int8','full':'kokoro-v1.0'}[mode]
    return Kokoro(f'models/{name}.onnx','models/voices-v1.0.bin')

def speech(k,v,text,speed=1):
    x,sr=k.create(text,voice=v,lang='en-gb' if v.startswith('b') else 'en-us',speed=speed)
    if not len(x) or not np.isfinite(x).all() or np.max(abs(x))<.001: raise ValueError('Invalid audio')
    return x/max(1,float(np.max(abs(x)))/.96),sr

if __name__=='__main__':
    mode=sys.argv[1]
    folder=Path('auditions')/mode
    folder.mkdir(exist_ok=True,parents=True)
    k=engine(mode)
    now=lambda:round(time.perf_counter()-t0,3)
    stats={'mode':mode,'ready':now(),'lines':[]}
    parts=[]
    for i,(v,text) in enumerate(scene):
        t=now()
        x,sr=speech(k,v,text)
        sf.write(folder/f'{i}.wav',x,sr)
        if i==0:stats['first']=now()
        stats['lines'].append(dict(voice=v,text=text,seconds=len(x)/sr,render=round(now()-t,3)))
        print(stats['lines'][-1],flush=True)
        if i:parts.append(np.zeros(int(sr*.38)))
        parts.append(x)
    mix=np.concatenate(parts)
    sf.write(folder/'scene.wav',mix,sr)
    stats.update(total=now(),duration=len(mix)/sr,peakMiB=round(psutil.Process().memory_info().peak_wset/1048576))
    (folder/'metrics.json').write_text(json.dumps(stats,indent=2))
    print(stats)
