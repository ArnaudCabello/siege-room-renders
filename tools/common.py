"""Shared by the tools: where Blender is, the font, and how a Blender script is run."""
import glob, os, shutil, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FONT = str(ROOT / "assets/fonts/BarlowCondensed-Bold.ttf")


def blender():
    """The BLENDER environment variable, then the PATH, then the usual places."""
    e = os.environ.get("BLENDER")
    if e:
        if Path(e).is_file(): return e
        raise SystemExit(f"BLENDER is set to {e}, and there is no such file")
    found = shutil.which("blender")
    if found: return found
    for p in ("C:/Program Files/Blender Foundation/Blender 4.*/blender.exe", "/Applications/Blender.app/Contents/MacOS/Blender", str(Path.home() / "Applications/Blender.app/Contents/MacOS/Blender")):
        hit = sorted(glob.glob(p))
        if hit: return hit[-1]
    raise SystemExit("Blender not found: install Blender 4.5 from blender.org, or set the BLENDER environment variable to its program file")


def run_blender(script, *args, timeout=None):
    """Runs a Blender script. If it fails, its last lines are printed. True when it worked."""
    script = Path(script).resolve()
    p = subprocess.run([blender(), "-b", "--python-exit-code", "1", "-P", str(script), "--", *map(str, args)], cwd=script.parent, capture_output=True, text=True, encoding="utf8", errors="replace", timeout=timeout)
    if p.returncode: print("\n".join((p.stdout + p.stderr).splitlines()[-25:]))
    return p.returncode == 0
