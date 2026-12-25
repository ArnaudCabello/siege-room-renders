"""Is this computer ready?  python tools/selftest.py [--quick]     --quick leaves the two small test renders out."""
import importlib, json, shutil, subprocess, sys, tempfile, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, blender, run_blender

bad = 0


def say(ok, what, fix=""):
    global bad; bad += not ok; print(("ok      " if ok else "MISSING ") + what + ("" if ok else f"  ->  {fix}"), flush=True)


for m, n in (("numpy", "numpy"), ("scipy", "scipy"), ("PIL", "Pillow"), ("cv2", "opencv-python")):
    try: importlib.import_module(m); say(True, n)
    except ImportError: say(False, n, "pip install -r requirements.txt")
say(bool(shutil.which("ffmpeg")), "ffmpeg", "install it and put it on the PATH")
try: b = blender(); v = subprocess.run([b, "--version"], capture_output=True, text=True).stdout.splitlines()[0]; say(v.startswith("Blender 4.5"), f"{v} ({b})", "tested only on Blender 4.5")
except SystemExit as e: b = None; say(False, "Blender", str(e))
if not bad:
    with tempfile.TemporaryDirectory() as t:
        t = Path(t); c = t / "closet"; shutil.copytree(ROOT / "examples/villa-closet", c, ignore=shutil.ignore_patterns("work"))
        p = subprocess.run([sys.executable, str(ROOT / "tools/room_model.py"), "solve", str(c)], capture_output=True, text=True); was, now = (json.loads((q / "room.json").read_text())["room"] for q in (ROOT / "examples/villa-closet", c))
        off = max(abs(was[k] - now[k]) for k in was if k in now); say(p.returncode == 0 and off < .01, f"the closet solves to the same room (largest difference {off * 1000:.2f} mm)", p.stdout[-400:] + p.stderr[-400:])
        if "--quick" not in sys.argv:
            s = time.time(); o = t / "closet.png"; say(run_blender(c / "room.py", "still", o, 7.5) and o.exists(), f"the closet renders ({time.time() - s:.0f} s a frame, with Blender's start)", "read the lines above")
            s = time.time(); e = ROOT / "examples/clubhouse-church"; subprocess.run([sys.executable, str(e / "art.py"), str(t)], check=True); say(run_blender(e / "model.py", t, "church", 16, 25) and (t / "church.png").exists(), f"the church renders ({time.time() - s:.0f} s, small)", "read the lines above")
print("\nVERDICT:", "ready" if not bad else f"NOT ready, {bad} to fix"); sys.exit(bool(bad))
