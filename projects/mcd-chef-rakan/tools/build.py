"""Build the McDonald's x Chef Rakan influencer coverage edit.

Usage: python3 tools/build.py   (from the project folder)

Writes index.html (footage, punch-ins, sfx), compositions/captions.html
(word-timed Arabic captions) and compositions/fx.html (brief items as motion
graphics in the campaign identity: deep green, McDonald's yellow and red).
Everything editable lives in tools/spec.py; the footage itself is never cut.
"""

import html
import json
import subprocess
from pathlib import Path

from spec import SPEC

W, H = 1080, 1920
ROOT = Path(__file__).resolve().parent.parent

GREEN = "#0d3b2b"
GREEN_D = "#062419"
GREEN_L = "#17604a"
YELLOW = "#ffbc0d"
RED = "#db0007"
CREAM = "#fff7e2"

# 29LT Bukra Bold is the campaign font: drop it at assets/fonts/29LT-Bukra-Bold.otf
# (kept out of git, licensed). Until then Cairo Black renders in its place.
FONT_FACE = """
    @font-face {
      font-family: "Bukra";
      src: url("assets/fonts/29LT-Bukra-Bold.otf") format("opentype");
      font-weight: 700;
      font-display: block;
    }
    @font-face {
      font-family: "CairoFallback";
      src: url("assets/fonts/Cairo-Black.ttf") format("truetype");
      font-weight: 100 1000;
      font-display: block;
    }"""
FONT = '"Bukra", "CairoFallback", sans-serif'

ICONS = {
    "pin": '<path d="M12 22s7-6.6 7-12.2A7 7 0 0 0 5 9.8C5 15.4 12 22 12 22z"/><circle cx="12" cy="9.8" r="2.6" fill="#0d3b2b"/>',
    "cal": '<rect x="3" y="5" width="18" height="16" rx="3"/><rect x="3" y="5" width="18" height="5" rx="2" fill="#db0007"/><rect x="7" y="2.5" width="2.4" height="5" rx="1"/><rect x="14.6" y="2.5" width="2.4" height="5" rx="1"/><rect x="6.5" y="13" width="3" height="3" rx=".6" fill="#0d3b2b"/><rect x="10.5" y="13" width="3" height="3" rx=".6" fill="#0d3b2b"/>',
    "hat": '<path d="M7 14.5h10V20a1 1 0 0 1-1 1H8a1 1 0 0 1-1-1z"/><path d="M6.5 13.5A4.2 4.2 0 0 1 7.6 5.3 4.8 4.8 0 0 1 16.4 5.3a4.2 4.2 0 0 1 1.1 8.2z"/>',
    "drop": '<path d="M12 2.5S5 10 5 14.5a7 7 0 0 0 14 0C19 10 12 2.5 12 2.5z"/>',
    "box": '<path d="M3 8l9-4.5L21 8v9l-9 4.5L3 17z"/><path d="M3 8l9 4.5L21 8M12 12.5v9" fill="none" stroke="#0d3b2b" stroke-width="1.6"/>',
    "seal": '<path d="M12 1.5l2.4 2 3.1-.4.9 3 2.8 1.5-.9 3 1.5 2.8-2.4 2-.2 3.1-3.1.5L12 22.5l-2.1-2.4-3.1-.5-.2-3.1-2.4-2 1.5-2.8-.9-3 2.8-1.5.9-3 3.1.4z"/><path d="M8 12.2l2.6 2.6L16.2 9" fill="none" stroke="#0d3b2b" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>',
    "clock": '<circle cx="12" cy="12" r="10"/><path d="M12 6v6.5l4 2.5" fill="none" stroke="#0d3b2b" stroke-width="2.4" stroke-linecap="round"/>',
    "store": '<path d="M3 9l1.6-5h14.8L21 9a3 3 0 0 1-6 0 3 3 0 0 1-6 0 3 3 0 0 1-6 0z"/><path d="M5 12.5V21h14v-8.5"/><rect x="10" y="15" width="4" height="6" fill="#0d3b2b"/>',
    "phone": '<rect x="6" y="1.5" width="12" height="21" rx="3"/><rect x="8" y="4.5" width="8" height="13" rx="1" fill="#0d3b2b"/><circle cx="12" cy="20" r="1.1" fill="#0d3b2b"/>',
    "bike": '<circle cx="5.5" cy="17" r="3.5"/><circle cx="18.5" cy="17" r="3.5"/><circle cx="5.5" cy="17" r="1.5" fill="#0d3b2b"/><circle cx="18.5" cy="17" r="1.5" fill="#0d3b2b"/><path d="M5.5 17l4-7h6l3 7M9.5 10l-1-3H6M14 6h3l1.5 4" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><rect x="11" y="3" width="6" height="5" rx="1"/>',
    "star": '<path d="M12 1.8l3.1 6.6 7.1.9-5.2 4.9 1.3 7.1L12 17.8l-6.3 3.5 1.3-7.1L1.8 9.3l7.1-.9z"/>',
}


