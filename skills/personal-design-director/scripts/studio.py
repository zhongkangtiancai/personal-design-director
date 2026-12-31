"""Optional Cinetic Studio runtime. No imports from the network at skill load."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import urllib.request
import venv
from zipfile import ZipFile, BadZipFile

from profiles import profile

ROOT = profile("studio")
VERSION = "3.1.0"
URL = f"https://github.com/Leonxlnx/cinetic/releases/download/v{VERSION}/cinetic-studio.zip"
DIGEST = "02002d7b93f9a4eee246006b34746c491c5410167f2be2ded55e5d8ae8942e74"
PACKAGES = ("numpy==2.2.6", "scipy==1.15.3", "skia-python==144.1",
            "uharfbuzz==0.55.0", "opencv-python-headless==4.12.0.88", "playwright==1.57.0")
COMMANDS = ("tempo", "listen", "lettering", "review", "canvas_movie", "graphic_study",
            "launch_study", "fx_preview", "sound", "rhythm", "study")
MAX_BYTES = 2_000_000


def paths(root):
    return (root / "env" / ("Scripts/python.exe" if os.name == "nt" else "bin/python"),
            root / "cinetic-studio")


def safe_root(root):
    for part in (root.parent.parent, root.parent, root):
        if part.is_symlink() or getattr(part, "is_junction", lambda: False)():
            raise ValueError(f"Linked managed path: {part}")


def validate(data):
    if hashlib.sha256(data).hexdigest() != DIGEST:
        raise ValueError("Unexpected Cinetic Studio archive (SHA-256 mismatch)")
    with ZipFile(io.BytesIO(data)) as z:
        names = z.namelist()
        for name in names:
            if not name.startswith("cinetic-studio/") or ".." in name.split("/") or "\\" in name or ":" in name:
                raise ValueError("Unexpected archive path")
        if z.testzip() or "cinetic-studio/SKILL.md" not in names:
            raise ValueError("Damaged Studio archive")


def fetch(archive=None):
    if archive:
        with archive.open("rb") as f:
            data = f.read(MAX_BYTES + 1)
    else:
        with urllib.request.urlopen(URL, timeout=90) as response:
            data = response.read(MAX_BYTES + 1)
    validate(data)
    return data


def integrity(root):
    safe_root(root)
    data = fetch(root / "upstream.zip")
    with ZipFile(io.BytesIO(data)) as z:
        for name in z.namelist():
            p = root / name
            if p.is_symlink() or p.resolve() != root.resolve() / name or not p.is_file() or p.read_bytes() != z.read(name):
                raise ValueError(f"Missing or changed file: {name}")
        extra = [p.name for p in (root / "cinetic-studio/scripts").glob("*.py")
                 if "cinetic-studio/scripts/" + p.name not in z.namelist()]
        if extra:
            raise ValueError("Unexpected Python files in Studio scripts")


def run(*args):
    subprocess.run([str(x) for x in args], check=True)


def preflight():
    if sys.version_info < (3, 11):
        raise ValueError("Use Python 3.11+ for this profile (3.12 recommended)")
    for cmd in ("ffmpeg", "ffprobe"):
        if not shutil.which(cmd):
            raise ValueError(f"Missing {cmd} on PATH")
    for option, required in (("-encoders", b"libx264 "), ("-filters", b"ebur128 ")):
        if required not in subprocess.check_output(["ffmpeg", "-hide_banner", option]):
            raise ValueError(f"FFmpeg lacks {required.decode().strip()}")
    subprocess.check_output(["ffprobe", "-version"])


def install(root, archive=None, wheels=None):
    safe_root(root)
    if root.exists():
        print("Existing profile: verify only. No overwrite.")
        return check(root)
    preflight()
    data = fetch(archive)
    root.mkdir(parents=True, exist_ok=False)
    (root / "upstream.zip").write_bytes(data)
    with ZipFile(io.BytesIO(data)) as z:
        z.extractall(root)
    venv.create(root / "env", with_pip=True)
    py, _ = paths(root)
    source = ["--no-index", "--find-links", wheels.resolve()] if wheels else ["--index-url", "https://pypi.org/simple"]
    run(py, "-I", "-m", "pip", "--isolated", "install", "--disable-pip-version-check",
        "--only-binary=:all:", *source, *PACKAGES)
    # Reuse the matching Playwright browser cache before requesting a browser.
    if not browser(py):
        run(py, "-I", "-m", "playwright", "install", "chromium", "--only-shell")
        check(root)
    else:
        check(root, browser_verified=True)


def browser(py):
    code = ("from playwright.sync_api import sync_playwright\n"
            "with sync_playwright() as p:\n"
            "    b = p.chromium.launch(headless=True, timeout=120000, args=['--disable-background-networking'])\n"
            "    print('Chromium', b.version)\n"
            "    b.close()\n")
    return subprocess.run([str(py), "-I", "-c", code], timeout=180).returncode == 0


def check(root, browser_verified=False):
    preflight()
    integrity(root)
    py, skill = paths(root)
    run(py, "-I", "-m", "pip", "--isolated", "check")
    run(py, "-I", "-B", "-c", """
