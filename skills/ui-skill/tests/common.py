from __future__ import annotations

from copy import deepcopy


def high_brief() -> dict:
    return {
        "request": "请用中文：做一个面向本地晚餐客人的海鲜餐厅网站，能看菜单并预约，暖色编辑感。",
        "language": "zh-CN",
        "language_evidence": "请用中文",
        "subject": {"value": "海鲜餐厅", "status": "explicit", "evidence": "海鲜餐厅"},
        "product_form": {"value": "餐厅网站", "status": "explicit", "evidence": "网站"},
        "audience": {"value": "本地晚餐客人", "status": "inferred", "evidence": "本地晚餐客人"},
        "primary_job": {"value": "查看菜单并预约", "status": "inferred", "evidence": "看菜单并预约"},
        "core_objects": {"value": ["菜单", "预约时段"], "status": "inferred", "evidence": "菜单、预约"},
        "state_model": {"value": "本地预约确认", "status": "inferred", "evidence": "预约"},
        "constraints": {"value": ["暖色", "编辑感"], "status": "explicit", "evidence": "暖色编辑感"},
        "tone": ["warm", "editorial"],
        "job_tags": ["book", "browse", "order"],
        "scenario_tags": ["restaurant", "local", "hospitality"],
        "content_shapes": ["menu", "booking", "story"],
        "avoid": ["dark", "generic hero cards"],
        "unknowns": [],
        "contradictions": [],
        "assumptions": ["菜单与预约作为同一条访客路径，不另建账户系统"],
    }


def medium_brief() -> dict:
    brief = deepcopy(high_brief())
    brief["primary_job"] = {"value": "了解餐厅并完成一次预约", "status": "assumed", "evidence": "未明说，按常见餐厅网站推断"}
    brief["audience"] = {"value": "本地晚餐客人", "status": "assumed", "evidence": "可由本地餐厅主体推断"}
    return brief


def monitor_brief() -> dict:
    return {
        "request": "做一个面向运维团队的实时事件工作台，按严重度处理，深色技术感。",
        "language": "zh-CN",
        "subject": {"value": "运维事件工作台", "status": "explicit", "evidence": "运维事件工作台"},
        "product_form": {"value": "Web 应用", "status": "explicit", "evidence": "工作台"},
        "audience": {"value": "运维团队", "status": "explicit", "evidence": "面向运维团队"},
        "primary_job": {"value": "监控、分诊并处理事件", "status": "inferred", "evidence": "实时事件、按严重度处理"},
        "core_objects": {"value": ["事件", "指标", "处理状态"], "status": "inferred", "evidence": "事件工作台"},
        "state_model": {"value": "本地状态变更与确认", "status": "inferred", "evidence": "处理"},
        "constraints": {"value": ["深色", "技术感", "实时"], "status": "explicit", "evidence": "深色技术感"},
        "tone": ["technical", "calm", "dense"],
        "job_tags": ["monitor", "triage", "operate"],
        "scenario_tags": ["saas", "operations", "analytics"],
        "content_shapes": ["metrics", "incidents", "time-series"],
        "avoid": ["marketing hero", "decorative bento"],
        "unknowns": [],
        "contradictions": [],
        "assumptions": ["无后端，状态只在当前浏览器会话内演示"],
    }


