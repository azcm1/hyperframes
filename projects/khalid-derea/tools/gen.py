# Build one HyperFrames project per question video from spec.json.
# usage: python3 tools/gen.py [slug ...]
import json, os, shutil, subprocess, sys, html, hashlib

K = "/home/user/khd/"
SPEC = json.load(open(K + "spec.json", encoding="utf8"))
AR = "٠١٢٣٤٥٦٧٨٩"
FPS = 30


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr[-2000:])
    return r.stdout


def dur(f):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]))


def words_of(clip):
    return [w for s in json.load(open(K + f"tx/{clip}.json", encoding="utf8")) for w in s["w"]]


_env = {}


def envelope(c):
    """10 ms RMS envelope of a clip's audio."""
    if c not in _env:
        import numpy as np
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", K + f"raw/{c}.mp4", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
        x = np.frombuffer(raw, np.int16).astype(np.float32)
        n = len(x) // 160
        _env[c] = np.sqrt((x[: n * 160].reshape(n, 160) ** 2).mean(1))
    return _env[c]


def snap(c, t, lo, hi):
    """Move a cut to the quietest 10 ms within [t+lo, t+hi]."""
    e = envelope(c)
    i0, i1 = max(0, int((t + lo) * 100)), min(len(e) - 1, int((t + hi) * 100))
    if i1 <= i0:
        return t
    # smooth over 50 ms so a single quiet sample between syllables is not picked
    import numpy as np
    w = np.convolve(e, np.ones(5) / 5, mode="same")
    k = i0 + int(np.argmin(w[i0 : i1 + 1]))
    return k / 100


def cut(seg):
    """Encode one segment to a cached mp4 at a frame-exact length."""
    c = seg["c"]
    if not seg.get("exact"):
        if not seg.get("xa"):
            seg["a"] = snap(c, seg["a"], -0.25, 0.05)
        if not seg.get("xb"):
            seg["b"] = snap(c, seg["b"], -0.05, 0.3)
    a, b = seg["a"], seg["b"]
    key = hashlib.md5(f"{c}{a}{b}v3".encode()).hexdigest()[:10]
    out = K + f"cache/{c}_{key}.mp4"
    n = round((b - a) * FPS)
    if not os.path.exists(out):
        os.makedirs(K + "cache", exist_ok=True)
        d = n / FPS
        run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-i", K + f"raw/{c}.mp4", "-t", f"{d:.3f}",
             "-map", "0:v:0", "-map", "0:a:0",
             "-vf", f"fps={FPS},scale=1080:1920,setsar=1", "-frames:v", str(n),
             "-af", f"loudnorm=I=-15:TP=-1.5:LRA=9,aresample=48000,afade=t=in:d=0.03,afade=t=out:st={d-0.04:.3f}:d=0.04,apad,atrim=0:{d:.3f}",
             "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-pix_fmt", "yuv420p",
             "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", out])
    return out, n / FPS


def caption_words(seg):
    """Corrected caption text spread over the whisper word timings inside the segment."""
    text = seg.get("tx")
    if not text:
        return []
    ws = [w for w in words_of(seg["c"]) if w[1] > seg["a"] + 0.02 and w[0] < seg["b"] - 0.02]
    toks = text.replace("…", " ").replace(".", " ").replace("،", " ").split()
    if not ws:
        s0, e0 = seg["a"] + 0.1, seg["b"] - 0.1
        ws = [[s0, e0, ""]]
    if len(ws) == len(toks):
        return [(max(w[0], seg["a"]), min(w[1], seg["b"]), t) for w, t in zip(ws, toks)]
    s0, e0 = max(ws[0][0], seg["a"]), min(ws[-1][1], seg["b"])
    tot = sum(len(t) + 2 for t in toks)
    out, acc = [], 0
    for t in toks:
        st = s0 + (e0 - s0) * acc / tot
        acc += len(t) + 2
        out.append((st, s0 + (e0 - s0) * acc / tot, t))
    return out


def groups_of(words, maxw=3):
    gs, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        gap = words[i + 1][0] - w[1] if i + 1 < len(words) else 9
        if len(cur) >= maxw or gap > 0.35 or w[2].endswith(("؟", "،", ".", "!")):
            gs.append(cur)
            cur = []
    if cur:
        gs.append(cur)
    return gs


