"""Build the three MSC World Asia TikTok edits.

Usage: python3 build.py <projects-dir> [1|2|3 ...]

For each video it writes index.html (footage, camera punch-ins, sfx),
compositions/captions.html (word-timed Arabic captions) and
compositions/fx.html (hook title, info chips, reaction stamps, meter, CTA).
Everything per-video lives in specs.py; the footage itself is never cut.
"""

import html
import json
import sys

from specs import SPECS

W, H = 1080, 1920

# ---------------------------------------------------------------- icons
ICONS = {
    "ship": '<path d="M3 15h18l-2.6 5.2a2 2 0 0 1-1.8 1.1H7.4a2 2 0 0 1-1.8-1.1z"/><path d="M6 15V9.5h12V15"/><path d="M9 9.5V6h6v3.5"/><path d="M11 6V3h2v3"/>',
    "pin": '<path d="M12 22s7-6.6 7-12.2A7 7 0 0 0 5 9.8C5 15.4 12 22 12 22z"/><circle cx="12" cy="9.8" r="2.6" fill="#06183a"/>',
    "bed": '<path d="M2 19v-9h2v4h16a2 2 0 0 1 2 2v3h-2v-2H4v2z"/><rect x="5" y="9" width="5" height="4" rx="1.5"/><path d="M11 13V10.5a1.5 1.5 0 0 1 1.5-1.5H18a3 3 0 0 1 3 3v1z"/>',
    "food": '<path d="M6 2v8a2 2 0 0 0 1.5 1.9V22h2V11.9A2 2 0 0 0 11 10V2H9.6v6h-.9V2H7.3v6h-.9V2z"/><path d="M15 2c2.8 0 4 3 4 7v4h-2v9h-2z"/>',
    "game": '<path d="M7 7h10a5 5 0 0 1 4.9 6l-.8 4a2.6 2.6 0 0 1-4.5 1.2L14.8 16H9.2l-1.8 2.2A2.6 2.6 0 0 1 2.9 17l-.8-4A5 5 0 0 1 7 7z"/><rect x="6" y="10.2" width="1.6" height="5" fill="#06183a"/><rect x="4.3" y="11.9" width="5" height="1.6" fill="#06183a"/><circle cx="16.6" cy="11" r="1.1" fill="#06183a"/><circle cx="18.6" cy="13.2" r="1.1" fill="#06183a"/>',
    "sun": '<circle cx="12" cy="14" r="5"/><path d="M1 20h22v2H1z"/><path d="M11 2h2v4h-2zM3.5 6.9l1.4-1.4 2.8 2.8-1.4 1.4zM16.3 8.3l2.8-2.8 1.4 1.4-2.8 2.8z"/>',
    "wave": '<path d="M1 15c2.2 0 2.2-2 4.4-2s2.2 2 4.4 2 2.2-2 4.4-2 2.2 2 4.4 2 2.2-2 4.4-2v3c-2.2 0-2.2 2-4.4 2s-2.2-2-4.4-2-2.2 2-4.4 2-2.2-2-4.4-2-2.2 2-4.4 2z"/><path d="M1 9c2.2 0 2.2-2 4.4-2s2.2 2 4.4 2 2.2-2 4.4-2 2.2 2 4.4 2 2.2-2 4.4-2v3c-2.2 0-2.2 2-4.4 2s-2.2-2-4.4-2-2.2 2-4.4 2-2.2-2-4.4-2-2.2 2-4.4 2z"/>',
    "star": '<path d="M12 1.8l3.1 6.6 7.1.9-5.2 4.9 1.3 7.1L12 17.8l-6.3 3.5 1.3-7.1L1.8 9.3l7.1-.9z"/>',
    "people": '<circle cx="8" cy="7" r="3.4"/><circle cx="16.5" cy="8" r="2.8"/><path d="M1.5 20c0-4 2.9-7 6.5-7s6.5 3 6.5 7z"/><path d="M15.5 20c0-2.6-.8-4.8-2.2-6.3a5.5 5.5 0 0 1 9.2 4.3V20z"/>',
    "drop": '<path d="M12 2.5S5 10 5 14.5a7 7 0 0 0 14 0C19 10 12 2.5 12 2.5z"/>',
    "bolt": '<path d="M13.5 1 4 13.5h6.5L9 23l10-13h-6.6z"/>',
    "show": '<path d="M2 4h20v12H2z"/><path d="M8 20h8v2H8z" /><path d="M10 7.5v5l4.5-2.5z" fill="#06183a"/>',
    "camera": '<path d="M4 6h3l1.6-2.4h6.8L17 6h3a2 2 0 0 1 2 2v11a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2z"/><circle cx="12" cy="13" r="4" fill="#06183a"/><circle cx="12" cy="13" r="2.4"/>',
}