def patterns() -> list[dict]:
    return [
        {
            "id": "control-desk",
            "name": "任务控制台",
            "summary": "把实时状态压缩成可扫描的任务场。",
            "job_tags": ["monitor", "triage", "operate"],
            "scenario_tags": ["saas", "operations", "analytics"],
            "content_shapes": ["metrics", "incidents", "time-series"],
            "composition_family": "control-desk",
            "visual_affinities": ["technical", "dense", "calm"],
            "structure": ["状态带先于标题", "异常队列成为主路径"],
            "navigation": ["按任务切换"],
            "interactions": ["筛选", "下钻", "确认"],
            "responsive": ["移动端先保留状态摘要和单队列"],
            "accessibility": ["图表提供文本摘要"],
            "anti_patterns": ["暗色仪表盘模板复制"],
            "match_tags": ["dashboard", "saas", "operations"],
            "source_count": 12,
        },
        {
            "id": "signal-field",
            "name": "信号场",
            "summary": "用连续信号和局部读数建立监控空间。",
            "job_tags": ["monitor", "operate"],
            "scenario_tags": ["operations", "analytics"],
            "content_shapes": ["metrics", "time-series", "signals"],
            "composition_family": "continuous-signal-band",
            "visual_affinities": ["technical", "atmospheric"],
            "structure": ["连续场作为主背景", "读数附着在局部"],
            "navigation": ["时间窗口切换"],
            "interactions": ["缩放", "定位"],
            "responsive": ["移动端聚焦单个时间窗"],
            "accessibility": ["信号变化同时提供数值"],
            "anti_patterns": ["霓虹渐变仪表盘"],
            "match_tags": ["monitoring", "analytics"],
            "source_count": 7,
        },
        {
            "id": "triage-queue",
            "name": "分诊队列",
            "summary": "以严重度和处理阶段组织行动队列。",
            "job_tags": ["triage", "operate"],
            "scenario_tags": ["operations", "service"],
            "content_shapes": ["incidents", "tickets", "queues"],
            "composition_family": "triage-queue",
            "visual_affinities": ["calm", "precise"],
            "structure": ["队列是首屏主角", "详情按需展开"],
            "navigation": ["按阶段筛选"],
            "interactions": ["分配", "升级", "关闭"],
            "responsive": ["移动端保留单列行动流"],
            "accessibility": ["严重度有文字标签"],
            "anti_patterns": ["卡片墙"],
            "match_tags": ["support", "admin", "operations"],
            "source_count": 5,
        },
        {
            "id": "indexed-catalog",
            "name": "索引目录",
            "summary": "让对象、筛选和阅读路径同时成立。",
            "job_tags": ["browse", "compare"],
            "scenario_tags": ["directory", "archive", "shop"],
            "content_shapes": ["cards", "records", "filters"],
            "composition_family": "open-index-ledger",
            "visual_affinities": ["editorial", "precise", "minimal"],
            "structure": ["首屏出现真实目录对象", "筛选与对象共享一条阅读轴"],
            "navigation": ["分类与搜索"],
            "interactions": ["筛选", "排序", "打开详情"],
            "responsive": ["移动端保留搜索和单列索引"],
            "accessibility": ["筛选结果数量用 live region"],
            "anti_patterns": ["只有标题和搜索框的空首屏"],
            "match_tags": ["directory", "catalog", "blog", "ecommerce"],
            "source_count": 20,
        },
        {
            "id": "playable-instrument",
            "name": "可玩乐器",
            "summary": "把产品核心能力变成一个可以直接操作的对象。",
            "job_tags": ["play", "create"],
            "scenario_tags": ["music", "toy", "creative"],
            "content_shapes": ["controls", "sound", "presets"],
            "composition_family": "single-object-instrument",
            "visual_affinities": ["playful", "tactile"],
            "structure": ["核心对象占据首屏", "控件围绕对象而不是放在页头"],
            "navigation": ["预设与模式"],
            "interactions": ["点击", "拖拽", "键盘"],
            "responsive": ["移动端优先保留单手势操作"],
            "accessibility": ["键盘可触发主要声音动作"],
            "anti_patterns": ["用视频伪装可玩体验"],
            "match_tags": ["toy", "music", "audio", "game"],
            "source_count": 9,
        },
    ]


