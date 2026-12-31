"""Run from the repository root with python -B tests/packaging.py."""
import re
import subprocess
import hashlib
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile


with TemporaryDirectory(dir=".") as tmp:
    out = Path(tmp) / "dist"
    subprocess.run([sys.executable, "-B", "package_release.py", str(out)], check=True)
    with ZipFile(out / "skill-root.zip") as lite:
        assert "SKILL.md" in lite.namelist()
        assert not any(name.startswith("scripts/") for name in lite.namelist())
        video = lite.read("references/video.md").decode("utf-8")
        assert "纯文档版" in video and "跳过桥接" in video
        assert "分镜" in video and "验收清单" in video
        assert {"references/direction.md", "references/review.md", "references/method.md",
                "references/tools.md", "references/continuity.md"} <= set(lite.namelist())
        entry = lite.read("SKILL.md").decode()
        for method in ["Reframe", "Sharpen", "references/method.md", "references/tools.md",
                       "references/review.md", "references/continuity.md"]:
            assert method in entry, method
        assert "本地工具（完整包）" not in lite.read("references/continuity.md").decode()
        assert "中文" in lite.read("references/studio.md").decode("utf-8")
        for name in lite.namelist():
            if name.endswith(".md"):
                for ref in re.findall(r"\]\(([^)]+)\)", lite.read(name).decode("utf-8")):
                    if not ref.startswith(("https://", "#")):
                        assert Path(name).parent.joinpath(ref).as_posix() in lite.namelist(), (name, ref)
            assert not name.endswith((".mjs", ".py", ".exe"))
            assert "scripts/" not in lite.read(name).decode("utf-8"), name
    with ZipFile(out / "personal-design-director.zip") as full:
        prefix = "personal-design-director/"
        assert full.testzip() is None
        observed = {n[len(prefix):] for n in full.namelist()}
        expected = {p.relative_to(Path("skills") / prefix).as_posix()
                    for p in (Path("skills") / prefix).rglob("*")
                    if p.is_file() and "__pycache__" not in p.parts}
        assert observed == expected | {"NOTICE.md", "LICENSE"}, (observed ^ expected)
        assert all(n.startswith(prefix) and ".." not in n.split("/") for n in full.namelist())
        assert full.read(prefix + "scripts/motion.mjs")
        for f in ("scripts/setup.py", "scripts/proof.py", "scripts/studio.py", "scripts/profiles.py",
                  "scripts/check_copy.py", "scripts/screen.py", "scripts/viewport.py", "scripts/cases.mjs",
                  "references/review.md", "references/direction.md", "references/tools.md",
                  "references/continuity.md", "references/method.md",
                  "references/studio.md", "agents/openai.yaml"):
            assert full.read(prefix + f) == (Path("skills") / prefix / f).read_text("utf8").encode()
        video = full.read(prefix + "references/video.md").decode("utf-8")
        assert "scripts/motion.mjs" in video and "OpenMotion 运行目录" in video
    assert (out / "SESSION.md").read_bytes() == Path("SESSION.md").read_text("utf-8").encode()
    session = (out / "SESSION.md").read_text("utf8")
    assert "scripts/" not in session
    assert all(word in session for word in ("Reframe", "Sharpen", "自审", "内置", "复测"))
    sums = (out / "SHA256SUMS.txt").read_text("ascii").splitlines()
    assert len(sums) == 3
    for row in sums:
        digest, name = row.split("  ", 1)
        assert hashlib.sha256((out / name).read_bytes()).hexdigest() == digest

print("Both package layouts and OpenMotion instructions OK")
