"""Shows whether a model traced from a blueprint really lies on it (the `room-from-blueprint` skill).
  python tools/blueprint_check.py <blueprint> <workdir> <name> <out.jpg> [--lines lines.json]
Reads from <workdir>: top.png (the model from straight above, the blueprint's shape), <name>.png and <name>.json (the finished view and its o, ex, ey).
lines.json: a list of outlines in blueprint pixels, [[[x, y], [x, y], ...], ...]: walls, doors, big furniture. They are drawn on the floor of the finished view.
Top row: blueprint, model from above, one on the other. Below: the finished view with the outlines."""
import argparse, json, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import FONT

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for n in ("blueprint", "workdir", "name", "out"): p.add_argument(n, type=str if n == "name" else Path)
    p.add_argument("--lines", type=Path); a = p.parse_args()
    bp = Image.open(a.blueprint).convert("RGB"); t = Image.open(a.workdir / "top.png").convert("RGBA")
    if abs(t.width / t.height - bp.width / bp.height) > .005: sys.exit(f"top.png is {t.size}, the blueprint {bp.size}: not the same shape, so they can't be compared")
    top = Image.new("RGBA", t.size, "black"); top.alpha_composite(t); top = top.convert("RGB").resize(bp.size, Image.LANCZOS)
    W = 940; h = round(bp.height * W / bp.width); v = Image.open(a.workdir / f"{a.name}.png").convert("RGBA").resize((1920, 1080), Image.LANCZOS)
    big = Image.new("RGBA", v.size, (18, 20, 26, 255)); big.alpha_composite(v); d = ImageDraw.Draw(big); j = json.loads((a.workdir / f"{a.name}.json").read_text())
    px = lambda x, y: tuple(j["o"][i] + x * j["ex"][i] + y * j["ey"][i] for i in (0, 1))
    for q in json.loads(a.lines.read_text()) if a.lines else []: d.line([px(*k) for k in q], fill=(0, 255, 255, 255), width=3)
    S = Image.new("RGB", (3 * W + 20, 50 + h + 50 + 1080), (18, 20, 26)); d = ImageDraw.Draw(S); f = ImageFont.truetype(FONT, 34)
    for n, (im, s) in enumerate(((bp, "THE BLUEPRINT"), (top, "THE MODEL FROM ABOVE"), (Image.blend(bp, top, .5), "ONE ON THE OTHER"))): S.paste(im.resize((W, h), Image.LANCZOS), (n * (W + 10), 50)); d.text((n * (W + 10) + 8, 6), s, font=f, fill="white")
    d.text((478, h + 56), "THE FINISHED VIEW, WITH THE BLUEPRINT'S OUTLINES ON ITS FLOOR", font=f, fill="white"); S.paste(big.convert("RGB"), (470, h + 100)); S.save(a.out, quality=90)
    print(f"{a.out}\nNEXT: look at it at full size. Every wall, door and big piece of furniture must lie on the blueprint's. Nothing here can tell you that it does.")
