---
name: ui-skill
description: Use when a user asks to design or build a website, web app, landing page, portfolio, dashboard, interactive experience, or UI from a short product idea, especially when the result needs a reusable design rationale, a structured build prompt, and a browser-tested, English-first multi-page frontend.
metadata:
  short-description: From one idea to a designed, tested interface
  version: "1.1.0"
---

# UI Skill

把一句话需求变成有依据、可构建、可验收的界面。核心不是挑一份模板，而是：

1. 把需求解析成可判断的设计约束；
2. 从蒸馏知识卡中检索并组合结构与原则；
3. 写出信息架构、布局、视觉、状态、交互、响应式和验收契约；
4. 按契约实现网页；
5. 用真实浏览器留下证据。

## 知识边界

运行时读取五层蒸馏知识：

- `knowledge/patterns.json`：39 张结构模式卡；
- `knowledge/principles.json`：12 张设计原则卡；
- `knowledge/styles.json`：14 个风格胶囊；
- `knowledge/negative-patterns.json`：12 个负向模式；
- `knowledge/template-fingerprints.json`：303 张视觉指纹，一一对应原始模板库。

303 份模板正文（`DESIGN.md`、`prompt.md`、README、品牌资产）**不进入运行时**，也不得为了“找参考”去搜索原始 `templates/`。但模板库没有被舍弃：每份模板都被蒸馏成一张可检索的视觉指纹，完整参与方向检索和空间构图组合。

- 指纹只描述空间轮廓、锚定对象、叠压/深度、形状语法、材料、字体行为、视觉母题和避免项，不包含模板正文、品牌、色板值、图片或代码。
- 模式卡决定任务结构与信息优先级；指纹决定空间构图；二者必须组合，不得把指纹当模板复刻。
- 多个候选方向必须首先在 `composition_family`、`silhouette` 和结构断点上不同，不能只是同一版换色。
- `provenance/` 只用于开发期来源追踪，不参与生成。
- 许可与来源说明见 `NOTICE.md`。

## 工作流

### 1. 解析需求

读取 `references/brief-spec.md`。把用户原话保留在 `request`，将七个维度写成 `{value, status, evidence}`，并生成检索用的英文分面标签。若用户明确说“只给方向 / 先看概念 / 不要生成网页”，同时写入 `delivery: {mode: "directions", evidence: 原话片段}`；这是交付阶段选择，不是低置信度。先写入工作目录：

```text
.ui-skill/brief.json
```

不要在这一阶段编造未提供的产品形态、受众或核心任务。可逆推断标为 `inferred`；为了继续推进而采用的假设标为 `assumed`，并写入 `assumptions`。

界面语言默认英文：无论用户原话是中文还是英文，默认写 `language: "en"`，页面文案、数据、状态、日期、ARIA 和错误信息都用英文。只有用户明确说出“中文 / 中文版 / 用中文 / Chinese”时，才写 `zh-CN`，并在 `project.language_evidence` 引用原话；只有明确要求“中英双语 / bilingual”时，才写 `zh-CN+en`。用户原话仍完整保留在 `request`。`language_intent` 是自动审计门槛：英文是默认，中文或双语必须由原话显式触发，不能靠页面里放几个中文词绕过。

`.ui-skill/directions.json` 中的 `language` 是有效界面语言；生成 DesignSpec 时必须沿用该值。检索层会忽略没有用户原话或 `language_evidence` 支持的 `zh-CN` 声明并回退到英文，防止中文请求被误判成中文界面。

### 2. 过置信度与检索

```bash
python3 "$SKILL_DIR/scripts/prepare.py" \
  --brief .ui-skill/brief.json \
  --out-dir .ui-skill
```

结果写入 `.ui-skill/confidence.json`、`.ui-skill/directions.json`，低置信度时还会写入 `.ui-skill/candidate-directions.md`。

