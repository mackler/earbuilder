"""Match active speech level to the corresponding Lili recording, with peak headroom."""
from math import gcd
import subprocess
import numpy as np

try:
    import soundfile
except ImportError:
    soundfile=None

ENCODER=('libsndfile '+soundfile.__libsndfile_version__+' VBR .35') if soundfile is not None else 'ffmpeg libmp3lame q4'

def decode(path,rate=24000):
    if soundfile is not None:
        from scipy.signal import resample_poly
        x,original_rate=soundfile.read(path,dtype='float32')
        if x.ndim!=1:raise ValueError('Expected mono speech')
        if original_rate==rate:return x
        divisor=gcd(rate,original_rate)
        return resample_poly(x,rate//divisor,original_rate//divisor)

    pcm=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-threads','1','-i',str(path),
        '-ar',str(rate),'-ac','1','-f','f32le','pipe:1'])
    return np.frombuffer(pcm,dtype='<f4')

def speech_level(signal,rate=24000):
    # Apply the 48 kHz BS.1770 K-weighting stages before comparing active
    # speech. Short isolated words can lack a full integrated loudness block.
    from scipy.signal import resample_poly,sosfilt
    divisor=gcd(48000,rate)
    signal=resample_poly(signal,48000//divisor,rate//divisor)
    signal=sosfilt([[1.53512485958697,-2.69169618940638,1.19839281085285,1,-1.69065929318241,.73248077421585],
                    [1,-2,1,1,-1.99004745483398,.99007225036621]],signal)
    frame=48000//50
    usable=len(signal)//frame*frame
    if not usable:raise ValueError('Empty utterance')
    rms=np.sqrt(np.mean(signal[:usable].reshape(-1,frame).astype('float64')**2,axis=1))
    active=rms[rms>max(1e-5,rms.max()*.02)]
    if not len(active):raise ValueError('Silent utterance')
    return float(np.sqrt(np.mean(active**2)))

def match_level(signal,reference):
    target=speech_level(reference)
    # Linear through most of the speech range; smooth peak limiting above the knee.
    def apply(gain):
        x=signal*gain
        mag=np.abs(x)
        return np.sign(x)*(np.minimum(mag,.62)+.18*np.tanh(np.maximum(0,mag-.62)/.18))
    low,high=.05,16.
    for _ in range(14):
        mid=(low+high)/2
        if speech_level(apply(mid))<target:low=mid
        else:high=mid
    return apply((low+high)/2).astype('<f4')

def encode(path,pcm):
    if soundfile is not None:
        soundfile.write(path,pcm,24000,format='MP3',bitrate_mode='VARIABLE',compression_level=.35)
    else:
        subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','f32le','-ar','24000','-ac','1',
                        '-i','pipe:0','-q:a','4',str(path)],input=pcm.tobytes(),check=True)