def icon(name, cls="ico"):
    return f'<svg class="{cls}" viewBox="0 0 24 24" fill="currentColor">{ICONS[name]}</svg>'


def esc(t):
    return html.escape(t)


def d(text):
    return "ltr" if text.isascii() else "rtl"


def two_layer(text, cls=""):
    """Stroked title: a solid deep-green stroke layer under the fill layer."""
    t = esc(text)
    return (
        f'<span class="tt {cls}" dir="{d(text)}"><span class="st" dir="{d(text)}" aria-hidden="true" data-layout-ignore>{t}</span>'
        f'<span class="fl" dir="{d(text)}">{t}</span></span>'
    )


# ---------------------------------------------------------------- captions


def caption_groups(words):
    fixes = SPEC.get("fixes", {})
    drop = set(SPEC.get("drop", []))
    emph = set(SPEC.get("emph", []))
    breaks = set(SPEC.get("breaks", []))
    hidden = SPEC.get("caption_off", [])
    ws = []
    for i, w in enumerate(words):
        if i in drop:
            continue
        if any(a <= w["start"] < b for a, b in hidden):
            continue
        t = fixes.get(i, w["text"]).strip()
        if not t:
            continue
        ws.append({"i": i, "t": t, "s": w["start"], "e": w["end"], "x": i in emph})
    groups, cur = [], []
    for w in ws:
        if cur:
            chars = sum(len(c["t"]) + 1 for c in cur) + len(w["t"])
            gap = w["s"] - cur[-1]["e"]
            if len(cur) >= 3 or chars > 17 or gap > 0.45 or w["i"] in breaks:
                groups.append(cur)
                cur = []
        cur.append(w)
    if cur:
        groups.append(cur)
    out = []
    for gi, g in enumerate(groups):
        s = max(0.05, g[0]["s"] - 0.06)
        e = g[-1]["e"] + 0.25
        out.append({"id": f"cg{gi}", "s": round(s, 3), "e": round(e, 3), "w": g})
    for a, b in zip(out, out[1:]):
        if a["e"] > b["s"] - 0.02:
            a["e"] = round(b["s"] - 0.02, 3)
    out[-1]["e"] = round(min(out[-1]["e"], SPEC["duration"] - 0.05), 3)
    return out