- `mode=candidates`：**立即停止**。只给出候选方向、取舍和需要确认的问题；不要生成 `DESIGN.md`、`prompt.md`、`site/`，也不要声称已经选择方向。
- `mode=build`：继续。`confidence=medium` 时必须在设计说明和最终回复中列出可逆假设。
- 检索结果最多使用 3–5 张模式卡、2–3 张原则卡、1 个风格胶囊、1 个负向模式；每个方向最多 3 张视觉指纹。不要自行扩大上下文。
- 同一 brief 的候选方向必须优先选择不同的 `composition_family`，并在 `silhouette`、锚定对象或结构断点上可辨认地不同。
- 没有正向模式匹配时，按原则驱动合成，不要硬套无关模板或无关指纹；只匹配一个结构时，可以提供一个原则驱动的替代方向。
- `local`、`service`、`saas`、`product` 等泛化场景标签，以及 `browse`、`choose`、`discover` 等宽泛动词，只能作为辅助证据，不能单独把一张模式卡抬成 anchor。多任务命中时至少要有一个具体场景，或两个具体内容对象；否则继续检索或降级为原则驱动。
- 指纹检索为空时才使用 `composition_source: "principle-synthesis"`，并写明 `synthesis_reason`。

批量任务（一次做多个相似页面、案例或 landing）必须共享一个构图历史文件：

```bash
python3 "$SKILL_DIR/scripts/prepare.py" \
  --brief .ui-skill/brief.json \
  --out-dir .ui-skill \
  --history ../composition-history.json
```

`--history` 只记录 `composition_family`、一个匿名 brief id 和时间，不保存需求正文。每次构建完成后，`render_artifacts.py` 会把实际选中的家族写入同一文件；下一次检索会优先选择近期最少使用的可行家族。单次独立构建可以省略。推荐结果里的 `selection.recommendation.portfolio` 会说明是否启用了批量轮换。

### 3. 选择方向并写复用账本

`directions.json` 里的数组顺序不是优先级。每个方向都带有 `retrieval_rank`、`selection_evidence` 和 `reuse_budget`；推荐方向也只是有证据的推荐，不是自动选择。

多方向构建时必须：

1. 不要直接选 `directions[0]`，也不要把 `recommended_direction_id` 当成已选方向；
2. 比较 anchor fit、brief need coverage 和 fingerprint fit，写出真实的选择理由；
3. 在 DesignSpec 中只标记一个 `chosen: true`，并填写：
   - `selection.direction_id`；
   - `selection.rationale`；
   - `selection.evidence`；
   - `selection.accepted_tradeoff`；
   - `selection.rejected`，为每个未选方向写明理由；
4. 依据选中方向的 `reuse_budget` 写 `pattern_use`，而不是凭印象说“参考了某卡”。

`pattern_use` 的硬约束：

- `complete_layout: false`；
- 覆盖 `outline`、`anchor_object`、`information_order`、`navigation`、`interaction` 五个维度；
- 同一个具体来源最多贡献两个维度；
- 至少两个维度来自 `principle` 或 `content_synthesis`；
- anchor 不得同时拥有 `information_order`、`navigation`、`interaction`；
- 至少三个 `open_slots`、两个 `new_moves`、一个 `rejected_from_source`；
- 每个 `transformation` 必须说明针对当前 brief 的改写；出现 “copy / same as / unchanged / 原样 / 照抄” 即失败。

如果所有候选在 `composition_family`、`silhouette` 或结构断点上仍然相似，不要随便挑一个；改用原则驱动合成，或重新检索并说明原因。

### 4. 合成 DesignSpec

读取：

- `references/knowledge-system.md`：卡片如何组合；
- `references/design-reasoning.md`：从卡片到具体界面决策；
- `references/design-spec.md`：DesignSpec 完整字段；
- `references/prompt-contract.md`：prompt 与验收契约。

选定一个 anchor pattern，把其余模式作为辅助流程，而不是等权拼贴。将每张原则卡的规则转成可验收的具体决策。将模式卡的结构、视觉指纹的空间构图、风格胶囊的排版/材质策略、负向模式的失败风险一起写入 `.ui-skill/design-spec.json`。

