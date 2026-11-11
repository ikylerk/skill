# 11 · UI 入场 · Bento 点亮（wall-reveal-moves（bento 式））

> 样片：[samples/11-ui-entrance-bento-light-up.mp4](../samples/11-ui-entrance-bento-light-up.mp4) ｜ 配方卡：`references/shots/ui-entrance/wall-reveal-moves.md` ｜ demo 源码：`demos/ui-entrance/wall-reveal-moves/BentoLightUp.tsx`
>
> 适用：功能墙/卡片墙/整页界面的整体亮相；内容已在原位、要"显形"而非"涌入"

## 提示词模板

```text
用 rk-video 的【wall-reveal-moves（bento 式）】镜头，给【产品/品牌名】做一段 5 秒样片。
- 墙面素材：【Bento 墙 / 功能墙整页截图】
- 点亮顺序：【波纹扩散 / 逐格扫描 / 指定起点】
- 亮相文案：【点亮完成后出现的主文案】
- 规格：【16:9 1920×1080 / 30fps / 5 秒（150f）】｜BGM：【无 / 指定曲目】
- 品牌替换：画面中出现的 logo / 品牌名 / 演示文案统一换成【品牌名】
- 输出：渲染 mp4 交付

执行要求：完整阅读 references/shots/ui-entrance/wall-reveal-moves.md 卡片全文，并按「参考实现」定位 demos/ui-entrance/wall-reveal-moves/BentoLightUp.tsx 源码后执行；卡片「已知坑/命门」标注的参数不得降档。
```

## 示例（填好版）

```text
用 rk-video 的 bento-light-up 给「简记 Notes」做 5 秒功能墙亮相。
- 墙面素材：功能总览页截图 features.png（9 格 Bento）
- 点亮顺序：左上角起波纹扩散
- 亮相文案：一个本子，装下所有灵感
- 规格：16:9 1080p / 5 秒；渲染 mp4
```

## 使用说明

1. 把「提示词模板」中所有【】占位符替换成实际内容，整段发给 WorkBuddy（需已安装 rk-video 技能）。
2. 能提供真实素材（项目路径 / 网页 URL / 截图）时效果最好——复刻类镜头强制使用真实截图。
3. 这是「单镜头/单动效」用法；要做完整宣传片时，在提示词里改说「做完整宣传片」，并指明模板 / 自主 / 共创三种模式之一。
4. 配 BGM 时 skill 会先做节拍分析再分镜，成片交付带 BGM 与无 BGM 两版。

## 可调参数
| 点亮顺序 | 逐格显形的次序 | 波纹 / 扫描 / 自定义 |
| 亮相文案 | 满墙后的主文案 | 品牌口号 |
