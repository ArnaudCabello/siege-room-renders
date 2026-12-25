"""A room of a map rebuilt in 3D from the player's own frames (the `room-from-gameplay` skill): the steps around the modelling.
  python tools/room_model.py new    <folder> --source <recording> [--work <folder for the big files>]     points.json to fill
  python tools/room_model.py frames <folder> 20273 20282 ... [--gamma 1.5]            f<t>.png, and g<t>.jpg with a pixel grid to read corners from
  python tools/room_model.py solve  <folder>                                          room.json: the room's sizes and the camera of every frame; points.jpg to look at
  python tools/room_model.py rect   <folder>                                          each wall, square on, cut out of his frames (textures)
  python tools/room_model.py check  <folder> [t ...] [--reuse]                         check.jpg: his frame beside the model from the same camera
  python tools/room_model.py anim   <folder> --count 504 [--from 0]                    the frames of the graphic, only the missing ones
check and anim start Blender on <folder>/room.py. Every step ends with VERDICT and NEXT.
room.py must answer:  blender -b -P room.py -- check <t> <out.png>   |   -- anim <outdir> <from> <to>   (worked example: examples/villa-closet/room.py)"""
import argparse, json, subprocess, sys, time
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import FONT, run_blender
START = {
    "_how": "metres; x east, y north, z up; (0,0,0) = a corner of the room on the floor. params: first guesses. points: name -> [x, y, z] written with the params. "
            "frames: time -> where he stands (guess x, y, z, and the way he looks in degrees: 0 east, 90 north), and the pixel of each point seen (null where only one of the two can be read). "
            "eye: the frame he stands upright in, its camera height fixes the scale. walls: flat pictures to cut out.",
    "source": "", "size": [1920, 1080], "work": "",
    "eye": {"frame": "FILL", "height": 1.62},
    "params": {"X": 5.0, "Y": 6.0, "dz": 2.1, "d0": 2.0, "d1": 3.2},
    "points": {"SW": ["0", "0", "0"], "SE": ["X", "0", "0"], "NW": ["0", "Y", "0"], "NE": ["X", "Y", "0"], "door L top": ["d0", "0", "dz"], "door R top": ["d1", "0", "dz"], "door L": ["d0", "0", "0"], "door R": ["d1", "0", "0"]},
    "frames": {}, "walls": {}}


def say(ok, words, nxt):
    print(f"VERDICT: {'ok' if ok else 'NOT ok'}: {words}\nNEXT: {nxt}")
    return 0 if ok else 1


def load(folder):
    return json.loads((folder / "points.json").read_text(encoding="utf8"))


def work(folder, d):
    w = Path(d.get("work") or folder / "work").resolve(); w.mkdir(parents=True, exist_ok=True); return w


def ev(e, r):
    return float(eval(str(e), {"__builtins__": {}}, r))


def project(c, f, X, size=(1920, 1080)):
    x, y, z, yaw, pit, rol = c; d = np.asarray(X, float) - [x, y, z]
    fw = d @ [np.cos(yaw), np.sin(yaw), 0]; rt = d @ [np.sin(yaw), -np.cos(yaw), 0]; up = d[..., 2]
    dep = fw * np.cos(pit) + up * np.sin(pit); u = up * np.cos(pit) - fw * np.sin(pit)
    a = rt * np.cos(rol) - u * np.sin(rol); b = rt * np.sin(rol) + u * np.cos(rol); dep = np.maximum(dep, .05)
    return np.stack([size[0] / 2 + f * a / dep, size[1] / 2 - f * b / dep], -1)