def principles() -> list[dict]:
    return [
        {
            "id": "task-first",
            "name": "任务先于装饰",
            "use_when": ["monitor", "book", "order", "browse", "play"],
            "rule": "首屏必须出现核心对象或核心动作。",
            "moves": ["把最重要的任务对象放入首屏", "减少与任务无关的营销层"],
            "evaluation": ["新访客能否在五秒内说出下一步"],
            "avoid": ["只有标题和按钮的首屏"],
        },
        {
            "id": "reading-path",
            "name": "明确阅读路径",
            "use_when": ["browse", "editorial", "learn", "story"],
            "rule": "用位置、尺度和节奏规定视线先后。",
            "moves": ["建立主阅读轴", "用一个反向区域形成节奏"],
            "evaluation": ["遮住颜色后仍能看出层级"],
            "avoid": ["所有模块同等权重"],
        },
        {
            "id": "state-completeness",
            "name": "状态完整",
            "use_when": ["book", "order", "monitor", "form", "play"],
            "rule": "每个会变化的控件和流程都要有完整状态。",
            "moves": ["列出默认、悬停、焦点、禁用、加载、成功、错误", "让状态可读而不只靠颜色"],
            "evaluation": ["每个交互都有可见反馈和恢复方式"],
            "avoid": ["按钮点击后没有反馈"],
        },
        {
            "id": "accessible-default",
            "name": "默认可访问",
            "use_when": ["all"],
            "rule": "语义、键盘、焦点、对比和触摸目标从第一版就成立。",
            "moves": ["用原生控件", "为动态区域提供 live region", "保留减少动态效果路径"],
            "evaluation": ["Tab 能到达所有操作且焦点可见"],
            "avoid": ["div 按钮", "仅靠颜色表达状态"],
        },
        {
            "id": "density-fit",
            "name": "密度匹配任务",
            "use_when": ["monitor", "directory", "dashboard", "editorial"],
            "rule": "信息密度服务于任务速度，而不是视觉风格。",
            "moves": ["按主要任务决定首屏信息量", "为高密度内容提供分组和摘要"],
            "evaluation": ["移动端不是简单压缩桌面"],
            "avoid": ["所有页面都做成疏朗营销页"],
        },
        {
            "id": "material-coherence",
            "name": "材质与主题一致",
            "use_when": ["all"],
            "rule": "字体、色彩、形状和图像要共同解释主题。",
            "moves": ["从主题提炼一到两个材料隐喻", "让装饰元素承担结构作用"],
            "evaluation": ["换掉主题后视觉语言是否失去理由"],
            "avoid": ["通用玻璃卡片和渐变"],
        },
    ]


def styles() -> list[dict]:
    return [
        {
            "id": "warm-editorial",
            "name": "暖色编辑",
            "use_when": ["restaurant", "local", "story", "craft"],
            "tone_tags": ["warm", "editorial"],
            "typography": "有性格的展示字体配合清晰正文字体",
            "palette_strategy": "纸张底色、深色文字、单一暖色强调",
            "surface": "少量真实纸张或印刷感层次",
            "shape": "以边界、留白和错位建立节奏",
            "imagery": "原创摄影或代码绘制的材料细节",
            "motion": "短促、克制，强调内容进入",
            "avoid": ["无意义的弧线卡片"],
        },
        {
            "id": "technical-calm",
            "name": "技术冷静",
            "use_when": ["saas", "operations", "analytics", "security"],
            "tone_tags": ["technical", "calm", "dense"],
            "typography": "紧凑但可读的界面字体与等宽数据字体",
            "palette_strategy": "低饱和表面、清晰层级、单点信号色",
            "surface": "以分隔线和层级块代替重阴影",
            "shape": "矩形、带状、可扫描的网格",
            "imagery": "代码绘制的图表、场和状态图",
            "motion": "状态变化可追踪，避免装饰性循环",
            "avoid": ["黑色底加霓虹绿即技术感"],
        },
        {
            "id": "playful-organic",
            "name": "趣味有机",
            "use_when": ["toy", "game", "music", "education"],
            "tone_tags": ["playful", "tactile", "warm"],
            "typography": "友好展示字体配合高可读正文",
            "palette_strategy": "两到三个明亮色块配一个沉稳底色",
            "surface": "圆润但不滥用玻璃",
            "shape": "可操作对象优先，边缘可有手绘或软体感",
            "imagery": "代码绘制的小型物体、粒子或插图",
            "motion": "反馈明确、可中断、尊重减少动态效果",
            "avoid": ["用满屏彩纸代替核心玩法"],
        },
        {
            "id": "swiss-precise",
            "name": "瑞士精确",
            "use_when": ["architecture", "portfolio", "directory", "editorial"],
            "tone_tags": ["precise", "editorial", "minimal"],
            "typography": "强网格、紧凑字距、明确字号层级",
            "palette_strategy": "纸色或白色底、深色文字、一个强对比色",
            "surface": "细线、留白和编号而非卡片阴影",
            "shape": "矩形和开放边界为主",
            "imagery": "结构图、排版或高对比摄影",
            "motion": "近乎无感的进入和筛选反馈",
            "avoid": ["把极简理解成空旷"],
        },
        {
            "id": "cinematic-immersive",
            "name": "电影沉浸",
            "use_when": ["travel", "launch", "story", "music"],
            "tone_tags": ["atmospheric", "dramatic", "premium"],
            "typography": "大尺度展示字与克制的辅助字",
            "palette_strategy": "深场色、局部高光和自然材质色",
            "surface": "连续场、裁切和局部叠压",
            "shape": "宽画幅、遮挡和开放边界",
            "imagery": "原创影像或代码绘制的环境场",
            "motion": "慢速但有目的的视线引导",
            "avoid": ["自动播放视频压住信息"],
        },
    ]


