# Tell host from guest per utterance: log-mel stats + pitch, compared to host refs (his questions) and guest refs (their own answers) in the same clip.
import json, subprocess, sys, re, numpy as np
K = "/home/user/khd/"
SR = 16000
def load(c):
    return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",K+f"raw/{c}.mp4","-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout,np.float32)
def melfb(n=40, nfft=512):
    hz2m=lambda f:2595*np.log10(1+f/700); m2hz=lambda m:700*(10**(m/2595)-1)
    pts=m2hz(np.linspace(hz2m(80),hz2m(7600),n+2)); b=np.floor((nfft+1)*pts/SR).astype(int)
    fb=np.zeros((n,nfft//2+1))
    for i in range(1,n+1):
        for k in range(b[i-1],b[i]): fb[i-1,k]=(k-b[i-1])/max(1,b[i]-b[i-1])
        for k in range(b[i],b[i+1]): fb[i-1,k]=(b[i+1]-k)/max(1,b[i+1]-b[i])
    return fb
FB=melfb()
def feats(x):
    f=np.lib.stride_tricks.sliding_window_view(x,512)[::160]*np.hanning(512)
    p=np.abs(np.fft.rfft(f))**2; e=p.sum(1); keep=e>np.percentile(e,40)
    lm=np.log(p[keep]@FB.T+1e-9)
    lm=lm-lm.mean(1,keepdims=True)  # spectral shape, loudness removed
    # pitch by autocorrelation on voiced frames
    ps=[]
    for fr in f[keep][::2]:
        ac=np.correlate(fr,fr,'full')[511:]; lo,hi=SR//400,SR//70
        k=lo+np.argmax(ac[lo:hi]); 
        if ac[k]>0.3*ac[0]: ps.append(SR/k)
    return lm, (np.median(ps) if ps else 0)
def vec(x, spans):
    xs=np.concatenate([x[int(a*SR):int(b*SR)] for a,b in spans])
    lm,p=feats(xs); return lm.mean(0), p
