"""Build index.html, compositions/fx.html and compositions/end.html from tools/cuts.json.

Beats are written as (segment, second in the source clip), so a graphic stays on
its word when a cut changes. Run tools/cut.py first, then this.
"""
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CUTS = json.loads((ROOT / "tools/cuts.json").read_text())
CORAL, CORAL_D, PLATE, GOLD, PILL, NAVY = "#ed6d52", "#c94a30", "#fbe2de", "#f6b93b", "#f9de91", "#3d4a6b"
SEG, t = {}, 0.0
for c in CUTS:
    d = round((c["out"] - c["in"]) * 30) / 30
    SEG[c["id"]] = (t, d, c["in"])
    t += d
FILM = round(t, 4)
END = 7.5
TOTAL = round(FILM + END, 4)


def T(seg, src=None):
    s, d, i = SEG[seg]
    return round(s if src is None else s + min(max(src - i, 0), d), 3)


def E(seg):
    return round(SEG[seg][0] + SEG[seg][1], 3)


FONT = """@font-face { font-family: "Bukra"; src: url("assets/fonts/29LT-Bukra-Bold.otf") format("opentype"); font-weight: 700; }"""
html, js, sfx = [], [], []


def clip(id, s, e, inner, cls="", track=1):
    html.append(f'    <div id="{id}" class="clip {cls}" data-start="{s:.3f}" data-duration="{e - s:.3f}" data-track-index="{track}">\n      {inner}\n    </div>')


def snd(name, at, vol):
    sfx.append((name, round(at, 3), vol))


def leave(sel, e, d=0.16):
    js.append(f'tl.to("{sel}", {{ opacity: 0, scale: 0.9, duration: {d}, ease: "power2.in" }}, {e - d - 0.01:.3f});')


def top(id, s, e, text, num=None, intro=True):
    """One-line title in the sky: a coral pill for questions, a plate with a gold number for answers."""
    badge = f'<span class="num">{num}</span>' if num else ""
    clip(id, s, e, f'<div class="bar {"ans" if num else "ask"}" id="{id}-b">{badge}<span class="btxt">{text}</span></div>', "topz")
    if intro:
        js.append(f'tl.fromTo("#{id}-b", {{ opacity: 0, y: -70, scale: 0.8 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.4, ease: "back.out(1.9)" }}, {s:.3f});')
    if num:
        js.append(f'tl.fromTo("#{id}-b .num", {{ scale: 0, rotation: -120 }}, {{ scale: 1, rotation: 0, duration: 0.45, ease: "back.out(2.2)" }}, {s + 0.08:.3f});')
        snd("pop", s + 0.05, 0.3)
    leave(f"#{id}-b", e)


def slam(sel, at, frm=1.9, rot=0):
    js.append(f'tl.fromTo("{sel}", {{ opacity: 0, scale: {frm}, rotation: {rot * 3} }}, {{ opacity: 1, scale: 1, rotation: {rot}, duration: 0.26, ease: "power4.in" }}, {at - 0.2:.3f});')


def burst(id, s, n, cy=1080, spread=1.0):
    """Coins thrown up and falling: position is a closed-form arc, so any frame seeks clean."""
    e = s + 1.7
    clip(id, s, e, "".join(f'<img class="coin" id="{id}-{i}" src="assets/coin.png" alt="" data-layout-ignore />' for i in range(n)), "coins", 3)
    js.append(f"""coins("{id}", {n}, {s:.3f}, {cy}, {spread});""")


# ---- the question, then straight into the best answer
top("ask-q", 0, T("charger", 20.0), "لو جاك مليون ريال وش بتسوي؟", intro=False)
clip("ask-n", 0, T("charger", 19.3), '<img class="numimg" id="ask-num" src="assets/kv-number.png" alt="1,000,000" />', "low")
js.append(f'tl.fromTo("#ask-num", {{ scale: 1.1 }}, {{ scale: 1, duration: 0.5, ease: "power4.out" }}, 0);'), leave("#ask-num", T("charger", 19.3))
snd("cash", T("ask", 11.4), 0.5)

# 1 the original charger
s = T("charger", 20.0)
top("a2", s, E("charger"), "شاحن أصلي!", 1)
clip("chg", s, E("charger"), '''<div class="plate" id="chg-p"><svg viewBox="0 0 420 300" width="420" height="300">
        <rect x="120" y="40" width="180" height="180" rx="40" fill="#fff" stroke="#3d4a6b" stroke-width="10" /><rect x="160" y="8" width="22" height="42" rx="6" fill="#3d4a6b" /><rect x="238" y="8" width="22" height="42" rx="6" fill="#3d4a6b" />
        <path d="M222 78 L176 142 H206 L196 188 L246 120 H214 Z" fill="#ed6d52" /><path id="cable" d="M210 220 V252 Q210 284 250 284 H400" fill="none" stroke="#3d4a6b" stroke-width="12" stroke-linecap="round" /></svg>
        <div class="stamp" id="chg-s">أصلي 100%</div></div>''', "low")
