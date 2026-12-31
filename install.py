"""Offline, no-overwrite Agent Skills installer. Python 3.9+."""
import argparse
import hashlib
import shutil
import sys
from pathlib import Path

NAME = "personal-design-director"
SRC = Path(__file__).resolve().parent / "skills" / NAME
ROOTS = {"workbuddy": ".workbuddy/skills", "codex": ".agents/skills", "cursor": ".cursor/skills",
         "claude": ".claude/skills", "agents": ".agents/skills"}

def inventory(root):
    result = {}
    for p in sorted(root.rglob("*")):
        if p.is_symlink() or getattr(p, "is_junction", lambda: False)():
            raise ValueError("Unexpected link: " + p.name)
        if p.is_file() and "__pycache__" not in p.parts:
            result[p.relative_to(root)] = hashlib.sha256(p.read_bytes()).hexdigest()
    return result

def main():
    cli = argparse.ArgumentParser(description=__doc__)
    dest = cli.add_mutually_exclusive_group(required=True)
    dest.add_argument("--host", choices=ROOTS)
    dest.add_argument("--skills-dir", type=Path, help="Parent skills directory")
    cli.add_argument("--dry-run", action="store_true")
    cli.add_argument("--verify", action="store_true")
    args = cli.parse_args()
    parent = args.skills_dir.expanduser() if args.skills_dir else Path.home() / ROOTS[args.host]
    target = parent.resolve() / NAME
    manifest = inventory(SRC)
    for rel in ["SKILL.md", "references/runtime.md", "references/studio.md",
                "references/direction.md", "references/review.md", "references/method.md",
                "references/tools.md", "references/continuity.md", "scripts/screen.py",
                "scripts/check_copy.py", "scripts/viewport.py", "scripts/profiles.py",
                "scripts/setup.py", "scripts/studio.py", "scripts/proof.py"]:
        if Path(rel) not in manifest:
            raise ValueError("Incomplete source: " + rel)
    print("Target:", target)
    if target.is_symlink() or getattr(target, "is_junction", lambda: False)():
        raise ValueError("Refusing a linked destination")
    if target.exists():
        if not target.is_dir() or inventory(target) != manifest:
            raise ValueError("Different installation found. Preserve it; review differences before upgrading.")
        print("VERIFIED: identical installation.")
    elif args.verify:
        raise ValueError("Not installed here.")
    elif args.dry_run:
        print("PLAN: new offline install,", len(manifest), "files. No changes.")
        return
    else:
        target.mkdir(parents=True, exist_ok=False)
        for rel in manifest:
            dst = target / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            with (SRC / rel).open("rb") as inp, dst.open("xb") as out:
                shutil.copyfileobj(inp, out)
        if inventory(target) != manifest:
            raise ValueError("Incomplete copy, inspect the target.")
        print("VERIFIED:", len(manifest), "files.")
    print("Reload skills or start a new chat. Try: personal-design-director / compare two cover concepts.")
    print("Optional check: python -B", repr(str(target / "scripts/setup.py")), "doctor")

if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as e:
        sys.exit(str(e))
