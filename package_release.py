"""Build a fresh full and script-free edition from a clean, reviewed release tree."""
from pathlib import Path
import hashlib
import sys
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parent
SKILL = ROOT / "skills" / "personal-design-director"
REFERENCES = ("cases", "continuity", "direction", "figma", "method", "preferences", "review",
              "runtime", "studio", "tools", "video", "visual")
SCRIPTS = ("cases.mjs", "motion.mjs", "proof.py", "setup.py", "studio.py", "profiles.py", "check_copy.py", "screen.py", "viewport.py")
LEGAL = ("LICENSE", "NOTICE.md")


def lite_text(path, text):
    if path == "references/runtime.md":
        return ("# 纯文档模式\n\n本包没有可执行脚本。使用宿主已经提供且获准的工具。"
                "缺少能力时说明范围，用方向、分镜、规范或复核建议继续。\n")
    if path == "references/cases.md":
        head, rest = text.split("## 运行环境\n")
        marker = "## 观察 → 提炼 → 试验\n"
        text = head + marker + rest.split(marker)[1]
    if path == "references/video.md":
        text, _ = text.split("**目录版或源码版**")
    if path in ("references/studio.md", "references/review.md", "references/continuity.md"):
        text, _ = text.split("## 本地工具（完整包）")
    if "scripts/" in text or "scripts\\" in text:
        raise ValueError("Script reference in documentation edition: " + path)
    return text.rstrip() + "\n"


def members(lite):
    paths = ["SKILL.md", *("references/" + n + ".md" for n in REFERENCES)]
    if not lite:
        paths.extend(["agents/openai.yaml", *("scripts/" + n for n in SCRIPTS)])
    for path in paths + list(LEGAL):
        root = ROOT if path in LEGAL else SKILL
        file = root / path
        if file.is_symlink() or file.resolve() != root.resolve() / path:
            raise ValueError("Linked release input: " + path)
        text = file.read_text("utf-8")
        yield path, (lite_text(path, text) if lite else text).encode("utf-8")


def write_zip(dest, lite):
    prefix = "" if lite else SKILL.name + "/"
    with ZipFile(dest, "x") as archive:
        for name, data in members(lite):
            info = ZipInfo(prefix + name, date_time=(2026, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data, compress_type=ZIP_DEFLATED)
    with ZipFile(dest) as archive:
        assert archive.testzip() is None and prefix + "SKILL.md" in archive.namelist()


def main(out):
    out.mkdir(parents=True, exist_ok=False)
    write_zip(out / "personal-design-director.zip", False)
    write_zip(out / "skill-root.zip", True)
    (out / "SESSION.md").write_bytes((ROOT / "SESSION.md").read_text("utf-8").encode())
    lines = [hashlib.sha256(p.read_bytes()).hexdigest() + "  " + p.name + "\n"
             for p in sorted(out.iterdir())]
    (out / "SHA256SUMS.txt").write_bytes("".join(lines).encode("ascii"))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
