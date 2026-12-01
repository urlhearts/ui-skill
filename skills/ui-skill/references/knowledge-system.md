# 知识系统：五层卡片的职责、检索与组合

## 为什么不是“把 300 份模板放进上下文”

原始知识库中的 303 份模板适合离线研究，但不适合整份进入运行时上下文：

- 每份文档都包含完整 prompt、设计叙述和实现建议，体量远大于一次生成所需；
- 直接阅读会增加“复制最近模板”的倾向，削弱跨场景泛化；
- 来源模板的品牌、文案、色板、图片和布局实现不应被迁移到新需求；
- 一次对话真正需要的是结构关系、设计原则、视觉语法和失败边界。

但模板库不能因此被舍弃。正确做法是：**把每份模板蒸馏成一张轻量视觉指纹，让 303 份模板全部留在检索层，完整参与构图组合。**

## 五层知识

| 文件 | 数量 | 作用 |
|---|---:|---|
| `knowledge/patterns.json` | 39 张模式卡 | 可组合的结构原型：任务、场景、内容形状、主路径、导航、交互、响应式和无障碍约束。 |
| `knowledge/principles.json` | 12 张原则卡 | 判断和约束结构的设计规则，例如任务先于装饰、渐进披露、状态可见。 |
| `knowledge/styles.json` | 14 个风格胶囊 | 字体、色板策略、表面、形状、影像、动效和避免项；提供视觉方向，不提供现成页面。 |
| `knowledge/negative-patterns.json` | 12 个负向模式 | 识别通用 SaaS 首屏、Bento 泛滥、假仪表盘、伪造成功等失败模式，并给出替代方向。 |
| `knowledge/template-fingerprints.json` | 303 张视觉指纹 | 每张一一对应一份原始模板，描述空间轮廓、锚定对象、叠压/深度、形状语法、材料、字体行为、母题和避免项。 |

运行时**不加载**模板正文、README 或品牌资产。`provenance/template-fingerprints-provenance.json` 保存指纹与来源 slug 的 1:1 映射，只用于开发期审计，不进入检索。

## 模式卡字段

```text
id, name, summary
job_tags, scenario_tags, content_shapes, visual_affinities
composition_family
structure, navigation, interactions
responsive, accessibility
anti_patterns, match_tags
source_count, license_note, provenance_note
```

运行时卡片中的 `source_count` 只是来源覆盖度的轻度信号，不参与主排序，也不含来源 ID。来源 slug 只在 `provenance/pattern-provenance.json` 中保留。

## 视觉指纹字段

```text
id, name
composition_family
scenario_tags, job_tags, content_shapes, tone_tags
silhouette              # 一眼可辨认的空间轮廓
anchor_object           # 必须成为主视觉/主操作对象的内容物
spatial_system          # 连续画布、网格锚点、越界规则
overlap_strategy        # 文字、控件、对象如何叠压
depth_strategy          # 透视、遮挡、前后景或层叠
shape_grammar           # 边缘、圆角、弧线、折角的形状规则
material_grammar        # 纸张/土壤/陶土/玻璃等材料过渡
typography_behavior     # 展示字、正文、等宽元数据的排版行为
visual_devices          # 刻度、页边注、票据、轨道环等母题
motion_composition      # 动效如何解释空间关系
density, avoid
page_count              # 来源模板的页面数量（离线从 README 蒸馏）
page_topology           # 单页长卷 / 紧凑多页 / 多页服务地图 / 深层多页系统
route_roles             # 总览、索引、详情、任务、解释等页面/内容角色
content_depth           # 来源模板的正文密度等级
signature               # family / silhouette / anchor / depth 的稳定签名
```

`page_count`、`page_topology`、`route_roles` 和 `content_depth` 只描述“页面如何组织、内容有多厚”，不包含模板正文。它们让检索结果不仅决定空间构图，也能提示站点应有多少真实页面、每页承担什么角色。303 份模板中有大量单页长卷，因此长卷本身不是天然错误：错误是长卷里只有 hero 和页脚。长滚动页必须有 6 个以上实质 section；标准网站、服务型或工具型需求应组合成 6–8 个互联页面，每页至少 4 个实质 section。只有在用户明确要求精简版时才降到 4 页，并记录用户证据。

指纹是**构图先例**，不是模板摘要。它不包含来源品牌、具体色板值、图片、代码或可直接复制的版式；目标是让实现者知道“空间怎么组织”，而不是“照着哪一页做”。

## 检索评分

`scripts/retrieval.py` 使用可解释的标签重叠，而不是向量相似度或模板全文搜索。模式卡与指纹共用一套词面分面：

