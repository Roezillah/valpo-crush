"""Build dist/valpo-crush.html: one offline file with every image embedded (for tablets/phones).
Usage: python3 tools/build_single.py"""
import base64, io, json, os
from PIL import Image
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
embed = {}
for f in sorted(os.listdir(os.path.join(root, "assets"))):
    if f.endswith(".jpg"):
        im = Image.open(os.path.join(root, "assets", f)).convert("RGB")
        im.thumbnail((720, 1290))
        b = io.BytesIO(); im.save(b, "JPEG", quality=80, optimize=True)
        embed["assets/" + f] = "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode()
for f in sorted(os.listdir(os.path.join(root, "assets", "pieces"))):
    if f.endswith(".png"):
        im = Image.open(os.path.join(root, "assets", "pieces", f)).convert("RGBA")
        im.thumbnail((160, 160))
        b = io.BytesIO(); im.save(b, "PNG", optimize=True)
        embed["assets/pieces/" + f] = "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()
html = open(os.path.join(root, "index.html"), encoding="utf-8").read()
# icons + manifest as data URLs so the single file carries its own app icon
def png_data(name, size):
    im = Image.open(os.path.join(root, "assets", "icon.png")).convert("RGB").resize((size, size), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()
i180, i192, i512 = png_data("i180", 180), png_data("i192", 192), png_data("i512", 512)
man = json.load(open(os.path.join(root, "manifest.webmanifest")))
man["icons"] = [{"src": i192, "sizes": "192x192", "type": "image/png"}, {"src": i512, "sizes": "512x512", "type": "image/png"}]
man_url = "data:application/manifest+json;base64," + base64.b64encode(json.dumps(man).encode()).decode()
for old, new in [('href="assets/icon-192.png"', 'href="' + i192 + '"'), ('href="assets/icon-180.png"', 'href="' + i180 + '"'), ('href="manifest.webmanifest"', 'href="' + man_url + '"')]:
    assert html.count(old) == 1, old; html = html.replace(old, new)
inject = "<script>window.EMBED=" + json.dumps(embed) + ";</script>\n<script>\n\"use strict\";"
assert html.count('<script>\n"use strict";') == 1
html = html.replace('<script>\n"use strict";', inject, 1)
os.makedirs(os.path.join(root, "dist"), exist_ok=True)
out = os.path.join(root, "dist", "valpo-crush.html")
open(out, "w", encoding="utf-8").write(html)
print(out, round(os.path.getsize(out)/1e6, 2), "MB,", len(embed), "images")
