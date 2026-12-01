# DesignSpec：可校验的设计与构建规格

`render_artifacts.py` 只接受通过 `validate_spec()` 的 DesignSpec。它不是自由散文；它是后续 `DESIGN.md`、`prompt.md` 和网页实现的唯一设计事实来源。

## 文件位置

```text
.ui-skill/design-spec.json
```

## 必填字段

| 字段 | 类型 | 要求 |
|---|---|---|
| `schema_version` | integer | 必须为 `1` |
| `project` | object | `title`、`summary`、`language`；语言默认 `en`，中文/双语必须附 `language_evidence` |
| `brief` | object | 完整 BriefSpec，保留用户原话和七个维度 |
| `confidence` | object | 抄自 `directions.json`；`level` 必须为 `high` 或 `medium` |
| `directions` | array | 至少一个方向；多个方向时恰好一个 `chosen: true` |
| `information_architecture` | array | 至少一个区块；每项有 `id`、`label`、`purpose` |
| `site_map` | object | `topology_id`、`scale`、`navigation`、`shared_shell`、`cross_page_states`；导航必须覆盖全部页面 |
| `pages` | array | 标准构建 6–8 个互联路由；明确精简模式至少 4 个；每项有 `id`、`path`、`title`、`role`、`purpose`、`sections`、`links_to` |
| `content_inventory` | array | 至少 3 类内容实体；每项有 `id`、`type`、`count>=4`、`fields>=2` |
| `layout` | object | `opening`、`primary_axis`、`navigation`、`rhythm`、`counterpoint`、`mobile_transformation`、`regions`、`composition` |
| `visual_direction` | object | `palette`、`typography`、`concept`、`shape`、`imagery`、`motion` |
| `content` | object | `voice`、`objects`、`demo_note` |
| `components` | array | 至少一个组件；每项有 `id`、`states`、`behavior` |
| `interactions` | array | 至少一个交互；每项有 `id`、`trigger`、`result`、`keyboard`、`reduced_motion` |
| `responsive` | object | `breakpoints`、`priorities`、`navigation` |
| `accessibility` | object | `contrast`、`keyboard`、`focus`、`semantics`、`motion`、`targets` |
| `technology` | object | `stack`、`build`、`files` |
| `variables` | array | 每项有 `key`（大写 token）、`description`、`default` |
| `acceptance_criteria` | array | 至少覆盖七类；每项有 `id`、`category`、`criterion`、`check`、`evidence` |
| `don'ts` | array | 至少一条明确的失败边界 |

`variables` 可以为空数组；其余必填项不可为空。不得出现 `TBD` 或 `TODO`。

`project.language` 不是自由装饰字段：默认 `en`，中文需求也默认生成英文界面。只有用户明确说出“中文 / 中文版 / 用中文 / Chinese”时才写 `zh-CN`，只有明确要求“中英双语 / bilingual”时才写 `zh-CN+en`；两种情况都要在 `project.language_evidence` 保留原话。自动审计会用 `language_intent` 检查这一点：未授权的中文或双语界面会失败，失败时不得报告验证通过。`language` 为 `en` 时，DesignSpec 中所有面向输出的标题、摘要、区块、内容、状态、交互和验收字段都应为英文。

## 多页站点契约：`site_map`、`pages`、`content_inventory`

只做一张长首页或把首页复制成多个路由都不合格。`render_artifacts.py` 会直接拒绝标准构建少于 6 个路由的 spec；只有带用户原话证据的明确精简模式才允许 4 个路由。

### `site_map`

```json
{
  "topology_id": "service-index-booking",
  "scale": "standard",
  "navigation": ["home", "menu", "visit", "book", "method", "journal"],
  "shared_shell": ["global header", "primary navigation", "footer", "demo-data notice"],
  "cross_page_states": [
    "selected date persists from home to booking",
    "menu filters remain in the URL",
    "booking receipt persists in local storage"
  ]
}
```

- `scale` 默认 `standard`，对应 6–8 页；只有用户明确要求精简版时才可写 `compact`，并在 `compact_evidence` 引用原话。
- `navigation` 必须包含 `pages` 的全部 `id`；`shared_shell` 和 `cross_page_states` 各至少 2 项。
- `topology_id` 描述页面关系，例如 `service-index-booking`、`catalog-detail-saved`、`editorial-index-article`、`workspace-record-detail`、`collection-object-route`。
- 页面拓扑来自模板库的蒸馏：只保留页面角色、内容密度和对象关系，不读取模板正文。

