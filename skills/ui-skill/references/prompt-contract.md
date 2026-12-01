# Prompt Contract：让构建 agent 不需要猜设计

`prompt.md` 是给实现 agent 的精确构建契约，不是灵感摘要。它必须能独立回答：做什么、怎么排、用什么视觉语法、有哪些状态、怎么交互、如何响应式、如何验收。

## 必需章节

`render_artifacts.py` 会校验以下章节标题（`##` 级别）：

```text
Brief
Confidence and Direction
Information Architecture
Layout and Composition
Pattern Reuse Ledger
Visual Direction
Content Model
Stack and Variables
Pages and Sections
Component States
Interactions
Responsive Behavior
Accessibility
Assets
Build and Verification
Acceptance Criteria
Don'ts
```

缺少任何章节、出现未定义的 `[VARIABLE]` 占位符，或包含 `TBD`/`TODO`，都视为失败。

`Layout and Composition` 还必须包含 `silhouette`、`anchor_object`、`structural_breaks` 和去方正约束；只有颜色、圆角、阴影的改动不构成通过。

## Brief

必须保留：

- 用户原始请求；
- 项目摘要；
- 界面语言（默认 `en`；`zh-CN` 必须来自明确中文请求，`zh-CN+en` 必须来自明确双语请求）；
- 英文默认时必须明确列出：导航、标题、正文、演示数据、日期、错误/空状态、元数据、图片替代文本和 ARIA 名称全部使用英文；
- 主任务；
- 受众；
- 演示数据边界。

不要在 prompt 里把用户需求改写成模板名称。模式只出现在设计依据中。

## Confidence and Direction

必须写：

- 置信度等级与关键维度状态；
- 可逆假设（medium 必填，high 如无则写“无额外假设”）；
- 选中方向的标题、thesis、tradeoff；
- 可能的负向风险。

这一节要让实现者知道哪些部分是事实，哪些是暂定选择。

## Information Architecture

每个区块包含：

- `label`：用户能理解的区块名；
- `purpose`：该区块完成什么任务；
- `content_objects`：真实内容对象；
- `actions`：用户可执行的动作；
- `priority`：主/次/支持。

不要把 IA 写成页面目录树；IA 是信息与任务之间的关系。

## Layout and Composition

必须把 `layout.composition` 翻译成可执行的构建指令，至少写：

- `silhouette`：一眼可辨认的空间轮廓；
- `anchor_object`：必须真实出现并与主任务发生关系的主对象；
- `spatial_system`：连续画布、轨道、叠页、展台或路线，以及越界规则；
- `overlap_strategy` / `depth_strategy`：前后景、叠压和裁切；
- `shape_grammar` / `material_transitions`：边缘、弧线、折角和材料系统；
- `visual_motifs`：与内容相关的原创图形母题；
- `structural_breaks`：至少一个真实内容对象跨栏、越界、裁切或叠压；
- opening、primary axis、navigation、rhythm、counterpoint、regions、mobile transformation。

必须明确写出：

1. 先实现轮廓和锚定对象，再安放标题、筛选和操作；不得先做通用网格再贴装饰。
2. 至少一个真实内容对象要跨栏、越界、裁切或叠压，并承载信息或交互。
3. 主任务不得完全由等宽卡片网格、普通表格或矩形 sidebar 承载。
4. 统一圆角、统一阴影、换色或加渐变不算实现非方正构图。
5. 移动端必须重新编排空间关系，不能只把桌面栏位压成一列矩形。

必须明确“不要把布局做成通用 header + hero + 三张功能卡”这类具体禁止项。

## Pattern Reuse Ledger

这一节必须让实现者能核对“检索到的模式如何被改写”，而不是让他们猜。至少写：

- 选中方向引用了哪些 pattern / fingerprint / principle，以及各自贡献哪个维度；
- 五个维度 `outline`、`anchor_object`、`information_order`、`navigation`、`interaction` 分别来自哪里；
- 每个被借用动作针对当前 brief 的 `transformation`；
- 至少三个 `open_slots`：实现者必须自行决定、不能从来源继承的空位；
- 至少两个 `new_moves`：只有当前内容模型才成立的新动作；
- 至少一个 `rejected_from_source`：明确不采用的源结构；
- 最多两个维度来自同一个具体来源；至少两个维度来自 `principle` 或 `content_synthesis`；
- anchor 不得同时拥有 `information_order`、`navigation`、`interaction` 三个结构维度；
- `complete_layout` 必须为 `false`。

