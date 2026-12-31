# 安装与配置：先看你要交付什么

**只想试一次？** 把 [SESSION.md](SESSION.md) 的全文粘贴给智能体，再发一条 [示例需求](EXAMPLES.md)。不用安装软件，当前会话即可体验设计判断。能否实际出图和导出取决于宿主。

## 选择一种安装方式

| 当前条件 | 操作 | 如何判断成功 |
|---|---|---|
| 智能体能联网、写入你的实际设备 | 复制 [首页](README.md) 的安装请求，交给它执行 [安装指引](AGENT_INSTALL.md) | 它能报告真实路径、文件校验和仍需手动完成的操作 |
| 客户端可以读取技能文件夹 | [下载目录版](https://raw.githubusercontent.com/zhongkangtiancai/personal-design-director/main/downloads/v3.4.0/personal-design-director.zip)，解压至技能父目录 | 最终路径是 `skills/personal-design-director/SKILL.md`，只有一层同名目录 |
| 平台要求 ZIP 根目录直接放 SKILL.md | [导入纯文档版](https://raw.githubusercontent.com/zhongkangtiancai/personal-design-director/main/downloads/v3.4.0/skill-root.zip) | 平台识别技能。此包不含脚本，跳过安装脚本、案例抽帧脚本及 OpenMotion 桥接命令 |
| 只能聊天或远程沙盒不能写本机 | 使用会话版 | 本轮能按要求选稿，不承诺跨会话保留 |

WorkBuddy、Claude Code、Cursor、Codex 有[目录与命令对照表](AGENT_INSTALL.md)。豆包工作等产品请以当前版本开放的导入能力为准。下载文件可对照 [SHA256 清单](downloads/v3.4.0/SHA256SUMS.txt) 验证，Windows 使用 Get-FileHash，macOS 使用 shasum -a 256。

**安装后用一分钟试一下。** 刷新技能列表或新开对话。要求“用个人设计总监给城市读书会做两版封面构图，只谈方向”。期待看到不同的视觉焦点、取舍和推荐。如果只收到一串形容词，检查技能是否启用、路径是否多套一层，以及当前工作区是否能读取它。部分宿主可用 `$personal-design-director` 或 `/personal-design-director` 显式调用。文件校验成功与宿主加载成功要分别确认。

## 3.4 升级时需要装什么

创意导演、跨媒介叙事和分项审稿已包含在三个版本里，不必为此下载视频组件。已有旧版的用户先备份自己的偏好与技能。完整包保留 3.3.0、3.2.0 中兼容的工具目录，新版本缺少对应组合时优先复用旧目录。先检查实际路径与启动结果，再决定是否需下载。无需重装可正常使用的 Cinetic Studio。

如需离线检查指定用词或过期信息，完整包的[文案复核](skills/personal-design-director/references/review.md)只需 Python 3.9+ 标准库。让智能体根据已确认的事实建立本地清单，在源文件里检查，分开报告字面结果和人工复查事项。不把材料、实际清单或检查结果上传仓库。

### 怎样知道方法和工具真的用过

精品、同一处反复修改或观看不适会进入 [Reframe 和 Sharpen](skills/personal-design-director/references/method.md)。宿主允许时分别读取同级原技能，缺少的部分使用内置方法，不需另行下载。项目不分发原技能。判断有没有用上，看它是否找到了可区分的问题，验证了关键假设，再据此决定改什么。

| 想查的事 | 已有能力和结果 |
|---|---|
| 参考案例到底长什么样 | [本地封面对照](skills/personal-design-director/references/cases.md)用已有 OpenMotion 目录、Node 和 FFmpeg 生成联系表。封面不能证明动效或音乐。 |
| 视频可否完整播放、两版声音是否相同 | [成片检查](skills/personal-design-director/references/continuity.md)可以只用 Python、FFmpeg 和 FFprobe 做完整解码、规格与首条音轨比对。联合审片再用 Studio 的节奏、关键帧、对照和试听工具。 |
| 网页在窄屏哪里被截断 | [首屏抽查](skills/personal-design-director/references/runtime.md)复用 Studio 或已有的 Python Playwright 和 Chromium，生成截图与复查提示。远程站点和真实操作用浏览器另测。 |
| 审稿之后是否真的改好 | [复测方法](skills/personal-design-director/references/review.md)保留初稿，在同一位置复查并查看最终导出。自审和未参与制作的独立审查分开说明。 |

上表中的脚本仅在完整目录版提供。纯文档和会话版用宿主已有能力。用户只要文字方向或没有执行权限时，说清待验项即可。

## 按目标选择依赖

已有同等能力就直接复用。以下五个可选组合可独立安装。运行安装助手需要 Python 3.9+，其中 motion 需要 Python 3.12+，studio 需要 Python 3.11+。手动复制核心技能无需 Python。

| 我需要 | 先具备什么 | 可选组合与自动安装内容 | 还要验证什么 |
|---|---|---|---|
| 诊断、创意简报、审稿 | 能读文本的智能体；看截图还需视觉能力 | 无 | 能否访问实际材料 |
| 原创图片、摄影或插画样稿 | 图像生成工具或已有授权素材 | 无内置生图模型 | 文字准确性、授权和输出分辨率 |
| 生成可编辑 PPTX | Python、venv、pip 及可用二进制包 | office · python-pptx、Pillow | 用目标演示软件打开，核对字体和溢出 |
| 网页交互与浏览器自检 | Node.js 22.18+、npm | web · Playwright、Chromium、GSAP | 实测视口、焦点和关键路径；Linux 可能另需系统库 |
| 程序化视频渲染 | Node.js 22.18+、npm | video · Remotion、React、渲染浏览器 | 实际渲染、播放与 [许可](https://www.remotion.dev/docs/license) |
| 参考检索与工程交换 | Python 3.12+、Node.js 22.18+、npm | motion · OpenMotion 0.2.1 本地目录与工程桥接 | 抽帧另需 FFmpeg，媒体参数检查另需 FFprobe；在线预览可能失效 |
| 参考运动分析、图形试验、Canvas 导出、中文动效字、配乐比较与审片 | Python 3.11+（推荐 3.12）、venv、pip、FFmpeg 含 libx264 与 ebur128、FFprobe、字体 | studio · 固定 Cinetic Studio 3.1.0、Python 隔离依赖与 Playwright Chromium | 用授权中文字体跑 4 秒试镜，再验证实际音源和目标播放器 |
| Figma 云端协作 | 宿主提供连接、用户授权、目标文件权限 | 由用户接入，未捆绑 | 单独验证读取与写入，桌面端安装不能证明已连接 |

**studio、video 和 motion 可以分开用。** 动效试镜或剪辑诊断可单独选 studio。 想把数据做成短片，先看 video；想研究案例，先看 motion。HyperFrames、其他设计技能、桌面软件、模型、音乐与账号不会随核心技能自动安装。

## 如何按需安装

以下命令只针对完整包。先进入含 SKILL.md 和 scripts 的技能目录。Windows 可用 py -3，macOS 或 Linux 可用 python3 替代 python。

先检查可用工具和安装计划。这两条命令不会下载依赖。

```sh
python -B scripts/setup.py doctor
python -B scripts/setup.py install office
```

确认下载来源、磁盘空间和安装范围后，再执行安装和检查。把两处 office 换为 web、video、motion 或 studio 即可选择对应组合。

```sh
python -B scripts/setup.py install office --yes
python -B scripts/setup.py check office
```

- **写到哪里**　全新组合位于 `~/.personal-design-director/3.4.0/` 下的同名目录。仅在新目录缺失时，逐组先查 `3.3.0/`，再查 `3.2.0/`。运行 doctor 显示实际路径，目录存在仍需进一步检查。office 和 studio 分别使用独立 Python 环境，其他组合使用各自的 node_modules。安装会按需访问 GitHub、PyPI、npm 或浏览器分发服务，浏览器及包管理器还可能写入用户缓存。
- **如何调用**　[运行环境说明](skills/personal-design-director/references/runtime.md) 列出了 Python、CLI 和 OpenMotion 路径。组合在独立目录，不会自动成为其他项目的全局依赖。
- **检查到哪一步**　doctor 查看命令和目录。check 分别验证 PPT 对象创建、浏览器启动、视频模块加载或案例目录统计。仍需用真实文件验证交付效果。
- **失败怎么办**　先看版本、网络、写入权限和磁盘。已有组合目录时助手只检查，不覆盖。中断后先备份并移开不完整目录再重试。不要关闭 TLS 校验或绕过企业策略。

## 选择 Studio 后怎样验证

在完整技能目录执行以下步骤。只想预览时停在第一行。获得安装许可后再运行后两行。

```sh
python -B scripts/setup.py install studio
python -B scripts/setup.py install studio --yes
python -B scripts/setup.py check studio
```

安装助手核对 [Cinetic Studio 3.1.0](https://github.com/Leonxlnx/cinetic/releases/tag/v3.1.0) 的官方压缩包 SHA-256，用独立环境安装指定版本的 NumPy、SciPy、Skia、HarfBuzz、OpenCV 和 Playwright。优先复用匹配的 Chromium。无需 API 密钥或 Node.js。手动配置过其他环境的用户可先尝试宿主工具。没有兼容二进制包或系统依赖时，其他工作流仍可使用。

以下命令定位工具并生成无声 MP4。将字体示例替换成实际的中文 TTF 或 OTF 路径，输出选一个新的项目目录。正常结果为 4 秒、120 帧，同时写入 timing.json 和 cues.json。工具会实际解码检查。手动回放确认文字没有缺字、碰撞或跳动。

```sh
python -B scripts/studio.py paths
python -B scripts/studio.py proof --font "FONT.otf" --text "让|想法|动起来" --style lift --times 0.2 0.8 1.4 --out test-shot
```

从 3.3 起单行试镜需要明确填写 --text。动作不再携带配色，预设为中性、直接显现。按项目指定字体、画幅、配色、文字强调和动作。若需复刻 3.2 的具体样片，在旧环境保留原脚本和参数。旧版的默认效果可能与 3.3 不同。

[更多动效、音乐和成片检查示例](skills/personal-design-director/references/studio.md)。试镜不附字体或音乐。纯文档版使用已有工具或输出时间表，无需安装上述依赖。

## 更新与移除

从旧版本升级时先检查 [新版本变更](CHANGELOG.md) 和权限需求。独立运行环境保留原状。安装器检测到不同内容时会停下，不会替你覆盖偏好。备份旧技能与独立偏好，再用宿主技能管理器更新；手动安装请先将旧目录移出扫描区，验证新版后再决定是否保留旧版。卸载时仅移除该技能或使用宿主卸载入口。可选组合和独立账号连接不会随技能移除，确认无其他项目使用后再按需移除或断开授权。

## 验证范围

参见[3.4 试用与验证记录](tests/FIELD-3.4.md)。发行前在独立临时目录验证离线复制、重复运行、冲突保护、文件完整性和诊断入口。具体客户端加载、不同平台权限、全部可选组合的全新联网安装及商用许可均需接收方按环境核对。
