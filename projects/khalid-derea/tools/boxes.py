# White rounded box holding the challenge picture, laid over the lower middle of the footage for the whole video
# (the Al-Ajlan layout). Writes cards/box_<name>.png with transparent corners and prints its size.
from PIL import Image, ImageDraw
PAD, R = 26, 34
def box(name, parts, w, gap=56, vs=True, foot=0):
    card = Image.open(f"cards/{name}.png").convert("RGB")
    crops = [card.crop(b) for b in parts]
    inner = w - 2 * PAD - gap * (len(crops) - 1)
    s = inner / sum(c.width for c in crops)
    crops = [c.resize((round(c.width * s), round(c.height * s)), Image.LANCZOS) for c in crops]
    h = max(c.height for c in crops) + 2 * PAD + foot
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(out).rounded_rectangle((0, 0, w - 1, h - 1), R, fill=(255, 255, 255, 255))
    x = PAD
    centres = []
    for c in crops:
        m = Image.new("L", c.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, c.width - 1, c.height - 1), 18, fill=255)
        out.paste(c, (x, PAD), m); centres.append(x + c.width // 2); x += c.width + gap
    if vs and len(crops) == 2:
        d = ImageDraw.Draw(out); cx = PAD + crops[0].width + gap // 2; cy = PAD + max(c.height for c in crops) // 2
        d.ellipse((cx - 24, cy - 24, cx + 24, cy + 24), fill=(31, 77, 58))
    out.save(f"cards/box_{name}.png")
    print(name, w, h, "centres", centres, "vsY", PAD + max(c.height for c in crops) // 2)
box("rice", [(80, 595, 1000, 1515)], 600)
box("diff", [(90, 384, 990, 1064), (90, 1104, 990, 1784)], 800)
box("milk", [(80, 492, 1000, 1706)], 560)
box("teacoffee", [(80, 1136, 1000, 1706), (80, 408, 1000, 978)], 800, foot=90)  # room for the score under each
