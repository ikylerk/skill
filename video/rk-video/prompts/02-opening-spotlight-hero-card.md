# 02 · 开场 · 聚光主角卡（spotlight-hero-card）

> 样片：[samples/02-opening-spotlight-hero-card.mp4](../samples/02-opening-spotlight-hero-card.mp4) ｜ 配方卡：`references/shots/opening/spotlight-hero-card.md` ｜ demo 源码：`demos/opening/spotlight-hero-card/SpotlightHeroCard.tsx`
>
> 适用："单一主角"式产品开场；把一个核心对象（卡片/条目/模块）立成全片主角

## 提示词模板

```text
用 rk-video 的【spotlight-hero-card】镜头，给【产品/品牌名】做一段 5 秒样片。
- 页面素材：【本地项目路径 / 网页 URL / 全页截图】（复刻必须真实截图）
- 主角对象：【页面中的哪张卡片 / 模块 / 条目，及其位置】
- 主角文案：【主角卡的标题与副行】
- 规格：【16:9 1920×1080 / 30fps / 5 秒（150f）】｜BGM：【无 / 指定曲目】
- 品牌替换：画面中出现的 logo / 品牌名 / 演示文案统一换成【品牌名】
- 输出：渲染 mp4 交付

执行要求：完整阅读 references/shots/opening/spotlight-hero-card.md 卡片全文，并按「参考实现」定位 demos/opening/spotlight-hero-card/SpotlightHeroCard.tsx 源码后执行；卡片「已知坑/命门」标注的参数不得降档。
```

## 示例（填好版）

```text
用 rk-video 的 spotlight-hero-card 镜头给「简记 Notes」做 5 秒开场。
- 页面素材：本地项目 ./demo-app（起 dev server 截真实页面）
- 主角对象：首页中央的「今日灵感」卡片
- 主角文案：今日灵感 · 一条时间线
- 规格：16:9 1080p / 5 秒，无 BGM；品牌换成「简记 Notes」，渲染 mp4
```

## 使用说明

1. 把「提示词模板」中所有【】占位符替换成实际内容，整段发给 WorkBuddy（需已安装 rk-video 技能）。
2. 能提供真实素材（项目路径 / 网页 URL / 截图）时效果最好——复刻类镜头强制使用真实截图。
3. 这是「单镜头/单动效」用法；要做完整宣传片时，在提示词里改说「做完整宣传片」，并指明模板 / 自主 / 共创三种模式之一。
4. 配 BGM 时 skill 会先做节拍分析再分镜，成片交付带 BGM 与无 BGM 两版。

## 可调参数
| 主角对象 | 被聚光锁定、悬浮立起的单一元素 | 定价卡 / 模板卡 / 数据模块 |
| 页面素材 | 聚光扫过的底图 | 真实页面截图（首选）|
