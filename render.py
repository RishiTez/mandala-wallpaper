#!/usr/bin/env python3
"""Render the mandala wallpaper. Usage: render.py docs.json out.png
docs.json: list of {"id": ..., "data": {...}} documents from the artifact's "mandala" collection."""
import json, sys
from PIL import Image, ImageDraw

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
    areas = [[(it["id"] if it else None) for it in a["items"]] for a in layout["areas"]]
else:
    areas = [[f"{n}-{k}" for k in range(8)] for n in AREAS]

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
                iid = areas[ai][k if k < 4 else k - 1]
                if iid and is_on(iid): fill = "#f5f5f7"
        rr(cx, cy, cs, cs, 20, fill)
img.resize((W, H), Image.LANCZOS).save(sys.argv[2], optimize=True)
