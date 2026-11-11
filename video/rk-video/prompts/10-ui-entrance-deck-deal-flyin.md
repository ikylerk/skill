# 10 · UI 入场 · 发牌飞入（deck-deal-flyin）

> 样片：[samples/10-ui-entrance-deck-deal-flyin.mp4](../samples/10-ui-entrance-deck-deal-flyin.mp4) ｜ 配方卡：`references/shots/ui-entrance/deck-deal-flyin.md` ｜ demo 源码：`demos/ui-entrance/deck-deal-flyin/DeckDealFlyin.tsx`
>
> 适用：展示"内容量大/源源不断汇入"的列表页与卡片墙；建立信息密度的第一印象

## 提示词模板

```text
用 rk-video 的【deck-deal-flyin】镜头，给【产品/品牌名】做一段 5 秒样片。
- 页面素材：【卡片墙/列表页全页截图；或项目路径由我截图】
- 卡片内容：【发进网格的卡片数量与内容来源】
- 桌面底色：【暗色石墨桌面 / 产品品牌底色】
- 规格：【16:9 1920×1080 / 30fps / 5 秒（150f）】｜BGM：【无 / 指定曲目】
- 品牌替换：画面中出现的 logo / 品牌名 / 演示文案统一换成【品牌名】
- 输出：渲染 mp4 交付

执行要求：完整阅读 references/shots/ui-entrance/deck-deal-flyin.md 卡片全文，并按「参考实现」定位 demos/ui-entrance/deck-deal-flyin/DeckDealFlyin.tsx 源码后执行；卡片「已知坑/命门」标注的参数不得降档。
```

## 示例（填好版）

```text
用 rk-video 的 deck-deal-flyin 给「简记 Notes」做 5 秒模板库开场。
- 页面素材：模板库整页截图 templates.png（24 张卡）
- 桌面底色：品牌深灰；发牌节奏按卡面默认
- 规格：16:9 1080p / 5 秒；品牌换成「简记 Notes」，渲染 mp4
```

## 使用说明

1. 把「提示词模板」中所有【】占位符替换成实际内容，整段发给 WorkBuddy（需已安装 rk-video 技能）。
2. 能提供真实素材（项目路径 / 网页 URL / 截图）时效果最好——复刻类镜头强制使用真实截图。
3. 这是「单镜头/单动效」用法；要做完整宣传片时，在提示词里改说「做完整宣传片」，并指明模板 / 自主 / 共创三种模式之一。
4. 配 BGM 时 skill 会先做节拍分析再分镜，成片交付带 BGM 与无 BGM 两版。

## 可调参数
| 卡片数量 | 发进网格的卡数 | 默认按卡面标定 |
| 桌面底色 | 牌堆特写的背景 | 深色石墨 / 品牌色 |
