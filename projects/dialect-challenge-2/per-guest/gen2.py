import json,subprocess,os,shutil,sys
B="/home/user/dialect2/"
s1=json.load(open(B+"build/spec.json")); s2=json.load(open(B+"build/spec2.json"))
g=open(B+"build/gen.py").read()
FONTS=g.split('FONTS="""')[1].split('"""')[0]
VARS=""":root{--navy:#101a3c;--ink:#ffffff;--accent:#ffc93c;--blue:#4f86c0;--muted:#5b6478;--card:#ffffff}"""
AR="٠١٢٣٤٥٦٧٨٩"
def an(n): return "".join(AR[int(c)] for c in str(n))
def dur(f): return float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f],capture_output=True,text=True).stdout)
HOST=s1["host"]
for i,p in enumerate(s2["people"]):
    q=s1["people"][i]; slug=p["slug"]; D=B+"v2_"+slug
    shutil.rmtree(D,ignore_errors=True); os.makedirs(D+"/compositions")
    for f in ["hyperframes.json","meta.json","package.json","CLAUDE.md","AGENTS.md"]:
        if os.path.exists(B+"video/"+f): shutil.copy(B+"video/"+f,D)
    shutil.copytree(B+"video/assets",D+"/assets",ignore=shutil.ignore_patterns("cut.mp4"))
    shutil.copy(B+"build/sa.svg",D+"/assets/flags/sa.svg")
    os.link(B+f"build/s2_{slug}.mp4",D+"/assets/footage.mp4")
    T=round(dur(D+"/assets/footage.mp4")-0.05,2)
    lenA=p["A"][1]-p["A"][0]; b0=p["B"][0]
    K=[list(p["A"])]; cur=p["B"][0]
    for a,b in sorted(p.get("cuts",[])):
        if a>cur: K.append([cur,a])
        cur=max(cur,b)
    K.append([cur,p["B"][1]])
    def mp(t):
        o=0
        for a,b in K:
            if t<a: return round(o,2)
            if t<=b: return round(o+t-a,2)
            o+=b-a
        return round(o,2)
    rel=[mp(t) for t in q["items"]]
    say=round(max(0.3,p["say"]-p["A"][0]),2)
    tags=[("hf",p["host"],"sa","السعودية",0.2)]+[(f"gf{j}",xy,q["flag"],q["country"],say+0.1*j) for j,xy in enumerate(p["guests"])]
    fl=[];tw=[]
    for tid,(x,y),code,name,t0 in tags:
        fl.append(f'''    <div id="{tid}" class="clip tag" data-start="{t0}" data-duration="{round(T-t0,2)}" data-track-index="{1 if tid=='hf' else 2}" style="left:{x-150}px; top:{y-215}px;">
      <div class="tagin" id="{tid}i"><img class="flag" src="assets/flags/{code}.svg" alt="" /><div class="tip"></div></div>
    </div>''')
        tw.append(f'tl.fromTo("#{tid}i",{{y:-40,scale:0.3,opacity:0}},{{y:0,scale:1,opacity:1,duration:0.5,ease:"back.out(2)"}},{t0});')
    it=[]
    for k in range(10):
        s=rel[k]; e=(rel[k+1]-0.12) if k<9 else min(T-0.15,s+8)
        orig=q["orig"][k] if q["orig"] else ""
        zh=" zh" if q["flag"]=="sg" else ""
        ol=f'<div class="orig{zh}">{orig}</div>' if orig else ""
        it.append(f'''    <div id="it{k+1}" class="clip item" data-start="{s}" data-duration="{round(e-s,2)}" data-track-index="{3+k%2}">
      <div class="card" id="c{k+1}">
        <span class="num">{k+1}</span><img src="assets/icons/{k+1}.png" alt="" />
      </div>
    </div>''')
        tw.append(f'tl.fromTo("#c{k+1}",{{y:60,opacity:0,scale:0.6}},{{y:0,opacity:1,scale:1,duration:0.45,ease:"back.out(1.8)"}},{s});')
        tw.append(f'tl.to("#c{k+1}",{{opacity:0,y:-24,duration:0.22,ease:"power2.in"}},{round(e-0.24,2)});')
    comp=f'''<template>
  <style>
{FONTS}
{VARS}
    #root {{ position:absolute; inset:0; font-family:Cairo, ZH, sans-serif; direction:rtl; }}
    .tag {{ position:absolute; width:300px; height:235px; }}
    .tagin {{ position:absolute; inset:0; display:flex; flex-direction:column; align-items:center; justify-content:flex-end; padding-bottom:40px; opacity:0; transform-origin:50% 100%; }}
    .flag {{ width:225px; height:150px; border-radius:18px; object-fit:cover; box-shadow:0 0 0 7px #fff, 0 12px 28px rgba(0,0,0,.4); }}
    .tname {{ margin-top:16px; padding:0 22px; border-radius:999px; background:rgba(16,26,60,.88); color:#fff; font-size:38px; font-weight:900; line-height:1.4; }}
    .tip {{ width:0; height:0; border-left:16px solid transparent; border-right:16px solid transparent; border-top:16px solid #fff; margin-top:7px; }}
    .item {{ position:absolute; left:300px; top:880px; width:480px; height:440px; }}
    .card {{ position:absolute; inset:0; display:flex; align-items:center; justify-content:center; background:#fff; border-radius:48px; opacity:0; box-shadow:0 18px 48px rgba(0,0,0,.35); }}
    .card img {{ width:390px; height:370px; object-fit:contain; }}
    .num {{ position:absolute; top:-30px; right:-30px; width:110px; height:110px; border-radius:50%; background:var(--blue); color:#fff; font-size:64px; font-weight:900; display:flex; align-items:center; justify-content:center; box-shadow:0 0 0 8px #fff; font-family:Cairo, sans-serif; direction:ltr; }}
  </style>
  <div id="root" data-composition-id="guest" data-width="1080" data-height="1920" data-layout-allow-overlap>
{chr(10).join(fl)}
{chr(10).join(it)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {(chr(10)+"    ").join(tw)}
    window.__timelines["guest"] = tl;
  </script>
</template>
'''
    open(D+"/compositions/guest.html","w").write(comp)
    idx=f'''<!doctype html>
<html lang="ar" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin:0; padding:0; box-sizing:border-box; }}
      html, body {{ width:1080px; height:1920px; overflow:hidden; background:#000; }}
      #root {{ position:relative; width:1080px; height:1920px; background:#000; }}
      #footage {{ position:absolute; inset:0; width:1080px; height:1920px; object-fit:cover; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{T}" data-width="1080" data-height="1920">
      <video id="footage" class="clip" src="assets/footage.mp4" data-start="0" data-duration="{T}" data-track-index="0" data-has-audio="true" playsinline></video>
      <div id="guest" data-composition-id="guest" data-composition-src="compositions/guest.html" data-start="0" data-duration="{T}" data-track-index="1" data-track-kind="graphics" data-width="1080" data-height="1920"></div>
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
'''
    open(D+"/index.html","w").write(idx)
    print(slug,T,"say",say,"item1",rel[0])
