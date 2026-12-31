# 个人设计总监 3.4 · Personal Design Director

**说不清想要什么风格？先让 AI 用同一份内容做两版，看过再选。**

个人设计总监是一套给 AI 智能体使用的设计工作流。先找出观众应该看懂什么，做出可比较的样稿，再把选中的创意带到 PPT、网页、Figma、海报或视频。核心流程无需额外软件。

[免安装试用](SESSION.md) · [下载安装包](https://github.com/zhongkangtiancai/personal-design-director/tree/main/downloads/v3.4.0) · [安装与配置](GUIDE.md) · [场景示例](EXAMPLES.md) · [智能体安装入口](AGENT_INSTALL.md)

> 精品模式。做一张「城市读书会」报名封面，按钮写「留一个座位」。一版让人想走进来，一版让人想开口聊。先给我看样稿。

![城市读书会同题双稿，左侧是暖光下为读者拉开的木椅，右侧是从蓝色书页中升起的两枚对话气泡](docs/book-club.webp)

| A · 留一把空椅子 | B · 让书页开口 |
|---|---|
| 用斜射的光把视线引到空座位。适合安静的小型沙龙，暗部细节需要用手机检查。 | 用对话气泡把「讨论」变成主角。适合社群招募，缩成小图仍醒目，但少了现场感。 |

**接下来你只需说**「选 A，椅子别动，标题小一点。再让我看看手机上按钮会不会被挡住。」

这是用图像生成工具制作的静态示例。能否生成图片、实现按钮或导出视频，取决于你使用的智能体和已连接工具。

## 3.4 · 改了两次，怎么还不对？

> 第二版从四分之一秒开始有点晕。先动镜头、转场还是声音？只帮我诊断。

给智能体两支匿名测试片。它比对相同区间的声音和 30 对相邻帧，发现旧版格纹大小不变，新版在 1.25 秒内放大约 14.6%。两版首条音轨的采样与起点一致。这次建议先关掉额外推近，保留剪辑和声音，再按原速看。原片保持不动。这个数值只描述测试画面，不能用作眩晕阈值。

| 你遇到的情况 | 3.4 怎么处理 |
|---|---|
| “再精致一点”说了几遍仍然没用 | 用 [Reframe 与 Sharpen](skills/personal-design-director/references/method.md) 区分问题，找到能验证的改法。可用时分别读取同级原技能，缺哪份就用相应的内置方法。 |
| 工具装了不少，不知道到底用上没有 | 先挑[能回答关键问题的工具](skills/personal-design-director/references/tools.md)试一份真实样本。可查本地案例封面、窄屏截图、成片异常、声音差异。打开输出后再决定。 |
| 第一版乍看不错，发出去才发现问题 | 精品保留候选稿，在权限允许时安排[独立审稿](skills/personal-design-director/references/review.md)，否则标明自审。修订后回到同一位置复查，再打开最终交付件。 |

[查看独立试用和可复现验证](tests/FIELD-3.4.md) · [查看 3.4.0 发行文件](https://github.com/zhongkangtiancai/personal-design-director/releases/tag/v3.4.0)

## 把这段话发给你的智能体

```text
请帮我安装并配置个人设计总监。
https://github.com/zhongkangtiancai/personal-design-director
先读 AGENT_INSTALL.md，根据你所在的平台完成安装和自检。
先用已有工具，缺什么按我的用途说明后再安装。
不能永久安装就启用会话版。最后告诉我哪些能力可用，带我试一次。
```

**给智能体** · 用户要求安装时，请读取 [AGENT_INSTALL.md 原文](https://raw.githubusercontent.com/zhongkangtiancai/personal-design-director/main/AGENT_INSTALL.md)，按权限执行并反馈结果。只浏览项目时无需安装。

## 3.3 · 同一个想法，放到不同媒介会怎样？

> 让孩子亲手发现，同样长的一根绳，能围出不同大小的面积。给我一种可以自己玩、也能在没有声音的屏幕上看懂的表达。

![周长始终为 12 个单位，5×1、4×2、3×3 三种围法的面积分别是 5、8、9 平方单位](docs/area.gif)

- **做讲义**　用同样大小的方格把三种围法并排，方便回看和核算。
- **做网页**　[保存交互示例](https://raw.githubusercontent.com/zhongkangtiancai/personal-design-director/main/docs/area.html)为 HTML 后在浏览器打开。可以用按钮或键盘切换，开启减少动态后直接看结果。
- **做短片**　用 Cinetic Studio 将同一几何关系渲染为 8 秒静音片段。画面始终保留一个角和周长，只让长宽变化。上图是缩小后的循环预览。

例子在文档目录中，安装包不带这些项目和配色。你可以用自己的业务内容，要求它做一份完全静态的报告，或把一个关键流程做成可操作的原型。

**3.3 还有哪些变化？**　[创意导演](skills/personal-design-director/references/direction.md)把表达方式提前到选稿阶段。[审稿方法](skills/personal-design-director/references/review.md)用真实内容检查信息、交互和体验。完整包支持离线查漏字、查过期表述，也可以固定字体与颜色单独比较动效。[查看八类试用和两次复测](tests/FIELD.md)

## 从一句话到一份能用的作品

```mermaid
flowchart TD
    A["目标、内容和交付边界"] --> B["Reframe 澄清要解决的问题<br/>Sharpen 找到风险和验证方法"]
    B --> C["创意导演 · 确定主角、证据和阅读顺序"]
    C -->|参考能帮助决策| D["OpenMotion 检索或自有素材<br/>观察后提炼一种可迁移的关系"]
    D --> E["在目标媒介先试最难的一处，检查实际输出"]
    C -->|已有方向或独立创作| E
    E -->|需要选稿| F["同题对照，按要求停在样稿"]
    F -->|用户选择后| G["锁定事实和识别，按媒介重排"]
    E -->|直接成稿| G
    G --> H["PPT 与平面<br/>证据和构图"]
    G --> I["网页与 Figma<br/>操作与结果"]
    G --> J["动效与视频<br/>Cinetic 试验与审片，选用合适渲染器"]
    H --> K["按媒介复核事实、表达与实际使用"]
    I --> K
    J --> K
    K -->|有问题| L["复现问题，修正后沿原路径复测"]
    L --> K
    K -->|达到目标| M["交付文件、验证范围和限制"]
```

**快速**适合小改，沿用已有风格。**专业**适合正式交付，先验证最容易出错的部分。**精品**适合重要项目，先诊断、试最难的一处，再审稿和复测。说「只点评」就不改稿，说「直接出成品」就不强制中途选稿。

## 团队里的角色如何分工

这些角色代表一个智能体切换的工作职责。工具列给出可选实现，安装核心技能无需同时配齐它们。

| 角色 | 要解决的问题 | 使用的方法或工具 | 你能看到的结果 |
|---|---|---|---|
| 设计总监 | 受众是谁，看到后要做什么？ | [Reframe 与 Sharpen 的设计应用](skills/personal-design-director/references/method.md) | 明确的设计目标和取舍依据 |
| 创意与叙事导演 | 观众最先看什么，凭什么相信？ | [视觉叙事](skills/personal-design-director/references/direction.md)、Cinetic 导演方法 | 同一信息用不同证据或顺序表达，决定是否值得运动 |
| 案例研究 | 参考中哪些细节真的有帮助？ | [OpenMotion 与分析方法](skills/personal-design-director/references/cases.md) | 观察过的区间、可用的机制、原创试验与限制 |
| 美术指导 | 为什么两版看起来还是一样？ | 构图草案、Frontend Design、图像生成 | 视觉焦点和阅读顺序都不同的样稿 |
| 信息设计师 | 图表能支持结论吗？ | 原始数据、演示工具、python-pptx | 先验证最难的内容页，再展开整套 |
| 视觉与品牌设计师 | 同一品牌换了媒介还认得出吗？ | 字体与色彩规则、UI/UX Pro Max、[Figma](skills/personal-design-director/references/figma.md) | 保持识别度的横版、竖版或可编辑稿 |
| 交互设计师 | 用户下一步能顺利完成吗？ | HTML/CSS、GSAP、Playwright、Figma 原型 | 可试用的关键路径和异常恢复 |
| 视频导演 | 什么时候让产品、实物、操作或图形带动叙事？ | [分镜与生产](skills/personal-design-director/references/video.md)、Cinetic、HyperFrames、Remotion | 一段能解释主题的关键镜头与可重建工程 |
| 动效导演 | 变化前后，观众还能跟住同一对象吗？ | [Cinetic Studio 动效试镜](skills/personal-design-director/references/studio.md)、中文字形与时间标记 | 同一句话的节奏对照与可复用参数 |
| 声音与剪辑 | 是音乐更好，还是仅仅更响？ | 配乐等响度对比、节奏分析、FFmpeg | 可选本地试听页、需复查的时间码 |
| 审稿人 | 交付前还有哪些问题？ | [分项审稿](skills/personal-design-director/references/review.md)、Impeccable、实际操作和回放 | 具体到页面、节点或时间码的修改和复测结果 |

## 先选一件你现在就想做的事

| 场景 | 可以直接发出的请求 |
|---|---|
| 汇报只有十分钟 | 把这份经营报告压成一条决策主线。先做最难解释的那张图，标明数据出处。 |
| 网页精致却不好用 | 用手机走一次预约流程，找出可能让人放弃的步骤。先只改最影响完成率的那一步。 |
| 产品即将发布 | 用同一套品牌语言做发布会封面、网页首屏和六秒试片。三处都要让人记住同一个卖点。 |
| 旧稿总改不到位 | 保留品牌色和原文。用同一页做两次对照，分别只改层级、只改间距，让我看出差别。 |

[查看 12 个完整任务示例，包括追问方式和验收标准](EXAMPLES.md)

## 需要装什么？

- **先体验** · 能聊天就能用 [会话版](SESSION.md) 讨论方向、诊断和分镜。无需 Python、Node 或 API Key。
- **长期使用** · 支持技能的客户端可以导入。WorkBuddy、Claude Code、Cursor 和 Codex 有常见目录方案。豆包工作及其他平台按实际导入能力选择，无法安装时用会话版。
- **制作文件** · 先用现有工具。可选安装助手分别提供 PPTX、浏览器测试、视频渲染、案例检索、动效审片五组依赖。[按目标查看安装与验收表](GUIDE.md)

纯聊天环境无法替你写入本机。Figma 需要单独授权，图片、配音等服务可能有费用。没有逐一实测所有客户端。只有实际渲染、操作或回放过的部分才应报告为已验证。

[3.4 升级记录](CHANGELOG.md) · [试用记录与局限](tests/FIELD-3.4.md) · [技能源码](skills/personal-design-director/SKILL.md) · [第三方工具和许可](NOTICE.md) · [MIT](LICENSE)
