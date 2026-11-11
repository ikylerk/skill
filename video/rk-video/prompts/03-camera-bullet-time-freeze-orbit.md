# 03 · 运镜 · 子弹时间（tension-camera-moves（bullet-time 式））

> 样片：[samples/03-camera-bullet-time-freeze-orbit.mp4](../samples/03-camera-bullet-time-freeze-orbit.mp4) ｜ 配方卡：`references/shots/camera/tension-camera-moves.md` ｜ demo 源码：`demos/camera/tension-camera-moves/BulletTimeFreezeOrbit.tsx`
>
> 适用：情绪节点（震撼/收束）的运镜语言；动作小、情绪重；全片合计 ≤2 式

## 提示词模板

```text
用 rk-video 的【tension-camera-moves（bullet-time 式）】镜头，给【产品/品牌名】做一段 5 秒样片。
- 冻结主体：【被冻结环绕的页面 / 元素 / 场景截图】
- 冻结时机与情绪：【在什么动作/节拍上冻结；要「震撼」还是「收束」】
- 注意：全片此类情绪运镜 ≤2 式
- 规格：【16:9 1920×1080 / 30fps / 5 秒（150f）】｜BGM：【无 / 指定曲目】
- 品牌替换：画面中出现的 logo / 品牌名 / 演示文案统一换成【品牌名】
- 输出：渲染 mp4 交付

执行要求：完整阅读 references/shots/camera/tension-camera-moves.md 卡片全文，并按「参考实现」定位 demos/camera/tension-camera-moves/BulletTimeFreezeOrbit.tsx 源码后执行；卡片「已知坑/命门」标注的参数不得降档。
```

## 示例（填好版）

```text
用 rk-video 的 bullet-time 冻结环绕给「简记 Notes」做 5 秒情绪镜头。
- 冻结主体：搜索结果飞出定格的一瞬（素材：search-burst.mp4 第 2 秒）
- 情绪：震撼收束，配 BGM 重音处冻结
- 规格：16:9 1080p / 5 秒；渲染 mp4
```

## 使用说明

1. 把「提示词模板」中所有【】占位符替换成实际内容，整段发给 WorkBuddy（需已安装 rk-video 技能）。
2. 能提供真实素材（项目路径 / 网页 URL / 截图）时效果最好——复刻类镜头强制使用真实截图。
3. 这是「单镜头/单动效」用法；要做完整宣传片时，在提示词里改说「做完整宣传片」，并指明模板 / 自主 / 共创三种模式之一。
4. 配 BGM 时 skill 会先做节拍分析再分镜，成片交付带 BGM 与无 BGM 两版。

## 可调参数
| 冻结时机 | 相机开始环绕的那一帧 | BGM 重音 / 动作顶点 |
| 环绕方向与幅度 | 左右环、高低差 | 默认按卡面调校参数 |
