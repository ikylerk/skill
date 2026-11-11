# 05 · 字版 · 重力落字（type-entrance-moves（letter-drop-physics 式））

> 样片：[samples/05-typography-letter-drop-physics.mp4](../samples/05-typography-letter-drop-physics.mp4) ｜ 配方卡：`references/shots/typography/type-entrance-moves.md` ｜ demo 源码：`demos/typography/type-entrance-moves/LetterDropPhysics.tsx`
>
> 适用：大标题/章节字卡的入场；与集结系、打字机同品类互斥选用

## 提示词模板

```text
用 rk-video 的【type-entrance-moves（letter-drop-physics 式）】镜头，给【产品/品牌名】做一段 5 秒样片。
- 标题文字：【落下的字，建议 4–8 个字符；过长会挤】
- 落点与末拍：【落到画面哪个位置；末拍集体立正归位默认保留】
- 注意：字符宽度按系统字体实测写死，换字体/字号需按注释重测
- 规格：【16:9 1920×1080 / 30fps / 5 秒（150f）】｜BGM：【无 / 指定曲目】
- 品牌替换：画面中出现的 logo / 品牌名 / 演示文案统一换成【品牌名】
- 输出：渲染 mp4 交付

执行要求：完整阅读 references/shots/typography/type-entrance-moves.md 卡片全文，并按「参考实现」定位 demos/typography/type-entrance-moves/LetterDropPhysics.tsx 源码后执行；卡片「已知坑/命门」标注的参数不得降档。
```

## 示例（填好版）

```text
用 rk-video 的 letter-drop-physics 给「简记 Notes」做 5 秒标题字卡。
- 标题文字：落笔即达
- 落点：画面中下 1/3 处，末拍立正后 hold 1s
- 规格：16:9 1080p / 5 秒，无 BGM；渲染 mp4
```

## 使用说明

1. 把「提示词模板」中所有【】占位符替换成实际内容，整段发给 WorkBuddy（需已安装 rk-video 技能）。
2. 能提供真实素材（项目路径 / 网页 URL / 截图）时效果最好——复刻类镜头强制使用真实截图。
3. 这是「单镜头/单动效」用法；要做完整宣传片时，在提示词里改说「做完整宣传片」，并指明模板 / 自主 / 共创三种模式之一。
4. 配 BGM 时 skill 会先做节拍分析再分镜，成片交付带 BGM 与无 BGM 两版。

## 可调参数
| 标题文字 | 参与物理落定的字符 | 4–8 字最佳 |
| 底色/字色 | 舞台配色 | 从产品设计 tokens 取 |
