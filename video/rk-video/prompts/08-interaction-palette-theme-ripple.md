# 08 · 交互 · 涟漪换肤（theme-switch-moves（palette-ripple 式））

> 样片：[samples/08-interaction-palette-theme-ripple.mp4](../samples/08-interaction-palette-theme-ripple.mp4) ｜ 配方卡：`references/shots/interaction/theme-switch-moves.md` ｜ demo 源码：`demos/interaction/theme-switch-moves/PaletteThemeRipple.tsx`
>
> 适用：深色模式/主题功能的叙事段落；同一 UI「在你眼前变色」而非切到新场景

## 提示词模板

```text
用 rk-video 的【theme-switch-moves（palette-ripple 式）】镜头，给【产品/品牌名】做一段 5 秒样片。
- UI 素材：【同一界面的两套主题截图（亮色 + 暗色）；或项目路径由我截图】
- 触发点：【⌘K 面板位置与外观；涟漪起点】
- 换肤方向：【亮 → 暗 / 暗 → 亮；扫过处就地变色】
- 规格：【16:9 1920×1080 / 30fps / 5 秒（150f）】｜BGM：【无 / 指定曲目】
- 品牌替换：画面中出现的 logo / 品牌名 / 演示文案统一换成【品牌名】
- 输出：渲染 mp4 交付

执行要求：完整阅读 references/shots/interaction/theme-switch-moves.md 卡片全文，并按「参考实现」定位 demos/interaction/theme-switch-moves/PaletteThemeRipple.tsx 源码后执行；卡片「已知坑/命门」标注的参数不得降档。
```

## 示例（填好版）

```text
用 rk-video 的 palette-ripple 给「简记 Notes」做 5 秒深色模式演示。
- UI 素材：编辑页亮色（light.png）与暗色（dark.png）两套截图
- 触发点：右上角 ⌘K 面板收缩成点，涟漪从点荡开
- 规格：16:9 1080p / 5 秒；渲染 mp4
```

## 使用说明

1. 把「提示词模板」中所有【】占位符替换成实际内容，整段发给 WorkBuddy（需已安装 rk-video 技能）。
2. 能提供真实素材（项目路径 / 网页 URL / 截图）时效果最好——复刻类镜头强制使用真实截图。
3. 这是「单镜头/单动效」用法；要做完整宣传片时，在提示词里改说「做完整宣传片」，并指明模板 / 自主 / 共创三种模式之一。
4. 配 BGM 时 skill 会先做节拍分析再分镜，成片交付带 BGM 与无 BGM 两版。

## 可调参数
| 主题对 | 换肤前后两套界面 | 亮/暗 / 品牌色 A/B |
| 触发起点 | 涟漪荡开的位置 | ⌘K 面板 / 切换按钮 |
