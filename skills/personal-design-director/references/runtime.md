# 先用宿主已有能力

核心创意、叙事与审稿仅需可读文字的智能体。工具名都是能力映射。找不到某个插件时优先使用已授权等效工具。只能聊天时给结构、分镜、可运行源码或审查建议，如实标明未渲染。若要求真实成品且当前环境做不到，说明差距。

先从技能文件所在目录定位 scripts。若宿主可以运行命令并已获相应授权，可使用 Python 3.9+ 执行下列独立检查。不得假定浏览、写文件或执行命令的权限。不要在加载技能时安装依赖。用户授权按需补齐后，先说明下载来源、范围和磁盘影响，再按需执行。

- python -B scripts/setup.py doctor 检查工具和托管目录。显示 present 只代表存在。先核对当前技能根目录和定位结果。候选功能还要用任务样本实际测试。
- python -B scripts/setup.py install office 预览计划。明确同意后在末尾加 --yes 安装。完成后用 python -B scripts/setup.py check office 验证。其他组合替换 office。已存在的目录只检查，不覆盖。
- 新环境位于当前用户 ~/.personal-design-director/3.4.0/ 下。每个组独立查找，已有 3.4.0 时优先，仅缺少对应目录时按 3.3.0、3.2.0 的顺序复用兼容的同名目录。doctor 会显示实际位置，检查通过再使用。已有目录只检查不覆盖，检查失败时保留现场，不自动切换或重装。office 使用 office/Scripts/python.exe（Windows）或 office/bin/python（其他）；web、video 在各自包目录解析模块，CLI 来自 node_modules/.bin。使用隔离的工作文件，不要把测试产物写进用户源码。
- web 为 Playwright 与 GSAP，需 Node 22.18+、npm，另下载 Chromium。video 提供 Remotion、React、专用浏览器，同样需 Node 和 npm。导出前检查许可和字体。motion 是 OpenMotion 0.2.1 的本地目录与 ZIP 桥接用途，需 Python 3.12+ 和上述 Node 环境。用该目录下的 motion 子目录作为 ROOT，不自动配置云端服务。FFmpeg 和 FFprobe 需要另行可用才能抽帧与检查视频。
- 如缺 Python、Node、FFmpeg、系统浏览器依赖等，先确认系统和用户可用的软件管理器，经许可从官方渠道补齐所需项并复查，不自动提权。无法安装时明确最小手动步骤。设计平台、付费服务、账号授权及系统字体由用户选择。

## Studio 独立组合

完整目录且获准执行时才使用可选工具。用户只要方案、分镜、设计审稿时无需配置 Studio。跨媒介字面检查使用 Python 3.9+ 标准库即可。个人设计总监 3.4.0 的 studio 组合独立于 motion、web、video、office。技能目录版本与 Cinetic Studio 自身的 3.1.0 版本分开。已有兼容环境不删除、不搬迁，按上面的顺序定位并验证。需要 Python 3.11+（建议 3.12）、venv、pip、FFmpeg（libx264 与 ebur128）、FFprobe、可用的本地字体，以及平台支持的二进制包和 Chromium。无 Node 要求。

先用 `python -B scripts/setup.py install studio` 查看计划，授权后追加 `--yes`。从 GitHub 官方 Release 获取 Cinetic Studio 3.1.0，校验固定 SHA-256 并保留许可。全新安装仅在 ~/.personal-design-director/3.4.0/studio/env 安装 NumPy、SciPy、Skia、HarfBuzz、OpenCV、Playwright 等 Python 依赖。优先复用匹配的浏览器，必要时由 Playwright 下载 Chromium headless shell 至用户缓存，不更改系统设置。安装或启动失败时保留记录，检查权限、网络和缓存，不覆盖现有目录。

`python -B scripts/setup.py check studio` 验证包内容、模块、版本、FFmpeg 及浏览器启动。再按 [动效导演与审片](studio.md) 用授权字体执行实际试镜。安装失败时其他配置仍可单独使用。不要把用户的音频、字体、样片或运行环境打入公开包。

## 已有环境能直接做什么

- 只用 Python 可做[字面核对](review.md)。已具备 FFmpeg 与 FFprobe 时，可做[成片严格解码](continuity.md)。本地案例目录与 Node、FFmpeg 可做[封面对照](cases.md)。
- 复用 Studio 时，用 [proof](studio.md) 试文字、[screen](continuity.md) 做联合审片。已有 Python Playwright 和匹配浏览器也能单独检查[静态网页](#本地网页的首屏抽查)。浏览器进程、临时目录或工作区访问失败时先检查运行权限和输出位置。只在已获准的范围内重试，不通过更换工具绕过权限。

## 本地网页的首屏抽查

仅处理自己制作或已确认可信的静态 HTML，脚本仍会在浏览器中运行。不要对未知文件使用。默认只给浏览器提供该 HTML，逐一指定同目录及子目录内允许的相对资源，用正斜杠。以隔离、离线的 Chromium 会话在 360、768 和 1440 CSS 像素宽截图。无真实浏览器个人资料，不点击、不提交。使用新建的私有输出目录，截图可能包含页面正文。

~~~sh
python -B scripts/studio.py viewport page.html --asset styles/site.css --asset cover.jpg --out first-look
python -B scripts/viewport.py page.html --widths 320 1024 --height 800 --reduced-motion --out reduced
~~~

后者直接使用当前 Python 的 Playwright。按输入补齐资源。打开各尺寸 PNG 与 `result.json`，核对横向溢出、可能被裁的文字、失效图片和脚本错误。受限资源与刻意截断都可能需要人工确认。返回 0 表示未触发所选规则，1 表示需要复查，2 表示无法完成检查。只检查首屏，不能据此认定全文可读、依赖完整或通过真机与交互测试。须验证功能时另用运行中的应用走通关键操作。
