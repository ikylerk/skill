# 09 · 冲击 · 连击计数（impact-feedback（hit-counter 式））

> 样片：[samples/09-effects-hit-counter.mp4](../samples/09-effects-hit-counter.mp4) ｜ 配方卡：`references/shots/effects/impact-feedback.md` ｜ demo 源码：`demos/effects/impact-feedback/HitCounter.tsx`
>
> 适用：命中一瞬的游戏级手感：顿帧 + 伤害数字 + combo 跳字；元素级技法，寄生在落位动作上

## 提示词模板

```text
用 rk-video 的【impact-feedback（hit-counter 式）】镜头，给【产品/品牌名】做一段 5 秒样片。
- 宿主动作：【寄生在哪个落位/撞击镜头上：什么元素、怎么落】
- 计数文案：【伤害数字 / combo 文案，如 x3 COMBO、+99】
- 强度：【轻 / 中 / 重（按卡面强度阶梯选式）】
- 规格：【16:9 1920×1080 / 30fps / 5 秒（150f）】｜BGM：【无 / 指定曲目】
- 品牌替换：画面中出现的 logo / 品牌名 / 演示文案统一换成【品牌名】
- 输出：渲染 mp4 交付

执行要求：完整阅读 references/shots/effects/impact-feedback.md 卡片全文，并按「参考实现」定位 demos/effects/impact-feedback/HitCounter.tsx 源码后执行；卡片「已知坑/命门」标注的参数不得降档。
```

## 示例（填好版）

```text
用 rk-video 的 hit-counter 给「简记 Notes」的收藏动作做命中反馈。
- 宿主动作：卡片收藏时砸入底部收藏栏（接 deck-deal-flyin 之后的一镜）
- 计数文案：+1 连击，第 3 击跳 COMBO x3
- 强度：中；渲染 5 秒 mp4
```

## 使用说明

1. 把「提示词模板」中所有【】占位符替换成实际内容，整段发给 WorkBuddy（需已安装 rk-video 技能）。
2. 能提供真实素材（项目路径 / 网页 URL / 截图）时效果最好——复刻类镜头强制使用真实截图。
3. 这是「单镜头/单动效」用法；要做完整宣传片时，在提示词里改说「做完整宣传片」，并指明模板 / 自主 / 共创三种模式之一。
4. 配 BGM 时 skill 会先做节拍分析再分镜，成片交付带 BGM 与无 BGM 两版。

## 可调参数
| 宿主镜头 | 命中反馈附着在哪个动作上 | 卡片落位 / 砸入 |
| 计数与跳字 | 数字与文案 | +N / COMBO xN |
