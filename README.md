<div align="center">

# RK Skill Hub

**面向 AI Agent 的生产级技能仓库 —— 从一句话需求到可交付成片**

[![Platform](https://img.shields.io/badge/platform-WorkBuddy-4f46e5?logo=openai&logoColor=white)](https://www.workbuddy.cn)
[![Skills](https://img.shields.io/badge/skills-1-brightgreen)](#-技能目录)
[![License](https://img.shields.io/badge/license-MIT%20·%20Apache--2.0-lightgrey)](#-许可证)
[![Status](https://img.shields.io/badge/status-actively%20maintained-success)](#-路线图)
[![PRs](https://img.shields.io/badge/PRs-welcome-ff6f00)](#-贡献规范)

*每个技能 = 自包含目录 + `SKILL.md` 入口 + 方法论文档 + 可渲染工程，开箱即用。*

</div>

---

## 📖 简介

**RK Skill Hub** 是一个长期维护的个人 AI Agent 技能仓库。这里存放的每一个技能（Skill）都遵循统一规范：自包含、可安装、带真实样片与提示词模板，装进 Agent 即可从一句话需求直接产出交付物。

当前首发技能 **rk-video** 聚焦「产品宣传片 / 观点短片」的工业化生产：125 张镜头配方卡 × Remotion 渲染工程 × 音乐卡点方法论，支持从完整宣传片到单镜头动效的全粒度创作。

## ✨ 特性

- **🎯 方法论驱动** — 每个镜头效果都有配方卡（适用场景 / 强度阶梯 / 已知坑），不是玄学调参
- **🎬 真实可渲染** — 内置 Remotion 工程，`npx remotion render` 一条命令出片，30fps / 1080p
- **📝 提示词模板** — 每种风格配「填空即用」的提示词模板，复制 → 替换占位符 → 下单制作
- **🖼 样片验证** — 每个技能附带真实渲染的样片，效果先看后用
- **📦 自包含分发** — 整目录复制即安装，无隐藏依赖

## 📦 技能目录

| 分类 | 技能 | 版本 | 简介 | 文档 |
|------|------|:----:|------|------|
| `video/` | **rk-video** | v1.0 | 电影感产品视频制作：Remotion + 真实页面截图 + 125 张镜头配方卡 + Ink Press 模板 + 音乐卡点 + 声音设计。支持完整宣传片（模板 / 自主 / 共创）、单镜头动效、剪映工程导出 | [README](video/rk-video/README.md) · [SKILL](video/rk-video/SKILL.md) |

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

# 把技能整体复制到 WorkBuddy 技能目录
cp -R skill/video/rk-video ~/.workbuddy/skills/rk-video
```

### 使用技能

装好后对 Agent 说一句话即可，例如：

```text
用 rk-video 的 fracture 碎片聚合镜头，给「我的产品」做一段 5 秒开场，
聚合主画面用首页截图 home.png，规格 16:9 1080p。
```

更多现成提示词见 [prompts/ 目录](video/rk-video/prompts/)（复制 → 替换【】占位符 → 发送）。

### 本地渲染样片

```bash
cd skill/video/rk-video/template
npm install
npx remotion render src/render-root.tsx Fracture out/fracture.mp4
```

## 📁 仓库结构

```
skill/
├── README.md                ← 本文件：总索引、使用说明、入库规范
└── video/
    └── rk-video/            ← 电影感产品视频制作技能
        ├── SKILL.md         ← 技能入口：触发条件、核心理念、工作流
        ├── README.md        ← 技能主页：样片展示网格 + 能力说明
        ├── samples/         ← 12 支 5 秒风格样片（mp4 + 封面图）
        ├── prompts/         ← 12 份风格提示词模板
        ├── references/      ← 方法论：流水线 / 审美准则 / 卡点 / 声音设计 / 配方卡
        ├── demos/           ← 每张镜头卡的自包含 Remotion 源码
        ├── template/        ← 完整宣传片可渲染工程（Ink Press）
        ├── assets/          ← 可复用组件 / 脚本 / BGM
        └── ...              ← workbench / gallery / 剪映导出 / 发布脚本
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

- [x] `video/rk-video` v1.0 — 样片验证 + 提示词模板体系
- [ ] `rk-video` 竖版（3:4）观点短片模板沉淀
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
| 仓库结构与自研文档（根目录 README、索引等） | [MIT License](LICENSE) | [LICENSE](LICENSE) |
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