`layout.composition` 是必填块，必须写明 `composition_source`、`fingerprint_ids`、`composition_family`、`signature`、`silhouette`、`anchor_object`、`spatial_system`、`overlap_strategy`、`depth_strategy`、`shape_grammar`、`anti_uniformity`、`structural_breaks`。没有它，`render_artifacts.py` 必须拒绝生成。

### 站点模型：默认 6–8 个真实页面，而不是一张长首页

标准网站、工作台和服务型产品默认必须规划 **6–8 个真实页面**，每页承担不同职责，而不是把首页拉长或把同一页复制多次。默认角色矩阵为：

1. 总览 / 定位页；
2. 索引 / 目录 / 比较页；
3. 详情 / 档案 / 单对象页；
4. 主任务 / 工具 / 表单页；
5. 方法 / 指南 / 编辑解释页；
6. 信任 / FAQ / 联系 / 运营透明页；
7. 可选：第二任务、比较、日志、价格、支持或记录页；
8. 可选：深层详情、历史、确认或回执页。

- 不是每个项目都机械凑满八页；但标准构建少于 6 页视为不合格。每增加一页都必须有独立标题、目的、内容对象、动作和 4–6 个实质 section，禁止用空壳页面凑数。
- 只有在用户明确要求“精简版 / 只要几页 / compact”时，才可采用 4 页的紧凑模式，并在 `site_map.scale: "compact"` 与 `site_map.compact_evidence` 中记录原话；不得自行降级。
- 每页至少 4 个实质 section；以长滚动、故事或编辑内容为主的页面至少 6 个，不能只有一个 hero 和一个页脚。
- 所有页面共享 header、主导航和 footer；导航必须覆盖全部页面。
- 选中对象、筛选条件、草稿和回执可跨页延续；直接打开深链并刷新仍可用。
- 禁止用弹窗、抽屉或折叠面板代替独立目录页、详情页、任务页或解释页。

这个多页模型是对 303 份模板的蒸馏，而不是舍弃模板库：模板的丰富内容被压缩成“页面角色 + 内容密度 + 构图指纹”，运行时通过模式卡检索组合，不读取模板正文。

关键要求：

- 从真实内容对象和主任务开始，不先画通用 hero。
- 先实现 `silhouette` 和 `anchor_object`，再安放标题、筛选和操作；至少一个真实内容对象要跨栏、越界、裁切或叠压。
- 主任务不得退化为等宽卡片网格、普通表格或“矩形 sidebar + 卡片表单”；换色、圆角和阴影不算非方正构图。
- 视觉色板、字体和图形必须是本需求的原创组合；颜色需写明用途与对比策略。
- 至少覆盖默认、悬停、焦点、禁用、加载、空、错误、成功中与体验相关的状态。
- 每个交互写明键盘路径和 `prefers-reduced-motion` 行为。
- 响应式要重排信息优先级，不是缩小桌面稿。
- 验收标准必须包含 `build/interaction/keyboard/responsive/motion/accessibility/visual`；自动化检查优先使用脚本支持的 `auto_check`。

### 5. 生成契约

```bash
python3 "$SKILL_DIR/scripts/render_artifacts.py" \
  --spec .ui-skill/design-spec.json \
  --history ../composition-history.json
```

批量任务要传与 prepare 相同的 `--history`；单次构建可省略。

生成 `DESIGN.md`、`prompt.md`、`direction-selection.md`。如果校验失败，修正 DesignSpec 后重跑；不要绕过校验。

### 6. 实现网页

按 `prompt.md` 实现可真实运行的 `site/`。默认采用无依赖的静态 `HTML + CSS + JavaScript`，除非用户明确要求框架。实现必须：