import importlib.metadata as meta, sys
from pathlib import Path
if sys.prefix == sys.base_prefix:
    raise SystemExit("Expected a venv")
for spec in sys.argv[2:]:
    pkg, ver = spec.split("==")
    if meta.version(pkg) != ver:
        raise SystemExit("Different package version: " + pkg)
sys.path.insert(0, sys.argv[1])
import skia, cv2, uharfbuzz, scipy.ndimage, numpy, lettering, kinetic, graphic, tempo, listen
print("Studio imports OK")
""", skill / "scripts", *PACKAGES)
    if not browser_verified and not browser(py):
        raise ValueError("Chromium launch failed. Check browser cache, permissions and system libraries.")
    print("CHECK OK: studio", VERSION, "(imports, integrity, FFmpeg, browser; no film rendered)")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=["paths", "check", "install", "proof", "screen", "viewport", *COMMANDS])
    args = p.parse_args(sys.argv[1:2])
    extra = sys.argv[2:]
    if args.action in ("paths", "check") and extra:
        p.error("No additional arguments for " + args.action)
    py, skill = paths(ROOT)
    if args.action == "paths":
        print(json.dumps({"python": str(py), "studio": str(skill), "scripts": str(skill / "scripts"),
                          "version": VERSION, "present": (skill / "SKILL.md").is_file()}, indent=2))
    elif args.action == "check":
        check(ROOT)
    elif args.action == "install":
        installer = argparse.ArgumentParser()
        installer.add_argument("--yes", action="store_true")
        installer.add_argument("--archive", type=Path)
        installer.add_argument("--wheels", type=Path)
        opts = installer.parse_args(extra)
        print("Studio", VERSION, ROOT, URL, PACKAGES, "and Playwright Chromium (reuse if available)")
        if ROOT.exists():
            print("Existing runtime: verification only. No new installation.")
        if opts.yes:
            install(ROOT, opts.archive, opts.wheels)
        else:
            print("PLAN ONLY. Use --yes only after approval.")
    else:
        integrity(ROOT)
        if args.action == "viewport":
            script = Path(__file__).with_name("viewport.py")
            sys.exit(subprocess.call([str(py), "-I", "-B", "-X", "utf8", str(script), *extra]))
        if args.action == "screen":
            script = Path(__file__).with_name("screen.py")
            sys.exit(subprocess.call([str(py), "-I", "-B", "-X", "utf8", str(script), "--studio", *extra]))
        if args.action == "proof":
            run(py, "-I", "-B", "-X", "utf8", Path(__file__).with_name("proof.py"), skill, *extra)
        else:
            run(py, "-B", "-X", "utf8", skill / "scripts" / (args.action + ".py"), *extra)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, BadZipFile, subprocess.SubprocessError) as exc:
        sys.exit(f"Studio unavailable: {exc}. Preserve existing files. Use storyboards or an available renderer.")