def negative_patterns() -> list[dict]:
    return [
        {
            "id": "hero-feature-cards",
            "tags": ["landing", "marketing", "generic"],
            "pattern": "大标题 + 装饰图 + 三张等宽功能卡 + CTA",
            "why_bad": "首屏没有产品自己的对象或行动。",
            "replace_with": "先确定一个可操作对象或内容索引，再组织首屏。",
        },
        {
            "id": "dark-console-inspector",
            "tags": ["dashboard", "monitor", "saas"],
            "pattern": "暗色顶栏 + 左导航 + 指标卡 + 右 inspector",
            "why_bad": "把不同运维任务压成同一个监控壳。",
            "replace_with": "从事件流、时间或异常队列本身生长出布局。",
        },
    ]


def make_pages() -> list[dict]:
    return [
        {
            "id": "home", "path": "/", "title": "今日潮线", "nav_label": "今日",
            "role": "orientation", "purpose": "让访客从今日菜单和餐段进入，而不是先读品牌宣言。",
            "sections": [
                {"id": "today-menu", "label": "今日菜单", "purpose": "按餐段扫描真实菜品与食材。", "content_objects": ["菜单项", "食材"], "actions": ["筛选餐段", "查看菜品"], "priority": "primary"},
                {"id": "next-table", "label": "可预约餐段", "purpose": "把日期、时段与人数直接接到预约路径。", "content_objects": ["餐段", "日期"], "actions": ["选择日期", "开始预约"], "priority": "primary"},
                {"id": "kitchen-note", "label": "厨房手记", "purpose": "用当日食材故事解释菜单选择。", "content_objects": ["食材", "短故事"], "actions": ["阅读手记"], "priority": "supporting"},
                {"id": "service-promise", "label": "服务边界", "purpose": "说明过敏沟通、儿童餐和最后点单时间。", "content_objects": ["服务规则"], "actions": ["阅读规则"], "priority": "secondary"},
            ],
            "links_to": ["menu", "dish", "visit", "book"],
        },
        {
            "id": "menu", "path": "/menu/", "title": "完整菜单", "nav_label": "菜单",
            "role": "catalog", "purpose": "提供完整菜品、价格、过敏原和餐段说明。",
            "sections": [
                {"id": "menu-index", "label": "菜品索引", "purpose": "按餐段和饮食需求筛选完整菜单。", "content_objects": ["菜单项", "过敏原"], "actions": ["筛选", "展开菜品"], "priority": "primary"},
                {"id": "drinks", "label": "佐餐酒单", "purpose": "连接菜品与少量本地酒饮。", "content_objects": ["酒饮", "配餐建议"], "actions": ["查看配餐"], "priority": "secondary"},
                {"id": "menu-notes", "label": "点单说明", "purpose": "解释时令替换、过敏原与儿童份量。", "content_objects": ["饮食说明"], "actions": ["阅读说明"], "priority": "supporting"},
                {"id": "diet-guide", "label": "饮食筛选说明", "purpose": "解释无麸质、素食与贝类标记的判断方式。", "content_objects": ["饮食标签"], "actions": ["查看图例"], "priority": "supporting"},
            ],
            "links_to": ["home", "dish", "visit", "book"],
        },
        {
            "id": "dish", "path": "/menu/tide-plate/", "title": "潮线拼盘", "nav_label": "本日主菜",
            "role": "detail", "purpose": "完整说明一道主菜的食材、来源、配餐和过敏信息。",
            "sections": [
                {"id": "dish-dossier", "label": "菜品档案", "purpose": "集中展示份量、价格、风味和当日状态。", "content_objects": ["菜单项", "食材"], "actions": ["加入点单草稿"], "priority": "primary"},
                {"id": "sourcing", "label": "食材来源", "purpose": "说明当日鱼获和蔬菜来自哪里。", "content_objects": ["食材", "供应商"], "actions": ["阅读来源"], "priority": "secondary"},
                {"id": "pairing", "label": "配餐建议", "purpose": "给出酒饮和无酒精搭配。", "content_objects": ["酒饮", "配餐建议"], "actions": ["查看配餐"], "priority": "secondary"},
                {"id": "allergens", "label": "过敏与替换", "purpose": "明确过敏原和可行的厨房替换。", "content_objects": ["过敏原", "替换规则"], "actions": ["阅读过敏说明"], "priority": "supporting"},
            ],
            "links_to": ["menu", "book", "faq"],
        },
        {
            "id": "visit", "path": "/visit/", "title": "到店与厨房", "nav_label": "到店",
            "role": "story", "purpose": "建立信任并回答位置、时间、无障碍和厨房方法问题。",
            "sections": [
                {"id": "room-story", "label": "餐厅与厨房", "purpose": "解释空间、团队和每日采购方式。", "content_objects": ["团队成员", "厨房方法"], "actions": ["阅读故事"], "priority": "primary"},
                {"id": "visit-facts", "label": "到店事实", "purpose": "集中展示地址、营业时间、交通与无障碍信息。", "content_objects": ["到店信息", "交通提示"], "actions": ["查看地图说明"], "priority": "secondary"},
                {"id": "access", "label": "无障碍到店", "purpose": "说明入口、座位和洗手间可达性。", "content_objects": ["无障碍信息"], "actions": ["阅读说明"], "priority": "supporting"},
                {"id": "questions", "label": "到店问答", "purpose": "回答儿童、过敏、取消和团体用餐问题。", "content_objects": ["问答"], "actions": ["展开回答"], "priority": "supporting"},
            ],
            "links_to": ["home", "menu", "book", "faq"],
        },
        {
            "id": "book", "path": "/book/", "title": "预约餐桌", "nav_label": "预约",
            "role": "task", "purpose": "完成日期、人数、联系方式和本地确认回执。",
            "sections": [
                {"id": "booking-form", "label": "预约表单", "purpose": "收集必要信息并给出明确校验。", "content_objects": ["预约时段", "人数"], "actions": ["选择日期", "填写信息", "确认"], "priority": "primary"},
                {"id": "booking-policy", "label": "预约规则", "purpose": "说明保留时间、取消和过敏沟通。", "content_objects": ["预约规则"], "actions": ["阅读规则"], "priority": "secondary"},
                {"id": "receipt", "label": "本地回执", "purpose": "显示成功、错误和清空路径，且不伪造服务器提交。", "content_objects": ["本地回执"], "actions": ["查看回执", "重新预约"], "priority": "primary"},
                {"id": "alternatives", "label": "无座替代", "purpose": "在没有合适时段时提供候补或改日路径。", "content_objects": ["候补规则"], "actions": ["查看候补"], "priority": "supporting"},
            ],
            "links_to": ["home", "menu", "visit", "faq"],
        },
        {
            "id": "faq", "path": "/faq/", "title": "常见问题与联系", "nav_label": "问答",
            "role": "support", "purpose": "集中回答付款、取消、过敏、无障碍和联系渠道问题。",
            "sections": [
                {"id": "service-faq", "label": "服务问答", "purpose": "回答订位、付款和团体用餐问题。", "content_objects": ["问答"], "actions": ["筛选问题"], "priority": "primary"},
                {"id": "cancel-rules", "label": "取消与迟到", "purpose": "解释取消窗口、迟到保留和改期。", "content_objects": ["预约规则"], "actions": ["阅读规则"], "priority": "secondary"},
                {"id": "access-faq", "label": "无障碍问答", "purpose": "补充入口、座位和辅助需求信息。", "content_objects": ["无障碍信息"], "actions": ["阅读说明"], "priority": "supporting"},
                {"id": "contact", "label": "联系厨房", "purpose": "提供电话、邮件和响应时间。", "content_objects": ["联系渠道"], "actions": ["拨打电话", "发送邮件"], "priority": "supporting"},
            ],
            "links_to": ["home", "menu", "visit", "book"],
        },
    ]