def build_captions(words):
    groups = caption_groups(words)

    def word_html(gid, k, wd):
        cls = "cw" + (" emph" if wd["x"] else "") + (" ltr" if wd["t"].isascii() else "")
        t = esc(wd["t"])
        return (
            f'<span id="{gid}-w{k}" class="{cls}"><span class="st" aria-hidden="true" data-layout-ignore>{t}</span>'
            f'<span class="fl">{t}</span></span>'
        )

    rows = []
    for g in groups:
        inner = " ".join(word_html(g["id"], k, wd) for k, wd in enumerate(g["w"]))
        rows.append(
            f'    <div id="{g["id"]}" class="clip cgroup" data-start="{g["s"]}" '
            f'data-duration="{round(g["e"] - g["s"], 3)}" data-track-index="0">'
            f'<div class="cin" dir="rtl">{inner}</div></div>'
        )
    timing = [
        {"id": g["id"], "s": g["s"], "e": g["e"], "w": [[round(w["s"], 3), round(w["e"], 3), w["x"]] for w in g["w"]]}
        for g in groups
    ]
    top = SPEC.get("caption_top", 1330)
    out = f"""<template>
  <style>{FONT_FACE}
    #root {{ position: absolute; inset: 0; overflow: visible; pointer-events: none; }}
    .cgroup {{
      position: absolute; left: 70px; right: 150px; top: {top}px; height: 170px;
      display: flex; align-items: center; justify-content: center; overflow: visible;
    }}
    .cin {{
      display: flex; flex-wrap: nowrap; justify-content: center; align-items: center; gap: 0 26px;
      font-family: {FONT}; font-weight: 900; font-size: 92px; line-height: 1.35; white-space: nowrap;
      filter: drop-shadow(0 8px 0 {GREEN_D}) drop-shadow(0 16px 20px rgba(0, 0, 0, 0.5));
    }}
    .cw {{ position: relative; display: inline-block; transform-origin: 50% 70%; }}
    .cw .st {{ color: {GREEN}; -webkit-text-stroke: 15px {GREEN}; paint-order: stroke fill; }}
    .cw .fl {{ position: absolute; inset: 0; color: #ffffff; }}
    .cw.emph .st {{ color: {RED}; -webkit-text-stroke-color: {RED}; }}
  </style>
  <div id="root" data-composition-id="captions" data-width="{W}" data-height="{H}">
{chr(10).join(rows)}
  </div>
  <script>
    (function () {{
      const G = {json.dumps(timing, ensure_ascii=False)};
      const tl = gsap.timeline({{ paused: true }});
      G.forEach(function (g) {{
        const el = document.querySelector("#" + g.id + " .cin");
        const n = el.textContent.replace(/\\s+/g, " ").trim().length;
        el.style.fontSize = (n <= 9 ? 96 : n <= 13 ? 84 : n <= 17 ? 72 : 62) + "px";
        tl.fromTo(el, {{ scale: 0.86, y: 14, opacity: 0 }},
          {{ scale: 1, y: 0, opacity: 1, duration: 0.15, ease: "power2.out" }}, g.s);
        g.w.forEach(function (wd, k) {{
          const word = "#" + g.id + "-w" + k;
          const on = Math.max(g.s, wd[0]);
          // white until spoken, then McDonald's yellow
          tl.set(word + " .fl", {{ color: "#ffffff" }}, g.s);
          tl.set(word + " .fl", {{ color: "{YELLOW}" }}, on);
          tl.fromTo(word, {{ scale: wd[2] ? 1.22 : 1.08 }}, {{ scale: 1, duration: wd[2] ? 0.32 : 0.18, ease: "power3.out" }}, on);
        }});
        tl.to(el, {{ opacity: 0, scale: 0.92, duration: 0.1, ease: "power2.in" }}, g.e - 0.1);
        tl.set("#" + g.id, {{ opacity: 0, visibility: "hidden" }}, g.e);
      }});
      window.__timelines["captions"] = tl;
    }})();
  </script>
</template>
"""
    return out, groups


# ---------------------------------------------------------------- fx


