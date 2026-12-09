import sys,json,subprocess,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel("medium",device="cpu",compute_type="int8",cpu_threads=4)
def load(p):
    return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",p,"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout,np.float32)
for n in sys.argv[1:]:
    a=load(f"/home/user/khd/raw/{n}.mp4")
    segs,info=m.transcribe(a,language="ar",word_timestamps=True,vad_filter=True,condition_on_previous_text=False,initial_prompt="مقابلة في معرض، شركة خالد الدرع، تأسست عام ١٩٩٢، شاهي ولا قهوة، كم حبة رز، حليب، سوبر ماركت")
    out=[]
    for s in segs:
        out.append({"s":round(s.start,2),"e":round(s.end,2),"t":s.text,"w":[[round(w.start,2),round(w.end,2),w.word] for w in s.words]})
        print(n,f"{s.start:7.2f}-{s.end:7.2f}",s.text,flush=True)
    json.dump(out,open(f"/home/user/khd/tx/{n}.json","w"),ensure_ascii=False)
