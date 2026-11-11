# 04 · 转场 · 马赛克重构（mosaic-reframe）

> 样片：[samples/04-transition-mosaic-reframe.mp4](../samples/04-transition-mosaic-reframe.mp4) ｜ 配方卡：`references/shots/transition/mosaic-reframe.md` ｜ demo 源码：`demos/transition/mosaic-reframe/MosaicReframe.tsx`
>
> 适用："同一批内容多种看法"的陈列转场：作品集/模板库/相册产品的布局能力展示

## 提示词模板

```text
用 rk-video 的【mosaic-reframe】镜头，给【产品/品牌名】做一段 5 秒样片。
- 内容卡组：【12 张瓦片的内容来源：截图 / 色板 / 缩略图，如何生成】
- 三种排版：【默认 Grid → Mosaic → Cascade；可指定顺序与每段停留文案】
- 段间标注：【每段顶部的切换控件文案，如 Grid / Mosaic / Cascade】
- 规格：【16:9 1920×1080 / 30fps / 5 秒（150f）】｜BGM：【无 / 指定曲目】
- 品牌替换：画面中出现的 logo / 品牌名 / 演示文案统一换成【品牌名】
- 输出：渲染 mp4 交付

执行要求：完整阅读 references/shots/transition/mosaic-reframe.md 卡片全文，并按「参考实现」定位 demos/transition/mosaic-reframe/MosaicReframe.tsx 源码后执行；卡片「已知坑/命门」标注的参数不得降档。
```

## 示例（填好版）

```text
用 rk-video 的 mosaic-reframe 镜头给「简记 Notes」做 5 秒模板库转场。
- 内容卡组：模板库 12 张缩略图（assets/shots/*.png）
- 排版：Grid → Mosaic → Cascade，末段停留 1s 出文案「一款模板，三种看法」
- 规格：16:9 1080p / 5 秒；品牌换成「简记 Notes」，渲染 mp4
```

## 使用说明

1. 把「提示词模板」中所有【】占位符替换成实际内容，整段发给 WorkBuddy（需已安装 rk-video 技能）。
2. 能提供真实素材（项目路径 / 网页 URL / 截图）时效果最好——复刻类镜头强制使用真实截图。
3. 这是「单镜头/单动效」用法；要做完整宣传片时，在提示词里改说「做完整宣传片」，并指明模板 / 自主 / 共创三种模式之一。
4. 配 BGM 时 skill 会先做节拍分析再分镜，成片交付带 BGM 与无 BGM 两版。

## 可调参数
| 卡组内容 | 瓦片里显示什么 | 产品截图 / 插画 / 色板 |
| 排版顺序 | 三种布局及其节奏 | 默认 Grid→Mosaic→Cascade |
