from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
import os,sys,json,time,uuid,re,subprocess,threading,shutil,webbrowser,io,base64,traceback,gc
os.chdir(Path(__file__).resolve().parent)
from bench import scene,engine,speech,np,sf
import vox,performance,secrets,consistency
from scipy.signal import resample_poly
import math
data=Path('library')
data.mkdir(exist_ok=True)
uid=lambda:uuid.uuid4().hex
rate=24000
lock=threading.Lock()
loaded=None
model=None
def file(key):
    if not re.fullmatch('[a-z0-9]{1,48}',key):raise ValueError('Bad file ID')
    return data/(key+'.wav')
def initial():
    lines=[]
    for i,(voice,text) in enumerate(scene):
        sid='demo'+str(i)
        if not file(sid).exists():shutil.copyfile(f'auditions/preview/{i}.wav',file(sid))
        take=dict(id=sid,voice=voice,text=text,speed=1,mode='preview',direction='',duration=sf.info(file(sid)).duration)
        lines.append(dict(**take,line=uid(),takes=[take],gap=.38,locked=False))
    return dict(title='The Lighthouse',lines=lines,cast={'bf_emma':'Narrator','am_michael':'Elias','af_heart':'Luna'})
def voices():
    with np.load('models/voices-v1.0.bin') as v:return sorted(k for k in v.files if k[:2] in ['bf','bm','af','am'])
