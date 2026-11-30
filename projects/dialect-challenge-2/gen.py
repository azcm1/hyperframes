import json,subprocess
B="/home/user/dialect2/"
sp=json.load(open(B+"build/spec.json"))
def dur(f): return float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f],capture_output=True,text=True).stdout)
total=round(dur(B+"video/assets/cut.mp4")-0.05,2)
AR_NUM="٠١٢٣٤٥٦٧٨٩"
def an(n): return "".join(AR_NUM[int(c)] for c in str(n))
FONTS="""
@font-face{font-family:Cairo;font-weight:700;src:url(assets/fonts/cairo-arabic-700-normal.woff2) format("woff2");unicode-range:U+0600-06FF,U+0750-077F,U+FB50-FDFF,U+FE70-FEFF,U+200C-200F}
@font-face{font-family:Cairo;font-weight:900;src:url(assets/fonts/cairo-arabic-900-normal.woff2) format("woff2");unicode-range:U+0600-06FF,U+0750-077F,U+FB50-FDFF,U+FE70-FEFF,U+200C-200F}
@font-face{font-family:Cairo;font-weight:700;src:url(assets/fonts/cairo-latin-700-normal.woff2) format("woff2");unicode-range:U+0000-00FF}
@font-face{font-family:Cairo;font-weight:900;src:url(assets/fonts/cairo-latin-900-normal.woff2) format("woff2");unicode-range:U+0000-00FF}
@font-face{font-family:Cairo;font-weight:700;src:url(assets/fonts/cairo-latin-ext-700-normal.woff2) format("woff2");unicode-range:U+0100-024F,U+0259,U+1E00-1EFF}
@font-face{font-family:Cairo;font-weight:900;src:url(assets/fonts/cairo-latin-ext-900-normal.woff2) format("woff2");unicode-range:U+0100-024F,U+0259,U+1E00-1EFF}
@font-face{font-family:ZH;src:url(assets/fonts/zh-subset.woff2) format("woff2")}
"""
VARS=""":root{--navy:#101a3c;--ink:#ffffff;--accent:#ffc93c;--blue:#4f86c0;--muted:#5b6478;--card:#ffffff}"""
starts=[];t=0
for p in sp["people"]:
    p["len"]=round(p["out"]-p["in"],2) if False else None
for i,p in enumerate(sp["people"]):
    L=dur(B+f"build/seg{i}.mp4"); p["len"]=round(L,3); p["start"]=round(t,3); t+=L
INTRO=3.4
hosts=[]
for i,p in enumerate(sp["people"]):
    cid=f"p{i+1}"
    L=p["len"]; 
    if p["start"]+L>total: L=round(total-p["start"],3)
    rel=[round(x-p["in"],2) for x in p["items"]]
    bstart=round(INTRO-p["start"],2) if i==0 else 0.15
    clips=[];tw=[]
    clips.append(f'''    <div id="banner" class="clip" data-start="{bstart}" data-duration="{round(L-bstart-0.1,2)}" data-track-index="1">
      <div class="pill" id="pill"><img class="flag" src="assets/flags/{p["flag"]}.svg" alt="" /><span class="cname" data-var-text="country">{p["country"]}</span></div>
    </div>''')
    tw.append(f'tl.fromTo("#pill",{{y:-60,opacity:0}},{{y:0,opacity:1,duration:0.45,ease:"back.out(1.6)"}},{bstart});')
    for k in range(10):
        s=rel[k]; e=(rel[k+1]-0.12) if k<9 else min(L-0.15, s+8)
        d=round(e-s,2)
        orig=p["orig"][k] if p["orig"] else ""
        zh=" zh" if p["flag"]=="sg" else ""
        origline=f'<div class="orig{zh}">{orig}</div>' if orig else ""
        clips.append(f'''    <div id="it{k+1}" class="clip item" data-start="{s}" data-duration="{d}" data-track-index="{2+k%2}">
      <div class="card" id="c{k+1}">
        <div class="pic"><span class="num">{an(k+1)}</span><img src="assets/icons/{k+1}.png" alt="" /></div>
        <div class="txt"><div class="word" id="w{k+1}">{p["ar"][k]}</div>{origline}<div class="ours">وإحنا نقول: <b>{sp["host"][k]}</b></div></div>
      </div>
    </div>''')
        tw.append(f'tl.fromTo("#c{k+1}",{{y:70,opacity:0,scale:0.94}},{{y:0,opacity:1,scale:1,duration:0.38,ease:"power3.out"}},{s});')
        tw.append(f'tl.fromTo("#w{k+1}",{{scale:0.55,opacity:0}},{{scale:1,opacity:1,duration:0.42,ease:"back.out(2.2)"}},{round(s+0.85,2)});')
        tw.append(f'tl.to("#c{k+1}",{{opacity:0,y:-24,duration:0.22,ease:"power2.in"}},{round(e-0.24,2)});')
    html=f'''<template>
  <style>
{FONTS}
{VARS}
    #root {{ position:absolute; inset:0; font-family:Cairo, ZH, sans-serif; direction:rtl; }}
    #banner {{ position:absolute; top:176px; left:0; right:0; display:flex; justify-content:center; }}
    .pill {{ display:flex; align-items:center; gap:22px; padding:14px 36px 14px 20px; border-radius:999px; background:rgba(16,26,60,.86); box-shadow:0 10px 30px rgba(0,0,0,.3); opacity:0; }}
    .flag {{ width:92px; height:69px; border-radius:12px; object-fit:cover; box-shadow:0 0 0 3px rgba(255,255,255,.9); }}
    .cname {{ color:var(--ink); font-size:60px; font-weight:900; line-height:1.1; }}
    .item {{ position:absolute; left:48px; right:48px; top:1000px; height:310px; }}
    .card {{ position:absolute; inset:0; display:flex; align-items:center; gap:30px; padding:22px 30px; background:var(--card); border-radius:40px; opacity:0; box-shadow:0 18px 48px rgba(0,0,0,.35); }}
    .pic {{ position:relative; flex:0 0 250px; height:250px; border-radius:30px; background:#eef3fa; display:flex; align-items:center; justify-content:center; }}
    .pic img {{ max-width:200px; max-height:200px; object-fit:contain; }}
    .num {{ position:absolute; top:-18px; right:-18px; width:76px; height:76px; border-radius:50%; background:var(--blue); color:#fff; font-size:44px; font-weight:900; display:flex; align-items:center; justify-content:center; box-shadow:0 0 0 6px #fff; }}
    .txt {{ flex:1; display:flex; flex-direction:column; align-items:flex-start; gap:6px; min-width:0; }}
    .word {{ color:var(--navy); font-size:92px; font-weight:900; line-height:1.15; transform-origin:right center; white-space:nowrap; opacity:0; }}
    .orig {{ color:var(--muted); font-size:44px; font-weight:700; line-height:1.1; direction:ltr; }}
    .orig.zh {{ font-family:ZH, sans-serif; font-size:52px; }}
    .ours {{ margin-top:8px; padding:4px 22px; border-radius:999px; background:var(--accent); color:var(--navy); font-size:36px; font-weight:700; }}
    .ours b {{ font-weight:900; }}
  </style>
  <div id="root" data-composition-id="{cid}" data-width="1080" data-height="1920" data-layout-allow-overlap>
{chr(10).join(clips)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {chr(10)+"    ".join(tw)}
    window.__timelines["{cid}"] = tl;
  </script>
</template>
'''
    open(B+f"video/compositions/{cid}.html","w").write(html)
    hosts.append(f'''      <div id="{cid}" data-composition-id="{cid}" data-composition-src="compositions/{cid}.html" data-start="{p["start"]}" data-duration="{L}" data-track-index="2" data-track-kind="graphics" data-width="1080" data-height="1920"></div>''')
