"""Offline finish for VoxCPM2 takes. Input and output are mono float samples."""
import numpy as np
from scipy import signal,ndimage

def rms(x):
    return np.sqrt(np.mean(x*x)+1e-12)

def whisper(x,sr,seed):
    # Replace periodic excitation with shaped air, retaining the original fricatives.
    n=int(sr*.032)
    _,_,z=signal.stft(x,sr,nperseg=n,noverlap=3*n//4)
    rng=np.random.default_rng(seed)
    _,_,noise=signal.stft(rng.normal(size=x.size),sr,nperseg=n,noverlap=3*n//4)
    smooth=lambda v:ndimage.gaussian_filter1d(abs(v)**2,3,axis=0)
    envelope=np.sqrt(smooth(z)/(smooth(noise)+1e-12))
    hz=np.arange(len(z))[:,None]*sr/n
    tilt=np.interp(hz,[0,180,450,1100,3000,6500],[0,.12,.6,1,1.7,1])
    dry=np.interp(hz,[0,2200,5200],[.26,.32,.94])
    _,y=signal.istft(z*dry+noise*envelope*tilt*(1-dry),sr,nperseg=n,noverlap=3*n//4)
    return y[:len(x)]

def finish(x,sr,acting,seed):
    x=np.array(x,dtype=float)
    if x.ndim!=1 or not len(x) or not np.all(np.isfinite(x)):raise ValueError('Invalid voice audio')
    x=signal.sosfilt(signal.butter(2,65,fs=sr,btype='highpass',output='sos'),x)
    if acting=='scream':
        # Add irregular strain on loud vowels only. Keep the pitch and consonants intact.
        core=signal.sosfilt(signal.butter(2,[220,2200],fs=sr,btype='bandpass',output='sos'),x)
        energy=np.sqrt(np.maximum(0,ndimage.uniform_filter1d(core*core,int(.035*sr))))
        weight=np.clip((energy/(np.max(energy)+1e-9)-.24)*1.9,0,1)
        rng=np.random.default_rng(seed)
        t=np.arange(len(x))/sr
        flutter=np.interp(t,np.arange(0,t[-1]+.045,.045),rng.uniform(35,67,len(np.arange(0,t[-1]+.045,.045))))
        x*=1+.19*weight*np.sin(2*np.pi*np.cumsum(flutter)/sr)
        acting='shout'
    if acting=='whisper':
        x=whisper(x,sr,seed)
    elif acting=='shout':
        # Project the existing performance without shifting pitch or formants.
        # Compress only louder syllables and preserve the attack of each word.
        mid=signal.sosfilt(signal.butter(2,[800,3400],fs=sr,btype='bandpass',output='sos'),x)
        x=x+.13*mid
        power=np.maximum(0,ndimage.uniform_filter1d(x*x,int(.045*sr)))
        limit=max(1e-6,np.sqrt(np.max(power))*.42)
        gain=np.minimum(1,(limit/np.sqrt(power+1e-12))**.38)
        x*=ndimage.uniform_filter1d(gain,int(.016*sr))
        x=.82*x+.18*np.tanh(3*x)/2.2
    levels={'whisper':-27,'shout':-17,'laugh':-21}
    env=ndimage.uniform_filter1d(x*x,int(.035*sr))
    active=x[env>np.max(env)*.002]
    if len(active)==0:raise ValueError('Silent take')
    gain=10**(levels.get(acting,-21)/20)/rms(active)
    x*=min(gain,4,.91/max(abs(x)))
    fade=np.linspace(0,1,min(int(.005*sr),len(x)//2))
    if len(fade):
        x[:len(fade)]*=fade
        x[-len(fade):]*=fade[::-1]
    if acting=='shout':
        # Soft knee for isolated peaks, retaining level on sustained vowels.
        x*=min(1.7,.146/(rms(x[env>np.max(env)*.002])+1e-8))
        x=np.sign(x)*np.where(abs(x)>.68,.68+.22*np.tanh((abs(x)-.68)/.22),abs(x))
    return x

STYLES={
    'whisper':'ASMR, whispering a secret directly into your ear, extremely breathy, barely audible, voiceless whisper',
    'scream':'She is SCREAMING at the top of her lungs in absolute terror, shrill ragged screams, her voice cracks under the strain, desperate and terrified',
    'shout':'A sudden piercing desperate SHOUT, calling out at full volume across a roaring crowd. Forceful open vowels, pushing hard from the chest, breathless with urgency',
    'laugh':'Bursting into genuine uncontrollable laughter, laughing out loud, chuckling between words',
}

GENTLE={
    'whisper':'Whisper in a soft low breathy voice, quiet but clear, keeping the same speaking tone',
    'laugh':'Warm spontaneous chuckle followed by conversational speech with a smile',
}

def prepare(text,acting,direction,gentle=False):
    import re
    if acting not in STYLES:raise ValueError('Choose a supported delivery')
    user=re.sub(r'[()\r\n]',' ',direction).strip()[:240]
    prompt=(GENTLE[acting] if gentle and acting in GENTLE else STYLES[acting])+(', '+user if user else '')
    if acting=='laugh' and not re.match(r'^(?:ha[ ,.!-]*){2}',text,re.I):
        text=('Ha ha! ' if gentle else 'Ha ha ha! ')+text
    if acting in ('shout','scream'):
        text=re.sub(r'!+', '!!!',text.upper())
        if not text.endswith(('!','?')):text=text.rstrip('.')+'!!!'
    return text,prompt



def panic_edge(y,sr):
    # Unstable throat resonance that follows the most projected vowels.
    core=signal.sosfilt(signal.butter(2,[300,2500],fs=sr,btype='bandpass',output='sos'),y)
    env=np.sqrt(np.maximum(0,ndimage.uniform_filter1d(core**2,int(.032*sr))))
    pressure=np.clip(env/(np.percentile(env,98)+1e-8),0,1)
    t=np.arange(len(y))/sr
    tremor=.20*np.sin(2*np.pi*43*t+2*np.sin(31*t))+.13*np.sin(2*np.pi*74*t+3*np.sin(12*t))
    edge=np.tanh(8*core)*.16
    z=y+pressure*(core*tremor+edge*.52)
    return z*min(.91/(np.max(abs(z))+1e-9),1)
