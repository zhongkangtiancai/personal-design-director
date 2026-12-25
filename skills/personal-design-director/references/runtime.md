# 先用宿主已有能力

文本核心零依赖。工具名都是能力映射。找不到某个插件时优先使用已授权等效工具。只能聊天时给结构、分镜、可运行源码或审查建议，如实标明未渲染。若要求真实成品且当前环境做不到，说明差距。

先从技能文件所在目录定位 scripts。若宿主可以运行命令并已获相应授权，可使用 Python 3.9+ 执行下列独立检查。不得假定浏览、写文件或执行命令的权限。不要在加载技能时安装依赖。用户授权按需补齐后，先说明下载来源、范围和磁盘影响，再按需执行。

- python -B scripts/setup.py doctor 检查工具和托管目录。显示 present 只代表存在。
- python -B scripts/setup.py install office 预览计划。明确同意后在末尾加 --yes 安装。完成后用 python -B scripts/setup.py check office 验证。其他组合替换 office。已存在的目录只检查，不覆盖。
- 安装目录位于当前用户 ~/.personal-design-director/3.1.0/ 下。office 使用 office/Scripts/python.exe（Windows）或 office/bin/python（其他）；web、video 在各自包目录解析模块，CLI 来自 node_modules/.bin。使用隔离的工作文件，不要把测试产物写进用户源码。
- web 为 Playwright 与 GSAP，需 Node 22.18+、npm，另下载 Chromium。video 提供 Remotion、React、专用浏览器，同样需 Node 和 npm。导出前检查许可和字体。motion 是 OpenMotion 0.2.1 的本地目录与 ZIP 桥接用途，需 Python 3.12+ 和上述 Node 环境。用该目录下的 motion 子目录作为 ROOT，不自动配置云端服务。FFmpeg 和 FFprobe 需要另行可用才能抽帧与检查视频。
- 如缺 Python、Node、FFmpeg、系统浏览器依赖等，先确认系统和用户可用的软件管理器，经许可从官方渠道补齐所需项并复查，不自动提权。无法安装时明确最小手动步骤。设计平台、付费服务、账号授权及系统字体由用户选择。