js.append(f'tl.fromTo("#chg-p", {{ opacity: 0, scale: 0.3, rotation: -14 }}, {{ opacity: 1, scale: 1, rotation: 0, duration: 0.45, ease: "back.out(2)" }}, {s:.3f});')
js.append(f'tl.fromTo("#cable", {{ strokeDasharray: 230, strokeDashoffset: 230 }}, {{ strokeDashoffset: 0, duration: 0.5, ease: "power2.out" }}, {s + .25:.3f});')
slam("#chg-s", s + .75, 2.2, -9), leave("#chg-p", E("charger"))
snd("impact-bass-1", s + .72, 0.4)

# 2 projects
top("a3", T("projects"), E("projects"), "يفتح مشاريع", 2)
for i, (w, at) in enumerate([("سلسلة مطاعم", 15.6), ("تطبيقات", 16.95)]):
    clip(f"pr{i}", T("projects", at), E("projects"), f'<div class="tag" id="pr{i}-t">{w}</div>', "low")
    html[-1] = html[-1].replace('class="clip low"', f'class="clip low" style="top: {1020 + i * 150}px"')
    js.append(f'tl.fromTo("#pr{i}-t", {{ opacity: 0, x: {-160 if i else 160} }}, {{ opacity: 1, x: 0, duration: 0.35, ease: "power4.out" }}, {T("projects", at)});')
    leave(f"#pr{i}-t", E("projects")), snd("pop", T("projects", at), 0.25)

# 3 a VIP trip
top("a3b", T("travel"), E("vip"), "يسافر VIP", 3)
s = T("vip")
clip("vip", s, E("vip"), '<div class="plate icon" id="vip-p"><svg viewBox="0 0 24 24" width="230" height="230"><g id="plane"><path d="M21 16v-2l-8-5V3.5a1.5 1.5 0 0 0-3 0V9l-8 5v2l8-2.5V19l-2 1.5V22l3.5-1 3.5 1v-1.5L13 19v-5.5z" fill="#ed6d52" /></g></svg><div class="stamp" id="vip-s">VIP</div></div>', "low")
js.append(f'tl.fromTo("#vip-p", {{ opacity: 0, scale: 0.5 }}, {{ opacity: 1, scale: 1, duration: 0.35, ease: "back.out(1.8)" }}, {s:.3f});')
js.append(f'tl.fromTo("#plane", {{ rotation: 45, x: -14, y: 14, svgOrigin: "12 12" }}, {{ rotation: 45, x: 0, y: 0, svgOrigin: "12 12", duration: 0.7, ease: "power4.out" }}, {s:.3f});')
slam("#vip-s", T("vip", 25.5), 2.2, -8), leave("#vip-p", E("vip")), snd("whoosh-short", s, 0.3), snd("pop", T("vip", 25.45), 0.3)

# 4 friend: depends on his morals today
top("a1", T("friend1", 11.5), E("friend3"), "يعطيها صاحبه!", 4)
s = T("friend3", 17.75)
clip("gauge", s, E("friend3"), '''<div class="plate" id="gauge-p"><div class="ptitle">أخلاقه اليوم</div>
        <svg viewBox="0 0 520 285" width="520" height="285"><g fill="none" stroke-width="54">
          <path d="M60 255 A200 200 0 0 1 160 82" stroke="#f4b6a6" /><path d="M160 82 A200 200 0 0 1 360 82" stroke="#f9de91" /><path d="M360 82 A200 200 0 0 1 460 255" stroke="#ed6d52" /></g>
          <g id="needle"><path d="M250 255 L260 92 L270 255 Z" fill="#3d4a6b" /></g><circle cx="260" cy="255" r="24" fill="#3d4a6b" /></svg>
        <div class="glab"><span>رايقة</span><span>مزاج</span><span>قافلة</span></div></div>''', "low")
js.append(f'tl.fromTo("#gauge-p", {{ opacity: 0, y: 120, scale: 0.8 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.42, ease: "back.out(1.6)" }}, {s:.3f});')
nd = [(0, 50, .35), (.4, -35, .35), (.8, 25, .3)]
prev = -60
for dt, a, d in nd + [(T("friend3", 20.0) - s, 58, .3), (T("friend3", 20.0) - s + .32, -48, .35), (T("friend3", 20.0) - s + .7, 44, .45)]:
    js.append(f'tl.fromTo("#needle", {{ rotation: {prev}, svgOrigin: "260 255" }}, {{ rotation: {a}, svgOrigin: "260 255", duration: {d}, ease: "power2.inOut", immediateRender: false }}, {s + .3 + dt:.3f});')
    prev = a