写法要求：

- 不要写“参考了某模板的风格”这类无法审计的话；
- 不要把来源卡的名字当成设计理由；
- 不要从示例文档复制任何 section 顺序或页面骨架；
- `open_slots` 必须真的留给实现者，不能先写答案再声称是开放决策。

## Visual Direction

必须包含：

- 视觉概念/材料隐喻；
- palette 中每个角色的用途；
- display/body/meta 字体策略；
- 形状语言；
- 影像策略；
- 动效策略。

色板要有实际值；字体可以写系统字体、本地字体或授权字体，不要假装已经加载了未存在的资源。

## Content Model

至少列出 2 个演示对象，每个对象有 `id`、`type`、`fields`。写清：

- 内容语气；
- 哪些是演示数据；
- 无后端时的提交边界。

## Stack and Variables

写明技术栈、构建/运行方式、文件清单和可替换变量。默认静态 HTML/CSS/JS；若使用框架，写明真实构建命令和产物目录。

变量键必须是大写 token（如 `BRAND`、`CITY`），不能重复，不能有未声明变量。

## Pages and Sections

这里必须给出完整的站点契约，而不是一句“做一个首页”：

- 先用表格列出全部路由：`Page | Route | Role | Sections | Links`；
- 写明共享外壳：header、主导航、footer、演示状态提示；
- 逐页说明 `role` 和 `purpose`，每页至少 4 个实质 section；
- 每个 section 写明标签、目的、内容对象、用户动作和优先级；
- 说明哪些内容对象在索引页、详情页和任务页之间复用；
- 说明跨页状态：筛选条件、选中对象、草稿、预约/回执如何延续；
- 明确深链和刷新行为；
- 标准构建明确规划 6–8 个互联页面，每页至少 4 个实质 section；只有用户明确要求精简版时可用 4 页，并记录 `compact_evidence`；
- 禁止用弹窗、抽屉或折叠面板代替独立目录页、详情页或任务页；
- 移动端是同一内容模型和同一组路由的重新编排，不是删掉页面。

长滚动页面（landing、story、editorial）至少 6 个 section；不能只有一个 hero、一段文案和页脚。

## Component States

每个组件至少说明相关状态：default、hover、focus、selected/active、disabled、loading、empty、error、success。不要机械给所有组件加无关状态；状态要对应真实流程。

## Interactions

每个交互必须包含：

- trigger；
- result；
- keyboard；
- reduced_motion。

鼠标、键盘和触摸应能完成同一组主要任务。没有后端时，说明本地状态如何结束。

## Responsive Behavior

写断点、优先内容、导航变化。移动端要重排信息层级，不是隐藏桌面内容或缩小字号。明确哪个主行动始终可达。

## Accessibility

至少写：

- 对比度；
- 键盘；
- 焦点；
- 语义；
- 减少动态效果；
- 触摸目标。

不要把“用颜色表示状态”作为唯一方案。

## Assets

只允许：

- 原创 CSS/SVG 图形；
- 用户提供或明确授权的资产；
- 可合法使用的自托管字体。

不得引用来源模板图片、品牌资产或未经授权的外部图库。

## Build and Verification

写明：

- 如何启动/服务页面；
- 若要构建，真实构建命令与输出目录；
- 浏览器审计命令；
- 在什么条件下才算自动验证通过；
- 人工视觉审阅仍待完成。

## Acceptance Criteria

必须生成 Markdown 表格，表头固定为：

```markdown
| ID | Category | Criterion | Check | Evidence |
|---|---|---|---|---|
```

每个 ID 必须唯一，且覆盖 `build/interaction/keyboard/responsive/motion/accessibility/visual`。推荐加一条 `runtime_clean`。

## Don'ts

至少包含：

- 禁止通用首屏/等权卡片墙；
- 禁止复制来源模板；
- 禁止伪造真实提交、支付、实时状态；
- 禁止颜色唯一状态；
- 与当前方向有关的特定失败模式。

## 交付前命令

```bash
python3 "$SKILL_DIR/scripts/render_artifacts.py" \
  --spec .ui-skill/design-spec.json
```

成功后检查：

```text
DESIGN.md
prompt.md
direction-selection.md
```

如果 `prompt.md` 校验失败，修正 `design-spec.json`，不要直接手改生成文件后重跑脚本。
