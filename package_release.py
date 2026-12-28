"""Build fresh release files into a new directory. Run from repository root."""
import hashlib
from pathlib import Path
import zipfile
import sys

out=Path(sys.argv[1])
out.mkdir(parents=True,exist_ok=False)
root=Path("skills/personal-design-director")
def write_member(z, name, data):
    # Do not bake packaging time, platform attributes or local paths into the ZIP.
    info = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))
    info.create_system = 3
    info.external_attr = 0o100644 << 16
    z.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED)

for name,lite in [("personal-design-director.zip",False),("skill-root.zip",True)]:
    paths=[root/"SKILL.md",*sorted((root/"references").glob("*.md"))]
    if not lite:
        paths.extend([root/"agents/openai.yaml",root/"scripts/setup.py",root/"scripts/motion.mjs",
                      root/"scripts/cases.mjs",root/"scripts/studio.py",root/"scripts/proof.py"])
    prefix="" if lite else root.name+"/"
    with zipfile.ZipFile(out/name,"x",zipfile.ZIP_DEFLATED) as z:
        for p in paths:
            data=p.read_text("utf8")
            if lite and p.name=="runtime.md":
                data="# 纯文档模式\n本包没有可执行脚本。只用宿主已有的工具，忽略其他文档的本地脚本步骤。缺少能力时说明限制。"
            if lite and p.name=="cases.md":
                data=data.split("## 运行环境")[0]+"## 观察与迁移\n"+data.split("## 观察 → 提炼 → 试验")[-1]
            if lite and p.name=="video.md":
                data=data.split("**目录版或源码版**")[0].rstrip()+"\n"
            if lite and p.name=="studio.md":
                data=data.split("## 本地工具（完整包）")[0].rstrip()+"\n\n纯文档版跳过本地脚本，按宿主能力交付。\n"
            if lite and "scripts/" in data:
                raise ValueError(f"Script reference in docs-only build: {p}")
            write_member(z,prefix+p.relative_to(root).as_posix(),data)
        for legal in ("LICENSE","NOTICE.md"):
            write_member(z,prefix+legal,Path(legal).read_text("utf8"))
    with zipfile.ZipFile(out/name) as z:
        assert z.testzip() is None and prefix+"SKILL.md" in z.namelist()
        if lite: assert not any(p.startswith("scripts/") for p in z.namelist())
(out/"SESSION.md").write_bytes(Path("SESSION.md").read_bytes())
(out/"SHA256SUMS.txt").write_text("".join(hashlib.sha256(p.read_bytes()).hexdigest()+"  "+p.name+"\n" for p in sorted(out.iterdir())),encoding="ascii")

