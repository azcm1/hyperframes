import sys,json,subprocess,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel("medium",device="cpu",compute_type="int8",cpu_threads=4)
for arg in sys.argv[1:]:
    n,a,b=arg.split(":"); a=float(a); b=float(b)
    x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-ss",str(a),"-t",str(b-a),"-i",f"raw/{n}.mp4","-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout,np.float32)
    segs=m.transcribe(x,language="ar",word_timestamps=True,condition_on_previous_text=False)[0]
    new=[]
    for s in segs:
        new.append({"s":round(s.start+a,2),"e":round(s.end+a,2),"t":s.text,"w":[[round(w.start+a,2),round(w.end+a,2),w.word] for w in s.words]})
        print(n,f"{s.start+a:7.2f}-{s.end+a:7.2f}",s.text,flush=True)
    old=json.load(open(f"tx/{n}.json"))
    keep=[s for s in old if s["s"]>=b-0.3]
    json.dump(sorted(new+keep,key=lambda s:s["s"]),open(f"tx/{n}.json","w"),ensure_ascii=False)
