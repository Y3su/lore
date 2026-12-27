"""Local reference similarity for casting QA. This is not an identity guarantee."""
from pathlib import Path
import math
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

_extractor=None
def embed(samples,sr):
    global _extractor
    if _extractor is None:
        import sherpa_onnx as so
        config=so.SpeakerEmbeddingExtractorConfig(model="models/campplus.onnx",num_threads=2,provider="cpu")
        _extractor=so.SpeakerEmbeddingExtractor(config)
    if samples.ndim==2:samples=samples.mean(axis=1)
    g=math.gcd(sr,16000)
    a=resample_poly(samples,16000//g,sr//g).astype('float32')
    st=_extractor.create_stream()
    st.accept_waveform(16000,a)
    st.input_finished()
    if not _extractor.is_ready(st):raise ValueError("Clip too short")
    v=np.asarray(_extractor.compute(st))
    if not np.isfinite(v).all() or not np.linalg.norm(v):raise ValueError('No stable voice signal')
    return v/np.linalg.norm(v)

def vector(p):return embed(*sf.read(p))
def score(ref,samples,sr):
    if len(samples)<sr*1.3:return None
    return round(float(vector(ref)@embed(samples,sr)),3)

if __name__=='__main__':
    import sys
    anchors=[vector(Path('library')/(s+'.wav')) for s in ['fablecast','preset-af_heart']]
    print('File, Finn, Luna')
    for path in sys.argv[1:]:
        v=vector(path)
        print(Path(path).name,*[round(float(v@a),3) for a in anchors])

