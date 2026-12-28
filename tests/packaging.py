"""Run from the repository root with python -B tests/packaging.py."""
import subprocess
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
        # Omitting the bridge instructions entirely is also safe.
        if "scripts/motion.mjs" in video:
            before = video.split("scripts/motion.mjs", 1)[0]
            assert "纯文档版" in before and "跳过桥接" in before, "Missing lite fallback before bridge"
            assert "分镜" in before and "验收清单" in before
    with ZipFile(out / "personal-design-director.zip") as full:
        prefix = "personal-design-director/"
        assert full.read(prefix + "scripts/motion.mjs")
        video = full.read(prefix + "references/video.md").decode("utf-8")
        assert "scripts/motion.mjs" in video and "OpenMotion 运行目录" in video

print("Both package layouts and OpenMotion instructions OK")