def solve(d):
    from scipy.optimize import least_squares
    K, FK, W = list(d["params"]), list(d["frames"]), d["size"]
    names = {k: list(d["frames"][k]["px"]) for k in FK}
    seen = {k: np.array([[np.nan if a is None else a for a in v] for v in d["frames"][k]["px"].values()], float) for k in FK}
    code = {n: [compile(str(e), n, "eval") for e in p] for n, p in d["points"].items()}

    def un(v):
        i = len(K); return dict(zip(K, map(float, v))), v[i] * 1000, {k: v[i + 1 + 6 * j:i + 7 + 6 * j] for j, k in enumerate(FK)}

    def err(v):
        r, f, C = un(v); P = {n: [eval(e, {"__builtins__": {}}, r) for e in p] for n, p in code.items()}
        return {k: np.nan_to_num(project(C[k], f, np.array([P[n] for n in names[k]], float), W) - seen[k]) for k in FK}

    ek, eh = d["eye"]["frame"], d["eye"]["height"]
    soft = [(compile(e["is"], "tie", "eval"), e["about"], e.get("weight", 10)) for e in d.get("ties", [])]

    def res(v):
        r, f, C = un(v); e = err(v)
        return np.concatenate([np.concatenate([e[k].ravel() for k in FK]) / 6, [(C[ek][2] - eh) * 200], [C[k][5] * 3 for k in FK], [(eval(c, {"__builtins__": {}}, r) - a) * w for c, a, w in soft]])
    best = None
    for f0 in (.8, 1.0, 1.2):                                       # three lenses to start from
        v = list(d["params"].values()) + [f0 * W[0] / 1920]
        for k in FK:
            x, y, z, deg = d["frames"][k]["guess"]; v += [x, y, z, np.radians(deg), -.08, 0]
        s = least_squares(res, v, loss="soft_l1", x_scale="jac", max_nfev=3000)
        if best is None or s.cost < best.cost: best = s
    return (*un(best.x), err(best.x), names, seen)


def cmd_new(a):
    p = a.folder / "points.json"
    if p.exists(): return say(False, f"{p} is there already", "fill it, or name another folder")
    a.folder.mkdir(parents=True, exist_ok=True); p.write_text(json.dumps({**START, "source": a.source, "work": a.work or ""}, indent=1), encoding="utf8")
    return say(True, f"{p} written", "choose 8 to 12 seconds that see every wall from both ends, then: frames <folder> <seconds>")


def cmd_frames(a):
    d = load(a.folder); w = work(a.folder, d); font = ImageFont.truetype(FONT, 15); bad = []
    for t in a.times:
        o = w / f"f{t}.png"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", t, "-i", d["source"], "-frames:v", "1", "-vf", f"eq=gamma={a.gamma}", str(o)], timeout=120)
        if not o.exists(): bad.append(t); continue
        im = Image.open(o).convert("RGB"); q = ImageDraw.Draw(im, "RGBA")
        for x in range(0, im.width, 50): q.line((x, 0, x, im.height), fill=(255, 255, 0, 150 if x % 100 == 0 else 55))
        for y in range(0, im.height, 50): q.line((0, y, im.width, y), fill=(255, 255, 0, 150 if y % 100 == 0 else 55))
        for x in range(0, im.width, 100): q.text((x + 2, 1), str(x), font=font, fill=(255, 255, 255)); q.text((x + 2, 541), str(x), font=font, fill=(255, 255, 255))
        for y in range(100, im.height, 100): q.text((2, y + 1), str(y), font=font, fill=(255, 255, 255)); q.text((962, y + 1), str(y), font=font, fill=(255, 255, 255))
        im.save(w / f"g{t}.jpg", quality=92)
    return say(not bad, f"{len(a.times) - len(bad)} frames in {w}" + (f", none at {bad}" if bad else ""), "open each g<t>.jpg at full size, read the pixel of every corner you can name into points.json, then: solve <folder>")


