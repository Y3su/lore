from pathlib import Path
import subprocess,time,psutil,json
import soundfile as sf
import numpy as np
base=Path('models/VoxCPM2-Q8_0.gguf')
decoder=Path('models/mmproj-VoxCPM2-BF16.gguf')
def ready():
    return all(p.exists() and p.stat().st_size==s for p,s in [(base,1565764064),(decoder,2007741504)])

def generate(path,text,description='',ref=None,seed=None):
    if not ready(): raise RuntimeError('Voice design model is not installed')
    args=['llama/llama-tts.exe','-m',str(base),'-mm',str(decoder),'-t','6','-ngl','0','-c','1024','-p',('('+description+')' if description else '')+text,'-o',str(path)]
    if ref: args+=['--tts-speaker-file',str(ref)]
    if seed is not None: args+=['--seed',str(int(seed))]
    start=time.perf_counter()
    peak=0
    with open('vox.log','w') as log:
        with subprocess.Popen(args,stdout=log,stderr=log,creationflags=subprocess.CREATE_NO_WINDOW) as proc:
            ps=psutil.Process(proc.pid)
            while proc.poll() is None:
                try: peak=max(peak,ps.memory_info().peak_wset)
                except psutil.NoSuchProcess: break
                if time.perf_counter()-start>480:
                    proc.kill()
                    raise RuntimeError('Voice render timed out')
                time.sleep(.1)
            if proc.wait(): raise RuntimeError('Voice render failed. See vox.log')
    audio,sr=sf.read(path)
    if len(audio)<.25*sr or not np.isfinite(audio).all() or np.max(abs(audio))<.001:raise ValueError('Unusable audio')
    return dict(file=str(path),elapsed=round(time.perf_counter()-start,2),peakMiB=round(peak/1048576),seconds=len(audio)/sr)

if __name__=='__main__':
    folder=Path('auditions/acting')
    folder.mkdir(exist_ok=True,parents=True)
    ref=folder/'cast.wav'
    rows=[]
    for name,text,style in [
        ('cast',"When I was a boy, I used to count the ships from this window. There were always seven.",'A young adult man, clear American English, warm low voice, thoughtful'),
        ('quiet','You knew? And you never told me?','In a hushed whisper, hurt and disbelieving'),
        ('angry','You knew? And you never told me?','Shouting angrily in betrayal, raised voice')]:
        rows.append(generate(folder/(name+'.wav'),text,style,ref if rows else None))
        (folder/'metrics.json').write_text(json.dumps(rows,indent=2))
        print(rows[-1],flush=True)