- 为 `pages` 中的每个路由生成真实页面文件或可服务路由，不能只做首页加 anchor；
- 每页有独立标题、主任务和至少 4 个实质 section；长滚动页面至少 6 个；
- 共享 header、主导航和 footer，导航链接覆盖全部页面；
- 目录、详情、任务、解释页各自承担不同职责，不能互相复制；
- 内容对象在页面之间保持一致：同一医生、货柜、藏品或事件在索引页与详情页使用同一数据；
- 使用语义化 HTML、原生可操作控件、可见焦点和可访问名称；
- 每个顶层 section 必须写 `data-section-role`（opening/index/compare/detail/task/method/story/proof/trust/cta/utility/other 之一），供结构近邻审计读取；
- 包含足够演示数据，明确标注演示性质，不伪造服务器成功；
- 在桌面与移动端都保持核心任务完整；
- 不用外部图片或来源模板资产来填充视觉；
- 让动效服务于状态和关系，并提供减少动态效果路径。

### 7. 浏览器自检

读取 `references/build-and-verify.md`，先确认页面能通过 HTTP 运行，再执行自动审计和人工视觉审阅。

```bash
python3 "$SKILL_DIR/scripts/audit_site.py" \
  --site site \
  --spec .ui-skill/design-spec.json \
  --out verification/report.json \
  --screenshots verification/screenshots
```

只有同时满足以下条件才可报告自动验证通过：

- 命令退出码为 0；
- `verification/report.json` 中 `summary.failed == 0`；
- `report.checks.runtime_clean == true`；
- `report.checks.language_intent == true`；
- 桌面 `1440×900` 与移动 `390×844` 截图都已生成；
- `page_coverage`、`page_content_depth`、`shared_navigation`、`no_broken_links` 全部为 `true`；
- 每个路由都生成了 `{route}-desktop.png` 与 `{route}-mobile.png`；标准构建应覆盖 6–8 个路由。

然后运行结构复用审计，检查本次构建的账本和首页骨架是否与同批案例近重复：

```bash
python3 "$SKILL_DIR/scripts/reuse_audit.py" \
  --suite . \
  --require-ledger \
  --out verification/reuse-report.json \
  --markdown verification/reuse-report.md
```

单次构建可以只检查账本；批量回归还必须检查 `first_direction_share`、`dominant_family_share` 和 `near_duplicate_rate`。只有 `gate.pass` 为 true 才能报告结构复用审计通过。

然后实际查看根页面截图和每个路由的桌面/移动截图，按验收矩阵记录人工视觉审阅。不能把 `manual` 或 `visual_review` 自动记为通过；如果无法查看截图，必须明确说视觉审阅尚未完成。

交互测试必须随多页架构一起写，不能沿用旧单页脚本：

- 覆盖每一条路由：跨页导航、深链参数、页间状态延续、刷新恢复；
- 每条路由至少断言一个只属于该页的职责（目录的比较、详情的单点数据、任务页的提交），防止四页其实是同一页复制；
- 截图命名带路由或状态前缀（`interaction-<route|state>-desktop.png`），旧版本的截图先清理再重跑，避免报告和截图对不上；
- 测试脚本以 `path.resolve(__dirname, '..')` 定位站点，保证交付副本和原始测试目录都能直接重跑；
- 报告里的通过数必须来自本次运行；架构改过而测试没改时，旧通过数无效。

## 低置信度输出

低置信度不是失败，而是需要用户做一次方向选择。只输出 2–3 个候选方向，每个包含：

- 结构假设与适用理由；
- 主要取舍；
- 一个需要用户回答的问题；
- 明确说明尚未生成设计稿或网页。

## 完成标准

构建完成必须留下：

```text
.ui-skill/brief.json
.ui-skill/confidence.json
.ui-skill/directions.json
.ui-skill/design-spec.json
DESIGN.md
prompt.md
direction-selection.md
site/
verification/report.json
verification/reuse-report.json
verification/interaction-test.js
verification/interaction-report.json
verification/screenshots/desktop.png
verification/screenshots/mobile.png
verification/screenshots/*-desktop.png
verification/screenshots/*-mobile.png
```

最终回复说明方向、关键假设、实现路径、自动检查结果和仍需人工确认的部分。没有运行测试或浏览器审计时，不得声称“已完成”或“已验证”。
