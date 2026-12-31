"""Run from repository root: python -B tests/smoke.py"""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

skill=Path("skills/personal-design-director")
def run(*args,ok=True):
    p=subprocess.run([sys.executable,"-B","-X","utf8",*args],capture_output=True)
    assert (p.returncode==0)==ok, (args,p.stderr)
    return p.stdout

with tempfile.TemporaryDirectory(dir=".") as folder:
    root=Path(folder)/"test skills"
    cmd=("install.py","--skills-dir",str(root))
    run(*cmd,"--dry-run")
    assert not root.exists()
    run(*cmd,"--verify",ok=False)
    run(*cmd)
    run(*cmd)
    run(*cmd,"--verify")
    target=root/skill.name
    setup=str(target/"scripts/setup.py")
    plain=run(setup,"doctor")
    assert all((name + " use built-in method").encode() in plain for name in ("reframe","sharpen"))
    for name in ("reframe","sharpen"):
        (root/name).mkdir()
        (root/name/"SKILL.md").write_text("Private test description",encoding="utf8")
        info=run(setup,"doctor")
        assert (name+" sibling file found").encode() in info and b"Private test" not in info
        if name=="reframe":
            assert b"sharpen use built-in method" in info
    for profile in ["office","web","video","motion","studio"]:
        assert b"PLAN ONLY" in run(setup,"install",profile)
    f=target/"SKILL.md"
    f.write_text("custom",encoding="utf8")
    run(*cmd,ok=False)
    assert f.read_text()=="custom"
for p in [*Path(".").glob("*.md"),*skill.rglob("*.md"),Path("tests/FIELD-3.4.md")]:
    for link in re.findall(r"\]\(([^)]+)\)",p.read_text("utf8")):
        if not link.startswith(("https://","#")):
            assert (p.parent/link).is_file(), (p,link)
print("Offline install, verify, idempotency, conflict protection, doctor, plans and links OK")
