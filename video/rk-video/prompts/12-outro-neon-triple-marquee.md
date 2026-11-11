# 12 · 收尾 · 霓虹跑马灯（neon-triple-marquee）

> 样片：[samples/12-outro-neon-triple-marquee.mp4](../samples/12-outro-neon-triple-marquee.mp4) ｜ 配方卡：`references/shots/outro/neon-triple-marquee.md` ｜ demo 源码：`demos/outro/neon-triple-marquee/NeonTripleMarquee.tsx`
>
> 适用：片尾主题词复读机段落；三连词口号的"余韵"拍法；音乐段无旁白铺陈

## 提示词模板

```text
用 rk-video 的【neon-triple-marquee】镜头，给【产品/品牌名】做一段 5 秒样片。
- 三连词：【上中下三行霓虹字，如 灵感 / 落笔 / 成稿】
- 墙面与灯色：【砖墙底色；霓虹管颜色（可三行同色或各异）】
- 收尾：【逐行断电熄灯默认保留；末帧停在哪行】
- 规格：【16:9 1920×1080 / 30fps / 5 秒（150f）】｜BGM：【无 / 指定曲目】
- 品牌替换：画面中出现的 logo / 品牌名 / 演示文案统一换成【品牌名】
- 输出：渲染 mp4 交付

执行要求：完整阅读 references/shots/outro/neon-triple-marquee.md 卡片全文，并按「参考实现」定位 demos/outro/neon-triple-marquee/NeonTripleMarquee.tsx 源码后执行；卡片「已知坑/命门」标注的参数不得降档。
```

## 示例（填好版）

```text
用 rk-video 的 neon-triple-marquee 给「简记 Notes」做 5 秒片尾。
- 三连词：记下 / 改写 / 发布
- 墙面：深红砖墙，霓虹管品牌橙
- 规格：16:9 1080p / 5 秒，结尾逐行断电；渲染 mp4
```

## 使用说明

1. 把「提示词模板」中所有【】占位符替换成实际内容，整段发给 WorkBuddy（需已安装 rk-video 技能）。
2. 能提供真实素材（项目路径 / 网页 URL / 截图）时效果最好——复刻类镜头强制使用真实截图。
3. 这是「单镜头/单动效」用法；要做完整宣传片时，在提示词里改说「做完整宣传片」，并指明模板 / 自主 / 共创三种模式之一。
4. 配 BGM 时 skill 会先做节拍分析再分镜，成片交付带 BGM 与无 BGM 两版。

## 可调参数
| 三连词 | 三行霓虹口号 | 2–4 字/词，节奏对仗 |
| 灯色 | 霓虹管颜色 | 品牌色 / 经典红蓝 |
