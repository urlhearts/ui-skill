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

## 完整结构示例

以下示例展示字段形状，并假定用户明确要求了中文界面；默认英文模式应把示例中的输出字段改为英文，只有 `brief.request` 保留原话。不要复制其中的品牌、文案或色板到另一个需求；要根据当前 brief 重新创作。

```json
{
  "schema_version": 1,
  "project": {
    "title": "潮线晚宴",
    "summary": "面向本地晚餐客人的海鲜菜单与预约体验。",
    "language": "zh-CN",
    "language_evidence": "请用中文"
  },
  "brief": {
    "request": "请用中文做一个面向本地晚餐客人的海鲜餐厅网站，能看菜单并预约，暖色编辑感。",
    "language": "zh-CN",
    "language_evidence": "请用中文",
    "subject": {"value": "海鲜餐厅", "status": "explicit", "evidence": "海鲜餐厅"},
    "product_form": {"value": "网站", "status": "explicit", "evidence": "网站"},
    "audience": {"value": "本地晚餐客人", "status": "inferred", "evidence": "本地晚餐客人"},
    "primary_job": {"value": "查看菜单并预约", "status": "inferred", "evidence": "看菜单并预约"},
    "core_objects": {"value": ["菜单", "预约时段"], "status": "inferred", "evidence": "菜单、预约"},
    "state_model": {"value": "本地预约确认", "status": "assumed", "evidence": "无后端信息"},
    "constraints": {"value": ["暖色", "编辑感"], "status": "explicit", "evidence": "暖色编辑感"},
    "tone": ["warm", "editorial"],
    "job_tags": ["browse", "book", "order"],
    "scenario_tags": ["restaurant", "local", "hospitality"],
    "content_shapes": ["menu", "booking", "story"],
    "avoid": ["dark", "generic hero cards"],
    "unknowns": [],
    "contradictions": [],
    "assumptions": ["预约仅保存在当前浏览器会话"]
  },
  "confidence": {
    "level": "high",
    "score": 0.82,
    "reasons": ["主体和页面形态明确"],
    "assumptions": ["预约仅保存在当前浏览器会话"],
    "dimensions": {}
  },
  "directions": [
    {
      "id": "D1",
      "title": "菜单账本 × 暖调编辑",
      "thesis": "以菜单账本承载浏览主轴，把预约作为附着在餐段上的第二任务。",
      "fit": 1.0,
      "tradeoff": "需要原创内容编排，不能堆通用营销区块。",
      "anchor_pattern_id": "menu-ledger",
      "support_pattern_ids": ["booking-calendar"],
      "principle_ids": ["task-first", "state-visibility", "responsive-recomposition"],
      "style_id": "warm-editorial",
      "chosen": true
    }
  ],
  "information_architecture": [
    {
      "id": "menu",
      "label": "今日菜单",
      "purpose": "让客人先看到可点的菜与价格，并展开食材说明。",
      "priority": 1,
      "content_objects": ["菜单项", "餐段"],
      "actions": ["浏览菜单", "筛选餐段"]
    },
    {
      "id": "booking",
      "label": "预约今晚",
      "purpose": "把可用时段和确认结果放在同一条低摩擦路径上。",
      "priority": 2,
      "content_objects": ["预约时段"],
      "actions": ["选择时段", "确认本地预约"]
    }
  ],
  "layout": {
    "opening": "首屏是一条可扫描的菜单账本，右侧嵌入今日预约条。",
    "primary_axis": "从餐段标题到菜单条目，再到预约确认。",
    "navigation": "顶部保留菜单、预约、到店三个锚点。",
    "rhythm": "宽菜单行与窄厨房注记交替。",
    "counterpoint": "一张裁切的原创食材图形打破行式节奏。",
    "regions": [
      {"id": "menu-ledger", "role": "菜单主索引", "priority": "primary"},
      {"id": "booking-strip", "role": "预约时段", "priority": "secondary"},
      {"id": "kitchen-note", "role": "食材故事", "priority": "supporting"}
    ],
    "mobile_transformation": "菜单保持单列，餐段变为横向筛选带，预约入口固定在底部。"
  },
  "visual_direction": {
    "style_id": "warm-editorial",
    "concept": "海风晒过的纸张与鱼市标签",
    "palette": {
      "surface": "#F4EFE5",
      "surface_alt": "#E5D8C7",
      "text": "#1F241F",
      "muted": "#6C655B",
      "accent": "#B54E32",
      "support": "#4E6A5A"
    },
    "typography": {
      "display": "自托管衬线展示字体，600",
      "body": "系统无衬线，400/500",
      "meta": "等宽或表格数字，500"
    },
    "shape": "开放行、粗细交替分割线和纸标签；不用圆角卡片网格。",
    "imagery": "用 CSS/SVG 绘制潮线、食材印记和纸标签，不使用图库。",
    "motion": "筛选 160ms 淡入；确认 220ms 展开；减少动态效果时立即切换。"
  },
  "content": {
    "voice": "短句、具体食材和少量海风意象，不写夸张营销语。",
    "objects": [
      {"id": "dish-1", "type": "菜单项", "fields": {"name": "炭烤鲭鱼", "price": "¥88", "note": "紫苏、青柠"}},
      {"id": "slot-1", "type": "预约时段", "fields": {"time": "18:30", "seats": "剩余 4 位"}}
    ],
    "demo_note": "所有餐厅、菜品、价格和位置均为演示数据。"
  },
  "components": [
    {
      "id": "menu-row",
      "name": "菜单条目",
      "states": ["default", "hover", "focus", "selected", "disabled"],
      "behavior": "点击展开食材说明；键盘 Enter 与 Space 均可触发。"
    },
    {
      "id": "booking-strip",
      "name": "预约条",
      "states": ["default", "loading", "success", "error", "empty"],
      "behavior": "选择时段后在本地生成确认，不提交到服务器。"
    }
  ],
  "interactions": [
    {
      "id": "filter-menu",
      "trigger": "点击餐段标签",
      "result": "菜单行按餐段过滤并保持当前焦点",
      "keyboard": "Tab 到标签，Enter/Space 切换",
      "reduced_motion": "即时切换，无位移动画"
    }
  ],
  "responsive": {
    "breakpoints": {"desktop": ">= 1024px", "tablet": "640-1023px", "mobile": "< 640px"},
    "priorities": ["移动端先显示今日餐段", "预约入口保持可达", "厨房故事排在菜单之后"],
    "navigation": "移动端使用顶部锚点和底部预约按钮，不复制桌面双栏。"
  },
  "accessibility": {
    "contrast": "正文至少 4.5:1，大字号至少 3:1。",
    "keyboard": "筛选、菜单展开和预约控件全部可键盘操作。",
    "focus": "2px accent 焦点环，3px offset。",
    "semantics": "使用 main、nav、section、button、label 和 aria-live。",
    "motion": "实现 prefers-reduced-motion，不阻塞操作。",
    "targets": "触摸目标至少 44×44px。"
  },
  "technology": {
    "stack": "静态 HTML + CSS + vanilla JavaScript",
    "build": "无需安装依赖；直接服务 site/index.html",
    "files": ["site/index.html", "site/styles.css", "site/app.js"]
  },
  "assets": [
    "原创 CSS/SVG 潮线与纸标签",
    "字体使用系统字体或已授权本地字体"
  ],
  "variables": [
    {"key": "BRAND", "description": "餐厅名", "default": "潮线晚宴"},
    {"key": "CITY", "description": "城市", "default": "青岛"},
    {"key": "PRIMARY_CTA", "description": "主行动", "default": "预约今晚"}
  ],
  "acceptance_criteria": [
    {"id": "AC-01", "category": "build", "criterion": "静态入口可服务", "check": "打开 site/index.html", "evidence": "审计导航", "auto_check": "build"},
    {"id": "AC-02", "category": "interaction", "criterion": "菜单筛选与预约确认可用", "check": "点击、键盘均能完成", "evidence": "操作记录", "auto_check": "manual"},
    {"id": "AC-03", "category": "keyboard", "criterion": "主要操作可键盘到达", "check": "Tab 顺序与焦点可见", "evidence": "键盘检查", "auto_check": "keyboard_focus"},
    {"id": "AC-04", "category": "responsive", "criterion": "两种视口无横向溢出", "check": "1440 与 390 宽度检查", "evidence": "审计结果", "auto_check": "no_horizontal_overflow"},
    {"id": "AC-05", "category": "motion", "criterion": "减少动态效果生效", "check": "prefers-reduced-motion 检查", "evidence": "审计结果", "auto_check": "reduced_motion"},
    {"id": "AC-06", "category": "accessibility", "criterion": "交互控件有可访问名称", "check": "按钮和链接检查", "evidence": "审计结果", "auto_check": "interactive_names"},
    {"id": "AC-07", "category": "build", "criterion": "运行时无错误", "check": "控制台、页面和资源检查", "evidence": "审计结果", "auto_check": "runtime_clean"},
    {"id": "AC-08", "category": "visual", "criterion": "首屏体现菜单主轴和预约路径", "check": "桌面与移动截图审阅", "evidence": "截图", "auto_check": "visual_review"}
  ],
  "don'ts": [
    "不要做通用 header + hero + 三张功能卡。",
    "不要声称真实预约已提交或使用真实餐厅数据。",
    "不要用颜色作为唯一状态信号。"
  ]
}
```

## 生成前检查

- `confidence.level` 不能是 `low`。
- 多方向时只允许一个 `chosen: true`。
- 每个组件状态都应与真实内容或流程有关，不要机械列表。
- 每个 `auto_check` 都必须对应 `audit_site.py` 支持的值。
- 视觉审阅项保持 `visual_review`，不要写成自动通过。
- 生成后运行 `render_artifacts.py`，它会检查 Markdown 章节、占位符和验收矩阵。
