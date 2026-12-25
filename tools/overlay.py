"""Lays the rendered frames of a room over a video, with a soft shadow and labels that arrive on time.
  python tools/overlay.py <frames folder> <out.mov>  [--labels labels.json]                      a see-through .mov for an editing program
  python tools/overlay.py <frames folder> <out.mp4>  [--labels labels.json] --over video.mp4 --start 12.5     laid over that video, from second 12.5, with its sound
labels.json: [{"text": "WINDOW", "at": 0.75, "xy": [1772, 480], "size": 50}]   at = seconds from the start, xy = the middle of the word on the 1920x1080 picture
Without --over an .mp4 gets a plain dark background."""
import argparse, json, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import FONT


def ease(x): return 1 - (1 - min(1, max(0, x))) ** 3


def fade(im, a):
    if a >= 1: return im
    im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * max(0, a)))); return im


def word(text, size):
    """white letters with a dark soft edge, no box"""
    f = ImageFont.truetype(FONT, size); b = f.getbbox(text); P = 30; im = Image.new("RGBA", (b[2] - b[0] + 2 * P, b[3] - b[1] + 2 * P))
    ImageDraw.Draw(im).text((P - b[0], P - b[1]), text, font=f, fill="white"); a = im.getchannel("A")
    sh = Image.new("RGBA", im.size, (6, 8, 12, 0))
    for m in (a.filter(ImageFilter.GaussianBlur(9)), a.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(2))):
        k = Image.new("RGBA", im.size, (6, 8, 12, 255)); k.putalpha(m); sh.alpha_composite(k)
    sh.alpha_composite(im); return sh


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("frames", type=Path); p.add_argument("out", type=Path); p.add_argument("--labels", type=Path); p.add_argument("--over", type=Path); p.add_argument("--start", type=float, default=0)
    p.add_argument("--fps", default="60000/1001"); p.add_argument("--at", type=int, nargs=2, default=(600, 60), metavar=("X", "Y"), help="where the frames' top left corner goes")
    a = p.parse_args(); F = sorted(a.frames.glob("f*.png"))
    if not F: sys.exit(f"no f0000.png, f0001.png ... in {a.frames}")
    n, d = (a.fps.split("/") + ["1"])[:2]; fps = float(n) / float(d); end = len(F) / fps
    L = [(q["at"], word(q["text"], q.get("size", 50)), q["xy"]) for q in (json.loads(a.labels.read_text(encoding="utf8")) if a.labels else [])]
    clear = a.out.suffix.lower() == ".mov"
    if clear and a.over: sys.exit("--over makes an .mp4; a .mov is see-through, for your editing program")
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", "1920x1080", "-r", a.fps, "-i", "-"]
    if clear: cmd += ["-c:v", "qtrle", "-pix_fmt", "argb"]
    else:
        cmd += ["-ss", str(a.start), "-t", f"{end:.3f}", "-i", str(a.over)] if a.over else ["-f", "lavfi", "-t", f"{end:.3f}", "-i", f"color=0x14161c:s=1920x1080:r={a.fps}"]
        cmd += ["-filter_complex", f"[1:v]scale=1920:1080,fps={a.fps},setsar=1[b];[b][0:v]overlay=format=auto,format=yuv420p[v]", "-map", "[v]", "-map", "1:a?", "-c:v", "libx264", "-crf", "18", "-c:a", "aac", "-movflags", "+faststart", "-t", f"{end:.3f}"]
    a.out.parent.mkdir(parents=True, exist_ok=True); w = subprocess.Popen(cmd + [str(a.out)], stdin=subprocess.PIPE)
    for i, f in enumerate(F):
        t = (i + .5) / fps; m = Image.open(f).convert("RGBA"); c = Image.new("RGBA", (1920, 1080))
        al = Image.new("L", c.size); al.paste(m.getchannel("A"), (a.at[0], a.at[1] + 16)); al = al.resize((480, 270)).filter(ImageFilter.GaussianBlur(6)).resize(c.size, Image.BICUBIC).point(lambda v: int(v * .72))
        c = Image.new("RGBA", c.size, (3, 4, 8, 255)); c.putalpha(al); lay = Image.new("RGBA", c.size); lay.paste(m, tuple(a.at)); c.alpha_composite(lay)
        for at, im, (x, y) in L:
            k = (t - at) / .2
            if k > 0: g = Image.new("RGBA", c.size); g.paste(fade(im, k * 1.5), (round(x - im.width / 2), round(y - im.height / 2 - 16 * (1 - ease(k))))); c.alpha_composite(g)
        w.stdin.write(fade(c, min(1, t / .12, (end - t) / .3)).tobytes())
    w.stdin.close()
    if w.wait(): sys.exit("ffmpeg failed")
    print(f"{a.out}: {len(F)} frames, {end:.1f} s")