grid="".join(f'<div class="g"><span>{an(k)}</span><img src="assets/icons/{k}.png" alt="" /></div>' for k in range(1,11))
index=f'''<!doctype html>
<html lang="ar" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
{FONTS}
{VARS}
      * {{ margin:0; padding:0; box-sizing:border-box; }}
      html, body {{ width:1080px; height:1920px; overflow:hidden; background:#000; }}
      #root {{ position:relative; width:1080px; height:1920px; background:#000; font-family:Cairo, sans-serif; direction:rtl; }}
      #footage {{ position:absolute; inset:0; width:1080px; height:1920px; object-fit:cover; }}
      #intro {{ position:absolute; inset:0; }}
      #ttl {{ position:absolute; top:176px; left:0; right:0; display:flex; flex-direction:column; align-items:center; gap:10px; }}
      #ttl h1 {{ padding:6px 44px 14px; border-radius:30px; background:var(--accent); color:var(--navy); font-size:96px; font-weight:900; line-height:1.2; box-shadow:0 12px 36px rgba(0,0,0,.35); }}
      #ttl p {{ padding:6px 30px; border-radius:999px; background:rgba(16,26,60,.86); color:#fff; font-size:46px; font-weight:700; }}
      #grid {{ position:absolute; left:40px; right:40px; top:880px; padding:26px 22px; border-radius:40px; background:#fff; display:grid; grid-template-columns:repeat(5,1fr); gap:18px 10px; direction:ltr; box-shadow:0 18px 48px rgba(0,0,0,.35); }}
      .g {{ position:relative; height:180px; display:flex; align-items:center; justify-content:center; }}
      .g img {{ max-width:150px; max-height:140px; object-fit:contain; margin-top:20px; }}
      .g span {{ position:absolute; top:-4px; left:50%; margin-left:-26px; width:52px; height:52px; border-radius:50%; background:var(--blue); color:#fff; font-size:32px; font-weight:900; display:flex; align-items:center; justify-content:center; z-index:1; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{total}" data-width="1080" data-height="1920">
      <video id="footage" class="clip" src="assets/cut.mp4" data-start="0" data-duration="{total}" data-track-index="0" data-has-audio="true" playsinline></video>
      <div id="intro" class="clip" data-start="0" data-duration="{INTRO}" data-track-index="1" data-track-kind="graphics">
        <div id="ttl"><h1 id="ttlh">تحدّي اللهجات</h1><p id="ttlp">١٠ أشياء · كيف تسمّونها؟</p></div>
        <div id="grid">{grid}</div>
      </div>
{chr(10).join(hosts)}
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      tl.fromTo("#ttlh", {{ y: -80, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.5, ease: "back.out(1.7)" }}, 0);
      tl.fromTo("#ttlp", {{ y: -30, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.4, ease: "power3.out" }}, 0.2);
      tl.fromTo("#grid", {{ y: 90, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.45, ease: "power3.out" }}, 0.15);
      tl.fromTo(".g", {{ scale: 0.4, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.35, ease: "back.out(2)", stagger: 0.07 }}, 0.3);
      tl.to(["#ttl", "#grid"], {{ opacity: 0, y: -30, duration: 0.3, ease: "power2.in" }}, {INTRO - 0.32});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
'''
open(B+"video/index.html","w").write(index)
print("total",total,[ (p["country"],p["start"],p["len"]) for p in sp["people"]])
