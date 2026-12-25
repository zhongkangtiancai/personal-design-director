# 从第一次使用到稳定复用

## 安装与验证

把首页的安装请求交给自己的智能体。智能体能写本机目录时，按 [安装说明](AGENT_INSTALL.md) 完成。需要手工导入时从 [v3.1.0](https://github.com/zhongkangtiancai/personal-design-director/tree/main/downloads/v3.1.0) 选包。

- personal-design-director.zip 含同名顶层文件夹，解压到技能父目录，最后应为 skills/personal-design-director/SKILL.md，避免多套一层。含脚本。
- skill-root.zip 是纯文档兼容版，SKILL.md 直接在根目录。适合平台导入或不允许脚本的环境，无法本地自动装依赖或抽帧。
- SESSION.md 可直接粘贴到对话，适合临时试用。
- SHA256SUMS.txt 可用于核对上面三个文件，Windows 使用 Get-FileHash，macOS 使用 shasum -a 256。

重载技能或新建对话。说“使用个人设计总监，先介绍你能实际调用的工具”。若无法识别，检查目录层级、当前用户、工作区和开关。支持显式调用的宿主可用 `$personal-design-director` 或 `/personal-design-director`。不同产品语法不同。

## 是否要装软件

先用现有工具。只做方案、审稿、视觉策略或让智能体写 HTML 时一般不需要额外运行环境。下列命令均从完整技能目录执行，示例演示如何先检查，再按授权安装和验证。安装会联网下载第三方代码。可跳过任一组合。

```sh
python scripts/setup.py doctor
python scripts/setup.py install office
python scripts/setup.py install office --yes
python scripts/setup.py check office
```

| 组合 | 提供的能力 | 额外条件和局限 |
|---|---|---|
| office | 独立 Python 环境中的 python-pptx、Pillow | 需支持 venv 和 wheels；检查能否创建演示对象，无法替代 Office 实际渲染 |
| web | Playwright、Chromium、GSAP | 需 Node 22.18+ 与 npm，首次下载浏览器较大，Linux 可能还缺系统库 |
| video | Remotion、React、专用浏览器 | 同上。检查只加载模块，正式使用前试渲染并确认 [Remotion 许可](https://www.remotion.dev/docs/license) |
| motion | 固定 OpenMotion 0.2.1 的目录检索和工程桥接 | Python 3.12+、Node 22.18+ 与 npm。非完整云服务，公开预览可能失效；抽帧另需 FFmpeg |

没有 Python 时可直接复制技能文件。安装助手不改全局软件，按组合写入 ~/.personal-design-director/3.1.0/，浏览器和包管理器可能使用自己的缓存。办公包从 PyPI 安装，其余从 npm 及相应浏览器服务下载。若下载中断，不会自动清理用户目录；检查对应目录，备份后移至新的位置再重试。不要关闭 TLS 验证。企业设备遵守管理员规则。

## 使用诀窍

1. 说清“给谁看、看完做什么、交付什么”。不确定风格就先出两版。不要一开始要求同时套五种风格。
2. 给一份能暴露难点的材料，如最长标题、最复杂的表格或最窄的屏幕。先解决它。
3. 反馈具体到感受即可。“第一眼我看不到异常”“转场太快”“只保留 B 的留白”都很有用。
4. 可实测的问题让智能体验证，主观取舍交给自己。未实际播放的作品不能声称节奏已验收。
5. 长期偏好只在明确同意后保存在私人位置。避免把客户名、个人信息、工作链接和密钥交给外部服务。

### 可直接复制的请求

- “专业模式。只读评审这个 Figma 节点，告诉我三处影响阅读的问题，不改原稿。”
- “精品模式。给公益展做海报和手机页面。先做两组同内容的真实样稿，指出两种观看距离下的差异。”
- “先找两段能展示数据变化的参考，写清看过哪些时间段。用我的脱敏数据做六秒试片，静音也能读懂。”
- “给现有首页做快速修正，保留品牌色和文案，检查键盘焦点与窄屏换行。”

## 更新与移除

先检查新版本变更和权限需求。备份旧技能与独立偏好，再用宿主技能管理器更新；手动安装请先将旧目录移出扫描区，验证新版后再决定是否保留旧版。卸载时仅移除该技能或使用宿主卸载入口。可选组合和独立账号连接不会随技能移除，确认无其他项目使用后再按需移除或断开授权。

## 验证范围

发行前在独立临时目录验证离线复制、重复运行、冲突保护、文件完整性和诊断入口。具体客户端加载、不同平台权限、所有 optional profiles 的全新联网安装及商用许可均需接收方按环境核对。