leave("#gauge-p", E("friend3")), snd("whoosh-short", s, 0.25)

# 5 house
top("a4", T("house"), E("house"), "يشتري بيت", 5)
s = T("house", 7.45)
clip("home", s, E("house"), '<div class="plate icon" id="home-p"><svg viewBox="0 0 200 180" width="260" height="234"><path d="M100 12 L190 92 H164 V168 H36 V92 H10 Z" fill="#ed6d52" /><rect x="82" y="108" width="36" height="60" rx="5" fill="#f9de91" /></svg></div>', "low")
js.append(f'tl.fromTo("#home-p", {{ opacity: 0, y: -240, scaleY: 1.2 }}, {{ opacity: 1, y: 0, scaleY: 1, duration: 0.4, ease: "bounce.out" }}, {s:.3f});'), leave("#home-p", E("house"))
# do you want the million? everybody says yes
top("want", T("w1"), T("pitch"), "تبي مليون؟")
clip("want-n", T("w1"), T("w1", 26.8), '<img class="numimg" id="want-num" src="assets/kv-number.png" alt="1,000,000" />', "low")
js.append(f'tl.fromTo("#want-num", {{ opacity: 0, scale: 0.4 }}, {{ opacity: 1, scale: 1, duration: 0.4, ease: "back.out(1.8)" }}, {T("w1") + .05:.3f});'), leave("#want-num", T("w1", 26.8), .1)
snd("cash", T("w1") + .1, 0.5)
for i, (seg, at, text) in enumerate([("w1", 26.92, "أبي مليون!"), ("w2", 48.4, "إي والله!"), ("w3", 38.55, "بيجي الخير!"), ("w4", 31.75, "محد يقول لا!"), ("w5", 14.9, "أكيد!")]):
    e = T("w5", 16.05) if seg == "w5" else E(seg)
    clip(f"y{i}", T(seg, at) - .2 if T(seg, at) - .2 > T(seg) else T(seg), e, f'<div class="stamp solo" id="y{i}-t">{text}</div>', "low")
    slam(f"#y{i}-t", max(T(seg, at), T(seg) + .2), 1.9, -5 if i % 2 else 5), leave(f"#y{i}-t", e, .1), snd("pop", max(T(seg, at), T(seg) + .2), 0.35)
s = T("w5", 16.25)
clip("who", s - .2, E("w5"), '<div class="tag" id="who-t">من ما يبي مليون؟</div>', "low"), slam("#who-t", s, 1.6, -3), leave("#who-t", E("w5"), .1), snd("pop", s, 0.3)

# the offer: save 1,000 and enter the draw
top("how", T("pitch"), T("pitch", 18.5), "وش المطلوب؟")
s = T("pitch", 18.5)
amount = '<div class="amt"><span>ادّخر</span><b dir="ltr">1,000</b><img src="assets/riyal-{c}.png" alt="ريال" /></div>'
clip("offer", s, E("pitch"), f'<div class="plate" id="offer-p">{amount.format(c="coral")}<div class="ylw">وادخل السحب</div></div>', "low")
js.append(f'tl.fromTo("#offer-p", {{ opacity: 0, scale: 0.5 }}, {{ opacity: 1, scale: 1, duration: 0.4, ease: "back.out(1.9)" }}, {s:.3f});')
js.append(f'tl.fromTo("#offer-p .ylw", {{ opacity: 0, y: 40 }}, {{ opacity: 1, y: 0, duration: 0.35, ease: "power4.out" }}, {s + .45:.3f});'), leave("#offer-p", E("pitch")), snd("impact-bass-1", s, 0.4)
logo = '<div class="logo" id="{i}-l"><img src="assets/d360-logo.png" alt="بنك D360" /></div>'
clip("lg1", T("pitch", 19.6), E("pitch"), logo.format(i="lg1"), "topz")
js.append(f'tl.fromTo("#lg1-l", {{ opacity: 0, y: -80 }}, {{ opacity: 1, y: 0, duration: 0.4, ease: "back.out(1.7)" }}, {T("pitch", 19.6)});'), leave("#lg1-l", E("pitch"))
html[-1] = html[-1]