### `pages`

```json
{
  "id": "menu",
  "path": "/menu/",
  "title": "Full menu",
  "nav_label": "Menu",
  "role": "catalog",
  "purpose": "Provide the complete dish list, prices, allergens and service notes.",
  "sections": [
    {
      "id": "menu-index",
      "label": "Dish index",
      "purpose": "Filter the full menu by service period and dietary need.",
      "content_objects": ["dish", "allergen"],
      "actions": ["filter", "expand dish"],
      "priority": "primary"
    }
  ],
  "links_to": ["home", "book", "visit"]
}
```

硬性要求：

- 标准构建 6–8 个路由；明确精简模式至少 4 个；恰好一个根路由 `/`；路径必须是绝对站点路径并以 `/` 结尾（根路由除外）。
- 每页至少 4 个 section；每个 section 必须有 `id`、`label`、`purpose`、`content_objects`、`actions`。
- 每个 section 的 `content_objects` 和 `actions` 必须是非空列表；不能写“更多内容”这类空壳。
- 每页 `links_to` 至少一个有效页面 id；所有链接目标必须存在。
- 页面职责必须不同：总览、索引、详情、任务、解释、信任、记录等；至少出现 4 种角色，且不允许两个页面只换标题却复制同一目的。
- 以长滚动为主的页面（如 landing、story、editorial）至少 6 个 section；其他页面至少 4 个，建议 4–6 个。
- 跨页状态必须落到实现：筛选条件、选中对象、草稿、预约/回执等至少有一项能在页面间延续。

### `content_inventory`

```json
[
  {"id": "dishes", "type": "dish", "count": 8, "fields": ["name", "price", "ingredients", "allergens"]},
  {"id": "slots", "type": "booking slot", "count": 6, "fields": ["date", "time", "seats", "status"]}
]
```

内容库存决定页面是否能“有内容”。至少 3 类实体、每类至少 4 条、每条至少 2 个字段。实现时必须真的写出这些条目，不能只留空 section。

### 多页验收项

`acceptance_criteria` 至少加入以下 `auto_check`：

| `auto_check` | 含义 |
|---|---|
| `page_coverage` | 所有约定路由可直接访问并包含 `main` |
| `page_content_depth` | 每页至少 3 个有标题和正文深度的实质 section |
| `shared_navigation` | 每页都有主导航，且导航覆盖全部页面 |
| `no_broken_links` | 所有约定路由和页面内发现的本地链接都返回成功状态 |

审计会逐路由生成桌面与移动截图；`screenshots.routes` 记录每个页面的截图路径。只检查首页不算通过。

## Acceptance 类别

必须同时出现以下 `category`：

```text
build
interaction
keyboard
responsive
motion
accessibility
visual
```

`auto_check` 可使用：

| 值 | 审计含义 |
|---|---|
| `build` | 存在可服务的入口文件或构建产物 |
| `manual` | 必须人工核验，脚本不自动判通过 |
| `no_horizontal_overflow` | 两个视口都没有横向溢出 |
| `keyboard_focus` | Tab 能到达可见控件且焦点可见 |
| `reduced_motion` | `prefers-reduced-motion: reduce` 下没有持续动画/过渡 |
| `interactive_names` | 可见交互控件都有可访问名称 |
| `runtime_clean` | 无控制台错误、页面错误或失败请求 |
| `page_coverage` | 所有约定路由可直接访问并包含 `main` |
| `page_content_depth` | 每页至少 3 个有标题和正文深度的实质 section |
| `shared_navigation` | 每页都有主导航，且导航覆盖全部页面 |
| `no_broken_links` | 所有约定路由和页面内发现的本地链接都返回成功状态 |
| `visual_review` | 生成截图，但状态保持 `manual`，等待人工审阅 |

不要为了“全部通过”把交互和视觉审阅标成 `auto_check: build`。自动化证据和人工判断必须分开。

## 构图块：`layout.composition`

构建规格必须写明空间构图。它不是装饰说明，而是 DOM、几何关系和叠压行为的契约。`render_artifacts.py` 会拒绝缺少该块的 spec。