def render(d):
    global loaded,model
    mode=d['mode']
    voice=d['voice']
    text=d['text'].strip()
    if not 0<len(text)<=500:raise ValueError('Enter 1 to 500 characters')
    key=uid()
    path=file(key)
    acting=d.get('acting','natural')
    extra={}
    if mode=='vox' or acting!='natural' or voice.startswith('ref') or voice=='design':
        ref=None
        if voice.startswith('ref'):
            ref=file(voice[3:])
            if not ref.exists():raise ValueError('The reference file is missing')
        elif voice!='design':
            if voice not in voices():raise ValueError('Unknown preset')
            ref=data/('preset-'+voice+'.wav')
            if not ref.exists():
                if model!='preview':
                    loaded=model=None
                    gc.collect()
                    loaded=engine('preview')
                    model='preview'
                sample,sr=speech(loaded,voice,"I was standing by the window, watching the lights go out. At the end of the street, someone was waiting for me.")
                sf.write(ref,sample,sr)
        # Identity is always measured against the original, never a previous take.
        original=ref
        if acting in ('shout','scream') and ref:
            tuned={'reffablecast':'finncallref','af_heart':'lunacallref'}.get(voice)
            if tuned and file(tuned).exists():ref=file(tuned)
        gentle=voice=='af_heart' and acting in performance.GENTLE
        if gentle and file('lunastable').exists():ref=file('lunastable')
        direction=d.get('direction','')
        if acting!='natural':
            text,direction=performance.prepare(text,acting,direction,gentle)
            if acting=='scream' and voice!='af_heart':
                direction=direction.replace('She is SCREAMING','SCREAMING',1).replace('her voice','the voice',1)
        elif not direction and voice!='design':direction='Natural conversational delivery, clear and calm'
        seed=secrets.randbelow(2147483646)+1
        if not d.get('alternate') and voice in ('reffablecast','af_heart'):
            seed={'natural':142,'whisper':857,'laugh':142 if gentle else 1919344435,'shout':222,'scream':222}[acting]
        model=loaded=None
        gc.collect()
        raw=path.with_suffix('.raw.wav')
        def perform(path,anchor,key,style=direction):
            result=vox.generate(path,text,style,anchor,key)
            audio,s=sf.read(path)
            if voice!='design':audio=performance.finish(audio,s,acting,key)
            if s!=rate:audio=resample_poly(audio,rate//math.gcd(rate,s),s//math.gcd(rate,s),axis=0)
            if acting=='scream' and voice=='af_heart':
                audio=performance.panic_edge(audio,rate)
            return result,audio
        if acting=='scream' and voice=='af_heart' and file('lunascream').exists():
            fallback=ref
            ref=file('lunascream')
            if not d.get('alternate'):seed=857
            stats,x=perform(raw,ref,seed)
            trial=path.with_suffix('.trial.wav')
            try:
                first=consistency.score(original,x,rate)
                if first is not None and first<.4:
                    second_seed=1919344435 if not d.get('alternate') else secrets.randbelow(2147483646)+1
                    retry_style=direction
                    if file('lunastable').exists():
                        fallback=file('lunastable')
                        retry_style='An adult woman screaming in sheer terror, raw full-throated sustained scream from the chest in her own mature speaking register, her voice tears and breaks, gasping desperately for air'+direction[len(performance.STYLES['scream']):]
                    alt,y=perform(trial,fallback,second_seed,retry_style)
                    stats['elapsed']+=alt['elapsed']
                    second=consistency.score(original,y,rate)
                    if second is not None and second>first:
                        trial.replace(raw)
                        direction=retry_style
                        ref,seed,x=fallback,second_seed,y
            except Exception:
                traceback.print_exc()
            finally:
                trial.unlink(missing_ok=True)
        else:
            stats,x=perform(raw,ref,seed)
        speech_only=x
        if acting=='scream' and voice=='af_heart' and d.get('gasp',True) and file('lunagasp').exists():
            breath,sr=sf.read(file('lunagasp'))
            if sr==rate and breath.ndim==1 and 0<len(breath)<rate:
                x=np.concatenate((breath,x))
        sf.write(path,x/max(1,np.max(abs(x))/.96),rate)
        extra=dict(seed=seed,spoken=text,secondsToRender=stats['elapsed'],raw=True)
        if acting=="scream" and voice=="af_heart":extra["gasp"]=len(x)>len(speech_only)
        if original:
            try:
                similarity=consistency.score(original,speech_only,rate)
            except Exception:
                traceback.print_exc()
                similarity=None
            extra.update(similarity=similarity,review=similarity is None or similarity<.4)
        path.with_suffix('.meta.json').write_text(json.dumps(dict(**extra,model='VoxCPM2-Q8',acting=acting,direction=direction,voice=voice,reference=ref.name if ref else None)))
    else:
        if voice not in voices():raise ValueError('Unknown voice')
        if model!=mode:
            loaded=model=None
            gc.collect()
            loaded=engine(mode)
            model=mode
        x,s=speech(loaded,voice,text,float(d['speed']))
        sf.write(path,x,s)
    return dict(id=key,duration=sf.info(path).duration,**extra)
def stamp(s):
    m,ms=divmod(round(s*1000),1000)
    h,m=divmod(m,3600)
    m,s=divmod(m,60)
    return f'{h:02}:{m:02}:{s:02},{ms:03}'
def cues(path,text):
    cache=path.with_suffix('.json')
    if not cache.exists():
        script=path.with_suffix('.txt')
        script.write_text(text,encoding='utf8')
        exe=next(Path('lip').rglob('rhubarb.exe'))
        p=subprocess.run([str(exe),'-f','json','-d',str(script),'--threads','3',str(path)],capture_output=True,timeout=120,creationflags=subprocess.CREATE_NO_WINDOW)
        if p.returncode:raise ValueError('Lip sync failed: '+p.stderr.decode(errors='replace')[-150:])
        cache.write_text(json.dumps(json.loads(p.stdout)['mouthCues']))
    return json.loads(cache.read_text())
def export(project):
    folder=Path('exports')/(time.strftime('%Y%m%d-%H%M%S')+'-'+uid()[:5])
    tracks={}
    meta=[]
    cursor=0
    for l in project['lines']:
        path=file(l['id'])
        n=sf.info(path).frames
        pos=round(float(l['start'])*rate) if l.get('start') not in ('',None) else cursor
        if pos<0 or pos+n>rate*900:raise ValueError('Invalid timing or scene longer than 15 minutes')
        if l.get('end') not in ('',None) and pos+n>round(float(l['end'])*rate):raise ValueError('Overrun on '+l['text'][:28])
        meta.append((pos,n,path,l))
        cursor=pos+n+round(float(l.get('gap',.38))*rate)
    length=max(p+n for p,n,_,_ in meta)
    if length*(len({l['voice'] for _,_,_,l in meta})+2)>90000000:raise ValueError('Split this scene before exporting')
    folder.mkdir(parents=True)
    manifest=dict(version=1,title=project['title'],seconds=length/rate,mix='mix.wav',subtitles='captions.srt',lines=[],tracks={})
    caps=[]
    for i,(p,n,path,l) in enumerate(sorted(meta,key=lambda x:x[0]),1):
        v=l['voice']
        if v not in tracks:tracks[v]=np.zeros(length,dtype=np.float32)
        samples,s=sf.read(path,dtype='float32')
        if s!=rate:raise ValueError('Inconsistent sample rate')
        tracks[v][p:p+n]+=samples
        clip=f'line-{i:03}.wav'
        shutil.copyfile(path,folder/clip)
        t,e=p/rate,(p+n)/rate
        mouth=[dict(start=round(t+c['start'],5),end=round(t+c['end'],5),shape=c['value']) for c in cues(path,l.get('spoken',l['text']))]
        manifest['lines'].append(dict(line=l['line'],take=l['id'],speaker=v,name=project['cast'].get(v,v),text=l['text'],audio=clip,start=t,end=e,window=[l.get('start'),l.get('end')],mode=l['mode'],acting=l.get('acting','natural'),mouth=mouth))
        caps.append(f"{i}\n{stamp(t)} --> {stamp(e)}\n{l['text']}\n\n")
    mix=sum(tracks.values())
    scale=max(1,max(np.max(abs(a)) for a in [mix,*tracks.values()])/.96)
    for i,(k,a) in enumerate(tracks.items(),1):
        manifest['tracks'][k]=f'track-{i}.wav'
        sf.write(folder/f'track-{i}.wav',a/scale,rate)
    sf.write(folder/'mix.wav',mix/scale,rate)
    (folder/'captions.srt').write_text(''.join(caps),encoding='utf8')
    (folder/'scene.json').write_text(json.dumps(manifest,indent=2))
    player=Path('player.html').read_text(encoding='utf8')
    (folder/'preview.html').write_text(player.replace('__SCENE__',json.dumps(manifest).replace('<','\\u003c')),encoding='utf8')
    (folder/'README.md').write_text('''# Lore scene for Claude
Read scene.json relative to this directory. Play mix.wav once OR all tracks from zero. Each line audio is isolated. Times including mouth cues are absolute seconds. Use the audio clock, even after a seek. For each speaker find the cue with start <= t < end. Default to X. Multiple speakers may overlap.
A closed, B teeth, C open, D wide, E rounded, F puckered, G teeth on lip, H tongue raised, X resting.
For animation first, import JSON with a lines array of objects containing speaker (cast ID), text, start, end in seconds. Divide frame numbers by actual fps.
Open preview.html alongside mix.wav to audition the performance and check the mouth cues. Use the correction panel to save adjusted JSON. Load the adjusted file in the preview to check it.
''')
    return dict(folder=str(folder.resolve()),preview='/exports/'+folder.name+'/preview.html')
class API(BaseHTTPRequestHandler):
    def send(self,b,typ='application/json',code=200):
        interval=None
        if typ=='audio/wav' and self.headers.get('Range'):
            match=re.fullmatch(r'bytes=(\d+)-(\d*)',self.headers['Range'])
            if match:
                first=int(match[1])
                last=min(int(match[2]) if match[2] else len(b)-1,len(b)-1)
                if first>last:return self.send_error(416)
                interval=f'bytes {first}-{last}/{len(b)}'
                code=206
                b=b[first:last+1]
        self.send_response(code)
        if typ=='audio/wav':self.send_header('Accept-Ranges','bytes')
        if interval:self.send_header('Content-Range',interval)
        self.send_header('Content-Type',typ)
        self.send_header('Content-Length',str(len(b)))
        self.send_header('Cache-Control','no-store')
        self.send_header('Cross-Origin-Resource-Policy','same-origin')
        self.send_header('X-Frame-Options','DENY')
        self.end_headers()
        self.wfile.write(b)
    def do_GET(self):
        if self.headers.get('Host')!=host:return self.send_error(403)
        if self.path=='/':return self.send(Path('index.html').read_bytes(),'text/html; charset=utf-8')
        if re.fullmatch(r'/exports/\d{8}-\d{6}-[0-9a-f]{5}/(mix\.wav|preview\.html|scene\.json)',self.path):
            f=Path(self.path[1:])
            if f.is_file():return self.send(f.read_bytes(),{'.wav':'audio/wav','.html':'text/html; charset=utf-8','.json':'application/json'}[f.suffix])
            return self.send_error(404)
        if self.path=='/init':return self.send(json.dumps(dict(demo=initial(),voices=voices(),vox=vox.ready(),full=Path('models/kokoro-v1.0.onnx').stat().st_size==325532387)).encode())
        if re.fullmatch('/original/[a-z0-9_]{1,52}',self.path):
            voice=self.path[10:]
            if voice.startswith('ref') and re.fullmatch('[a-z0-9]{1,48}',voice[3:]):
                f=file(voice[3:])
            elif voice in voices():
                f=data/('preset-'+voice+'.wav')
            else:return self.send_error(404)
            if f.is_file():return self.send(f.read_bytes(),'audio/wav')
            return self.send_error(404)
        if re.fullmatch('/raw/[a-f0-9]{32}',self.path):
            f=file(self.path[5:]).with_suffix('.raw.wav')
            if f.exists():return self.send(f.read_bytes(),'audio/wav')
        if re.fullmatch('/audio/[a-z0-9]{1,48}',self.path):
            f=file(self.path[7:])
            if f.exists():return self.send(f.read_bytes(),'audio/wav')
        self.send_error(404)
    def do_POST(self):
        if self.headers.get('Host')!=host or self.headers.get('Origin')!='http://'+host or self.headers.get('Content-Type')!='application/json':return self.send_error(403)
        try:
            size=int(self.headers['Content-Length'])
            if not 0<size<16000000:raise ValueError('Request too large')
            d=json.loads(self.rfile.read(size))
            with lock:
                if self.path=='/render':result=render(d)
                elif self.path=='/export':result=export(d)
                elif self.path=='/reference':
                    if d.get('permission')!=True:raise ValueError('Permission required')
                    with sf.SoundFile(io.BytesIO(base64.b64decode(d['wav']))) as f:
                        if f.format!='WAV' or not 5<=f.frames/f.samplerate<=30:raise ValueError('Use 5 to 30 seconds of WAV')
                        k=uid()
                        sf.write(file(k),f.read(always_2d=True).mean(axis=1),f.samplerate)
                        file(k).with_suffix('.consent').write_text('Permission confirmed '+time.ctime())
                        result=dict(id=k)
                else:raise ValueError('Unknown action')
            self.send(json.dumps(result).encode())
        except Exception as exc:
            traceback.print_exc()
            self.send(json.dumps(dict(error=str(exc))).encode(),code=400)
host='127.0.0.1:8764'
if __name__=='__main__':
    server=ThreadingHTTPServer(('127.0.0.1',8764),API)
    if '--open' in sys.argv:webbrowser.open('http://'+host)
    server.serve_forever()
