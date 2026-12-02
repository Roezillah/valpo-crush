"""Cut a game piece out of its flat white background and save a 256px transparent PNG.

Usage: python3 tools/process_piece.py <input.png> <output.png>
Flood-fills near-white pixels connected to the image border (the ink outline stops the fill),
so white details inside the piece (highlights, egg wash) are kept.
"""
import sys
from collections import deque
from PIL import Image, ImageFilter

src, dst = sys.argv[1], sys.argv[2]
im = Image.open(src).convert("RGBA")
im.thumbnail((512, 512))
w, h = im.size
px = im.load()

def whiteish(p, tol=38):
    r, g, b, _ = p
    return r > 255 - tol and g > 255 - tol and b > 255 - tol

bg = bytearray(w * h)
q = deque()
for x in range(w):
    q.append((x, 0)); q.append((x, h - 1))
for y in range(h):
    q.append((0, y)); q.append((w - 1, y))
while q:
    x, y = q.popleft()
    i = y * w + x
    if bg[i] or not whiteish(px[x, y]):
        continue
    bg[i] = 1
    if x > 0: q.append((x - 1, y))
    if x < w - 1: q.append((x + 1, y))
    if y > 0: q.append((x, y - 1))
    if y < h - 1: q.append((x, y + 1))

mask = Image.new("L", (w, h), 255)
mp = mask.load()
for y in range(h):
    for x in range(w):
        if bg[y * w + x]:
            mp[x, y] = 0
# soften the cut edge a little
mask = mask.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
im.putalpha(mask)

bbox = mask.point(lambda v: 255 if v > 20 else 0).getbbox()
im = im.crop(bbox)
side = max(im.size)
canvas = Image.new("RGBA", (side, side), (0, 0, 0, 0))
canvas.paste(im, ((side - im.size[0]) // 2, (side - im.size[1]) // 2))
canvas = canvas.resize((256, 256), Image.LANCZOS)
canvas.save(dst, optimize=True)
print("saved", dst)