def make_content_inventory() -> list[dict]:
    return [
        {"id": "dishes", "type": "菜单项", "count": 8, "fields": ["name", "price", "ingredients", "allergens"]},
        {"id": "slots", "type": "预约时段", "count": 6, "fields": ["date", "time", "seats", "status"]},
        {"id": "team", "type": "团队成员", "count": 4, "fields": ["name", "role", "note"]},
        {"id": "questions", "type": "常见问题", "count": 6, "fields": ["question", "answer"]},
    ]


def make_spec() -> dict:
    return {
        "schema_version": 1,
        "project": {
            "title": "潮汐餐桌",
            "summary": "面向本地晚餐客人的海鲜菜单与预约体验。",
            "language": "zh-CN",
        },
        "brief": high_brief(),
        "confidence": {
            "level": "high",
            "score": 0.82,
            "reasons": ["主体和页面形态明确", "受众与任务有直接证据"],
            "assumptions": ["预约只保存在当前浏览器"],
        },
        "directions": [
            {
                "id": "d1",
                "title": "菜单作为潮汐索引",
                "thesis": "把当日菜单组织成沿潮线变化的阅读轴，预约附着在具体餐段上。",
                "fit": 0.91,
                "tradeoff": "需要较强的内容编排，减少通用营销区块。",
                "anchor_pattern_id": "indexed-catalog",
                "support_pattern_ids": ["booking-calendar"],
                "principle_ids": ["task-first", "reading-path", "accessible-default"],
                "style_id": "warm-editorial",
                "chosen": True,
                "retrieval_rank": 1,
                "selection_evidence": {
                    "raw_score": 18.0,
                    "fit": 1.0,
                    "matched_needs": 4,
                    "brief_need_coverage": 0.8,
                    "principle_ids": ["task-first", "reading-path", "accessible-default"],
                    "basis": ["job_tags: browse, book", "content_shapes: menu, booking"],
                },
                "pattern_use": {
                    "complete_layout": False,
                    "open_slots": [
                        "the exact opening gesture that replaces a generic hero",
                        "how the reservation slip attaches to a specific service band",
                        "the mobile reading order for menu, story, and booking",
                    ],
                    "new_moves": [
                        "a tide-line progress cue that marks the current dinner service",
                        "an inline booking slip that stays attached to the chosen seating",
                    ],
                    "rejected_from_source": [
                        "the source catalog's flat category-column header, replaced by a service timeline",
                    ],
                    "dimensions": [
                        {
                            "dimension": "outline",
                            "source_type": "fingerprint",
                            "source_id": "tf-demo-tide",
                            "move": "tidal band as the catalog outline",
                            "transformation": "Rebuilt as a dinner-service timeline that shifts with the current seating period rather than the source's seasonal tide.",
                        },
                        {
                            "dimension": "anchor_object",
                            "source_type": "pattern",
                            "source_id": "indexed-catalog",
                            "move": "catalog as the primary operable object",
                            "transformation": "Menu entries attach to service bands and seat availability instead of a flat category index.",
                        },
                        {
                            "dimension": "information_order",
                            "source_type": "principle",
                            "source_id": "task-first",
                            "move": "put the decision before the archive",
                            "transformation": "Guests see tonight's available seatings before the full dish archive, matching a same-night booking task.",
                        },
                        {
                            "dimension": "navigation",
                            "source_type": "content_synthesis",
                            "source_id": "content-model",
                            "move": "derive navigation from the six page roles",
                            "transformation": "Navigation mirrors browse, inspect, book, visit, method and FAQ routes rather than the source card's internal tabs.",
                        },
                        {
                            "dimension": "interaction",
                            "source_type": "principle",
                            "source_id": "accessible-default",
                            "move": "state feedback with keyboard parity",
                            "transformation": "Seat selection, filter changes and local booking receipts expose the same state to keyboard and pointer users.",
                        },
                    ],
                },
            }
        ],
        "information_architecture": [
            {
                "id": "today",
                "label": "今日潮线",
                "purpose": "展示今天可点的菜单与餐段",
                "priority": 1,
                "content_objects": ["菜单项", "餐段"],
                "actions": ["查看菜品", "选择预约时段"],
            },
            {
                "id": "story",
                "label": "厨房手记",
                "purpose": "解释食材与当日选择",
                "priority": 2,
                "content_objects": ["短故事", "食材"],
                "actions": ["阅读"],
            },
        ],
        "site_map": {
            "topology_id": "service-index-booking",
            "scale": "standard",
            "navigation": ["home", "menu", "dish", "visit", "book", "faq"],
            "shared_shell": ["global header", "primary navigation", "footer", "demo-data notice"],
            "cross_page_states": ["selected date persists from home to booking", "menu filters remain in the URL", "booking receipt persists in local storage"],
        },
        "pages": make_pages(),
        "content_inventory": make_content_inventory(),
        "layout": {
            "opening": "首屏以一条横向菜单索引为骨架，右侧嵌入今日预约条。",
            "primary_axis": "从潮线标题到菜品索引，再到预约确认的单一阅读路径。",
            "navigation": "顶部导航覆盖今日、菜单、本日主菜、到店、预约和问答，不设全屏导航。",
            "rhythm": "宽菜单行与窄手记段落交替。",
            "counterpoint": "一张从右侧裁切的食材照片打破行式节奏。",
            "regions": [
                {"id": "menu-ledger", "role": "菜单主索引", "priority": "primary"},
                {"id": "booking-strip", "role": "预约时段", "priority": "secondary"},
                {"id": "kitchen-note", "role": "厨房故事", "priority": "supporting"},
            ],
            "mobile_transformation": "菜单索引变成可横向滑动的餐段带，预约固定在底部操作区。",
            "composition": {
                "composition_source": "fingerprint",
                "fingerprint_ids": ["tf-demo-tide", "tf-demo-ledger"],
                "composition_family": "play-diorama",
                "signature": "play-diorama / tidal ledger / reservation slip",
                "silhouette": "潮线切开的餐桌岛屿，预约签从桌沿垂下来",
                "anchor_object": "当日菜单与潮汐刻度",
                "spatial_system": "一条潮线贯穿菜单、餐段和预约签，局部对象越出画布边界",
                "overlap_strategy": "菜单标题压住潮线图，预约签从桌沿叠上菜单末尾",
                "depth_strategy": "前景纸张与后方潮线图形成两层遮挡",
                "shape_grammar": "不规则纸边、弧线刻度与少量标签",
                "material_transitions": "纸面、铅笔线与湿润反光",
                "visual_motifs": ["潮线", "餐段刻度", "订位票签"],
                "motion_composition": "潮线缓慢推进，筛选时局部淡入；减少动态时静止",
                "structural_breaks": [
                    "菜单标题跨出潮线图边界",
                    "预约签从桌面下缘叠到菜单区",
                    "至少一张食材图被画布裁切",
                ],
                "anti_uniformity": "不能用等宽菜单卡片或三栏仪表盘承载主任务",
            },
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
                "support": "#4E6A5A",
            },
            "typography": {
                "display": "Fraunces 600",
                "body": "IBM Plex Sans 400",
                "meta": "IBM Plex Mono 500",
            },
            "shape": "开放行、粗细交替分割线和少量纸标签，不用圆角卡片网格。",
            "imagery": "原创食材静物与代码绘制的潮线图，不使用外部图片库。",
            "motion": "菜单筛选 160ms 淡入；预约确认使用 220ms 高度展开；减少动态效果时立即切换。",
        },
        "content": {
            "voice": "短句、具体食材名、少量海风意象，不写夸张营销语。",
            "objects": [
                {"id": "dish-1", "type": "菜单项", "fields": {"name": "炭烤鲭鱼", "price": "¥88", "note": "紫苏、青柠"}},
                {"id": "slot-1", "type": "预约时段", "fields": {"time": "18:30", "seats": "剩余 4 位"}},
            ],
            "demo_note": "所有餐厅、菜品、价格和位置均为演示数据。",
        },
        "components": [
            {
                "id": "menu-row",
                "name": "菜单条目",
                "states": ["default", "hover", "focus", "selected", "disabled"],
                "behavior": "点击展开食材说明；键盘 Enter 与 Space 均可触发。",
            },
            {
                "id": "booking-strip",
                "name": "预约条",
                "states": ["default", "loading", "success", "error", "empty"],
                "behavior": "选择时段后在本地生成确认，不提交到服务器。",
            },
        ],
        "interactions": [
            {
                "id": "filter-menu",
                "trigger": "点击餐段标签",
                "result": "菜单行按餐段过滤并保持当前焦点",
                "keyboard": "Tab 到标签，Enter/Space 切换",
                "reduced_motion": "即时切换，无位移动画",
            }
        ],
        "responsive": {
            "breakpoints": {"desktop": ">= 1024px", "tablet": "640-1023px", "mobile": "< 640px"},
            "priorities": ["移动端先显示今日餐段", "预约入口保持可达", "厨房故事排在菜单之后"],
            "navigation": "移动端使用可展开的共享导航与底部预约按钮，覆盖全部六个路由。",
        },
        "accessibility": {
            "contrast": "正文对比度至少 4.5:1，大字号至少 3:1。",
            "keyboard": "所有筛选、菜单展开和预约控件可键盘操作。",
            "focus": "焦点环 2px accent，3px offset。",
            "semantics": "使用 main、nav、section、button、label 和 aria-live。",
            "motion": "实现 prefers-reduced-motion；不因动画阻塞操作。",
            "targets": "触摸目标至少 44×44px。",
        },
        "technology": {
            "stack": "Vite + React + TypeScript + plain CSS",
            "build": "npm install && npm run build，输出 site/dist/index.html",
            "files": ["src/content.ts", "src/App.tsx", "src/index.css"],
        },
        "assets": [
            "使用原创 SVG/CSS 绘制潮线与纸标签",
            "字体使用 @fontsource 包自托管",
        ],
        "variables": [
            {"key": "BRAND", "description": "餐厅名", "default": "潮汐餐桌"},
            {"key": "CITY", "description": "城市", "default": "青岛"},
            {"key": "PRIMARY_CTA", "description": "主行动", "default": "预约今晚"},
        ],
        "acceptance_criteria": [
            {"id": "AC-01", "category": "build", "criterion": "生产构建成功", "check": "npm run build", "evidence": "构建日志", "auto_check": "build"},
            {"id": "AC-02", "category": "interaction", "criterion": "菜单筛选可用", "check": "点击、键盘均能过滤", "evidence": "操作记录", "auto_check": "manual"},
            {"id": "AC-03", "category": "keyboard", "criterion": "所有主要操作可键盘到达", "check": "Tab 顺序与焦点可见", "evidence": "键盘检查", "auto_check": "keyboard_focus"},
            {"id": "AC-04", "category": "responsive", "criterion": "390px 无横向溢出", "check": "移动端布局检查", "evidence": "移动截图", "auto_check": "no_horizontal_overflow"},
            {"id": "AC-05", "category": "motion", "criterion": "减少动态效果生效", "check": "prefers-reduced-motion 检查", "evidence": "媒体查询与运行检查", "auto_check": "reduced_motion"},
            {"id": "AC-06", "category": "accessibility", "criterion": "交互控件有可访问名称", "check": "按钮和链接检查", "evidence": "审计结果", "auto_check": "interactive_names"},
            {"id": "AC-07", "category": "visual", "criterion": "首屏体现菜单索引与预约路径", "check": "桌面与移动截图审阅", "evidence": "截图", "auto_check": "visual_review"},
            {"id": "AC-08", "category": "content", "criterion": "六个页面都有四个以上实质区块", "check": "逐页区块与正文密度检查", "evidence": "页面审计", "auto_check": "page_content_depth"},
            {"id": "AC-09", "category": "navigation", "criterion": "共享导航和页间链接完整", "check": "逐页导航与断链检查", "evidence": "页面审计", "auto_check": "shared_navigation"},
            {"id": "AC-10", "category": "content", "criterion": "标准站点包含六个真实路由", "check": "路由规模与精简证据检查", "evidence": "页面审计", "auto_check": "route_scale"},
            {"id": "AC-11", "category": "content", "criterion": "页面角色和目的具有可辨认差异", "check": "页面职责去重检查", "evidence": "页面审计", "auto_check": "route_diversity"},
        ],
        "don'ts": [
            "不要做通用的 header + hero + 三张功能卡。",
            "不要声称真实预约已提交或使用真实餐厅数据。",
            "不要用颜色作为唯一状态信号。",
        ],
    }