# reactions
clip("shk", T("shock"), T("2000"), '<div class="huge" id="shk-t"><b dir="ltr">1,000</b> ريال؟!</div>', "topz")
slam("#shk-t", T("shock", 35.55), 2.0), snd("impact-bass-1", T("shock", 35.55), 0.35)
js.append(f'tl.to("#shk-t", {{ keyframes: [{{ x: -16, duration: 0.05 }}, {{ x: 14, duration: 0.05 }}, {{ x: -9, duration: 0.05 }}, {{ x: 0, duration: 0.06 }}] }}, {T("shock", 36.95)});')
clip("bas", T("only"), E("only"), '<div class="huge bas" id="bas-t">بس؟!</div>', "low"), slam("#bas-t", T("only") + .2, 2.4), snd("pop", T("only") + .1, 0.35)
leave("#shk-t", T("2000"), .1)
s = T("2000", 63.75)
top("now", T("2000"), E("2000"), "يا شيخ الحين الحين!")
clip("two", s - .2, E("2000"), '<div class="plate gold" id="two-p"><div class="amt big"><b dir="ltr">2,000</b><img src="assets/riyal-coral.png" alt="ريال" /></div><div class="ylw">مو ألف… ألفين!</div></div>', "low")
slam("#two-p", s, 2.1, -3), leave("#two-p", E("2000")), burst("cb", s, 14), snd("impact-bass-1", s, 0.45), snd("cash", s + .05, 0.55)
s = T("real", 75.25)
top("why", T("real"), E("real"), "السحب على مليون ريال")
clip("jk", s - .2, E("real"), '<div class="stamp solo" id="jk-t">ما فيها مزح!</div>', "low"), slam("#jk-t", s, 2.2, -6), leave("#jk-t", E("real")), snd("impact-bass-1", s, 0.35)

# download
top("dl", T("load"), E("load"), "حمّل التطبيق الحين")
clip("app", T("load") + .1, E("load"), '<div class="plate app" id="app-p"><img src="assets/d360-logo.png" alt="بنك D360" /><div class="track"><i id="app-f"></i></div></div>', "low")
js.append(f'tl.fromTo("#app-p", {{ opacity: 0, y: 140 }}, {{ opacity: 1, y: 0, duration: 0.4, ease: "back.out(1.5)" }}, {T("load") + .1:.3f});')
js.append(f'tl.fromTo("#app-f", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 1.5, ease: "power1.inOut" }}, {T("load") + .4:.3f});'), leave("#app-p", E("load")), snd("whoosh-short", T("load") + .1, 0.2)

# host closes
top("cq", T("cta"), T("cta", 10.95), "مين ما يبي مليون ريال؟")
clip("cn", T("cta", 7.5), T("cta", 10.9), '<img class="numimg" id="cn-n" src="assets/kv-number.png" alt="1,000,000" />', "low")
js.append(f'tl.fromTo("#cn-n", {{ opacity: 0, scale: 0.4 }}, {{ opacity: 1, scale: 1, duration: 0.45, ease: "back.out(1.8)" }}, {T("cta", 7.5)});'), leave("#cn-n", T("cta", 10.9)), snd("cash", T("cta", 7.55), 0.45)
s = T("cta", 10.95)
clip("co", s, T("cta", 14.0), f'<div class="plate" id="co-p"><div class="amt eq"><span>ادّخر</span><b dir="ltr">1,000</b><span>ريال</span><span id="co-c">= فرصة</span></div><div class="ylw" id="co-y">كل ما زاد رصيدك زادت فرصك</div></div>', "low")
js.append(f'tl.fromTo("#co-p", {{ opacity: 0, scale: 0.5 }}, {{ opacity: 1, scale: 1, duration: 0.4, ease: "back.out(1.9)" }}, {s:.3f});'), js.append(f'tl.fromTo("#co-c", {{ opacity: 0, scale: 0.4 }}, {{ opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2)" }}, {s + .4:.3f});'), js.append(f'tl.fromTo("#co-y", {{ opacity: 0, y: 40 }}, {{ opacity: 1, y: 0, duration: 0.35, ease: "power4.out" }}, {s + .75:.3f});'), leave("#co-p", T("cta", 14.0)), snd("pop", s, 0.35)
clip("lg2", T("cta", 12.7), E("bye"), logo.format(i="lg2"), "topz")
js.append(f'tl.fromTo("#lg2-l", {{ opacity: 0, y: -80 }}, {{ opacity: 1, y: 0, duration: 0.4, ease: "back.out(1.7)" }}, {T("cta", 12.7)});')
s = T("bye", 29.35)
clip("cm", s, T("bye", 30.6), '<div id="cm-w"><div class="tag">وفالكم</div><img id="cm-m" src="assets/kv-million.png" alt="المليون" /></div>', "low")
js.append(f'tl.fromTo("#cm-w", {{ opacity: 0, scale: 0.35, rotation: -8 }}, {{ opacity: 1, scale: 1, rotation: 0, duration: 0.4, ease: "back.out(1.9)" }}, {s:.3f});'), leave("#cm-w", T("bye", 30.6), .12), burst("cc", s + .1, 16, spread=2), snd("cash", s + .05, 0.5)
clip("by", T("bye", 30.6), E("bye"), '<div class="tag" id="by-t">يعطيكم العافية</div>', "low")
js.append(f'tl.fromTo("#by-t", {{ opacity: 0, y: 90 }}, {{ opacity: 1, y: 0, duration: 0.35, ease: "back.out(1.7)" }}, {T("bye", 30.6)});')

