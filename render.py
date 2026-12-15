#!/usr/bin/env python3
"""Render the mandala wallpaper. Usage: render.py docs.json out.png
docs.json: list of {"id": ..., "data": {...}} documents from the artifact's "mandala" collection."""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont

NAMES = ["Health", "Money", "Fashion", "Personality", "Time", "Habits", "Knowledge", "Presence"]
DEFAULT_TEXT = {
    "health": ["Get & stay lean", "10K run every week", "50K cycling once a month", "One sport", "3+ L of water every day", "10-15K steps every day", "5 AM club", "Skin & hair routine every day"],
    "money": ["Monthly expenses as passive income", "Active source of income", "Cash flow business", "Automated trading strategy", "Super car & usage car", "Mansion", "Real estate", "Pub / club"],
    "fashion": ["Hair / beard styles", "Color theory", "Interior designing", "Clothing styles", "Digital aesthetics", "Accessories styling", "Fragrance understanding", "Good Insta account"],
    "personality": ["Supportive", "Small talk", "Music", "Talk in depth", "Continuing conversation", "Momentos", "Behaviour analysis", "Cold reading"],
    "time": ["Time blocking", "Parkinson's law for 11:00 AM", "Automate work", "Travel 30 countries", "Go to live shows", "Take pictures to be proud of", "Adventures", "Go to concerts"],
    "habits": ["1 micro habit every week", "Drawing", "Cooking", "Reading 200 pages every day", "Gaming", "Learn guitar", "Chess", "Dancing"],
    "knowledge": ["Physics / math", "Competitive programming contests", "One new topic every day", "Up to date on news", "Writing", "Understanding tech", "Dummy project, one per week", "Reading research articles"],
    "presence": ["Speech therapy", "Posture", "Dorito body", "Calm & composed", "Talk in public", "Prepared for content to meet", "Deliberate eye contact", "Story telling to sell"],
}
AREAS = ["health", "money", "fashion", "personality", "time", "habits", "knowledge", "presence"]
HUE = ["#30d158", "#ffd60a", "#ff6482", "#bf5af2", "#0a84ff", "#ff9f0a", "#64d2ff", "#ff453a"]
W, H, G, GAP, PAD, CG, S = 2560, 1664, 1400, 24, 14, 8, 2  # S = supersampling

def rgb(h): return tuple(int(h[i:i+2], 16) for i in (1, 3, 5))
def mix(h, a, bg): return tuple(round(c * a + b * (1 - a)) for c, b in zip(rgb(h), rgb(bg)))

docs = {d["id"]: d["data"] for d in json.load(open(sys.argv[1]))}
layout = docs.get("layout")
def is_on(item_id):
    d = docs.get("s-" + item_id) or {}
    return d.get("on") is True or d.get("status") == "done"
if layout and len(layout.get("areas", [])) == 8:
    areas = [[((it["id"], it["text"]) if it else None) for it in a["items"]] for a in layout["areas"]]
    names = [a["name"] for a in layout["areas"]]
else:
    areas = [[(f"{n}-{k}", DEFAULT_TEXT[n][k]) for k in range(8)] for n in AREAS]
    names = NAMES

HERE = os.path.dirname(os.path.abspath(__file__))
def font(weight, size): return ImageFont.truetype(os.path.join(HERE, "fonts", "Inter-%s.otf" % weight), round(size * S))
def wrap(text, f, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw or not cur: cur = t
        else: lines.append(cur); cur = w
    return lines + ([cur] if cur else [])
def label(cx, cy, w, h, text, weight, size, min_size, color):
    """Centre text in the box, shrinking the font until it fits."""
    sz = size
    while True:
        f = font(weight, sz)
        lines = wrap(text, f, (w - 16) * S)
        lh = sz * 1.22 * S
        fits = len(lines) * lh <= (h - 12) * S and all(d.textlength(l, font=f) <= (w - 10) * S for l in lines)
        if fits or sz <= min_size: break
        sz -= 1
    y = (cy + h / 2) * S - len(lines) * lh / 2
    for l in lines:
        d.text(((cx + w / 2) * S - d.textlength(l, font=f) / 2, y), l, font=f, fill=color)
        y += lh

img = Image.new("RGB", (W * S, H * S), "#000000")
d = ImageDraw.Draw(img)
bw = (G - 2 * GAP) / 3
cs = (bw - 2 * PAD - 2 * CG) / 3
x0, y0 = (W - G) / 2, (H - G) / 2 + 20
def rr(x, y, w, h, r, fill): d.rounded_rectangle([x * S, y * S, (x + w) * S, (y + h) * S], r * S, fill=fill)
for b in range(9):
    bx, by = x0 + (b % 3) * (bw + GAP), y0 + (b // 3) * (bw + GAP)
    if b != 4: rr(bx, by, bw, bw, 40, "#272729")
    for k in range(9):
        cx, cy = bx + PAD + (k % 3) * (cs + CG), by + PAD + (k // 3) * (cs + CG)
        fill = "#1d1d1f"
        if b == 4:
            if k == 4: fill = "#f5f5f7"
        else:
            ai = b if b < 4 else b - 1
            if k == 4: fill = mix(HUE[ai], .5, "#272729")
            else:
                it = areas[ai][k if k < 4 else k - 1]
                if it and is_on(it[0]): fill = "#f5f5f7"
        rr(cx, cy, cs, cs, 20, fill)
        if b == 4:
            if k == 4: label(cx, cy, cs, cs, "Me", "SemiBold", 44, 30, "#1d1d1f")
            else: label(cx, cy, cs, cs, names[k if k < 4 else k - 1], "SemiBold", 22, 14, "#f5f5f7")
        else:
            ai = b if b < 4 else b - 1
            if k == 4: label(cx, cy, cs, cs, names[ai], "SemiBold", 26, 15, "#ffffff")
            else:
                it = areas[ai][k if k < 4 else k - 1]
                if it: label(cx, cy, cs, cs, it[1], "SemiBold" if fill == "#f5f5f7" else "Regular", 19, 13, "#1d1d1f" if fill == "#f5f5f7" else "#cccccc")
img.resize((W, H), Image.LANCZOS).save(sys.argv[2], optimize=True)
