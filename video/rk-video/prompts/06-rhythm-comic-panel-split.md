# 06 · 节奏 · 漫画分格（panel-grid-moves（comic-panel-split 式））

> 样片：[samples/06-rhythm-comic-panel-split.mp4](../samples/06-rhythm-comic-panel-split.mp4) ｜ 配方卡：`references/shots/rhythm/panel-grid-moves.md` ｜ demo 源码：`demos/rhythm/panel-grid-moves/ComicPanelSplit.tsx`
>
> 适用：把"格子"当节奏器：同主体多机位定格并列，逐格踩拍劈出；吃拍点

## 提示词模板

```text
用 rk-video 的【panel-grid-moves（comic-panel-split 式）】镜头，给【产品/品牌名】做一段 5 秒样片。
- 主体素材：【同一主体的三个机位/状态：截图或视频帧】
- 分格顺序与节拍：【三格的先后与每格停留；配 BGM 时逐格踩拍】
- 末格处理：【斜边吃屏成海报，海报主文案：…】
- 规格：【16:9 1920×1080 / 30fps / 5 秒（150f）】｜BGM：【无 / 指定曲目】
- 品牌替换：画面中出现的 logo / 品牌名 / 演示文案统一换成【品牌名】
- 输出：渲染 mp4 交付

执行要求：完整阅读 references/shots/rhythm/panel-grid-moves.md 卡片全文，并按「参考实现」定位 demos/rhythm/panel-grid-moves/ComicPanelSplit.tsx 源码后执行；卡片「已知坑/命门」标注的参数不得降档。
```

## 示例（填好版）

```text
用 rk-video 的 comic-panel-split 给「简记 Notes」做 5 秒节奏镜头。
- 主体：编辑页三机位（全页 / 卡片特写 / 移动端）
- 分格：咔咔咔三格各停 0.5s，末格吃屏出海报文案「灵感不断格」
- 规格：16:9 1080p / 5 秒，BGM 重音踩格；渲染两版（带/无 BGM）
```

## 使用说明

1. 把「提示词模板」中所有【】占位符替换成实际内容，整段发给 WorkBuddy（需已安装 rk-video 技能）。
2. 能提供真实素材（项目路径 / 网页 URL / 截图）时效果最好——复刻类镜头强制使用真实截图。
3. 这是「单镜头/单动效」用法；要做完整宣传片时，在提示词里改说「做完整宣传片」，并指明模板 / 自主 / 共创三种模式之一。
4. 配 BGM 时 skill 会先做节拍分析再分镜，成片交付带 BGM 与无 BGM 两版。

## 可调参数
| 机位数 | 分格数量 | 3 格（demo 标定）|
| 末格文案 | 吃屏后海报上的主文案 | 品牌口号 |
