import json,subprocess,sys
B="/home/user/dialect2/"
s1=json.load(open(B+"build/spec.json")); s2=json.load(open(B+"build/spec2.json"))
def keeps(p):
    k=[list(p["A"])]; cur=p["B"][0]
    for a,b in sorted(p["cuts"]):
        if a>cur: k.append([cur,a])
        cur=max(cur,b)
    if cur<p["B"][1]: k.append([cur,p["B"][1]])
    return k
for i,p in enumerate(s2["people"]):
    if p["slug"] not in sys.argv[1:]: continue
    src=f"{B}raw/{s1['people'][i]['clip']}.mp4"; K=keeps(p)
    args=["ffmpeg","-v","error","-y"]; fc=""; cat=""
    for j,(a,b) in enumerate(K):
        args+=["-ss",str(a),"-t",f"{b-a:.3f}","-i",src]
        fc+=f"[{j}:a]afade=t=in:d=0.03,afade=t=out:st={b-a-0.04:.3f}:d=0.04[a{j}];"; cat+=f"[{j}:v][a{j}]"
    fc+=f"{cat}concat=n={len(K)}:v=1:a=1[v0][a];[v0]scale=1080:1920,fps=30,format=yuv420p[v]"
    subprocess.run(args+["-filter_complex",fc,"-map","[v]","-map","[a]","-c:v","libx264","-preset","veryfast","-crf","18","-g","30","-threads","4","-c:a","aac","-b:a","192k","-ar","48000","-ac","2","-movflags","+faststart",f"{B}build/s2_{p['slug']}.mp4"],check=True)
    print(p["slug"],len(K),"pieces",subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f"{B}build/s2_{p['slug']}.mp4"],capture_output=True,text=True).stdout.strip(),flush=True)