FX = f"""<template>
  <style>
    {FONT}
    #root {{ position: absolute; inset: 0; overflow: hidden; direction: rtl; font-family: "Bukra", sans-serif; font-weight: 700; color: {NAVY}; }}
    .topz {{ position: absolute; left: 40px; right: 40px; top: 178px; height: 150px; display: flex; justify-content: center; align-items: center; }}
    .low {{ position: absolute; left: 60px; right: 60px; top: 1010px; height: 420px; display: flex; justify-content: center; align-items: flex-start; }}
    .coins {{ position: absolute; inset: 0; z-index: 1; }}
    .topz, .low {{ z-index: 2; }}
    .bar {{ display: flex; align-items: center; gap: 22px; height: 126px; padding: 0 44px; border-radius: 63px; white-space: nowrap; box-shadow: 0 14px 34px rgba(110, 35, 18, .32); }}
    .btxt {{ font-size: 60px; line-height: 1.5; }}
    .ask {{ background: {CORAL}; color: #fff; }}
    .ans {{ background: {PLATE}; color: {CORAL_D}; padding-right: 18px; }}
    .num {{ display: flex; align-items: center; justify-content: center; width: 92px; height: 92px; border-radius: 50%; font-size: 54px; line-height: 1; color: #7a4708; background: radial-gradient(circle at 35% 28%, #ffe9a8, {GOLD} 62%, #d99524); box-shadow: inset 0 0 0 6px rgba(255, 255, 255, .45); }}
    .plate {{ position: relative; background: {PLATE}; border-radius: 46px; padding: 30px 44px 34px; text-align: center; box-shadow: 0 22px 54px rgba(110, 35, 18, .36); }}
    .ptitle {{ font-size: 52px; line-height: 1.5; color: {NAVY}; white-space: nowrap; }}
    .glab {{ display: flex; justify-content: space-between; direction: ltr; font-size: 32px; line-height: 1.5; margin-top: 6px; }}
    .tag {{ display: inline-block; background: {CORAL}; color: #fff; font-size: 72px; line-height: 1.5; padding: 4px 46px 10px; border-radius: 34px; white-space: nowrap; box-shadow: 0 16px 38px rgba(110, 35, 18, .35); }}
    .stamp {{ position: absolute; left: -36px; bottom: -34px; background: {PILL}; color: {CORAL_D}; border: 7px solid {CORAL_D}; font-size: 50px; line-height: 1.5; padding: 0 28px 4px; border-radius: 22px; white-space: nowrap; }}
    .stamp.solo {{ position: static; font-size: 92px; padding: 6px 50px 14px; border-width: 10px; border-radius: 34px; box-shadow: 0 18px 44px rgba(110, 35, 18, .35); }}
    .amt {{ display: flex; align-items: center; justify-content: center; gap: 20px; font-size: 92px; line-height: 1.3; color: {CORAL}; white-space: nowrap; }}
    .amt b {{ font-size: 124px; }} .amt img {{ height: 92px; }} .amt.big b {{ font-size: 176px; }} .amt.big img {{ height: 130px; }}
    .amt.eq {{ font-size: 68px; gap: 14px; }} .amt.eq b {{ font-size: 94px; }}
    .ylw {{ background: {PILL}; color: {CORAL_D}; border-radius: 40px; font-size: 56px; line-height: 1.5; padding: 4px 44px 10px; margin-top: 14px; white-space: nowrap; }}
    .huge {{ background: {PLATE}; color: {CORAL_D}; font-size: 88px; line-height: 1.4; padding: 0 50px; border-radius: 44px; white-space: nowrap; box-shadow: 0 14px 34px rgba(110, 35, 18, .32); }}
    .bas {{ background: {CORAL}; color: #fff; font-size: 170px; padding: 0 70px 16px; }}
    .logo {{ background: #fff; border-radius: 40px; padding: 18px 40px; box-shadow: 0 14px 34px rgba(110, 35, 18, .3); }}
    .logo img {{ height: 112px; display: block; }}
    .numimg {{ width: 880px; filter: drop-shadow(0 0 3px #fff) drop-shadow(0 0 3px #fff) drop-shadow(0 16px 20px rgba(110, 35, 18, .4)); }}
    #cm-w {{ text-align: center; }} #cm-m {{ display: block; width: 760px; margin-top: 4px; filter: drop-shadow(0 16px 20px rgba(110, 35, 18, .4)); }}
    .app img {{ height: 150px; }}
    .track {{ width: 560px; height: 34px; border-radius: 17px; background: #f4c3b7; margin-top: 26px; overflow: hidden; }}
    .track i {{ display: block; height: 100%; border-radius: 17px; background: {CORAL}; transform-origin: 100% 50%; }}
    .coin {{ position: absolute; left: 480px; top: 0; width: 120px; opacity: 0; }}
  </style>
  <div id="root" data-composition-id="fx" data-width="1080" data-height="1920">
{chr(10).join(html)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    function coins(id, n, s, cy, spread) {{
      for (let i = 0; i < n; i++) {{
        const u = (i + 0.5) / n, a = spread > 1 ? (u < 0.5 ? u * 0.5 : 1 - (1 - u) * 0.5) : (u + 0.09 * Math.sin(i * 7.3)) % 1, h = Math.sin(i * 91.7 + 4.1) * 437.5, b = h - Math.floor(h), k = "#" + id + "-" + i, size = 0.6 + b * 0.8;
        tl.fromTo(k, {{ opacity: 1, x: 0, scale: 0.3, rotation: 0 }}, {{ opacity: 1, x: (a - 0.5) * 1080, scale: size, rotation: (a - 0.5) * 540, duration: 1.6, ease: "power1.out", immediateRender: false }}, s);
        tl.fromTo(k, {{ y: cy }}, {{ y: cy - 260 - b * 640, duration: 0.6, ease: "power2.out", immediateRender: false }}, s);
        tl.to(k, {{ y: 2060, duration: 1.0, ease: "power2.in" }}, s + 0.6);
      }}
    }}
    {(chr(10) + "    ").join(js)}
    window.__timelines["fx"] = tl;
  </script>
</template>
"""
(ROOT / "compositions/fx.html").write_text(FX)