```json
{
  "composition_source": "fingerprint",
  "fingerprint_ids": ["tf-061", "tf-110", "tf-157"],
  "composition_family": "play-diorama",
  "signature": "play-diorama / cut-earth island / 种子标本 / 纸面叠压",
  "silhouette": "切土浮岛悬在纸面田野上，幼苗越出岛体",
  "anchor_object": "中央种子盘与季节刻度",
  "spatial_system": "一幅连续浮岛画布；城市节点沿岛缘轨道排布",
  "overlap_strategy": "交换单从标本田下缘叠上来，标本签互相错位",
  "depth_strategy": "土壤剖面与根须形成前后景遮挡",
  "shape_grammar": "切土剖面、弧形轨道、手绘根须、折角纸签",
  "material_transitions": "纸张→泥土→陶土→植物脉络",
  "visual_motifs": ["切土浮岛", "根须", "四季刻度", "城市轨道"],
  "motion_composition": "浮岛缓慢呼吸，筛选时标本签归位；减少动态时静止",
  "structural_breaks": [
    "幼苗越出 SVG 岛体边界",
    "城市节点沿轨道排列而非放入矩形 sidebar",
    "交换单从标本田下缘叠上来"
  ],
  "anti_uniformity": "不得用等宽卡片网格、普通表格或矩形 sidebar 承载主任务"
}
```

字段要求：

- `composition_source`：`fingerprint` 或 `principle-synthesis`；
- `fingerprint_ids`：来自 `directions.json`；只有原则合成时可为空，但必须写 `synthesis_reason`；
- `composition_family`、`signature`、`silhouette`、`anchor_object`、`spatial_system`、`overlap_strategy`、`depth_strategy`、`shape_grammar`、`anti_uniformity`：非空；
- `structural_breaks`：至少一条，必须是可观察的 DOM/几何行为，不能写“更有层次”“更不方正”这类空话；
- `material_transitions`、`visual_motifs`、`motion_composition` 建议填写，用于生成 prompt 和验收项；
- `anti_uniformity` 必须明确禁止等宽卡片网格、普通表格或矩形 sidebar 作为主任务结构。

如果多个候选方向，`composition_family` 和 `silhouette` 必须在方向之间可辨认地不同。

## 字段形状片段（不是布局模板）

下面只展示**字段形状和合同**，不是一套可复制的页面，也不是推荐骨架。每个片段彼此独立、故意来自不同任务层；任何 agent 都不得把它们拼成同一个页面，也不得沿用某个片段里的开场、导航或内容顺序。

字段名是硬合同；值只表示“这里必须写当前 brief 的具体决策”。如果片段与上面的字段表冲突，以字段表和 `validate_spec()` 为准。

### 片段 A：项目与置信度形状

```json
{
  "project": {"title": "<current brief title>", "summary": "<one-sentence scope>", "language": "en"},
  "confidence": {"level": "high", "score": 0.0, "reasons": ["<evidence>"], "assumptions": []},
  "brief": {"request": "<verbatim user request>", "language": "en"}
}
```

### 片段 B：方向与复用账本形状

复用账本是必填合同，不是叙事装饰。`open_slots` 必须是实现者要自行决定的内容，`new_moves` 必须是当前 brief 才成立的动作，`rejected_from_source` 必须点名一个被拒绝的源结构。

```json
{
  "directions": [
    {
      "id": "d1",
      "title": "<direction name>",
      "thesis": "<why this structure fits this task>",
      "tradeoff": "<what this direction gives up>",
      "anchor_pattern_id": "<one retrieved pattern>",
      "support_pattern_ids": ["<optional second pattern>"],
      "principle_ids": ["<principle>"],
      "chosen": true,
      "pattern_use": {
        "complete_layout": false,
        "open_slots": ["<decision 1>", "<decision 2>", "<decision 3>"],
        "new_moves": ["<brief-specific move 1>", "<brief-specific move 2>"],
        "rejected_from_source": ["<source move deliberately not used>"],
        "dimensions": [
          {
            "dimension": "outline",
            "source_type": "fingerprint",
            "source_id": "<id present in this direction>",
            "move": "<borrowed spatial idea, not a page copy>",
            "transformation": "<how this brief changes the idea>"
          }
        ]
      }
    }
  ]
}
```

`dimensions` 必须覆盖 `outline`、`anchor_object`、`information_order`、`navigation`、`interaction` 五项。每个具体来源最多贡献两项；至少两项必须来自 `principle` 或 `content_synthesis`。不要把五个维度都写成同一个 anchor。

