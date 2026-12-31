"""Optional local profiles. No global installs, no profile changes."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import urllib.request
import venv

from profiles import profile
NPM = "https://registry.npmjs.org"
PIP = "https://pypi.org/simple"
PROFILES = {"studio": ["cinetic-studio@3.1.0"],
            "web": ["playwright@1.57.0", "gsap@3.15.0"],
            "video": ["remotion@4.0.551", "@remotion/cli@4.0.551",
                      "@remotion/renderer@4.0.551", "react@19.2.4", "react-dom@19.2.4"],
            "office": ["python-pptx==1.0.2", "Pillow>=11,<13"],
            "motion": ["@openmotion/app@0.2.1"]}
def run(folder, *args):
    subprocess.run([str(x) for x in args], cwd=folder, check=True)

def python_at(folder):
    return folder / ("Scripts/python.exe" if os.name == "nt" else "bin/python")

def unpack_motion(folder):
    if sys.version_info < (3,12):
        sys.exit("motion requires Python 3.12+ with safe tar extraction")
    package = folder / "app.tgz"
    with urllib.request.urlopen(NPM+"/@openmotion/app/-/app-0.2.1.tgz", timeout=120) as response, package.open("xb") as out:
        shutil.copyfileobj(response, out)
    if hashlib.sha256(package.read_bytes()).hexdigest() != "7fb02b674e208796094303c0e9c3c3e46071043c21e1eb118e6535cc920e903f":
        sys.exit("Unexpected OpenMotion package; stopped")
    with tarfile.open(package) as ar:
        with ar.extractfile("package/payload/openmotion-application-0.2.1.tar.gz") as payload, tarfile.open(fileobj=payload, mode="r:gz") as inner:
            inner.extractall(folder, filter="data")

def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=["doctor","install","check"])
    cli.add_argument("profile", choices=list(PROFILES), nargs="?")
    cli.add_argument("--yes", action="store_true", help="Only after informed approval")
    args = cli.parse_args()
    p = args.profile
    if args.action == "doctor":
        print("Core: no external runtime required. Python:", sys.version.split()[0])
        for exe in ["node","npm","ffmpeg","ffprobe"]:
            print(exe, "found" if shutil.which(exe) else "not on PATH")
        skill = Path(__file__).resolve().parents[1]
        for method in ("reframe", "sharpen"):
            ext = skill.parent / method / "SKILL.md"
            print(method, "sibling file found, read before adapting" if ext.is_file() and not ext.is_symlink() and not ext.parent.is_symlink() else "use built-in method")
        print("Offline checks: check_copy.py | screen.py (needs FFmpeg and FFprobe)")
        print("With Studio: studio.py proof, study, review, screen, listen or viewport")
        print("With OpenMotion: cases.mjs find, board or frames")
        for name in PROFILES:
            folder = profile(name)
            print(name, "present; use check" if folder.is_dir() else "not managed", folder)
        return
    if not p:
        cli.error("Choose one profile")
    if p == "studio":
        script = Path(__file__).resolve().with_name("studio.py")
        if not script.is_file():
            sys.exit("Missing studio.py. Use the complete skill directory.")
        cmd = [sys.executable, "-B", "-X", "utf8", str(script), args.action]
        if args.action == "install" and args.yes:
            cmd.append("--yes")
        sys.exit(subprocess.call(cmd))
    folder = profile(p)
    print(p, PROFILES[p], folder)
    if args.action == "install" and not args.yes:
        print("PLAN ONLY. Existing directory: verify only." if folder.exists() else
              "PLAN ONLY. web and video also download a browser. Use --yes after approval.")
        return
    npm = shutil.which("npm")
    node = shutil.which("node")
    if p != "office":
        if not npm or not node:
            sys.exit("Need Node.js 22.18+ and npm")
        run(Path.cwd(), node, "-e", "const [a,b]=process.versions.node.split('.').map(Number);if(a<22||(a===22&&b<18))process.exit(1)")
    if folder.is_symlink():
        sys.exit("Refusing linked profile")
    if args.action == "install" and not folder.exists():
        folder.mkdir(parents=True, exist_ok=False)
        if p == "office":
            venv.create(folder, with_pip=True)
            run(folder,python_at(folder),"-m","pip","--isolated","install","--index-url",PIP,"--only-binary=:all:",*PROFILES[p])
        else:
            flags = ["--ignore-scripts","--no-fund","--no-audit","--registry="+NPM]
            if p == "motion":
                unpack_motion(folder)
                run(folder,npm,"ci","--omit=dev",*flags)
            else:
                (folder/"package.json").write_text(json.dumps({"private":True}),encoding="utf8")
                run(folder,npm,"install","--save-exact",*flags,*PROFILES[p])
                if p == "web":
                    run(folder,node,"node_modules/playwright/cli.js","install","chromium")
                else:
                    run(folder,node,"node_modules/@remotion/cli/remotion-cli.js","browser","ensure")
    if not folder.is_dir():
        sys.exit("Missing profile")
    if p == "office":
        run(folder,python_at(folder),"-c","from pptx import Presentation;from PIL import Image;Presentation();Image.new('RGB',(2,2))")
    if p == "motion":
        run(folder,node,Path(__file__).resolve().with_name("cases.mjs"),folder,"stats")
    if p == "web":
        run(folder,node,"-e","const {chromium}=require('playwright');require('gsap');chromium.launch().then(b=>b.close()).catch(()=>process.exit(1))")
    if p == "video":
        run(folder,node,"-e","require('remotion');require('@remotion/renderer');require('fs').accessSync('node_modules/@remotion/cli/remotion-cli.js')")
    print("CHECK OK:",p,"(not an end-to-end render)")
if __name__=="__main__":
    try:
        main()
    except (subprocess.CalledProcessError,OSError,ValueError,tarfile.TarError) as e:
        sys.exit("Profile unavailable. No automatic overwrite. "+str(e))