def icon(name, cls="ico"):
    return f'<svg class="{cls}" viewBox="0 0 24 24" fill="currentColor">{ICONS[name]}</svg>'


def esc(t):
    return html.escape(t)


def two_layer(text, cls="", tid=None):
    """Stroked Arabic title: a solid navy stroke layer under a gradient/white fill layer."""
    i = f' id="{tid}"' if tid else ""
    t = esc(text)
    d = "ltr" if text.isascii() else "rtl"
    return (
        f'<span{i} class="tt {cls}" dir="{d}"><span class="st" aria-hidden="true" data-layout-ignore>{t}</span>'
        f'<span class="fl">{t}</span></span>'
    )


FONT_FACE = """
    @font-face {
      font-family: "Lalezar";
      src: url("assets/fonts/Lalezar-Regular.ttf") format("truetype");
      font-display: block;
    }"""

# ---------------------------------------------------------------- captions


def build_captions(spec, words):
    dur = spec["duration"]
    groups = []
    for gi, g in enumerate(spec["groups"]):
        ws = []
        for item in g:
            # item: index | (index, text) | (index, text, emph) | (a, b, text, emph) spanning
            if isinstance(item, int):
                a, b, text, em = item, item, None, False
            elif len(item) == 2:
                a, b, text, em = item[0], item[0], item[1], False
            elif len(item) == 3:
                a, b, text, em = item[0], item[0], item[1], item[2]
            else:
                a, b, text, em = item
            ws.append(
                {
                    "t": text or words[a]["text"],
                    "s": words[a]["start"],
                    "e": words[b]["end"],
                    "x": em,
                }
            )
        s = max(0.15, ws[0]["s"] - 0.08)
        e = ws[-1]["e"] + 0.15
        groups.append({"id": f"cg{gi}", "s": round(s, 3), "e": round(e, 3), "w": ws})
    for a, b in zip(groups, groups[1:]):
        if a["e"] > b["s"] - 0.02 or b["s"] - a["e"] < 0.4:
            a["e"] = round(b["s"] - 0.02, 3)
    groups[-1]["e"] = round(min(groups[-1]["e"] + 0.3, dur - 0.05), 3)

    def word_html(gid, k, wd):
        ltr = wd["t"].isascii()
        cls = "cw" + (" emph" if wd["x"] else "") + (" ltr" if ltr else "")
        t = esc(wd["t"])
        return (
            f'<span id="{gid}-w{k}" class="{cls}"><span class="st" aria-hidden="true" data-layout-ignore>{t}</span>'
            f'<span class="fl">{t}</span></span>'
        )

    rows = []
    for g in groups:
        inner = " ".join(word_html(g["id"], k, wd) for k, wd in enumerate(g["w"]))
        d = "ltr" if all(wd["t"].isascii() for wd in g["w"]) else "rtl"
        rows.append(
            f'    <div id="{g["id"]}" class="clip cgroup" data-start="{g["s"]}" '
            f'data-duration="{round(g["e"] - g["s"], 3)}" data-track-index="0">'
            f'<div class="cin" dir="{d}">{inner}</div></div>'
        )
    timing = [
        {"id": g["id"], "s": g["s"], "e": g["e"], "w": [[round(w["s"], 3), round(w["e"], 3), w["x"]] for w in g["w"]]}
        for g in groups
    ]
    top = spec.get("caption_top", 1075)
    out = f"""<template>
  <style>{FONT_FACE}
    #root {{ position: absolute; inset: 0; overflow: visible; pointer-events: none; }}
    .cgroup {{
      position: absolute; left: 60px; right: 160px; top: {top}px; height: 180px;
      display: flex; align-items: center; justify-content: center; overflow: visible;
    }}
    .cin {{
      display: flex; flex-wrap: nowrap; justify-content: center; align-items: center; gap: 0 30px;
      font-family: "Lalezar", sans-serif; font-size: 96px; line-height: 1.3; white-space: nowrap;
      filter: drop-shadow(0 8px 0 #17b6dc) drop-shadow(0 18px 20px rgba(2, 10, 30, 0.55));
    }}
    .cw {{ position: relative; display: inline-block; transform-origin: 50% 70%; }}
    .cw.ltr {{ font-family: "Archivo Black", sans-serif; font-size: 0.62em; margin: 0 6px; }}
    .cw .st {{ color: #06183a; -webkit-text-stroke: 16px #06183a; paint-order: stroke fill; }}
    .cw .fl {{
      position: absolute; inset: 0; color: #ffffff;
      background-image: linear-gradient(180deg, #fff6d2 0%, #ffd66b 45%, #f2a12b 100%);
      -webkit-background-clip: text; background-clip: text;
    }}
  </style>
  <div id="root" data-composition-id="captions" data-width="{W}" data-height="{H}">
{chr(10).join(rows)}
  </div>
  <script>
    (function () {{
      const G = {json.dumps(timing, ensure_ascii=False)};
      const tl = gsap.timeline({{ paused: true }});
      G.forEach(function (g, gi) {{
        const el = document.querySelector("#" + g.id + " .cin");
        const n = el.textContent.replace(/\\s+/g, " ").trim().length;
        el.style.fontSize = (n <= 9 ? 116 : n <= 13 ? 100 : n <= 17 ? 86 : n <= 21 ? 74 : 64) + "px";
        const tilt = gi % 2 ? 3 : -3;
        tl.fromTo(el, {{ scale: 0.6, y: 36, rotation: tilt, opacity: 0 }},
          {{ scale: 1, y: 0, rotation: 0, opacity: 1, duration: 0.2, ease: "back.out(2.2)" }}, g.s);
        g.w.forEach(function (wd, k) {{
          const word = "#" + g.id + "-w" + k;
          const fl = word + " .fl";
          const on = Math.max(g.s, wd[0]);
          // white until spoken, then gold
          tl.set(fl, {{ webkitTextFillColor: "#ffffff" }}, g.s);
          tl.set(fl, {{ webkitTextFillColor: "transparent" }}, on);
          tl.fromTo(word, {{ scale: wd[2] ? 1.2 : 1.08 }}, {{ scale: 1, duration: wd[2] ? 0.32 : 0.18, ease: "power3.out" }}, on);
          if (wd[2]) tl.fromTo(word, {{ rotation: -6 }}, {{ rotation: 0, duration: 0.32, ease: "back.out(3)" }}, on);
        }});
        tl.to(el, {{ opacity: 0, scale: 0.9, duration: 0.1, ease: "power2.in" }}, g.e - 0.1);
        tl.set("#" + g.id, {{ opacity: 0, visibility: "hidden" }}, g.e);
      }});
      window.__timelines["captions"] = tl;
    }})();
  </script>
</template>
"""
    return out, groups