FONTS = """    @font-face { font-family: "Cairo"; src: url("assets/fonts/cairo-arabic-900-normal.woff2") format("woff2"); font-weight: 900; unicode-range: U+0600-06FF, U+0750-077F, U+0870-088E, U+0890-0891, U+0898-08E1, U+08E3-08FF, U+200C-200E, U+2010-2011, U+204F, U+2E41, U+FB50-FDFF, U+FE70-FE74, U+FE76-FEFC; }
    @font-face { font-family: "Cairo"; src: url("assets/fonts/cairo-latin-900-normal.woff2") format("woff2"); font-weight: 900; }
    @font-face { font-family: "Cairo"; src: url("assets/fonts/cairo-arabic-700-normal.woff2") format("woff2"); font-weight: 700; unicode-range: U+0600-06FF, U+0750-077F, U+0870-088E, U+0890-0891, U+0898-08E1, U+08E3-08FF, U+200C-200E, U+2010-2011, U+204F, U+2E41, U+FB50-FDFF, U+FE70-FE74, U+FE76-FEFC; }
    @font-face { font-family: "Cairo"; src: url("assets/fonts/cairo-latin-700-normal.woff2") format("woff2"); font-weight: 700; }"""

VARS = "--green:#214d3a; --deep:#17382a; --cream:#fff5e4; --gold:#f2c14e; --red:#8b1e1e;"
BRAND = "شركة خالد درع الدرع وشريكه"