LEGAL = json.loads((ROOT / "tools/legal.json").read_text())
PHONE = os.environ.get("PRIZE_PHONE", "iPhone Duo")
ENDC = f"""<template>
  <style>
    {FONT}
    #root {{ position: absolute; inset: 0; overflow: hidden; direction: rtl; font-family: "Bukra", sans-serif; font-weight: 700; color: {NAVY}; text-align: center; }}
    #en-bg {{ position: absolute; inset: 0; background: radial-gradient(circle at 50% 28%, #f4826a 0%, {CORAL} 55%, #e35f44 100%); }}
    #en-t {{ position: absolute; left: 0; right: 0; top: 178px; display: flex; justify-content: center; align-items: center; gap: 12px; }}
    #en-a {{ width: 290px; }} #en-m {{ width: 440px; }}
    .pl {{ position: absolute; background: {PLATE}; border-radius: 44px; }}
    #en-p {{ left: 80px; right: 80px; top: 385px; height: 352px; padding-top: 12px; font-size: 50px; line-height: 1.45; }}
    #en-p img {{ display: block; width: 720px; margin: 2px auto 0; }}
    #en-c {{ display: inline-block; margin-top: 14px; background: {CORAL}; color: #fff; border-radius: 34px; font-size: 48px; line-height: 1.5; padding: 0 40px 6px; white-space: nowrap; }}
    #en-w {{ left: 80px; right: 80px; top: 757px; height: 168px; display: flex; align-items: center; justify-content: center; gap: 26px; white-space: nowrap; }}
    #en-w b {{ font-size: 128px; line-height: 1; color: {CORAL}; }} #en-w span {{ font-size: 64px; line-height: 1.4; }}
    .pz {{ top: 945px; width: 450px; height: 226px; font-size: 46px; line-height: 1.4; white-space: nowrap; }}
    .pz svg {{ display: block; margin: 16px auto 4px; height: 122px; }}
    #en-i {{ right: 80px; }} #en-g {{ left: 80px; }}
    #en-y {{ position: absolute; right: 80px; top: 1191px; width: 636px; height: 128px; border-radius: 64px; background: {PILL}; color: {CORAL_D}; display: flex; align-items: center; justify-content: center; gap: 12px; font-size: 45px; white-space: nowrap; }}
    #en-y img {{ height: 44px; }}
    #en-l {{ position: absolute; left: 80px; top: 1191px; width: 264px; height: 128px; background: #fff; border-radius: 40px; display: flex; align-items: center; justify-content: center; }}
    #en-l img {{ display: block; height: 92px; }}
    #en-d {{ position: absolute; left: 60px; right: 60px; top: 1338px; color: #fff; font-size: 21px; line-height: 1.62; text-wrap: balance; }}
    .ec {{ position: absolute; }}
  </style>
  <div id="root" data-composition-id="end" data-width="1080" data-height="1920">
    <div id="en-bg"></div>
    <img class="ec" src="assets/coin.png" alt="" style="width: 190px; left: -70px; top: 110px" data-layout-ignore />
    <img class="ec" src="assets/coin.png" alt="" style="width: 170px; left: 965px; top: 190px" data-layout-ignore />
    <img class="ec" src="assets/coin.png" alt="" style="width: 230px; left: -70px; top: 1650px" data-layout-ignore />
    <img class="ec" src="assets/coin.png" alt="" style="width: 200px; left: 930px; top: 1620px" data-layout-ignore />
    <div id="en-t"><img id="en-a" src="assets/kv-ashal.png" alt="أسهل" /><img id="en-m" src="assets/kv-million.png" alt="مليون" /></div>
    <div id="en-p" class="pl">الجائزة الكبرى<img src="assets/kv-number.png" alt="1,000,000 ريال" /><span id="en-c">مع أكثر من 80,000 جائزة</span></div>
    <div id="en-w" class="pl"><b dir="ltr">1,000</b><span>فائز كل يوم</span></div>
    <div id="en-i" class="pl pz"><svg viewBox="0 0 150 122"><g fill="{NAVY}"><rect x="24" y="4" width="50" height="114" rx="11" /><rect x="77" y="4" width="50" height="114" rx="11" /></g><rect x="30" y="10" width="41" height="102" rx="6" fill="{CORAL}" /><rect x="80" y="10" width="41" height="102" rx="6" fill="#f4a08c" /></svg><span dir="ltr">{PHONE}</span></div>
    <div id="en-g" class="pl pz"><svg viewBox="0 0 210 122"><g stroke="#c98a1e" stroke-width="3" stroke-linejoin="round"><path d="M18 74 H92 L106 116 H4 Z" fill="{GOLD}" /><path d="M118 74 H192 L206 116 H104 Z" fill="{GOLD}" /><path d="M68 24 H142 L156 66 H54 Z" fill="#ffd675" /></g><path d="M78 34 H112 M28 84 H58 M128 84 H158" stroke="#fff" stroke-width="5" stroke-linecap="round" opacity=".8" /></svg>سبائك ذهب</div>
    <div id="en-y"><span>ادّخر</span><b dir="ltr">1,000</b><img src="assets/riyal-coral.png" alt="ريال" /><span>وادخل السحب</span></div>
    <div id="en-l"><img src="assets/d360-logo.png" alt="بنك D360" /></div>
    <div id="en-d">{"".join(f"<div>{x}</div>" for x in LEGAL)}</div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    tl.fromTo("#en-bg", {{ clipPath: "circle(0% at 50% 62%)" }}, {{ clipPath: "circle(120% at 50% 62%)", duration: 0.5, ease: "power2.inOut" }}, 0);
    tl.fromTo("#en-a", {{ opacity: 0, x: 260 }}, {{ opacity: 1, x: 0, duration: 0.4, ease: "power4.out" }}, 0.12);
    tl.fromTo("#en-m", {{ opacity: 0, scale: 2.2, rotation: -10 }}, {{ opacity: 1, scale: 1, rotation: 0, duration: 0.3, ease: "power4.in" }}, 0.3);
    tl.fromTo("#en-t", {{ y: 0 }}, {{ keyframes: [{{ y: 14, duration: 0.05 }}, {{ y: -8, duration: 0.06 }}, {{ y: 0, duration: 0.08 }}] }}, 0.6);
    tl.fromTo("#en-p", {{ opacity: 0, y: 90 }}, {{ opacity: 1, y: 0, duration: 0.4, ease: "back.out(1.5)" }}, 0.7);
    tl.fromTo("#en-c", {{ opacity: 0, scale: 0.4 }}, {{ opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2)" }}, 1.0);
    tl.fromTo("#en-w", {{ opacity: 0, scale: 0.6 }}, {{ opacity: 1, scale: 1, duration: 0.4, ease: "back.out(1.9)" }}, 1.25);
    tl.fromTo("#en-i", {{ opacity: 0, x: 200 }}, {{ opacity: 1, x: 0, duration: 0.4, ease: "power4.out" }}, 1.55);
    tl.fromTo("#en-g", {{ opacity: 0, x: -200 }}, {{ opacity: 1, x: 0, duration: 0.4, ease: "power4.out" }}, 1.7);
    tl.fromTo("#en-y", {{ opacity: 0, y: 60 }}, {{ opacity: 1, y: 0, duration: 0.35, ease: "back.out(1.6)" }}, 1.95);
    tl.fromTo("#en-l", {{ opacity: 0, scale: 0.6 }}, {{ opacity: 1, scale: 1, duration: 0.35, ease: "back.out(1.8)" }}, 2.05);
    tl.fromTo("#en-d", {{ opacity: 0 }}, {{ opacity: 1, duration: 0.3 }}, 0.8);
    tl.fromTo(".ec", {{ opacity: 0, scale: 0, rotation: -90 }}, {{ opacity: 1, scale: 1, rotation: 12, duration: 0.7, stagger: 0.08, ease: "back.out(1.5)" }}, 0.4);
    tl.to(".ec", {{ rotation: 40, y: 26, duration: {END - 1.6}, ease: "none" }}, 1.5);
    window.__timelines["end"] = tl;
  </script>
</template>
"""
(ROOT / "compositions/end.html").write_text(ENDC)
snd("whoosh", FILM - .1, 0.35), snd("impact-bass-1", FILM + .57, 0.5), snd("cash", FILM + .7, 0.5), snd("pop", FILM + 1.3, 0.3), snd("pop", FILM + 1.6, 0.25), snd("pop", FILM + 1.75, 0.25)

