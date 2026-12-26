<div align="center">

# RK Skill Hub

**面向 AI Agent 的生产级技能仓库 —— 从一句话需求到可交付成片**

[![Platform](https://img.shields.io/badge/platform-WorkBuddy-4f46e5?logo=openai&logoColor=white)](https://www.workbuddy.cn)
[![Skills](https://img.shields.io/badge/skills-2-brightgreen)](#-技能目录)
[![License](https://img.shields.io/badge/license-MIT%20·%20Apache--2.0-lightgrey)](#-许可证)
[![Status](https://img.shields.io/badge/status-actively%20maintained-success)](#-路线图)
[![PRs](https://img.shields.io/badge/PRs-welcome-ff6f00)](#-贡献规范)

*每个技能 = 自包含目录 + `SKILL.md` 入口 + 方法论文档 + 可渲染工程，开箱即用。*

</div>

---

## 📖 简介

**RK Skill Hub** 是一个长期维护的个人 AI Agent 技能仓库。这里存放的每一个技能（Skill）都遵循统一规范：自包含、可安装、带真实样片与提示词模板，装进 Agent 即可从一句话需求直接产出交付物。

当前 `video/` 分类提供两套**职责互补、零重叠**的工业化视频生产技能：

- **`rk-video`**（v1.0）：聚焦「**Web/桌面产品宣传片 & 单镜头动效**」——真实页面 2x/4x 截图 × 125 张镜头配方卡 × Ink Press 模板 × 30fps 音乐卡点 × Freesound 音效选材与后期工作台。
- **`cinema-broll-longform`**（v2.0）：聚焦「**16:9 电影感实拍长片 & 3:4 / 9:16 竖版观点短片 / 教学笔记**」——4 套严格四色 LUT 美学 × 跨工作区素材防撞库 × 复用式思维画布原语 × V3.0 双语/跨语言配音字级对齐 × EBU R128 同 MD5 双母版交付。

## ✨ 特性

- **🎯 方法论驱动** — 每个镜头效果都有配方卡（适用场景 / 强度阶梯 / 已知坑），不是玄学调参
- **🎬 真实可渲染** — 内置 Remotion 工程，`npx remotion render` 一条命令出片（产品宣传片 30fps / 电影长片与竖版短片 24fps）
- **📝 提示词模板** — 每种风格配「填空即用」的提示词模板，复制 → 替换占位符 → 下单制作
- **🖼 样片验证** — 每个技能附带真实渲染的样片，效果先看后用
- **📦 自包含分发** — 整目录复制即安装，无隐藏依赖

## 📦 技能目录

| 分类 | 技能 | 版本 | 简介 | 文档 |
|------|------|:----:|------|------|
| `video/` | **rk-video** | v1.0 | 电影感产品宣传片与单镜头动效：Remotion（30fps）+ 真实页面截图 + 125 张镜头配方卡 + Ink Press 模板 + 音乐卡点 + Freesound 音效选材 + 动效工作台 / 剪映导出 | [README](video/rk-video/README.md) · [SKILL](video/rk-video/SKILL.md) |
| `video/` | **cinema-broll-longform** | v2.0 | 电影感实拍长片 & 竖版观点短片 / 教学笔记制片厂：Remotion（24fps · 16:9 / 3:4 / 9:16）+ 4 色 LUT 实拍 B-roll / AI Hero Shot + 跨工作区防撞库 + 复用思维画布原语 + V3.0 配音字级对齐 + EBU R128 同 MD5 双母版 | [README](video/cinema-broll-longform/README.md) · [SKILL](video/cinema-broll-longform/SKILL.md) |

### 视频双技能分工速查（零重叠边界）

| 需求场景 | 选用技能 | 核心差异与协作方式 |
|---|---|---|
| Web / 桌面产品宣传片、真实网页录屏/截图演示、复刻 Ink Press | **`rk-video`** | 30fps · 16:9 · `PageCam` + 125 张镜头配方卡 + 强鼓点卡点 |
| 单个动效镜头、给已有视频找/换/对齐 Freesound SFX | **`rk-video`** | 直接抽卡或运行 `sfx-source.py` + `sound-design.md §4.6` 双偏移对齐 |
| 16:9 深度纪录片长片、3:4 / 9:16 竖版观点短片（Dan Koe / Kinfolk）、3:4 教学笔记 | **`cinema-broll-longform`** | 24fps · 实拍 B-roll 4 色 LUT + `MotionPrimitives.tsx` + V3.0 口播字级对齐 + 单渲染两遍 EBU R128 双母版；按需复用 `rk-video` 的 SFX 选材、独立终检清单与工作台/剪映导出 |

**rk-video 亮点速览：**

| 能力 | 说明 |
|------|------|
| 🎞 [12 支风格样片](video/rk-video/samples/README.md) | 开场 / 运镜 / 转场 / 字版 / 节奏 / 数据 / 交互 / 光效 / UI 入场 / 收尾，每支精确 5 秒 |
| 📝 [12 份提示词模板](video/rk-video/prompts/) | 每支样片一个风格，填空即用 |
| 🃏 125 张镜头配方卡 | `references/shots/` 逐卡方法论 + 可复用 Remotion 源码 |
| 🏗 完整宣传片三种模式 | 模板复用 / Agent 自主创作 / 用户共创 |
| 🎛 后期工作台 | 成片按镜头 / 转场 / 字幕 / 音效拆轨可视化调整（`workbench/`） |

## 🚀 快速开始

### 安装技能

```bash
# 克隆仓库
git clone https://github.com/ikylerk/skill.git

# 按需复制单个或全部视频技能到 Agent 技能目录（如 ~/.agents/skills 或 ~/.workbuddy/skills）
cp -R skill/video/rk-video ~/.agents/skills/rk-video
cp -R skill/video/cinema-broll-longform ~/.agents/skills/cinema-broll-longform
```

### 使用技能

装好后对 Agent 说一句话即可，例如：

```text
# 产品宣传片 / 单镜头动效（自动命中 rk-video）
用 rk-video 的 fracture 碎片聚合镜头，给「我的产品」做一段 5 秒开场，
聚合主画面用首页截图 home.png，规格 16:9 1080p。
```

```text
# 竖版观点短片 / 实拍长片（自动命中 cinema-broll-longform）
用 cinema-broll-longform 的 sunlit-kinfolk 风格，做一支 3:4（1080×1440）的 4 分钟观点短片，
75% 实拍 B-roll + 3 个复用思维画布 + 1 处 THE STOP 静默反转，输出同 MD5 双母版。
```

更多现成提示词见 [rk-video prompts/](video/rk-video/prompts/) 与 [cinema-broll-longform prompts/](video/cinema-broll-longform/prompts/)（复制 → 替换【】占位符 → 发送）。

### 本地渲染样片

```bash
cd skill/video/rk-video/template
npm install
npx remotion render src/render-root.tsx Fracture out/fracture.mp4
```

## 📁 仓库结构

```
skill/
├── README.md                        ← 本文件：总索引、分工速查、使用说明、入库规范
├── LICENSE                          ← 仓库结构与自研技能 MIT 许可证
└── video/
    ├── rk-video/                    ← 产品宣传片 & 单镜头动效 & 音效工具链（30fps）
    │   ├── SKILL.md                 ← 技能入口：触发边界、核心理念、工作流
    │   ├── README.md                ← 技能主页：12 支样片展示网格 + 能力说明
    │   ├── samples/                 ← 12 支 5 秒风格样片（mp4 + 封面图）
    │   ├── prompts/                 ← 12 份风格提示词模板
    │   ├── references/              ← 方法论：流水线 / 审美准则 / 卡点 / 声音设计 / 配方卡
    │   ├── demos/                   ← 每张镜头卡的自包含 Remotion 源码
    │   ├── template/                ← 完整宣传片可渲染工程（Ink Press）
    │   ├── assets/                  ← 可复用组件 / Freesound 选材脚本 / BGM
    │   └── ...                      ← workbench / gallery / 剪映导出 / 发布脚本
    └── cinema-broll-longform/       ← 电影感实拍长片 & 竖版观点短片 / 教学笔记（24fps）
        ├── SKILL.md                 ← 技能入口：与 rk-video 边界、5 项参数、7 步流水线
        ├── README.md                ← 技能主页：4 套配色、核心能力、快速开始
        ├── prompts/                 ← 3 份即用提示词模板（3:4 观点 / 16:9 长片 / 3:4 教学）
        ├── references/              ← 叙事分层、移动端可读性与 V3.0 配音混音手册
        ├── resources/               ← CinemaEngine.tsx + MotionPrimitives.tsx
        ├── scripts/                 ← cinema_pipeline.py + kyle_voice_pipeline.py（已脱敏）
        └── assets/                  ← voice_profile.example.json（个人音频已 .gitignore）
```

## 📐 技能规范

本仓库的每个技能目录都遵循以下四条约定，保证「拿到即可用、看到即理解」：

1. **先归类** — 按业务领域放入对应分类目录（`video/`、`office/`、`dev/`…），分类不存在时新建
2. **自包含** — 目录名 = 技能名；`SKILL.md` frontmatter 必含 `name`、`description`（描述触发场景）
3. **重资产克制** — 只保留功能必需的音视频 / 数据资产；展示样片统一放 `samples/`
4. **索引同步** — 新增或改动技能后，更新上方「技能目录」表

## 🤝 贡献规范

欢迎以两种方式参与：

- **新增技能**：按「技能规范」组织目录 → 提 PR 并更新索引表
- **改进现有技能**：样片、配方卡、提示词模板均可迭代；PR 请附上渲染效果说明

> 修复样片封面、文档链接类的小改动可直接提，无需额外讨论。

## 🗺 路线图

- [x] `video/rk-video` v1.0 — 产品宣传片样片验证 + 125 张配方卡 + 提示词模板体系
- [x] `video/cinema-broll-longform` v2.0 — 16:9 电影感实拍长片 & 3:4 / 9:16 竖版观点短片 / 教学笔记制片厂（与 `rk-video` 完成边界解耦）
- [ ] `office/` 分类 — 文档与表格类技能
- [ ] `dev/` 分类 — 研发效率类技能
- [ ] 技能安装脚本（一键安装全部 / 按分类安装）

## ❓ FAQ

<details>
<summary><b>什么是 Skill？和普通 Prompt 有什么区别？</b></summary>

Skill 是带工作流、参考文档和可执行资产的结构化能力包：`SKILL.md` 声明触发条件与流程，Agent 按需加载 `references/` 与 `assets/`。区别于单条 Prompt——它是可复用、可版本化、可协作维护的方法论沉淀。
</details>

<details>
<summary><b>不用 WorkBuddy 能用吗？</b></summary>

只要你的 Agent 支持 SKILL.md 规范（frontmatter 声明 `name` / `description` 的技能机制），把目录复制过去即可；渲染类技能还需要本地 Node.js 与 Chromium 环境。
</details>

<details>
<summary><b>样片里的「video-shotcraft」品牌字样是什么？</b></summary>

是 demo 自带的演示品牌件，仅用于样片展示。给自己的产品做片时，在 `demos/_fixtures/Brand.tsx` 替换标志与文案即可。
</details>

## 📄 许可证

本仓库按内容来源采用双许可证，各自提供完整官方许可文本：

| 范围 | 许可证 | 许可文本 |
|------|--------|----------|
| 仓库结构、自研文档与 `video/cinema-broll-longform/` 自研技能 | [MIT License](LICENSE) | [LICENSE](LICENSE) |
| `video/rk-video/` 技能代码、配方卡与素材 | Apache License 2.0 | [video/rk-video/LICENSE](video/rk-video/LICENSE) |

补充说明：

- `rk-video` 内置 BGM 为第三方音频，其授权条款见
  [video/rk-video/assets/audio/ATTRIBUTION.md](video/rk-video/assets/audio/ATTRIBUTION.md)
- 衍生使用 `rk-video` 时，请遵循 Apache-2.0 的条款保留许可与版权声明（NOTICE 要求见
  [Apache License 2.0 原文](https://www.apache.org/licenses/LICENSE-2.0) 第 4 条）

---

<div align="center">

**RK Skill Hub** · 让每个技能都能被一句话唤起

[⬆ 回到顶部](#rk-skill-hub)

</div>