# ---------------------------------------------------------------- fx


def build_fx(spec):
    dur = spec["duration"]
    hook = spec["hook"]
    parts, js = [], []

    # hook: on screen from frame 0 (thumbnail), exits upward
    he = hook["end"]
    parts.append(
        f"""    <div id="hook" class="clip fxc" data-start="0" data-duration="{he}" data-track-index="0">
      <div class="hook-in center">
        <span id="hook-pill" class="pill">{icon("ship")}<span>MSC WORLD ASIA</span></span>
        <div id="hook-l1" class="hook-line">{two_layer(hook["l1"], "big")}</div>
        <div id="hook-l2" class="hook-line">{two_layer(hook["l2"], "big gold")}</div>
        <svg id="hook-wave" class="wave" viewBox="0 0 600 40"><path d="M5 20 Q 42.5 0 80 20 T 155 20 T 230 20 T 305 20 T 380 20 T 455 20 T 530 20 T 595 20" /></svg>
      </div>
    </div>"""
    )
    js.append(
        f"""
      tl.fromTo("#hook-l1", {{ scale: 0.92 }}, {{ scale: 1, duration: 0.5, ease: "back.out(2)" }}, 0);
      tl.fromTo("#hook-l2", {{ scale: 0.85, rotation: -3 }}, {{ scale: 1, rotation: 0, duration: 0.6, ease: "back.out(2.4)" }}, 0.12);
      tl.fromTo("#hook-wave path", {{ strokeDashoffset: 700 }}, {{ strokeDashoffset: 0, duration: 1.1, ease: "power2.out" }}, 0);
      tl.to("#hook-wave path", {{ strokeDashoffset: -700, duration: {round(he - 1.1, 2)}, ease: "none" }}, 1.1);
      tl.to("#hook .hook-in", {{ y: -260, opacity: 0, duration: 0.3, ease: "power3.in" }}, {he - 0.3});"""
    )

    # persistent location tag (top-left, outside the right action rail)
    tag_s, tag_e = round(he, 2), round(spec["cta"]["start"] - 0.05, 2)
    parts.append(
        f"""    <div id="loc" class="clip" data-start="{tag_s}" data-duration="{round(tag_e - tag_s, 2)}" data-track-index="1">
      <span class="loc-in">{icon("pin")}<span>MSC World Asia</span></span>
    </div>"""
    )
    js.append(
        f"""
      tl.fromTo("#loc .loc-in", {{ x: -260, opacity: 0 }}, {{ x: 0, opacity: 1, duration: 0.45, ease: "back.out(1.8)" }}, {tag_s});
      tl.to("#loc .loc-in", {{ x: -260, opacity: 0, duration: 0.25, ease: "power2.in" }}, {round(tag_e - 0.25, 2)});"""
    )

    # info chips: slide in from the left under the location tag
    for k, c in enumerate(spec.get("chips", [])):
        cid = f"chip{k}"
        s, e = c["s"], c["e"]
        parts.append(
            f"""    <div id="{cid}" class="clip chip" data-start="{s}" data-duration="{round(e - s, 2)}" data-track-index="2">
      <span class="chip-in">{icon(c["icon"], "ico chip-ico")}<span class="chip-t" dir="auto">{esc(c["text"])}</span></span>
    </div>"""
        )
        js.append(
            f"""
      tl.fromTo("#{cid} .chip-in", {{ x: -520, rotation: -4 }}, {{ x: 0, rotation: 0, duration: 0.42, ease: "back.out(1.6)" }}, {s});
      tl.fromTo("#{cid} .chip-ico", {{ scale: 0.4, rotation: -30 }}, {{ scale: 1, rotation: 0, duration: 0.5, ease: "back.out(3)" }}, {s + 0.12});
      tl.to("#{cid} .chip-in", {{ x: -520, duration: 0.28, ease: "power3.in" }}, {round(e - 0.28, 2)});"""
        )

    # reaction stamps: big tilted word at a peak
    for k, st in enumerate(spec.get("stamps", [])):
        sid = f"stamp{k}"
        s, e = st["s"], st["e"]
        rot = st.get("rot", -6)
        y = st.get("y", 560)
        parts.append(
            f"""    <div id="{sid}" class="clip fxc stamp" data-start="{s}" data-duration="{round(e - s, 2)}" data-track-index="3" style="top: {y}px">
      <div class="stamp-in center">{two_layer(st["text"], "huge " + st.get("tone", "gold"))}</div>
    </div>"""
        )
        js.append(
            f"""
      tl.fromTo("#{sid} .stamp-in", {{ scale: 2.4, rotation: {rot * 2}, opacity: 0 }}, {{ scale: 1, rotation: {rot}, opacity: 1, duration: 0.28, ease: "power4.out" }}, {s});
      tl.fromTo("#{sid} .stamp-in", {{ x: -14 }}, {{ x: 0, duration: 0.24, ease: "rough({{ strength: 3, points: 8, randomize: false }})" }}, {s + 0.28});
      tl.to("#{sid} .stamp-in", {{ scale: 1.06, duration: {round(e - s - 0.6, 2)}, ease: "none" }}, {s + 0.3});
      tl.to("#{sid} .stamp-in", {{ scale: 0.6, opacity: 0, duration: 0.18, ease: "power2.in" }}, {round(e - 0.18, 2)});"""
        )

    # optional meter (fear / speed), left side inside the safe band
    m = spec.get("meter")
    if m:
        s, e = m["s"], m["e"]
        parts.append(
            f"""    <div id="meter" class="clip" data-start="{s}" data-duration="{round(e - s, 2)}" data-track-index="4">
      <div class="meter-in">
        <div class="meter-lbl">{two_layer(m["label"], "small")}</div>
        <div class="meter-bar"><div id="meter-fill"></div><div class="meter-ticks"></div></div>
        <div class="meter-icon">{icon(m["icon"])}</div>
        <div id="meter-max" class="meter-max">{two_layer(m["max"], "small red")}</div>
      </div>
    </div>"""
        )
        js.append(
            f"""
      tl.fromTo("#meter .meter-in", {{ x: -240 }}, {{ x: 0, duration: 0.45, ease: "back.out(1.6)" }}, {s});
      tl.set("#meter-fill", {{ scaleY: 0.04 }}, {s});"""
        )
        prev = s + 0.45
        for at, lvl in m["keys"]:
            js.append(
                f"""
      tl.to("#meter-fill", {{ scaleY: {lvl}, duration: {round(max(0.2, at - prev), 2)}, ease: "power1.inOut" }}, {round(prev, 2)});"""
            )
            prev = at
        js.append(
            f"""
      tl.fromTo("#meter-max", {{ scale: 0, rotation: -15 }}, {{ scale: 1, rotation: 0, duration: 0.35, ease: "back.out(3)" }}, {m["max_at"]});
      tl.to("#meter-max", {{ scale: 0, duration: 0.2, ease: "power2.in" }}, {round(m["max_at"] + 1.8, 2)});
      tl.fromTo("#meter .meter-in", {{ x: 0 }}, {{ immediateRender: false, x: 10, duration: 0.06, ease: "none", yoyo: true, repeat: 7 }}, {m["max_at"]});
      tl.to("#meter .meter-in", {{ x: -240, duration: 0.3, ease: "power3.in" }}, {round(e - 0.3, 2)});"""
        )

    # CTA at the end: follow + comment prompt
    c = spec["cta"]
    cs = c["start"]
    parts.append(
        f"""    <div id="cta" class="clip fxc" data-start="{cs}" data-duration="{round(dur - cs, 2)}" data-track-index="5">
      <div class="cta-in center">
        <div id="cta-l1">{two_layer(c["l1"], "big")}</div>
        <div id="cta-l2" class="cta-q">{icon("people", "ico q-ico")}<span dir="rtl">{esc(c["l2"])}</span></div>
        <svg id="cta-arrow" class="arrow" viewBox="0 0 60 80"><path d="M30 4 V64 M10 46 L30 70 L50 46" /></svg>
      </div>
    </div>"""
    )
    js.append(
        f"""
      tl.fromTo("#cta-l1", {{ y: -200, opacity: 0, scale: 0.8 }}, {{ y: 0, opacity: 1, scale: 1, duration: 0.45, ease: "back.out(2)" }}, {cs});
      tl.fromTo("#cta-l2", {{ scale: 0, rotation: 4 }}, {{ scale: 1, rotation: 0, duration: 0.4, ease: "back.out(2.4)" }}, {cs + 0.3});
      tl.fromTo("#cta-arrow", {{ opacity: 0, y: -20 }}, {{ opacity: 1, y: 0, duration: 0.3, ease: "power2.out" }}, {cs + 0.6});"""
    )
    # bounce the arrow a fixed number of times (no infinite repeats)
    t = cs + 0.9
    while t + 0.5 < dur:
        js.append(f'\n      tl.fromTo("#cta-arrow", {{ y: 0 }}, {{ immediateRender: false, y: 22, duration: 0.25, ease: "power1.inOut", yoyo: true, repeat: 1 }}, {round(t, 2)});')
        t += 0.6

    out = f"""<template>
  <style>{FONT_FACE}
    #root {{ position: absolute; inset: 0; overflow: visible; pointer-events: none; }}
    .fxc {{ position: absolute; left: 0; right: 0; overflow: visible; }}
    .center {{ display: flex; flex-direction: column; align-items: center; }}
    .tt {{ position: relative; display: inline-block; font-family: "Lalezar", sans-serif; line-height: 1.25; white-space: nowrap; }}
    .tt .st {{ color: #06183a; -webkit-text-stroke: 0.16em #06183a; paint-order: stroke fill; }}
    .tt .fl {{ position: absolute; inset: 0; color: #ffffff; }}
    .tt.gold .fl {{
      background-image: linear-gradient(180deg, #fff6d2 0%, #ffd66b 45%, #f2a12b 100%);
      -webkit-background-clip: text; background-clip: text; -webkit-text-fill-color: transparent;
    }}
    .tt.aqua .fl {{
      background-image: linear-gradient(180deg, #e9fdff 0%, #7fe6f5 50%, #17b6dc 100%);
      -webkit-background-clip: text; background-clip: text; -webkit-text-fill-color: transparent;
    }}
    .tt.red .fl {{
      background-image: linear-gradient(180deg, #fff0ec 0%, #ff8a73 45%, #ff3b3b 100%);
      -webkit-background-clip: text; background-clip: text; -webkit-text-fill-color: transparent;
    }}
    .tt.big {{ font-size: 116px; }}
    .tt.huge {{ font-size: 168px; }}
    .tt.small {{ font-size: 50px; }}
    .drop {{ filter: drop-shadow(0 8px 0 #17b6dc) drop-shadow(0 18px 22px rgba(2, 10, 30, 0.55)); }}
    .ico {{ width: 1em; height: 1em; flex: none; }}

    #hook {{ top: 285px; }}
    .hook-in {{ gap: 0; filter: drop-shadow(0 9px 0 #17b6dc) drop-shadow(0 18px 22px rgba(2, 10, 30, 0.55)); }}
    .hook-line {{ margin-top: -14px; }}
    .pill {{
      display: inline-flex; align-items: center; gap: 14px; padding: 10px 30px 8px; border-radius: 999px;
      font-family: "Archivo Black", sans-serif; font-size: 36px; letter-spacing: 0.14em; color: #ffd66b;
      background: #06183a; border: 4px solid #ffd66b; margin-bottom: 18px;
    }}
    .pill .ico {{ font-size: 44px; color: #ffd66b; }}
    .wave {{ width: 560px; height: 40px; margin-top: 4px; overflow: visible; }}
    .wave path {{ fill: none; stroke: #ffd66b; stroke-width: 9; stroke-linecap: round; stroke-dasharray: 700; }}

    #loc {{ position: absolute; left: 124px; top: 272px; overflow: visible; }}
    .loc-in {{
      display: inline-flex; align-items: center; gap: 10px; padding: 8px 22px 8px 16px; border-radius: 999px;
      font-family: "Archivo Black", sans-serif; font-size: 28px; color: #fff; letter-spacing: 0.04em;
      background: rgba(6, 24, 58, 0.82); border: 3px solid #ffd66b;
    }}
    .loc-in .ico {{ font-size: 34px; color: #ff5a4e; }}

    .chip {{ position: absolute; left: 124px; top: 350px; overflow: visible; }}
    .chip-in {{
      display: inline-flex; align-items: center; gap: 16px; padding: 10px 30px 12px 14px; border-radius: 26px;
      background: linear-gradient(180deg, #0b2b63, #06183a); border: 4px solid #17b6dc;
      box-shadow: 0 9px 0 #17b6dc, 0 18px 26px rgba(2, 10, 30, 0.45);
      direction: rtl;
    }}
    .chip-ico {{ font-size: 60px; color: #06183a; background: #ffd66b; border-radius: 18px; padding: 8px; width: 76px; height: 76px; }}
    .chip-t {{ font-family: "Lalezar", sans-serif; font-size: 62px; color: #fff; line-height: 1.2; white-space: nowrap; }}

    .stamp {{ height: 260px; }}
    .stamp-in {{ filter: drop-shadow(0 10px 0 #17b6dc) drop-shadow(0 20px 26px rgba(2, 10, 30, 0.6)); }}

    #meter {{ position: absolute; left: 124px; top: 500px; overflow: visible; }}
    .meter-in {{ display: flex; flex-direction: column; align-items: center; gap: 12px; }}
    .meter-lbl {{ filter: drop-shadow(0 5px 0 #17b6dc); }}
    .meter-bar {{
      position: relative; width: 70px; height: 400px; border-radius: 40px; overflow: hidden;
      background: rgba(6, 24, 58, 0.78); border: 5px solid #fff; box-shadow: 0 8px 0 #17b6dc;
    }}
    #meter-fill {{
      position: absolute; left: 0; right: 0; bottom: 0; height: 100%; transform-origin: 50% 100%;
      background: linear-gradient(0deg, #2be38a 0%, #ffd66b 50%, #ff3b3b 100%);
    }}
    .meter-ticks {{
      position: absolute; inset: 0;
      background: repeating-linear-gradient(180deg, transparent 0 46px, rgba(6, 24, 58, 0.55) 46px 50px);
    }}
    .meter-icon {{ font-size: 64px; color: #ffd66b; filter: drop-shadow(0 5px 0 #06183a); }}
    .meter-max {{ filter: drop-shadow(0 5px 0 #06183a); }}

    #cta {{ top: 300px; }}
    .cta-in {{ gap: 26px; filter: drop-shadow(0 9px 0 #17b6dc) drop-shadow(0 18px 22px rgba(2, 10, 30, 0.55)); }}
    .cta-q {{
      display: inline-flex; align-items: center; gap: 16px; padding: 14px 34px 16px; border-radius: 30px;
      background: #ffffff; border: 5px solid #06183a; direction: rtl;
      font-family: "Lalezar", sans-serif; font-size: 58px; color: #06183a; white-space: nowrap;
    }}
    .q-ico {{ font-size: 62px; color: #17b6dc; }}
    .arrow {{ width: 70px; height: 92px; overflow: visible; }}
    .arrow path {{ fill: none; stroke: #ffd66b; stroke-width: 11; stroke-linecap: round; stroke-linejoin: round; }}
  </style>
  <div id="root" data-composition-id="fx" data-width="{W}" data-height="{H}" data-layout-allow-overflow>
{chr(10).join(parts)}
  </div>
  <script>
    (function () {{
      const tl = gsap.timeline({{ paused: true }});{"".join(js)}
      window.__timelines["fx"] = tl;
    }})();
  </script>
</template>
"""
    return out


