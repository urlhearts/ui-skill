# BriefSpec：把一句话需求变成可判断的设计输入

## 目标

BriefSpec 不是营销文案，也不是模板名称。它要把用户原话拆成足够让检索和置信度判断工作的设计事实，同时保留不确定性。

用户通常只会说一句类似：

> 做一个给独立书店用的网站，让读者看新书、报名活动，气质安静但不要无聊。

## 语言策略

界面语言默认英文，不跟随用户原话的语言：

- 默认：`language: "en"`。即使用户用中文提出需求，也生成英文页面；`request` 仍保留中文原话。
- 明确中文：只有用户说出“中文 / 中文版 / 用中文 / Chinese”等明确意图时，才写 `zh-CN`，并把原话片段写入 `language_evidence`。
- 明确双语：只有用户说出“中英双语 / 中英文 / bilingual”时，才写 `zh-CN+en`，并记录证据。
- 当 `language` 为 `en` 时，除 `request` 外，七个维度值、`unknowns`、`assumptions` 以及 DesignSpec 中所有面向输出的字段都应写成英文；否则英文模板会夹带中文。

你需要输出：

- 七个设计维度的值、证据与状态；
- 用于卡片检索的英文分面标签；
- 已发现的未知项、矛盾和可逆假设；
- 原始请求与语言，不得改写用户原话。

## 顶层字段

```json
{
  "request": "做一个给独立书店用的网站，让读者看新书、报名活动，气质安静但不要无聊。",
  "language": "en",
  "language_evidence": "",
  "delivery": {"mode": "build", "evidence": "用户未要求停在方向阶段"},
  "subject": {"value": "Independent bookstore", "status": "explicit", "evidence": "独立书店"},
  "product_form": {"value": "Website", "status": "explicit", "evidence": "网站"},
  "audience": {"value": "Nearby readers", "status": "inferred", "evidence": "给读者"},
  "primary_job": {"value": "Browse new arrivals and register for events", "status": "inferred", "evidence": "看新书、报名活动"},
  "core_objects": {"value": ["new arrivals", "events", "registrations"], "status": "inferred", "evidence": "新书、活动"},
  "state_model": {"value": "Local event registration confirmation", "status": "assumed", "evidence": "一句话未说明是否需要支付"},
  "constraints": {"value": ["quiet", "not boring"], "status": "explicit", "evidence": "气质安静但不要无聊"},
  "tone": ["quiet", "editorial", "warm"],
  "job_tags": ["browse", "discover", "book"],
  "scenario_tags": ["bookstore", "local", "editorial"],
  "content_shapes": ["books", "events", "story"],
  "avoid": ["generic hero cards", "loud gradients"],
  "unknowns": ["Does event registration need accounts or payment?"],
  "contradictions": [],
  "assumptions": ["Treat registration as a free local demo; do not add payment or accounts."]
}
```

上例展示了默认英文模式：请求是中文，但界面与 DesignSpec 字段是英文。若用户明确说“请用中文”，则把 `language` 改为 `zh-CN`，写入 `language_evidence`，并相应把面向输出的字段改为中文。

## 交付阶段字段

`delivery` 独立于置信度，表示用户希望本轮走到哪里：

```json
{"mode": "build" | "directions", "evidence": "用户原话片段"}
```

- `build`：按正常流程生成设计契约和网页；
- `directions`：即使五个关键维度完整、置信度为 `high`，也只输出候选方向，不生成 `design-spec.json`、`DESIGN.md`、`prompt.md` 或 `site/`。

如果解析器能可靠识别“只给方向 / 先看概念 / 不要生成网页”等明确表达，应写入 `delivery`。`prepare.py` 也会对 `request` 和 `constraints` 做保守短语兜底，但结构化字段优先。用户要求只给方向不是低置信度，不得因此降低 confidence。

## 七个维度