# ---- framing: push in on whoever has the line. Origin y sits on the head top so faces stay clear of the title bar.
CAM = [("ask", None, 1.0, 720, 440), ("charger", None, 1.12, 760, 440), ("charger", 20.0, 1.3, 760, 440),
       ("projects", None, 1.18, 860, 540), ("travel", None, 1.0, 800, 450), ("vip", None, 1.22, 800, 450),
       ("friend1", None, 1.18, 420, 340), ("friend3", None, 1.0, 420, 340), ("friend3", 17.75, 1.16, 420, 340), ("house", None, 1.2, 800, 360),
      
       ("w1", None, 1.12, 700, 430), ("w2q", None, 1.0, 700, 430), ("w2", None, 1.24, 760, 430), ("w3q", None, 1.0, 420, 340), ("w3", None, 1.22, 420, 340), ("w4", None, 1.24, 860, 540), ("w5", None, 1.0, 700, 370), ("w5", 16.1, 1.2, 760, 370),
       ("pitch", None, 1.08, 420, 520), ("shock", None, 1.16, 860, 540), ("shock", 36.7, 1.32, 880, 540), ("only", None, 1.35, 780, 450), ("2000", None, 1.12, 760, 430), ("2000", 63.75, 1.3, 760, 430),
       ("real", None, 1.0, 700, 430), ("real", 75.25, 1.2, 600, 440), ("load", None, 1.1, 800, 370), ("cta", None, 1.06, 480, 520), ("cta", 10.95, 1.18, 480, 520), ("bye", None, 1.0, 540, 520)]