### 片段 C：信息架构与构图形状

```json
{
  "information_architecture": [
    {"id": "<id>", "label": "<user-facing label>", "purpose": "<task>", "priority": 1, "content_objects": ["<object>"], "actions": ["<action>"]}
  ],
  "layout": {
    "opening": "<first perceptible object or state>",
    "primary_axis": "<decision path>",
    "navigation": "<how the axis stays reachable>",
    "rhythm": "<contrast of density or scale>",
    "counterpoint": "<where the rhythm breaks>",
    "regions": [{"id": "<id>", "role": "<role>", "priority": "primary"}],
    "mobile_transformation": "<how relationships change, not shrink>",
    "composition": {
      "composition_source": "fingerprint",
      "fingerprint_ids": ["<id>"],
      "composition_family": "<distinct family name>",
      "signature": "<recognizable spatial signature>",
      "silhouette": "<outer shape before text>",
      "anchor_object": "<real content object>",
      "spatial_system": "<canvas/track/stack/stage/route>",
      "overlap_strategy": "<what crosses what>",
      "depth_strategy": "<foreground/background logic>",
      "shape_grammar": "<edge and material system>",
      "anti_uniformity": "<what equal-width grid is forbidden>",
      "structural_breaks": ["<observable DOM or geometry break>"]
    }
  }
}
```

### 片段 D：站点与内容形状

```json
{
  "site_map": {"topology_id": "<relation name>", "scale": "standard", "navigation": ["<page id>"], "shared_shell": ["<item>", "<item>"], "cross_page_states": ["<state>", "<state>"]},
  "pages": [{"id": "<id>", "path": "/<path>/", "title": "<title>", "role": "<role>", "purpose": "<job>", "sections": [{"id": "<id>", "label": "<label>", "purpose": "<job>", "content_objects": ["<object>"], "actions": ["<action>"]}], "links_to": ["<page id>"]}],
  "content_inventory": [{"id": "<id>", "type": "<entity>", "count": 4, "fields": ["<field>", "<field>"]}]
}
```

### 片段 E：视觉、组件与交互形状

```json
{
  "visual_direction": {"style_id": "<id>", "concept": "<material metaphor>", "palette": {"background": "<hex>", "text": "<hex>", "accent": "<hex>"}, "typography": {"display": "<strategy>", "body": "<strategy>", "meta": "<strategy>"}, "shape": "<grammar>", "imagery": "<original asset plan>", "motion": "<state-led motion>"},
  "components": [{"id": "<id>", "name": "<name>", "states": ["default", "focus"], "behavior": "<real behavior>"}],
  "interactions": [{"id": "<id>", "trigger": "<trigger>", "result": "<result>", "keyboard": "<keyboard path>", "reduced_motion": "<reduced-motion behavior>"}]
}
```

### 片段 F：验收与失败边界形状

```json
{
  "acceptance_criteria": [{"id": "AC-01", "category": "build", "criterion": "<observable criterion>", "check": "<how to check>", "evidence": "<evidence>", "auto_check": "build"}],
  "don'ts": ["<specific failure mode for this brief>"]
}
```

## 反示例污染规则

这些规则用于防止文档示例变成隐式模板：

1. 任何示例都不得构成完整页面骨架；只允许字段形状、局部合同或单个决策片段。
2. 多个示例如果同时出现，不能共享同一套 `opening → 主体 → CTA` 顺序，也不能都指向同一种内容结构。
3. 示例值不是文案库。品牌、标题、对象名、状态和色板必须来自当前 brief。
4. 不要从示例里继承 section 数量、导航项、页面拓扑或响应式顺序；这些由当前内容模型和检索结果决定。
5. 如果你发现自己正在“照着某个示例改”，停止并把示例缩小为它对应的单个字段。

## 生成前检查

- `confidence.level` 不能是 `low`。
- 多方向时只允许一个 `chosen: true`。
- 每个组件状态都应与真实内容或流程有关，不要机械列表。
- 每个 `auto_check` 都必须对应 `audit_site.py` 支持的值。
- 视觉审阅项保持 `visual_review`，不要写成自动通过。
- 生成后运行 `render_artifacts.py`，它会检查 Markdown 章节、占位符和验收矩阵。