| 维度 | 回答的问题 | 必需性 |
|---|---|---|
| `subject` | 产品/空间/内容是什么？ | 关键 |
| `product_form` | 用户实际打开的是什么形态？网站、应用、工具、游戏、目录、单页体验？ | 关键 |
| `audience` | 谁会使用，处于什么情境？ | 关键 |
| `primary_job` | 用户最重要的一个任务是什么？ | 关键 |
| `core_objects` | 页面上必须出现、比较或操作的实体是什么？ | 关键 |
| `state_model` | 哪些状态会变化？本地、实时、后端、无状态？ | 支持 |
| `constraints` | 用户明确给出的气质、内容、技术或边界要求。 | 支持 |

`state_model` 和 `constraints` 缺失不一定导致低置信度；五个关键维度中任意一个缺失或全部关键维度没有达到可采用的推断，才进入低置信度。

## 状态定义

只使用以下四种状态：

- `explicit`：用户原话直接支持，`evidence` 引用原话片段。
- `inferred`：从原话可以合理推断，但没有直接说出。
- `assumed`：为了让方案继续而暂定，必须同时写进顶层 `assumptions`。
- `missing`：没有值或无法安全推断；不得用通用套话补齐。

不要把“常见产品都这样”当作用户证据。不要把 `assumed` 写在 `explicit` 上以绕过置信度判断。

## 检索分面

即使原话是中文，也把这些字段写成小写英文标签，便于和知识卡匹配。使用产品语义而不是模板名称。

### `job_tags`

表达用户动作，优先使用：

```text
browse, discover, filter, compare, book, reserve, schedule, order,
monitor, triage, operate, investigate, create, play, experiment,
learn, read, share, publish, configure, send
```

### `scenario_tags`

表达场景/行业/体验类型，例如：

```text
restaurant, cafe, food, hospitality, local, saas, operations, analytics,
directory, catalog, ecommerce, editorial, education, game, toy, music,
3d, portfolio, conference, travel, real-estate, community
```

### `content_shapes`

表达页面必须承载的内容结构，例如：

```text
menu, booking, slots, metrics, incidents, time-series, cards, records,
filters, products, categories, story, chapters, controls, objects,
canvas, feed, itinerary, map, listing, code, docs
```

### `tone` 与 `avoid`

`tone` 是希望被感知的气质，例如 `warm, calm, precise, playful, editorial, technical, tactile, cinematic`。`avoid` 是明确的失败方向，例如 `dark, neon, generic hero cards, glassmorphism`。

如果用户没有给出某个分面，填 `[]`；不要为了凑匹配而编造。

## 置信度逻辑

脚本 `scripts/confidence.py` 使用五个关键维度和明确矛盾做门控：

- 任一关键维度为 `missing`、任一关键维度低于 `assumed`，或存在 `contradictions`：`low`，只输出候选方向。
- 五个关键维度都至少为 `inferred`，且至少两个为 `explicit`：`high`，可以构建。
- 其余但所有关键维度至少为 `assumed`：`medium`，可以构建，但必须列出可逆假设。

用户明确要求“只给方向/先看概念”时，即使置信度为 high，也应停在候选方向阶段；这是用户选择，不是低置信度。解析结果应优先写入 `delivery.mode = "directions"`。

## 解析原则

1. 先找主任务，再找页面形态；不要从视觉风格倒推产品。
2. 用户说“网站”不代表一定是营销首页；可能是目录、工作台、阅读器或工具。
3. 用户说“高级/科技/温暖”时，把它写成 `tone` 和 `constraints`，不要直接指定某个模板的色板。
4. 若“受众”和“主任务”只能从产品类别推断，标为 `inferred` 并给出简短证据。
5. 若无法确定产品形态或核心对象，宁可标 `missing` 并进入候选模式，也不要硬套一个模板。
6. 用户原话中的具体内容优先于任何卡片建议；卡片只能提供结构假设。

## 低置信度候选输出

当 `prepare.py` 返回 `mode=candidates`：

- 不写 `.ui-skill/design-spec.json`；
- 不生成 `DESIGN.md`、`prompt.md` 或 `site/`；
- 只展示 `.ui-skill/candidate-directions.md` 或根据 `directions.json` 写 2–3 个方向；
- 每个方向说明其结构假设、适用理由、取舍和一个关键问题；
- 明确说明“尚未选择方向，未进入构建”。