def build_fx():
    dur = SPEC["duration"]
    parts, js = [], []

    # paid-partnership disclosure, on screen the whole film (brief: الالتزام بالإفصاح الإعلاني)
    parts.append(
        f"""    <div id="ad" class="clip" data-start="0" data-duration="{dur}" data-track-index="0">
      <span class="ad-in" dir="rtl">إعلان</span>
    </div>"""
    )
    js.append(
        """
      tl.fromTo("#ad .ad-in", { scale: 0.6, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.35, ease: "back.out(2)" }, 0.1);"""
    )

    # hook: on screen from frame 0 (thumbnail)
    hk = SPEC["hook"]
    he = hk["end"]
    parts.append(
        f"""    <div id="hook" class="clip fxc" data-start="0" data-duration="{he}" data-track-index="1" style="top: {hk.get("top", 300)}px">
      <div class="hook-in center">
        <div id="hook-pill" class="pill" dir="rtl">{esc(hk["pill"])}</div>
        <div id="hook-l1">{two_layer(hk["l1"], "big")}</div>
        <div id="hook-l2">{two_layer(hk["l2"], "big yel")}</div>
        <svg id="hook-swoosh" class="swoosh" viewBox="0 0 600 60"><path d="M10 40 C 150 10, 420 10, 590 34" /></svg>
      </div>
    </div>"""
    )
    js.append(
        f"""
      tl.fromTo("#hook-pill", {{ scale: 0, rotation: -8 }}, {{ scale: 1, rotation: 0, duration: 0.4, ease: "back.out(2.6)" }}, 0);
      tl.fromTo("#hook-l1", {{ scale: 0.9, y: 30 }}, {{ scale: 1, y: 0, duration: 0.5, ease: "back.out(2)" }}, 0.08);
      tl.fromTo("#hook-l2", {{ scale: 0.8, rotation: -4 }}, {{ scale: 1, rotation: 0, duration: 0.6, ease: "back.out(2.4)" }}, 0.2);
      tl.fromTo("#hook-swoosh path", {{ strokeDashoffset: 700 }}, {{ strokeDashoffset: 0, duration: 0.9, ease: "power2.out" }}, 0.35);
      tl.to("#hook .hook-in", {{ y: -300, opacity: 0, duration: 0.3, ease: "power3.in" }}, {round(he - 0.3, 2)});"""
    )

    # chips: brief facts slide in from the right (RTL reading start)
    for k, c in enumerate(SPEC.get("chips", [])):
        cid = f"chip{k}"
        s, e = c["s"], c["e"]
        top = c.get("top", 300)
        sub = f'<span class="chip-sub" dir="auto">{esc(c["sub"])}</span>' if c.get("sub") else ""
        parts.append(
            f"""    <div id="{cid}" class="clip chip" data-start="{s}" data-duration="{round(e - s, 2)}" data-track-index="2" style="top: {top}px">
      <span class="chip-in">{icon(c["icon"], "ico chip-ico")}<span class="chip-tx"><span class="chip-t" dir="auto">{esc(c["text"])}</span>{sub}</span></span>
    </div>"""
        )
        js.append(
            f"""
      tl.fromTo("#{cid} .chip-in", {{ x: 620, rotation: 4 }}, {{ x: 0, rotation: 0, duration: 0.42, ease: "back.out(1.6)" }}, {s});
      tl.fromTo("#{cid} .chip-ico", {{ scale: 0.4, rotation: 30 }}, {{ scale: 1, rotation: 0, duration: 0.5, ease: "back.out(3)" }}, {round(s + 0.12, 2)});
      tl.to("#{cid} .chip-in", {{ x: 620, duration: 0.28, ease: "power3.in" }}, {round(e - 0.28, 2)});"""
        )

    # chef name card (lower third style, above the captions)
    nc = SPEC.get("name_card")
    if nc:
        s, e = nc["s"], nc["e"]
        parts.append(
            f"""    <div id="name" class="clip" data-start="{s}" data-duration="{round(e - s, 2)}" data-track-index="3" style="top: {nc.get("top", 1060)}px">
      <div class="name-in">
        <div class="name-bar"></div>
        <div class="name-tx">
          <span class="name-t" dir="rtl">{esc(nc["title"])}</span>
          <span class="name-s" dir="ltr">{esc(nc["script"])}</span>
        </div>
        {icon("hat", "ico name-ico")}
      </div>
    </div>"""
        )
        js.append(
            f"""
      tl.fromTo("#name .name-bar", {{ scaleX: 0 }}, {{ scaleX: 1, duration: 0.4, ease: "power3.out" }}, {s});
      tl.fromTo("#name .name-t", {{ y: 60, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.4, ease: "back.out(2)" }}, {round(s + 0.15, 2)});
      tl.fromTo("#name .name-s", {{ clipPath: "inset(0 100% 0 0)" }}, {{ clipPath: "inset(0 0% 0 0)", duration: 0.8, ease: "power2.out" }}, {round(s + 0.35, 2)});
      tl.fromTo("#name .name-ico", {{ scale: 0, rotation: -40 }}, {{ scale: 1, rotation: 0, duration: 0.5, ease: "back.out(3)" }}, {round(s + 0.2, 2)});
      tl.to("#name .name-in", {{ x: 700, duration: 0.3, ease: "power3.in" }}, {round(e - 0.3, 2)});"""
        )

    # product title card: the official meal name
    for k, pc in enumerate(SPEC.get("product", [])):
        pid = f"prod{k}"
        s, e = pc["s"], pc["e"]
        parts.append(
            f"""    <div id="{pid}" class="clip fxc" data-start="{s}" data-duration="{round(e - s, 2)}" data-track-index="4" style="top: {pc.get("top", 330)}px">
      <div class="prod-in center">
        <div class="prod-pre">{two_layer(pc["pre"], "mid")}</div>
        <div class="prod-main">{two_layer(pc["main"], "big yel")}</div>
        {('<div class="prod-tag" dir="rtl">' + esc(pc["tag"]) + "</div>") if pc.get("tag") else ""}
      </div>
    </div>"""
        )
        js.append(
            f"""
      tl.fromTo("#{pid} .prod-pre", {{ y: -40, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.35, ease: "power3.out" }}, {s});
      tl.fromTo("#{pid} .prod-main", {{ scale: 1.8, opacity: 0, rotation: -5 }}, {{ scale: 1, opacity: 1, rotation: 0, duration: 0.38, ease: "power4.out" }}, {round(s + 0.12, 2)});
      {f'tl.fromTo("#{pid} .prod-tag", {{ scale: 0, rotation: 8 }}, {{ scale: 1, rotation: -3, duration: 0.45, ease: "back.out(2.6)" }}, {round(s + 0.45, 2)});' if pc.get("tag") else ""}
      tl.to("#{pid} .prod-in", {{ y: -260, opacity: 0, duration: 0.3, ease: "power3.in" }}, {round(e - 0.3, 2)});"""
        )

    # reaction stamps
    for k, st in enumerate(SPEC.get("stamps", [])):
        sid = f"stamp{k}"
        s, e = st["s"], st["e"]
        rot = st.get("rot", -6)
        parts.append(
            f"""    <div id="{sid}" class="clip fxc stamp" data-start="{s}" data-duration="{round(e - s, 2)}" data-track-index="5" style="top: {st.get("y", 600)}px">
      <div class="stamp-in center">{two_layer(st["text"], "huge " + st.get("tone", "yel"))}</div>
    </div>"""
        )
        js.append(
            f"""
      tl.fromTo("#{sid} .stamp-in", {{ scale: 2.4, rotation: {rot * 2}, opacity: 0 }}, {{ scale: 1, rotation: {rot}, opacity: 1, duration: 0.28, ease: "power4.out" }}, {s});
      tl.fromTo("#{sid} .stamp-in", {{ x: -14 }}, {{ x: 0, duration: 0.24, ease: "rough({{ strength: 3, points: 8, randomize: false }})" }}, {round(s + 0.28, 2)});
      tl.to("#{sid} .stamp-in", {{ scale: 1.06, duration: {round(e - s - 0.6, 2)}, ease: "none" }}, {round(s + 0.3, 2)});
      tl.to("#{sid} .stamp-in", {{ scale: 0.6, opacity: 0, duration: 0.18, ease: "power2.in" }}, {round(e - 0.18, 2)});"""
        )

    # end card: availability + channels + closing line + hashtag
    ec = SPEC["end"]
    s = ec["start"]
    chans = "".join(
        f'<span class="ch" dir="rtl">{icon(ic, "ico ch-ico")}<span>{esc(t)}</span></span>' for ic, t in ec["channels"]
    )
    parts.append(
        f"""    <div id="end" class="clip" data-start="{s}" data-duration="{round(dur - s, 2)}" data-track-index="6">
      <div id="end-bg"></div>
      <div class="end-in center">
        <div id="end-q">{two_layer(ec["q"], "big")}</div>
        <div id="end-l1" class="end-line" dir="rtl">{esc(ec["l1"])}</div>
        <div id="end-l2">{two_layer(ec["l2"], "big yel")}</div>
        <div id="end-lim" class="end-lim">{icon("clock", "ico lim-ico")}<span class="lim-tx"><span class="lim-t" dir="rtl">{esc(ec["limited"])}</span><span class="lim-d" dir="rtl">{esc(ec["dates"])}</span></span></div>
        <div id="end-ch" class="chans">{chans}</div>
        <div id="end-tag" class="end-tag" dir="rtl">{esc(ec["tag"])}</div>
      </div>
    </div>"""
    )
    js.append(
        f"""
      tl.fromTo("#end-bg", {{ clipPath: "circle(0% at 50% 60%)" }}, {{ clipPath: "circle(80% at 50% 60%)", duration: 0.6, ease: "power3.inOut" }}, {s});
      tl.fromTo("#end-q", {{ y: -80, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.4, ease: "back.out(2)" }}, {round(s + 0.35, 2)});
      tl.fromTo("#end-l1", {{ opacity: 0, y: 20 }}, {{ opacity: 1, y: 0, duration: 0.3, ease: "power2.out" }}, {round(s + 0.6, 2)});
      tl.fromTo("#end-l2", {{ scale: 1.7, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.4, ease: "power4.out" }}, {round(s + 0.75, 2)});
      tl.fromTo("#end-lim", {{ x: 700 }}, {{ x: 0, duration: 0.45, ease: "back.out(1.6)" }}, {round(s + 1.1, 2)});
      tl.fromTo("#end-ch .ch", {{ y: 60, opacity: 0 }}, {{ y: 0, opacity: 1, duration: 0.35, ease: "back.out(2)", stagger: 0.1 }}, {round(s + 1.35, 2)});
      tl.fromTo("#end-tag", {{ scale: 0, rotation: -10 }}, {{ scale: 1, rotation: -3, duration: 0.5, ease: "back.out(2.6)" }}, {round(s + 1.7, 2)});"""
    )

    out = f"""<template>
  <style>{FONT_FACE}
    #root {{ position: absolute; inset: 0; overflow: visible; pointer-events: none; }}
    .fxc {{ position: absolute; left: 0; right: 0; overflow: visible; }}
    .center {{ display: flex; flex-direction: column; align-items: center; }}
    .tt {{ position: relative; display: inline-block; font-family: {FONT}; font-weight: 900; line-height: 1.3; white-space: nowrap; }}
    .tt .st {{ color: {GREEN}; -webkit-text-stroke: 0.16em {GREEN}; paint-order: stroke fill; }}
    .tt .fl {{ position: absolute; inset: 0; color: #ffffff; }}
    .tt.yel .fl {{ color: {YELLOW}; }}
    .tt.red .st {{ color: #ffffff; -webkit-text-stroke-color: #ffffff; }}
    .tt.red .fl {{ color: {RED}; }}
    .tt.big {{ font-size: 104px; }}
    .tt.mid {{ font-size: 60px; }}
    .tt.huge {{ font-size: 170px; }}
    .ico {{ width: 1em; height: 1em; flex: none; }}

    #ad {{ position: absolute; right: 44px; top: 150px; overflow: visible; }}
    .ad-in {{
      display: inline-block; padding: 6px 22px 8px; border-radius: 12px;
      font-family: {FONT}; font-weight: 800; font-size: 30px; color: {GREEN};
      background: rgba(255, 255, 255, 0.92); border: 3px solid {YELLOW};
    }}

    .hook-in {{ filter: drop-shadow(0 9px 0 {GREEN_D}) drop-shadow(0 18px 22px rgba(0, 0, 0, 0.5)); }}
    .pill {{
      display: inline-flex; align-items: center; padding: 8px 34px 12px; border-radius: 999px; margin-bottom: 10px;
      font-family: {FONT}; font-weight: 900; font-size: 46px; color: #fff; background: {RED};
      border: 4px solid {YELLOW};
    }}
    .swoosh {{ width: 560px; height: 60px; overflow: visible; margin-top: -6px; }}
    .swoosh path {{ fill: none; stroke: {YELLOW}; stroke-width: 12; stroke-linecap: round; stroke-dasharray: 700; }}

    .chip {{ position: absolute; right: 150px; overflow: visible; }}
    .chip-in {{
      display: inline-flex; align-items: center; gap: 18px; padding: 12px 16px 12px 34px; border-radius: 28px;
      background: linear-gradient(180deg, {GREEN_L}, {GREEN}); border: 4px solid {YELLOW};
      box-shadow: 0 9px 0 {GREEN_D}, 0 18px 26px rgba(0, 0, 0, 0.45); direction: rtl;
    }}
    .chip-ico {{ font-size: 60px; color: {GREEN}; background: {YELLOW}; border-radius: 20px; padding: 10px; width: 80px; height: 80px; }}
    .chip-tx {{ display: flex; flex-direction: column; align-items: flex-start; }}
    .chip-t {{ font-family: {FONT}; font-weight: 900; font-size: 52px; color: #fff; line-height: 1.25; white-space: nowrap; }}
    .chip-sub {{ font-family: {FONT}; font-weight: 700; font-size: 32px; color: {YELLOW}; line-height: 1.2; white-space: nowrap; }}

    #name {{ position: absolute; right: 0; overflow: visible; }}
    .name-in {{ position: relative; display: flex; align-items: center; gap: 20px; padding: 18px 60px 22px 40px; direction: rtl; }}
    .name-bar {{
      position: absolute; inset: 0; background: linear-gradient(90deg, rgba(13, 59, 43, 0.7), {GREEN} 35%);
      border-radius: 36px 0 0 36px; border-right: 14px solid {YELLOW}; transform-origin: 100% 50%;
      box-shadow: 0 16px 30px rgba(0, 0, 0, 0.45);
    }}
    .name-tx {{ position: relative; display: flex; flex-direction: column; align-items: flex-start; }}
    .name-t {{ font-family: {FONT}; font-weight: 900; font-size: 66px; color: #fff; line-height: 1.2; white-space: nowrap; }}
    .name-s {{ font-family: "Brush Script MT", "Segoe Script", cursive; font-style: italic; font-size: 56px; color: {YELLOW}; line-height: 1.1; white-space: nowrap; }}
    .name-ico {{ position: relative; font-size: 96px; color: #fff; }}

    .prod-in {{ gap: 4px; filter: drop-shadow(0 9px 0 {GREEN_D}) drop-shadow(0 18px 22px rgba(0, 0, 0, 0.5)); }}
    .prod-tag {{
      margin-top: 14px; padding: 8px 30px 12px; border-radius: 16px; background: {RED}; color: #fff;
      font-family: {FONT}; font-weight: 900; font-size: 44px; border: 4px solid {YELLOW}; white-space: nowrap;
    }}

    .stamp {{ height: 260px; }}
    .stamp-in {{ filter: drop-shadow(0 10px 0 {GREEN_D}) drop-shadow(0 20px 26px rgba(0, 0, 0, 0.6)); }}

    #end {{ position: absolute; inset: 0; overflow: hidden; }}
    #end-bg {{
      position: absolute; inset: 0;
      background: radial-gradient(120% 70% at 50% 40%, rgba(23, 96, 74, 0.94), rgba(13, 59, 43, 0.96) 55%, rgba(6, 36, 25, 0.98));
    }}
    .end-in {{ position: absolute; left: 0; right: 0; top: 360px; gap: 6px; }}
    #end-q, #end-l2 {{ filter: drop-shadow(0 8px 0 {GREEN_D}); }}
    .end-line {{ font-family: {FONT}; font-weight: 800; font-size: 50px; color: {CREAM}; line-height: 1.35; white-space: nowrap; }}
    .end-lim {{
      display: inline-flex; align-items: center; gap: 18px; margin-top: 34px; padding: 14px 34px 16px 18px; border-radius: 26px;
      background: {RED}; border: 4px solid {YELLOW}; direction: rtl; box-shadow: 0 9px 0 #7a0004;
    }}
    .lim-ico {{ font-size: 70px; color: {YELLOW}; }}
    .lim-tx {{ display: flex; flex-direction: column; align-items: flex-start; }}
    .lim-t {{ font-family: {FONT}; font-weight: 900; font-size: 40px; color: {YELLOW}; line-height: 1.2; white-space: nowrap; }}
    .lim-d {{ font-family: {FONT}; font-weight: 900; font-size: 52px; color: #fff; line-height: 1.25; white-space: nowrap; }}
    .chans {{ display: flex; flex-direction: row-reverse; gap: 18px; margin-top: 34px; }}
    .ch {{
      display: inline-flex; flex-direction: column; align-items: center; gap: 8px; width: 230px; padding: 20px 10px 18px;
      border-radius: 26px; background: rgba(255, 255, 255, 0.1); border: 3px solid rgba(255, 188, 13, 0.85);
      font-family: {FONT}; font-weight: 800; font-size: 34px; color: #fff; white-space: nowrap;
    }}
    .ch-ico {{ font-size: 72px; color: {YELLOW}; }}
    .end-tag {{
      margin-top: 44px; padding: 10px 40px 16px; border-radius: 999px; background: {YELLOW}; color: {GREEN};
      font-family: {FONT}; font-weight: 900; font-size: 64px; white-space: nowrap; box-shadow: 0 9px 0 #b07f00;
    }}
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

SFX_LEN = {}


def build_index():
    dur = SPEC["duration"]
    punch = []
    for p in SPEC.get("punches", []):
        at, sc, hold = p["at"], p.get("scale", 1.07), p.get("hold", 0.5)
        punch.append(
            f'      tl.fromTo("#cam", {{ scale: 1 }}, {{ immediateRender: false, scale: {sc}, duration: 0.22, ease: "power3.out" }}, {at}); // {p.get("note", "")}\n'
            f'      tl.to("#cam", {{ scale: 1, duration: 0.5, ease: "power2.inOut" }}, {round(at + 0.22 + hold, 2)});'
        )
    audios = []
    for k, (name, at, vol) in enumerate(SPEC.get("sfx", [])):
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
      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0" data-duration="{dur}" data-track-index="2" data-track-kind="captions" data-width="1080" data-height="1920" style="z-index: 2"></div>
      <div id="fx" data-composition-id="fx" data-composition-src="compositions/fx.html" data-start="0" data-duration="{dur}" data-track-index="1" data-track-kind="graphics" data-width="1080" data-height="1920" style="z-index: 3"></div>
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


def main():
    for p in (ROOT / "assets/sfx").glob("*.mp3"):
        out = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
            capture_output=True, text=True,
        ).stdout.strip()
        SFX_LEN[p.stem] = round(float(out), 2)
    words = json.load(open(ROOT / "assets/transcript.json"))
    (ROOT / "compositions").mkdir(exist_ok=True)
    cap, groups = build_captions(words)
    (ROOT / "compositions/captions.html").write_text(cap)
    (ROOT / "compositions/fx.html").write_text(build_fx())
    (ROOT / "index.html").write_text(build_index())
    print(f"{len(groups)} caption groups")
    for g in groups:
        print(f"  {g['id']:5} {g['s']:6.2f}-{g['e']:6.2f}  {' '.join(w['t'] + '(' + str(w['i']) + ')' for w in g['w'])}")


if __name__ == "__main__":
    main()