def build(v):
    slug = v["slug"]
    D = K + "v_" + slug
    shutil.rmtree(D, ignore_errors=True)
    os.makedirs(D + "/compositions")
    for f in ["hyperframes.json", "meta.json", "package.json"]:
        shutil.copy(K + "base/" + f, D)
    shutil.copytree(K + "base/assets", D + "/assets")
    if v.get("card"):
        shutil.copy(K + f"cards/{v['card']}.png", D + "/assets/card.png")
    PANEL = None
    BOX = v.get("box")  # challenge picture in a white box over the lower middle, for the whole video
    if BOX:
        shutil.copy(K + f"cards/box_{BOX}.png", D + "/assets/box.png")
        from PIL import Image
        BW, BH = Image.open(K + f"cards/box_{BOX}.png").size
        BX, BY = (1080 - BW) // 2, v["boxTop"]

    # ---- footage: cut + concat
    parts, t, segs = [], 0.0, []
    for s in v["segs"]:
        f, d = cut(s)
        parts.append(f)
        segs.append(dict(s, t0=round(t, 3), t1=round(t + d, 3)))
        t += d
    lst = D + "/concat.txt"
    open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", "-movflags", "+faststart", D + "/assets/footage.mp4"])
    os.remove(lst)
    F = round(dur(D + "/assets/footage.mp4") - 0.02, 2)
    OUT = 3.4 if v.get("cta") else 2.6  # brand outro (carries the CTA)
    T = round(F + OUT, 2)

    # ---- overlays
    els, tw = [], []
    cardsegs = [s for s in segs if s.get("card")]
    for i, s in enumerate(cardsegs):
        a, b = round(s["t0"], 2), round(s["t1"], 2)
        els.append(f'''    <div id="card{i}" class="clip cardw" data-start="{a}" data-duration="{round(b - a, 2)}" data-track-index="2">
      <img id="cardi{i}" class="cardi" src="assets/card.png" alt="" />
    </div>''')
        tw.append(f'tl.fromTo("#cardi{i}", {{opacity:0, scale:1.08}}, {{opacity:1, scale:1, duration:0.3, ease:"power3.out"}}, {a});')
        tw.append(f'tl.to("#cardi{i}", {{scale:1.035, duration:{round(b - a - 0.5, 2)}, ease:"none"}}, {a + 0.3});')
        tw.append(f'tl.to("#cardi{i}", {{opacity:0, scale:0.94, duration:0.18, ease:"power2.in"}}, {round(b - 0.2, 2)});')
    if BOX:
        vs = v.get("vs")
        vsel = f'<div class="vs3" style="left:{vs[0] - 24}px; top:{vs[1] - 24}px;">vs</div>' if vs else ""
        els.append(f'''    <div id="box" class="clip bxw" data-start="0" data-duration="{F}" data-track-index="2" data-layout-allow-safe-zone style="left:{BX}px; top:{BY}px; width:{BW}px; height:{BH}px;">
      <div id="bxi" class="bxi"><img class="bxim" src="assets/box.png" alt="" />{vsel}</div>
    </div>''')
        tw.append('tl.fromTo("#bxi", {opacity:0, scale:0.7, y:60}, {opacity:1, scale:1, y:0, duration:0.45, ease:"back.out(1.7)"}, 0.25);')
    # title pill: visible over footage whenever no card is up
    spans, cur = [], 0.0
    for s in cardsegs:
        if s["t0"] - cur > 0.3:
            spans.append((cur, s["t0"]))
        cur = s["t1"]
    if F - cur > 0.3:
        spans.append((cur, F))
    if v.get("score") and cardsegs:  # the live score takes the title's place once the card is shown
        spans = [sp for sp in spans if sp[1] <= cardsegs[0]["t0"] + 0.01]
    for i, (a, b) in enumerate(spans):
        a, b = round(a, 2), round(b, 2)
        els.append(f'''    <div id="ttl{i}" class="clip ttlw" data-start="{a}" data-duration="{round(b - a, 2)}" data-track-index="3">
      <div id="ttli{i}" class="ttl" data-layout-allow-safe-zone><span class="tq">{html.escape(v["title"])}</span></div>
    </div>''')
        if a == 0:
            tw.append(f'tl.set("#ttli{i}", {{opacity:1}}, 0);')
        else:
            tw.append(f'tl.fromTo("#ttli{i}", {{opacity:0, y:-30}}, {{opacity:1, y:0, duration:0.3, ease:"back.out(1.6)"}}, {a});')
        tw.append(f'tl.to("#ttli{i}", {{opacity:0, duration:0.12}}, {round(b - 0.13, 2)});')
    # name tags
    for i, s in enumerate(segs):
        if not s.get("name"):
            continue
        x, y = s.get("nxy", [640, 990 if s.get("big") else 820])
        a, b = round(s["t0"] + 0.15, 2), round(s["t1"], 2)
        els.append(f'''    <div id="nm{i}" class="clip nmw" data-start="{a}" data-duration="{round(b - a, 2)}" data-track-index="4" style="left:{min(max(x - 200, 80), 488)}px; top:{max(y, 300)}px;">
      <div id="nmi{i}" class="nm">{html.escape(s["name"])}<i class="tip"></i></div>
    </div>''')
        tw.append(f'tl.fromTo("#nmi{i}", {{opacity:0, y:24, scale:0.6}}, {{opacity:1, y:0, scale:1, duration:0.4, ease:"back.out(2)"}}, {a});')
        tw.append(f'tl.to("#nmi{i}", {{opacity:0, duration:0.12}}, {round(b - 0.13, 2)});')
    # big reveal (e.g. the founding year)
    for i, s in enumerate(segs):
        if not s.get("reveal"):
            continue
        a, b = round(s["t0"], 2), round(s["t1"], 2)
        top, big = s["reveal"][:2]
        rsz = s["reveal"][2] if len(s["reveal"]) > 2 else 150
        els.append(f'''    <div id="rv{i}" class="clip rvw" data-start="{a}" data-duration="{round(b - a, 2)}" data-track-index="5">
      <div id="rvi{i}" class="rv"><div class="rvt">{html.escape(top)}</div><div class="rvb" style="font-size:{rsz}px;">{html.escape(big)}</div></div>
    </div>''')
        tw.append(f'tl.fromTo("#rvi{i}", {{opacity:0, scale:0.5}}, {{opacity:1, scale:1, duration:0.45, ease:"back.out(1.8)"}}, {a + 0.1});')
        tw.append(f'tl.to("#rvi{i}", {{opacity:0, duration:0.15}}, {round(b - 0.16, 2)});')
    # big guess badge (number answers)
    for i, s in enumerate(segs):
        if not s.get("big") or BOX:
            continue
        a = round(s["t0"] + max(0.0, s.get("bigAt", s["a"] + 0.2) - s["a"]), 2)
        b = round(s["t1"], 2)
        if b - a < 0.4:
            a = round(b - 0.4, 2)
        els.append(f'''    <div id="bg{i}" class="clip bgw" data-start="{a}" data-duration="{round(b - a, 2)}" data-track-index="5">
      <div id="bgi{i}" class="bgn">{html.escape(s["big"].translate(str.maketrans("0123456789,", "٠١٢٣٤٥٦٧٨٩٬")))}</div>
    </div>''')
        tw.append(f'tl.fromTo("#bgi{i}", {{opacity:0, scale:0.3, rotation:-8}}, {{opacity:1, scale:1, rotation:-4, duration:0.35, ease:"back.out(2.4)"}}, {a});')
        tw.append(f'tl.to("#bgi{i}", {{opacity:0, duration:0.1}}, {round(b - 0.11, 2)});')
    # live score (tea vs coffee)
    if v.get("score"):
        teams = v["score"]  # [[key, label, colour, textColour], ...]
        votes = []
        for s in segs:
            for k in s.get("vote", "").split("+"):
                if k:
                    votes.append((round(s["t0"] + max(0.0, s.get("voteAt", s["a"] + 0.3) - s["a"]), 2), k))
        a = round(cardsegs[0]["t1"], 2) if cardsegs else 0.0
        b = F
        cols = []
        for key, label, bgc, fgc in teams:
            n = sum(1 for _, k in votes if k == key)
            digits = "".join(f'<b id="sc_{key}{j}" class="scd">{"".join(AR[int(c)] for c in str(j))}</b>' for j in range(n + 1))
            cols.append(f'<div id="sp_{key}" class="scp" style="background:{bgc}; color:{fgc};"><span class="scl">{html.escape(label)}</span><span class="scn">{digits}</span></div>')
            tw.append(f'tl.set("#sc_{key}0", {{opacity:1}}, {a});')
            tw.append(f'tl.set("#sp_{key}", {{scale:1}}, {a});')
            c = 0
            for t, k in votes:
                if k != key:
                    continue
                tw.append(f'tl.set("#sc_{key}{c}", {{opacity:0}}, {t});')
                c += 1
                tw.append(f'tl.set("#sc_{key}{c}", {{opacity:1}}, {t});')
                tw.append(f'tl.set("#sp_{key}", {{scale:1.18}}, {t});')
                tw.append(f'tl.to("#sp_{key}", {{scale:1, duration:0.4, ease:"back.out(3)"}}, {round(t + 0.01, 2)});')
        if BOX:
            cols = []
            for key, label, bgc, fgc in teams:
                n = sum(1 for _, k in votes if k == key)
                digits = "".join(f'<b id="sc_{key}{j}" class="scd2">{"".join(AR[int(c)] for c in str(j))}</b>' for j in range(n + 1))
                x = v["scoreX"][key]
                cols.append(f'<div id="sp_{key}" class="sc3" style="left:{x - 38}px; top:{BH - 84}px;">{digits}</div>')
            els.append(f'''    <div id="score" class="clip scw3" data-start="{a}" data-duration="{round(b - a, 2)}" data-track-index="4" data-layout-allow-safe-zone style="left:{BX}px; top:{BY}px; width:{BW}px; height:{BH}px;">
      <div id="scin" class="scin2">{''.join(cols)}</div>
    </div>''')
            tw.append(f'tl.fromTo("#scin", {{opacity:0}}, {{opacity:1, duration:0.3}}, {a});')
        else:
            els.append(f'''    <div id="score" class="clip scw" data-start="{a}" data-duration="{round(b - a, 2)}" data-track-index="4">
      <div id="scin" class="scin">{'<i class="vs">ضد</i>'.join(cols)}</div>
    </div>''')
            tw.append(f'tl.fromTo("#scin", {{opacity:0, y:-30}}, {{opacity:1, y:0, duration:0.35, ease:"back.out(1.6)"}}, {a});')
    # brand outro
    oc = f'      <div id="oc" class="oc" data-layout-allow-safe-zone><span class="ocp">{html.escape(v["cta"])}</span></div>\n' if v.get("cta") else ""
    els.append(f'''    <div id="outro" class="clip outw" data-start="{F}" data-duration="{OUT}" data-track-index="7">
      <div id="ob" class="ob"></div>
{oc}      <div id="o1" class="o1" data-layout-allow-safe-zone>{html.escape(BRAND)}</div>
      <div id="o2" class="o2" data-layout-allow-safe-zone><span class="o2p">منذ ١٩٩٢</span></div>
    </div>''')
    tw.append(f'tl.fromTo("#ob", {{opacity:0}}, {{opacity:1, duration:0.25, ease:"power2.out"}}, {F});')
    if v.get("cta"):
        tw.append(f'tl.fromTo("#oc", {{opacity:0, y:-40, scale:0.8}}, {{opacity:1, y:0, scale:1, duration:0.4, ease:"back.out(1.8)"}}, {F + 0.1});')
    tw.append(f'tl.fromTo("#o1", {{opacity:0, y:50}}, {{opacity:1, y:0, duration:0.45, ease:"power3.out"}}, {F + 0.15});')
    tw.append(f'tl.fromTo("#o2", {{opacity:0, scale:0.6}}, {{opacity:1, scale:1, duration:0.4, ease:"back.out(2)"}}, {F + 0.45});')

    ov = f'''<template>
  <style>
{FONTS}
    #root {{ position:absolute; inset:0; font-family:Cairo, sans-serif; direction:rtl; {VARS} }}
    .cardw {{ position:absolute; inset:0; overflow:hidden; background:var(--green); }}
    .cardi {{ position:absolute; inset:0; width:1080px; height:1920px; opacity:0; }}
    .ttlw {{ position:absolute; left:100px; top:150px; width:800px; text-align:center; }}
    .ttl {{ display:inline-block; max-width:800px; padding:8px 46px 18px; border-radius:999px; background:var(--green); box-shadow:0 0 0 6px var(--gold), 0 16px 40px rgba(0,0,0,.35); opacity:0; }}
    .ttl {{ text-wrap:balance; }}
    .tq {{ color:var(--cream); font-weight:900; font-size:{v.get("titleSize", 58)}px; line-height:1.35; }}
    .nmw {{ position:absolute; width:400px; text-align:center; }}
    .nm {{ position:relative; display:inline-block; padding:4px 34px 12px; border-radius:999px; background:var(--gold); color:var(--deep); font-weight:900; font-size:52px; opacity:0; box-shadow:0 10px 26px rgba(0,0,0,.35); }}
    .tip {{ position:absolute; left:50%; top:-16px; margin-left:-16px; border-left:16px solid transparent; border-right:16px solid transparent; border-bottom:17px solid var(--gold); }}
    .rvw {{ position:absolute; left:120px; top:470px; width:768px; text-align:center; }}
    .rv {{ display:inline-block; padding:20px 70px 34px; border-radius:48px; background:var(--green); box-shadow:0 0 0 8px var(--gold), 0 24px 60px rgba(0,0,0,.45); opacity:0; }}
    .rvt {{ color:var(--cream); font-weight:900; font-size:48px; line-height:1.4; }}
    .rvb {{ color:var(--gold); font-weight:900; font-size:150px; line-height:1.1; }}
    .ctaw {{ position:absolute; left:120px; top:470px; width:768px; text-align:center; }}
    .cta {{ display:inline-block; max-width:760px; padding:12px 44px 22px; border-radius:40px; background:var(--gold); color:var(--deep); font-weight:900; font-size:56px; line-height:1.35; opacity:0; box-shadow:0 18px 44px rgba(0,0,0,.4); }}
    .bgw {{ position:absolute; left:120px; top:820px; width:660px; text-align:center; }}
    .bgn {{ display:inline-block; padding:0 46px 12px; border-radius:36px; background:var(--gold); color:var(--deep); font-weight:900; font-size:110px; line-height:1.25; direction:ltr; opacity:0; box-shadow:0 0 0 7px var(--cream), 0 18px 40px rgba(0,0,0,.4); }}
    .scw {{ position:absolute; left:120px; top:330px; width:768px; text-align:center; }}
    .scin {{ display:inline-flex; align-items:center; gap:18px; opacity:0; }}
    .scp {{ display:inline-flex; align-items:center; gap:18px; padding:6px 30px 14px; border-radius:30px; font-weight:900; box-shadow:0 0 0 5px var(--cream), 0 14px 32px rgba(0,0,0,.35); }}
    .scl {{ font-size:50px; }}
    .scn {{ position:relative; display:inline-block; width:64px; height:80px; }}
    .scd {{ position:absolute; inset:0; font-size:64px; line-height:80px; text-align:center; opacity:0; }}
    .vs {{ font-style:normal; padding:0 16px 6px; border-radius:999px; background:var(--deep); color:var(--cream); font-weight:900; font-size:38px; }}
    .bxw {{ position:absolute; }}
    .bxi {{ position:absolute; inset:0; opacity:0; border-radius:34px; box-shadow:0 18px 50px rgba(0,0,0,.45); }}
    .bxim {{ position:absolute; inset:0; width:100%; height:100%; }}
    .vs3 {{ position:absolute; width:48px; height:48px; color:#fff; font-family:Cairo, sans-serif; font-weight:900; font-size:22px; line-height:44px; text-align:center; direction:ltr; }}
    .scw3 {{ position:absolute; }}
    .sc3 {{ position:absolute; width:76px; height:76px; border-radius:50%; background:#8b1e1e; }}
    .sc3 .scd2 {{ font-size:46px; line-height:72px; color:#fff; text-shadow:none; }}
    .pnw {{ position:absolute; left:0; top:0; width:1080px; height:1130px; }}
    .pnl {{ position:absolute; left:0; top:0; width:1080px; height:1130px; }}
    .scw2 {{ position:absolute; left:0; top:0; width:1080px; height:1130px; }}
    .scin2 {{ position:absolute; inset:0; opacity:0; }}
    .sc2 {{ position:absolute; top:930px; width:220px; height:160px; }}
    .scd2 {{ position:absolute; inset:0; text-align:center; color:var(--gold); font-weight:900; font-size:130px; line-height:160px; opacity:0; text-shadow:0 6px 20px rgba(0,0,0,.35); }}
    .vs2 {{ position:absolute; left:490px; top:720px; width:100px; height:100px; border-radius:50%; background:var(--gold); color:var(--deep); font-style:normal; font-weight:900; font-size:40px; line-height:92px; text-align:center; box-shadow:0 0 0 6px var(--green); }}
    .outw {{ position:absolute; inset:0; }}
    .ob {{ position:absolute; inset:0; background:var(--green); opacity:0; }}
    .oc {{ position:absolute; left:140px; width:800px; top:420px; text-align:center; opacity:0; }}
    .ocp {{ display:inline-block; padding:10px 44px 22px; border-radius:40px; background:var(--cream); color:var(--deep); font-weight:900; font-size:56px; line-height:1.35; }}
    .o1 {{ position:absolute; left:140px; width:800px; top:{760 if v.get("cta") else 600}px; text-align:center; color:var(--cream); font-weight:900; font-size:84px; line-height:1.3; opacity:0; }}
    .o2 {{ position:absolute; left:140px; width:800px; top:{1020 if v.get("cta") else 860}px; text-align:center; opacity:0; color:var(--deep); font-weight:900; font-size:64px; }}
    .o2p {{ display:inline-block; padding:6px 50px 16px; border-radius:999px; background:var(--gold); }}
  </style>
  <div id="root" data-composition-id="ov" data-width="1080" data-height="1920" data-layout-allow-overlap>
{chr(10).join(els)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {(chr(10) + "    ").join(tw)}
    window.__timelines["ov"] = tl;
  </script>
</template>
'''
    open(D + "/compositions/ov.html", "w", encoding="utf8").write(ov)

    # ---- captions
    rows, js, gi = [], [], 0
    for s in segs:
        if s.get("card") and not s.get("capOnCard"):
            continue
        ws = [(w0 - s["a"] + s["t0"], w1 - s["a"] + s["t0"], t) for w0, w1, t in caption_words(s)]
        cls = "host" if s.get("host") else "guest"
        for g in groups_of(ws, min(2, s.get("maxw", 2))):
            st = round(max(s["t0"] + 0.02, g[0][0] - 0.05), 2)
            spans_ = " ".join(f'<span class="cw{" num" if any(ch.isdigit() for ch in w[2]) else ""}">{html.escape(w[2])}</span>' for w in g)
            rows.append((gi, st, g, cls, spans_, s["t1"]))
            gi += 1
    for k, (gi, st, g, cls, spans_, segend) in enumerate(rows):
        nxt = rows[k + 1][1] if k + 1 < len(rows) else 9e9
        en = round(min(g[-1][1] + 0.35, nxt, segend), 2)
        if en - st < 0.25:
            en = round(min(st + 0.25, nxt), 2)
        js.append(f'    G("#cg{gi}", {st}, {en}, [{", ".join(str(round(w[0], 2)) for w in g)}]);')
        rows[k] = f'    <div id="cg{gi}" class="cg {cls}" data-layout-allow-safe-zone><span class="cp">{spans_}</span></div>'
    CAPB = 1920 - (BY - 30) if BOX else 700
    cap = f'''<template>
  <style>
{FONTS}
    #root {{ position:absolute; inset:0; direction:rtl; font-family:Cairo, sans-serif; {VARS} }}
    .cg {{ position:absolute; left:90px; width:900px; bottom:{CAPB}px; text-align:center; opacity:0; overflow:visible; }}
    .cp {{ display:inline-block; max-width:900px; font-weight:900; font-size:92px; line-height:1.2; color:#fff; -webkit-text-stroke:14px #000; paint-order:stroke fill; text-shadow:0 6px 18px rgba(0,0,0,.35); }}
    .cw {{ color:#fff; }}
    .cw {{ display:inline-block; }}
    .cw.num {{ color:var(--gold); font-size:1.3em; line-height:1; }}
  </style>
  <div id="root" data-composition-id="captions" data-width="1080" data-height="1920">
{chr(10).join(rows)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    const G = (sel, s, e, words) => {{
      tl.fromTo(sel, {{ opacity: 0, y: 16, scale: 0.92 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.14, ease: "power2.out" }}, s);
      words.forEach((w, i) => {{
        tl.fromTo(`${{sel}} .cw:nth-child(${{i + 1}})`, {{ scale: 1 }}, {{ scale: 1.1, duration: 0.1, ease: "power2.out" }}, Math.max(s, w));
        tl.to(`${{sel}} .cw:nth-child(${{i + 1}})`, {{ scale: 1, duration: 0.14 }}, Math.max(s, w) + 0.1);
      }});
      tl.to(sel, {{ opacity: 0, duration: 0.08, ease: "power2.in" }}, e - 0.08);
      tl.set(sel, {{ opacity: 0, visibility: "hidden" }}, e);
    }};
{chr(10).join(js)}
    window.__timelines["captions"] = tl;
  </script>
</template>
'''
    open(D + "/compositions/captions.html", "w", encoding="utf8").write(cap)

    vtag = f'<video id="footage" class="clip" src="assets/footage.mp4" data-start="0" data-duration="{F}" data-track-index="0" data-has-audio="true" playsinline></video>'
    if PANEL:
        # interviews in the lower window: source rows 380..1170 (faces and hands), under the picture panel
        VID = f'      <div id="fw" style="position:absolute; left:0; top:1130px; width:1080px; height:790px; overflow:hidden;">\n        {vtag.replace('id="footage"', 'id="footage" style="top:-380px;"')}\n      </div>'
    else:
        VID = "      " + vtag
    idx = f'''<!doctype html>
<html lang="ar" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin:0; padding:0; box-sizing:border-box; }}
      html, body {{ width:1080px; height:1920px; overflow:hidden; background:#214d3a; }}
      #root {{ position:relative; width:1080px; height:1920px; background:#214d3a; }}
      #footage {{ position:absolute; inset:0; width:1080px; height:1920px; object-fit:cover; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{T}" data-width="1080" data-height="1920">
{VID}
      <div id="ov" data-composition-id="ov" data-composition-src="compositions/ov.html" data-start="0" data-duration="{T}" data-track-index="1" data-track-kind="graphics" data-width="1080" data-height="1920"></div>
      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{F}" data-track-index="2" data-track-kind="captions" data-width="1080" data-height="1920"></div>
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
'''
    open(D + "/index.html", "w", encoding="utf8").write(idx)
    json.dump(segs, open(D + "/segs.json", "w"), ensure_ascii=False, indent=1)
    print(slug, "footage", F, "total", T, "segs", len(segs), "captions", len(rows))


for v in SPEC["videos"]:
    if len(sys.argv) > 1 and v["slug"] not in sys.argv[1:]:
        continue
    build(v)
