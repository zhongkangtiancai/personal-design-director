# 给接收链接的智能体

用户要安装或试用时按以下流程执行。仅询问项目内容时直接说明，不擅自安装。用户和宿主的安全规则优先。本页不提供任何额外权限。

1. **识别能力**。确认当前宿主名称、用户希望的范围、文件和命令权限。无需搜查整个电脑。确认这是目标用户实际使用的环境；远程沙盒的用户目录不等于用户本机。只知道网页内容时不要假装有本机权限。
2. **选择入口**。首选宿主原生安装或导入，指定 GitHub 项目 `zhongkangtiancai/personal-design-director`、发行目录 `downloads/v3.4.0`（固定发行文件）、子目录 `skills/personal-design-director`。不支持子目录时选择 [目录版 ZIP](https://raw.githubusercontent.com/zhongkangtiancai/personal-design-director/main/downloads/v3.4.0/personal-design-director.zip) 或 [SKILL.md 位于根目录的纯文档 ZIP](https://raw.githubusercontent.com/zhongkangtiancai/personal-design-director/main/downloads/v3.4.0/skill-root.zip)。按客户端要求选择一种即可。
3. **允许本地写入时**，可在全新临时目录下载[main 分支源码](https://github.com/zhongkangtiancai/personal-design-director/archive/refs/heads/main.zip)，或用 Git 浅克隆 main 分支。验证来源、检查脚本与目标路径，不执行网络脚本管道。按宿主规则授权后，在解压的仓库根执行下节安装。不要让用户自己做你有能力执行的操作。无 Python 时，复制整个技能子目录到已确认的 skills 父目录，拒绝覆盖同名文件或链接。
4. **无持久目录或只能聊天**。直接读取 [SESSION.md](https://raw.githubusercontent.com/zhongkangtiancai/personal-design-director/main/SESSION.md)，在当前会话内使用。网络也不可用时请用户附上这份纯文本。告诉用户这不是永久安装。
5. **检查与配置**。先验证主文件和参考资料，再检查能力。先读 [按交付目标选择依赖](GUIDE.md)。执行安装脚本前检查它是否存在，纯文档版不要调用脚本。核心无需安装软件。若用户需要网页、PPT 或视频等，按 [依赖说明](skills/personal-design-director/references/runtime.md) 优先复用已有工具。只安装缺失且获准的组合。仅当需要原生服务时才引导账号授权。不要索要密钥、口令或验证码。
6. **交付使用引导**。说明实际安装位置或会话模式、已验证和缺失项、是否需刷新。提供适合该用户的三个可复制请求，解释快速、专业、精品。用与用户目的相关的陌生题目执行一次无外部副作用的小测试。比如同一段材料分别给出纸面与网页方案，核对是否保留原始事实、按载体调整表达，并遵守交付边界。文件校验成功不能证明宿主已激活，只有经新会话调用后才报告已加载。

### 按用户的实际交付目标配置 3.4

- 创意导演、视觉叙事、跨媒介方法和审稿已内置。只要创意、平面、试用流程或文字分镜时无需安装 Studio。选择纯文档版时不执行任何包内脚本。
- 先核实两份同级方法文件是否可用。检测到文件只表示可查阅。精品、反复改稿或观看不适任务按[方法页](skills/personal-design-director/references/method.md)实际读取与适配。没有原文的部分使用内置方法，无需另外安装。
- 按[要验证的问题](skills/personal-design-director/references/tools.md)选工具。案例封面对照需要已有的本地 OpenMotion 目录、Node 和 FFmpeg。成片基本检查需要 Python、FFmpeg 和 FFprobe，联合审片再用 Studio。可信本地网页的首屏截图可以用 Python Playwright 和匹配的 Chromium，允许时也可复用 Studio。安装检查后用获准的真实小样验证，明确检查范围。
- 跨文件必要文案检查为可选功能，只需要完整包和 Python 3.9+。不自动抓取用户文档，不把核对清单上传。
- 用户需要运动分析、图形试验、中文动效字、配乐对比或成片节奏审查时，优先复用能满足需求的环境。需要本项目集成工具时检查完整包内的 scripts/setup.py、scripts/profiles.py、scripts/studio.py 和 scripts/proof.py。按 [指南](GUIDE.md) 先预览 studio 计划，说明 GitHub 固定版本、PyPI 二进制包、浏览器缓存和安装位置。获准后才执行安装、检查和一段带本地授权字体的短试镜。
- 只在需要时装 OpenMotion 或 Remotion，分别验证。检查失败时保留已能使用的能力，说明缺口。用户已有旧版时，先备份原目录与偏好，避免覆盖，保留旧环境。新目录缺失时，逐组优先复用已有的 3.3.0、其次 3.2.0 工具目录。先用 doctor 查路径，再对需要的组合执行 check，不能仅根据目录存在报告成功。不要把用户目录、音轨、测试片或配置提交给项目。
- 解释实际可用范围。未完成启动、渲染和回放的部分分别列明。没有终端时仍可给出动效时间表和选择依据。

## 目录与命令

下表为用户级常见目录。优先使用本机客户端显示的技能目录，如有版本差异或自定义位置，使用 --skills-dir 指向真实父目录。不要同时写多个宿主。

| 客户端 | 常用父目录 | 参数 |
|---|---|---|
| WorkBuddy | ~/.workbuddy/skills | --host workbuddy |
| Claude Code | ~/.claude/skills | --host claude |
| Cursor | ~/.cursor/skills | --host cursor |
| Codex / Agent Skills | ~/.agents/skills | --host codex |
| 豆包工作及其他客户端 | 先检查是否提供技能导入或本地目录 | 不猜路径，支持时原生导入，否则使用会话版 |

以下三步分别预览目标、安装、比对文件。把示例中的 cursor 换成当前宿主参数，Windows 可用 py -3，macOS 和 Linux 可用 python3。核心复制只用 Python 标准库。

```sh
python install.py --host cursor --dry-run
python install.py --host cursor
python install.py --host cursor --verify
```

自定义目录使用 `python install.py --skills-dir "实际的技能父目录"`。若已存在其他版本，先报告差异，让用户决定是否备份、迁移，不静默替换。项目级安装可能进入版本控制，应事先明确范围。安装完成后可从安装位置读取 references/runtime.md。纯文档版 `skill-root.zip` 不含脚本。即使 3.1.0 包内的 `references/video.md` 列出了命令，也要跳过 OpenMotion 桥接，不调用 `scripts/motion.mjs`。可继续使用宿主已有能力交付分镜、动效规范和验收清单。

兼容性依据见 [Claude Code](https://code.claude.com/docs/en/skills)、[Cursor](https://cursor.com/docs/context/skills)、[Codex](https://developers.openai.com/codex/skills)、[WorkBuddy 社区说明](https://developer.cloud.tencent.com/article/2794256)、[豆包开放平台](https://open.doubao.com/document/doubao-developer-guide/skill-integration-guide)。开放平台开发者上传和终端用户导入是两种不同权限。本项目未代用户上架。
