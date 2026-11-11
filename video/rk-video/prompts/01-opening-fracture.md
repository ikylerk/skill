# 01 · 开场 · 碎片聚合（fracture）

> 样片：[samples/01-opening-fracture.mp4](../samples/01-opening-fracture.mp4) ｜ 配方卡：`references/shots/opening/fracture.md` ｜ demo 源码：`demos/opening/fracture/Fracture.tsx`
>
> 适用：开场第一镜"从混沌到成形"的品牌/海报揭示；倒放或只取后半可作硬转场

## 提示词模板

```text
用 rk-video 的【fracture】镜头，给【产品/品牌名】做一段 5 秒样片。
- 聚合后显现的主画面：【整面海报 / 产品首页全页截图（提供路径或 URL）】
- 主文案：【主标语，如 一句话卖点】｜副文案：【副标语 / 品牌名】
- 出场方式：【正放（聚合→亮字→飞散）/ 只取聚合段 / 倒放作硬转场】
- 规格：【16:9 1920×1080 / 30fps / 5 秒（150f）】｜BGM：【无 / 指定曲目】
- 品牌替换：画面中出现的 logo / 品牌名 / 演示文案统一换成【品牌名】
- 输出：渲染 mp4 交付

执行要求：完整阅读 references/shots/opening/fracture.md 卡片全文，并按「参考实现」定位 demos/opening/fracture/Fracture.tsx 源码后执行；卡片「已知坑/命门」标注的参数不得降档。
```

## 示例（填好版）

```text
用 rk-video 的 fracture 碎片聚合镜头给「简记 Notes」做 5 秒开场。
- 聚合主画面：examples/home.png（产品首页全页截图）
- 主文案：想法，落笔即达 ｜ 副文案：简记 Notes
- 出场方式：正放完整版
- 规格：16:9 1080p / 30fps / 5 秒，无 BGM
- 品牌全部换成「简记 Notes」，渲染 mp4
```

## 使用说明

1. 把「提示词模板」中所有【】占位符替换成实际内容，整段发给 WorkBuddy（需已安装 rk-video 技能）。
2. 能提供真实素材（项目路径 / 网页 URL / 截图）时效果最好——复刻类镜头强制使用真实截图。
3. 这是「单镜头/单动效」用法；要做完整宣传片时，在提示词里改说「做完整宣传片」，并指明模板 / 自主 / 共创三种模式之一。
4. 配 BGM 时 skill 会先做节拍分析再分镜，成片交付带 BGM 与无 BGM 两版。

## 可调参数
| 主画面 | 聚合成形的那一整面画面 | 产品首页截图 / 品牌海报 |
| 出场方式 | 正放、截段或倒放 | 只取后半作下一镜的硬转场 |
