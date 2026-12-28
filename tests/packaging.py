"""Run from the repository root with python -B tests/packaging.py."""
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
        assert "中文" in lite.read("references/studio.md").decode("utf-8")
        for name in lite.namelist():
            assert not name.endswith((".mjs", ".py", ".exe"))
            assert "scripts/" not in lite.read(name).decode("utf-8"), name
    with ZipFile(out / "personal-design-director.zip") as full:
        prefix = "personal-design-director/"
        assert full.read(prefix + "scripts/motion.mjs")
        for f in ("scripts/setup.py", "scripts/proof.py", "scripts/studio.py",
                  "references/studio.md", "agents/openai.yaml"):
            assert full.read(prefix + f) == (Path("skills") / prefix / f).read_text("utf8").encode()
        video = full.read(prefix + "references/video.md").decode("utf-8")
        assert "scripts/motion.mjs" in video and "OpenMotion 运行目录" in video
    sums = (out / "SHA256SUMS.txt").read_text("ascii").splitlines()
    assert len(sums) == 3
    for row in sums:
        digest, name = row.split("  ", 1)
        assert hashlib.sha256((out / name).read_bytes()).hexdigest() == digest

print("Both package layouts and OpenMotion instructions OK")
