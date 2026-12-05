import sys,subprocess,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel("medium",device="cpu",compute_type="int8",cpu_threads=2)
f,a,b,lang=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]
x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-ss",str(a),"-t",str(b-a),"-i",f,"-ac","1","-ar","16000","-f","f32le","-"],capture_output=True).stdout,np.float32)
for s in m.transcribe(x,language=lang,word_timestamps=True,condition_on_previous_text=False)[0]:
    print(" ".join(f"{w.start+a:.1f}:{w.word.strip()}" for w in s.words))