| 命中 | 分值 |
|---|---:|
| `job_tags` | +6 / 命中项 |
| `scenario_tags` | +4 / 命中项 |
| `content_shapes` | +3 / 命中项 |
| `visual_affinities` / `tone_tags` | +2 / 命中项 |
| `avoid` / 模式 anti-pattern | -4 / 命中项 |
| 请求词面命中 | 最多 +3 |

指纹额外要求锚定对象与请求内容有语义关联；只有风格相似、对象无关的指纹不得成为首选项。

泛化标签（`local`、`service`、`saas`、`product` 等）和宽泛动词（`browse`、`choose`、`discover` 等）只做辅助证据。多个任务命中时，anchor 至少还需要一个具体场景，或两个具体内容对象；否则应继续检索、降级为支撑模式，或改用原则驱动。这样可以避免“书店/健身房被菜单账本接管”这类跨场景串味。

默认上限：

- 3–5 张模式卡；
- 2–3 张原则卡；
- 1 个风格胶囊；
- 1 个负向模式；
- 3 个方向；
- **每个方向最多 3 张指纹**。

同一 brief 的候选方向必须优先使用不同的 `composition_family`，并让 `silhouette`、`anchor_object` 或结构断点可辨认地不同。候选方向不能是同一版换色。

## 方向组合

每个方向由以下部分组成：

```text
anchor_pattern + 0–2 supporting patterns
+ 2–3 principles
+ 1 style capsule
+ 1 negative pattern (when relevant)
+ 1–3 visual fingerprints
```

- Anchor 决定主要阅读路径和信息优先级。
- Support 只补充第二任务、状态或次要内容，不与 anchor 等权。
- Principles 负责把结构卡翻译成具体决策；每个原则都要在 spec 中有对应落点。
- Style capsule 提供视觉语法，不决定信息架构。
- Visual fingerprints 决定空间轮廓、叠压、深度、形状语法和结构断点；它们必须改变 DOM 与几何关系，不能只影响颜色。
- Negative pattern 用来生成 `don'ts` 和验收风险。

组合顺序是：**先选空间轮廓与锚定对象，再安放信息和交互。** 不允许先做通用网格再贴装饰。

## 无匹配与单匹配

- 全部模式得分为 0：`fallback=principle-driven`，不选 anchor，直接由任务、内容关系和原则合成。这不等于丢弃模板库；如果仍能检索到指纹，优先用指纹提供空间构图。
- 指纹也为空：使用 `composition_source: "principle-synthesis"`，并在 spec 中写 `synthesis_reason`。
- 只有一个结构证据：保留该方向，同时生成一个原则驱动的替代方向，避免把单张卡当成唯一答案。
- 低置信度：即使检索到正向卡和指纹，也只能输出候选方向；不得进入 `DESIGN.md`、`prompt.md` 或 `site/`。

## 风格与构图多样性

风格胶囊不是预设主题包。最终色板必须根据主体、材料和气氛重新取值；字体可用系统字体或本地/授权字体，不得为了视觉效果引入来源模板资产。

同一 brief 的多个方向至少要在以下一项上明显不同：

- `composition_family`；
- `silhouette`；
- 主对象与页面的尺度关系；
- 叠压/裁切方式；
- 移动端重排后的空间关系。

只改色板、圆角、阴影或字体，不构成新方向。

## 来源与许可

- 来源：`https://github.com/liyupi/awesome-vibe-coding-websites`
- 来源许可：`CC BY-NC 4.0`
- `provenance/source-catalog.json` 是开发期的精简分面目录。
- `provenance/pattern-provenance.json` 是模式卡的来源 ID 证据。
- `provenance/template-fingerprints-provenance.json` 是指纹与 303 份模板的 1:1 来源映射。
- 运行时卡片包含 `license_note` 和 `provenance_note`，见 `NOTICE.md`。

## 维护知识层

调整模式卡时：

1. 编辑 `provenance/patterns.base.json`，不要只手改运行时 `knowledge/patterns.json`；
2. 更新 `provenance/source-catalog.json`（如果来源覆盖变化）；
3. 重新编译：

```bash
python3 scripts/compile_knowledge.py patterns \
  --patterns provenance/patterns.base.json \
  --sources provenance/source-catalog.json \
  --out knowledge/patterns.json \
  --provenance-out provenance/pattern-provenance.json
```

重建视觉指纹时：

```bash
python3 scripts/fingerprint_compiler.py --help
```

编译与运行时都要遵守：

- 指纹数量必须与模板目录数量一致（当前 303）；
- 每个指纹 ID 在 provenance 中恰好有一条 source mapping；
- 运行时不出现来源 slug、模板正文或品牌资产路径；
- 不把模板 `DESIGN.md`/`prompt.md` 的句子直接写入指纹；
- 不把模板图片、字体、色板值或代码复制进 skill。