# ---------------------------------------------------------------- index


def build_index(spec):
    dur = spec["duration"]
    punch = []
    for p in spec.get("punches", []):
        at, sc = p["at"], p.get("scale", 1.08)
        hold = p.get("hold", 0.5)
        punch.append(
            f'      tl.fromTo("#cam", {{ scale: 1 }}, {{ immediateRender: false, scale: {sc}, duration: 0.22, ease: "power3.out" }}, {at});'
            f' // {p.get("note", "")}\n'
            f'      tl.to("#cam", {{ scale: 1, duration: 0.5, ease: "power2.inOut" }}, {round(at + 0.22 + hold, 2)});'
        )
    audios = []
    for k, (name, at, vol) in enumerate(spec.get("sfx", [])):
        audios.append(
            f'      <audio id="sfx{k}" class="clip" src="assets/sfx/{name}.mp3" data-start="{at}" '
            f'data-duration="{round(min(SFX_LEN[name], dur - at), 2)}" data-track-index="{6 + k % 3}" data-volume="{vol}"></audio>'
        )
    return f"""<!doctype html>
<html lang="ar" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1080px; height: 1920px; overflow: hidden; background: #000; }}
      #root {{ background: #000; }}
      #cam {{ position: absolute; inset: 0; overflow: hidden; transform-origin: 50% 45%; }}
      #a-roll {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }}
      #fx, #captions {{ position: absolute; inset: 0; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{dur}" data-width="1080" data-height="1920">
      <div id="cam">
        <video id="a-roll" class="clip" src="assets/footage.mp4" playsinline data-start="0" data-duration="{dur}" data-track-index="0" data-has-audio="true"></video>
      </div>
      <div id="fx" data-composition-id="fx" data-composition-src="compositions/fx.html" data-start="0" data-duration="{dur}" data-track-index="1" data-track-kind="graphics" data-width="1080" data-height="1920" style="z-index: 2"></div>
      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{dur}" data-track-index="2" data-track-kind="captions" data-width="1080" data-height="1920" style="z-index: 3"></div>
{chr(10).join(audios)}
    </div>
    <script>
      const tl = gsap.timeline({{ paused: true }});
      // punch-ins on the spoken peaks (camera wrapper, never the timed video)
{chr(10).join(punch)}
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""


SFX_LEN = {}


def main():
    root = sys.argv[1]
    which = sys.argv[2:] or list(SPECS)
    import subprocess

    for n in which:
        spec = SPECS[str(n)]
        proj = f"{root}/{spec['dir']}"
        for name in ("whoosh", "whoosh-short", "pop", "impact-bass-1", "riser", "sparkle"):
            d = subprocess.run(
                ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{proj}/assets/sfx/{name}.mp3"],
                capture_output=True, text=True,
            ).stdout.strip()
            SFX_LEN[name] = round(float(d), 2)
        words = json.load(open(f"{proj}/assets/transcript.json"))
        cap, groups = build_captions(spec, words)
        open(f"{proj}/compositions/captions.html", "w").write(cap)
        open(f"{proj}/compositions/fx.html", "w").write(build_fx(spec))
        open(f"{proj}/index.html", "w").write(build_index(spec))
        print(f"== {spec['dir']}: {len(groups)} caption groups")
        for g in groups:
            print(f"  {g['id']:5} {g['s']:6.2f}-{g['e']:6.2f}  {' '.join(w['t'] for w in g['w'])}")


if __name__ == "__main__":
    main()
