"""Cut the street clips into one frame-exact A-roll. Usage: python3 tools/cut.py <folder with VID_*.mp4>"""
import json,subprocess,sys,re
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
SRC=Path(sys.argv[1]);ROOT=Path(__file__).resolve().parent.parent;TMP=SRC/"seg";TMP.mkdir(exist_ok=True)
CUTS=json.loads((ROOT/"tools/cuts.json").read_text())
clip=lambda n:next(SRC.glob(f"VID_*_{n}_*.mp4"))
def lufs(n):
    r=subprocess.run(["ffmpeg","-i",str(clip(n)),"-vn","-af","ebur128","-f","null","-"],capture_output=True,text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS",r)[-1])
G={n:min(14,-15-lufs(n)) for n in {c["clip"] for c in CUTS}}
print({k:round(v,1) for k,v in G.items()})
def run(i):
    c=CUTS[i];n=round((c["out"]-c["in"])*30);d=n/30;o=TMP/f"{i:02d}"
    subprocess.run(["ffmpeg","-v","error","-y","-ss",str(c["in"]),"-i",str(clip(c["clip"])),"-map","0:v","-vf","fps=30,scale=1080:1920:flags=lanczos,format=yuv420p","-frames:v",str(n),"-c:v","libx264","-preset","veryfast","-crf","14","-g","15","-threads","2",f"{o}.mp4"],check=True)
    subprocess.run(["ffmpeg","-v","error","-y","-ss",str(c["in"]),"-i",str(clip(c["clip"])),"-vn","-ac","2","-ar","48000","-af",f"highpass=f=80,volume={G[c['clip']]}dB,alimiter=limit=0.84:level=false,apad,atrim=end_sample={n*1600},afade=t=in:d=0.012,afade=t=out:st={d-.02}:d=0.02",f"{o}.wav"],check=True)
    return n
with ThreadPoolExecutor(2) as p: N=list(p.map(run,range(len(CUTS))))
for e in("mp4","wav"): (TMP/f"{e}.txt").write_text("".join(f"file '{i:02d}.{e}'\n" for i in range(len(CUTS))))
subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-i",str(TMP/"mp4.txt"),"-f","concat","-i",str(TMP/"wav.txt"),"-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","192k","-movflags","+faststart",str(ROOT/"assets/aroll.mp4")],check=True)
print("frames",sum(N),"seconds",sum(N)/30)
