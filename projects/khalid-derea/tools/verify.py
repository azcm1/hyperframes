import sys,json,subprocess,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel("medium",device="cpu",compute_type="int8",cpu_threads=3)
for slug in sys.argv[1:]:
    segs=json.load(open(f"v_{slug}/segs.json"))
    x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f"v_{slug}/assets/footage.mp4","-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout,np.float32)
    for s in segs:
        a,b=s["t0"],s["t1"]
        y=x[int(a*16000):int(b*16000)]
        t=" ".join(z.text.strip() for z in m.transcribe(y,language="ar",condition_on_previous_text=False)[0])
        print(f"{slug} {s['c']} {a:6.2f}-{b:6.2f} | {s['tx'][:60]} || {t}",flush=True)
