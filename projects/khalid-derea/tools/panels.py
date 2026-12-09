# Lay out each challenge card's picture area in the top panel (1080x1130) that stays up for the whole video.
from PIL import Image
BG = (31, 77, 58)
TOP, H = 410, 1110  # picture area inside the panel (below the question title)
def fit(im, w, h):
    s = min(w / im.width, h / im.height)
    return im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
def panel(name, parts, gap=24, maxw=1040):
    card = Image.open(f"cards/{name}.png").convert("RGB")
    crops = [card.crop(b) for b in parts]
    # side by side, scaled to one height that fits both the width and the height budget
    tw = sum(c.width for c in crops); th = max(c.height for c in crops)
    s = min((maxw - gap * (len(crops) - 1)) / tw, (H - TOP) / th)
    crops = [c.resize((round(c.width * s), round(c.height * s)), Image.LANCZOS) for c in crops]
    out = Image.new("RGB", (1080, 1130), BG)
    x = (1080 - (sum(c.width for c in crops) + gap * (len(crops) - 1))) // 2
    y0 = TOP + ((H - TOP) - max(c.height for c in crops)) // 2
    for c in crops:
        out.paste(c, (x, y0)); x += c.width + gap
    out.save(f"cards/panel_{name}.png"); print(name, "scale", round(s, 3), "y", y0)
panel("rice", [(80, 595, 1000, 1515)])
panel("diff", [(90, 384, 990, 1064), (90, 1104, 990, 1784)])
panel("milk", [(80, 492, 1000, 1706)])
panel("teacoffee", [(80, 1136, 1000, 1706), (80, 408, 1000, 978)], gap=120)  # coffee left, tea right (read first)