def cmd_solve(a):
    d = load(a.folder); fr = d["frames"]; W = d["size"]
    lost = sorted({n for k in fr for n in fr[k]["px"]} - set(d["points"]))
    if lost: return say(False, f"points nobody defined: {lost}", "add them to points")
    import re
    used = " ".join(str(e) for n in {n for k in fr for n in fr[k]["px"]} for e in d["points"][n]); idle = [k for k in d["params"] if not re.search(rf"\b{k}\b", used)]
    if idle: print(f"note: no reading decides {idle}: leave them out, their numbers mean nothing")
    if d["eye"]["frame"] not in fr: return say(False, "eye.frame is not one of the frames", "name a frame in which he stands upright")
    n = sum(v is not None for k in fr for p in fr[k]["px"].values() for v in p); unknown = len(d["params"]) + 1 + 6 * len(fr)
    if n < unknown * 1.2: return say(False, f"{n} readings for {unknown} unknowns", "read more corners, or add a frame that sees many of them")
    r, f, C, E, names, seen = solve(d)
    json.dump({"room": r, "f": f, "cam": {k: list(map(float, c)) for k, c in C.items()}}, open(a.folder / "room.json", "w"), indent=1)
    print("room", {k: round(v, 2) for k, v in r.items()}); print(f"lens: {2 * np.degrees(np.arctan(W[0] / 2 / f)):.1f} degrees across")
    L = {k: np.linalg.norm(e, axis=1) for k, e in E.items()}; far = []
    for k in fr:
        print(f"  {k:>9}: {len(L[k]):2} points, median {np.median(L[k]):5.1f} px, worst {L[k].max():5.1f} ({names[k][int(L[k].argmax())]}), eye {C[k][2]:.2f} m")
        far += [f"{k} {n} {e:.0f}" for n, e in zip(names[k], L[k]) if e > 30]
    allp = np.concatenate(list(L.values())); med = float(np.median(allp)); w = work(a.folder, d); T = []
    for k in fr:
        p = w / f"f{k}.png"
        if not p.exists(): continue
        im = Image.open(p).convert("RGB"); q = ImageDraw.Draw(im); P = project(C[k], f, np.array([[ev(e, r) for e in d["points"][n]] for n in names[k]]), W)
        for (x, y), (u, v) in zip(P, seen[k]):
            u, v = (x if np.isnan(u) else u), (y if np.isnan(v) else v); q.line((u, v, x, y), fill=(255, 40, 40), width=4); q.ellipse((u - 7, v - 7, u + 7, v + 7), outline=(255, 255, 0), width=3); q.line((x - 9, y, x + 9, y), fill=(0, 255, 120), width=3); q.line((x, y - 9, x, y + 9), fill=(0, 255, 120), width=3)
        q.rectangle((0, im.height - 44, 260, im.height), fill=(0, 0, 0)); q.text((8, im.height - 38), k, font=ImageFont.truetype(FONT, 30), fill=(255, 230, 0)); T.append(im.resize((960, 540), Image.LANCZOS))
    if T:
        S = Image.new("RGB", (1920, 540 * -(-len(T) // 2)))
        for i, im in enumerate(T): S.paste(im, (i % 2 * 960, i // 2 * 540))
        S.save(a.folder / "points.jpg", quality=88)
    print(f"all: {len(allp)} points in {len(fr)} frames, median {med:.1f} px; over 30 px: {far or 'none'}")
    return say(med <= 8 and len(far) <= .05 * len(allp), f"median {med:.1f} px (limit 8), {len(far)} of {len(allp)} points over 30 px (limit 5 %)",
               "look at points.jpg (yellow = read, green = the model), then rect <folder> and build room.py from room.json" if med <= 8 and len(far) <= .05 * len(allp) else "open the frames of the named points again: a corner read wrong, or two corners under one name")


def cmd_rect(a):
    import cv2
    d = load(a.folder); J = json.load(open(a.folder / "room.json")); r, f = J["room"], J["f"]; w = work(a.folder, d); o = w / "rect"; o.mkdir(exist_ok=True); n = 0
    for name, q in d["walls"].items():      # {"frames": [...], "corner": [x,y,z], "right": [1,0,0], "up": [0,0,1], "w": .., "h": ..}
        W_, H_ = int(ev(q["w"], r) * 200), int(ev(q["h"], r) * 200); g = np.stack(np.meshgrid((np.arange(W_) + .5) / 200, H_ / 200 - (np.arange(H_) + .5) / 200), -1)
        X = np.array([ev(e, r) for e in q["corner"]]) + g[..., :1] * np.array(q["right"], float) + g[..., 1:] * np.array(q["up"], float)
        for k in q["frames"]:
            p = project(J["cam"][k], f, X, d["size"]).astype(np.float32); im = cv2.imread(str(w / f"f{k}.png"))
            if im is None: print("no frame", k, "- run frames first"); continue
            cv2.imwrite(str(o / f"{name}-{k}.png"), cv2.remap(im, p[..., 0], p[..., 1], cv2.INTER_CUBIC, borderValue=(255, 0, 255))); n += 1
    return say(n > 0, f"{n} square-on wall pictures in {o} (200 px a metre; pink = outside the frame)", "put each wall together from the clean parts (gun, HUD, webcam and players out), then room.py" if n else "write walls in points.json")


def cmd_check(a):
    d = load(a.folder); w = work(a.folder, d); J = json.load(open(a.folder / "room.json")); K = a.times or list(J["cam"])[:6]; pairs, bad = [], []
    for k in K:
        o = w / f"c{k}.png"
        if not (a.reuse and o.exists()):
            if o.exists(): o.unlink()
            run_blender(a.folder / "room.py", "check", k, o)
        if o.exists() and (w / f"f{k}.png").exists(): pairs.append((k, w / f"f{k}.png", o))
        else: bad.append(k)
    if not pairs: return say(False, "no pair could be made", "run room.py by hand once and read its error")
    W_, H_ = 1152, 648; S = Image.new("RGB", (2 * W_ + 12, (H_ + 12) * len(pairs))); font = ImageFont.truetype(FONT, 30)
    for i, (k, p, c) in enumerate(pairs):
        m = Image.new("RGBA", (W_, H_), (40, 40, 44, 255)); m.alpha_composite(Image.open(c).convert("RGBA").resize((W_, H_)))
        for x, im, t in ((0, Image.open(p).convert("RGB").resize((W_, H_)), f"{k} s  his frame"), (W_ + 12, m.convert("RGB"), f"{k} s  model, same camera")):
            S.paste(im, (x, i * (H_ + 12))); q = ImageDraw.Draw(S); y = i * (H_ + 12) + H_; q.rectangle((x, y - 44, x + 470, y), fill=(0, 0, 0)); q.text((x + 8, y - 40), t, font=font, fill=(255, 230, 0))
    S.save(a.folder / "check.jpg", quality=90); yaw = sorted(np.degrees(J["cam"][k][3]) % 360 for k, *_ in pairs)
    gap = max(np.diff(yaw + [yaw[0] + 360])); ok = not bad and len(pairs) >= 4 and gap <= 200
    return say(ok, f"{len(pairs)} pairs in {a.folder / 'check.jpg'}, the widest direction nobody looks in is {gap:.0f} degrees" + (f"; missing {bad}" if bad else "") + ". Whether the room is RIGHT is decided by eye",
               "at full size, pair by pair: every opening, corner, window bar and shelf on the same place of the picture? Mend room.py until they are, and write down what still differs" if ok else "4 pairs or more, looking in every direction")


def cmd_anim(a):
    d = load(a.folder); o = work(a.folder, d) / "anim"; o.mkdir(exist_ok=True); miss = [i for i in range(a.first, a.count) if not (o / f"f{i:04d}.png").exists()]; t0 = time.time()
    if miss: run_blender(a.folder / "room.py", "anim", o, miss[0], miss[-1] + 1)
    left = [i for i in range(a.first, a.count) if not (o / f"f{i:04d}.png").exists()]
    return say(not left, f"{len(miss) - len(left)} frames rendered in {time.time() - t0:.0f} s, {len(left)} missing", f"lay it over the video: python tools/overlay.py {o} <out.mov> (see its --help)" if not left else "run it again, it goes on where it stopped")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = p.add_subparsers(dest="cmd", required=True)
    for n in ("new", "frames", "solve", "rect", "check", "anim"):
        q = s.add_parser(n); q.add_argument("folder", type=Path)
        if n == "new": q.add_argument("--source", required=True); q.add_argument("--work")
        if n == "frames": q.add_argument("times", nargs="+"); q.add_argument("--gamma", default="1.5")
        if n == "check": q.add_argument("times", nargs="*"); q.add_argument("--reuse", action="store_true")
        if n == "anim": q.add_argument("--count", type=int, required=True); q.add_argument("--from", dest="first", type=int, default=0)
    a = p.parse_args(); a.folder = a.folder.resolve(); sys.exit(globals()["cmd_" + a.cmd](a))
