# 07 · 数据 · 点群重组（chart-live-moves（unit-dot-swarm-regroup 式））

> 样片：[samples/07-data-unit-dot-swarm-regroup.mp4](../samples/07-data-unit-dot-swarm-regroup.mp4) ｜ 配方卡：`references/shots/data/chart-live-moves.md` ｜ demo 源码：`demos/data/chart-live-moves/UnitDotSwarmRegroupV2.tsx`
>
> 适用：数据叙事段落；讲"每个数字是一个人"的迁徙感

## 提示词模板

```text
用 rk-video 的【chart-live-moves（unit-dot-swarm-regroup 式）】镜头，给【产品/品牌名】做一段 5 秒样片。
- 数据故事：【点群代表什么：每个点 = 一个…；最终聚成什么数字/形状】
- 三幕迁徙：【幕 1 散点状态 → 幕 2 流动 → 幕 3 聚成数字，各幕文案】
- 数字与单位：【最终聚成的数值，如 1,000,000】
- 规格：【16:9 1920×1080 / 30fps / 5 秒（150f）】｜BGM：【无 / 指定曲目】
- 品牌替换：画面中出现的 logo / 品牌名 / 演示文案统一换成【品牌名】
- 输出：渲染 mp4 交付

执行要求：完整阅读 references/shots/data/chart-live-moves.md 卡片全文，并按「参考实现」定位 demos/data/chart-live-moves/UnitDotSwarmRegroupV2.tsx 源码后执行；卡片「已知坑/命门」标注的参数不得降档。
```

## 示例（填好版）

```text
用 rk-video 的 unit-dot-swarm-regroup 给「简记 Notes」做 5 秒数据镜头。
- 数据故事：每个点 = 一条被保存的灵感；点群三幕迁徙聚成「10,000,000」
- 幕间文案：散落各处 → 流向这里 → 汇成千万
- 规格：16:9 1080p / 5 秒；品牌换成「简记 Notes」，渲染 mp4
```

## 使用说明

1. 把「提示词模板」中所有【】占位符替换成实际内容，整段发给 WorkBuddy（需已安装 rk-video 技能）。
2. 能提供真实素材（项目路径 / 网页 URL / 截图）时效果最好——复刻类镜头强制使用真实截图。
3. 这是「单镜头/单动效」用法；要做完整宣传片时，在提示词里改说「做完整宣传片」，并指明模板 / 自主 / 共创三种模式之一。
4. 配 BGM 时 skill 会先做节拍分析再分镜，成片交付带 BGM 与无 BGM 两版。

## 可调参数
| 最终数字 | 点群聚成的数值 | 真实业务数据 |
| 幕间文案 | 每一幕的短标注 | 动词短语，≤6 字 |