cam = "\n".join(f'      tl.set("#cam", {{ transformOrigin: "{x}px {y}px", scale: {z} }}, {T(g, s)});' for g, s, z, x, y in CAM)
DUR = {"impact-bass-1": 2.1, "pop": .7, "cash": 1.1, "whoosh": .57, "whoosh-short": .57}
lanes, aud = [], []
for i, (n, at, v) in enumerate(sorted(sfx, key=lambda x: x[1])):
    at = max(0, at); d = min(DUR[n], TOTAL - at)
    k = next((j for j, e in enumerate(lanes) if e <= at), len(lanes))
    lanes[k:k + 1] = [at + d]
    aud.append(f'      <audio id="sfx-{i + 1:02d}" class="clip" src="assets/sfx/{n}.mp3" data-start="{at:.3f}" data-duration="{d:.3f}" data-track-index="{10 + k}" data-volume="{v}"></audio>')
(ROOT / "index.html").write_text(f"""<!doctype html>
<html lang="ar" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <title>أسهل مليون</title>
    <script src="assets/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: {CORAL}; }}
      #cam {{ position: absolute; inset: 0; }}
      #aroll {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; object-fit: cover; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920">
      <div id="cam">
        <video id="aroll" class="clip" src="assets/aroll.mp4" playsinline data-has-audio="true" data-start="0" data-duration="{FILM}" data-track-index="0"></video>
      </div>
      <div id="fx" class="clip" data-composition-id="fx" data-composition-src="compositions/fx.html" data-start="0" data-duration="{FILM}" data-track-index="1" data-track-kind="graphics" data-width="1080" data-height="1920" style="z-index: 5"></div>
      <div id="end" class="clip" data-composition-id="end" data-composition-src="compositions/end.html" data-start="{FILM}" data-duration="{END}" data-track-index="2" data-track-kind="graphics" data-width="1080" data-height="1920" style="z-index: 6"></div>
{chr(10).join(aud)}
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
{cam}
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
""")
print("film", FILM, "total", TOTAL, {k: round(v[0], 2) for k, v in SEG.items()})
