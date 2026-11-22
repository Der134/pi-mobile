# PiPocket 全局 UI 重构与 22 大设计风格体系总览（Master Index）

> **归档位置**：`UI-Design-Gemini/` 目录  
> **设计范围**：PiPocket 移动端（手机窄屏/横屏）与平板端（竖屏/横屏四栏）全量页面（导航、真实引擎看板、真实会话列表、真实聊天与 MCP 工具流、14 组系统设置树）及全新 **MCP UI 体系（ISSUE-080）**  
> **权威依据**：
> 1. **严格对齐项目根目录下《设计规范体系与示意图》（1-38.png）**，逐条对应每个设计条例与其示意图、核心动作（Primary Move）、表面行为（Surface Behavior）、视觉特征（Visual Signature）及 AI 提示词（AI Keywords）。
> 2. **严格 1:1 对齐真机现状成品（Xiaomi Pad 7S Pro / com.pipocket.pipoc / pipog）**：全面纠正此前引擎、聊天与设置页面的架构偏差，引擎页完整还原全部指标/扩展/保活/日志/自检/凭据，聊天页还原左栏会话、中栏正上方会话模型信息与下方会话目录整合、右侧引擎完整运行时栏，设置页还原两级二级导航与 14 组配置树。
> 3. **官方原生升级**：正式将仓库原生内置的 **PiPoC（Claude Code 暖白典雅版）** 与 **PiPoG（OpenAI Codex 深灰极简版）** 纳为升级版方案第 21 与 22 方案。
> **隔离纪律**：严禁修改 `UI-Design-Gemini/` 文件夹外的任何文件。

---

## 一、1-38.png 规范体系与 22 大风格映射表

| 方案序号 | 风格名称 | 对应图纸 / 官方来源 | 核心动作 (Primary Move) | 表面行为 (Surface Behavior) | 视觉特征 (Visual Signature) | 官方 AI 关键词 & 用户专属改进规范 | 核心基底与色彩规范 |
|:---:|:---|:---:|:---|:---|:---|:---|:---|
| **01** | **Bento Box Grid** | **1.png** | modular balance | varied scale | clear hierarchy | `modular cards, asymmetric grid, varied sizes, clear hierarchy`，**用更多配色加强层级感**（粉蓝/活力橙/薄荷绿/钴蓝/鹅黄） | `#FAF8F5` 米白底，`#1E56D0` 钴蓝，`#FF7A59` 珊瑚橙，`#2EC4B6` 薄荷绿，`#FFD166` 暖黄 |
| **02** | **Minimalism & Swiss** | **2.png** | rational order | mathematical spacing | disciplined clarity | `Swiss grid, clean typography, white space, high contrast`，严格网格分割线，巨型无衬线排印，极致留白，纯黑与瑞士国际红 | `#FFFFFF` 纯白，`#000000` 纯黑，`#E60000` 瑞士红，1px 绝对数学网格线，0px 直角 |
| **03** | **Glassmorphism** | **3.png** | layered transparency | frosted blur | luminous depth | **稍微重叠且交错的不同背景色，打破死板UI布局**，多层半透磨砂卡片错落重叠，背光流彩透过玻璃折射 | 天空浅蓝紫柔和弥散渐变底，`rgba(255,255,255,0.52)` 磨砂半透卡片，1.5px 白色高光亮边 |
| **04** | **Neubrutalism** | **4.png** | bold borders | black outlines | primary colors | `bold borders, hard shadows, primary colors, flat blocks`，2.5px 纯黑外框与 4px 纯黑硬实阴影，高饱和黄色与钴蓝 | `#FFFDF0` 暖奶白，`#FFDE59` 明黄，`#2563EB` 钴蓝，`#FF5757` 珊瑚红，纯黑粗描边与硬投影 |
| **05** | **Exaggerated Minimalism** | **5.png** | bold minimalism | oversized typography | high contrast | `oversized typography, extreme whitespace, high contrast, one accent color`，超大字号排印，极端留白，单点品红高光 | 纯白极端留白空间，巨幅黑体字（01 / 大标），纯黑文本，单点 `#FF007F` 电光玫红 |
| **06** | **Flat Design 2.0** | **6.png** | 2d | minimalist | bold colors | `flat colors, simple shapes, clean icons, no decorative shadows`，纯平纯色块，极简几何图形，无修饰利落图标，绝对零装饰阴影 | `#F4F6F9` 平整浅灰，纯 2D 零投影，`#1E88E5` 平面蓝，`#43A047` 平面绿，`#E53935` 平面红 |
| **07** | **Dimensional Layering** | **7.png** | depth | overlapping | z-index | `soft shadow`，优雅柔和的多层次环境光递进软阴影，Z 轴物理阶梯抬升，皇室蓝前景卡，半透徽章浮层 | `#F1F4F9` 浅色工作台，`#2563EB` 皇室蓝，多层环境光柔阴影 `0 4px 18px / 0 16px 40px` |
| **08** | **Soft UI Evolution** | **8.png** | evolved soft ui | better contrast | modern aesthetics | `better contrast, more subtle shadow, 更多温和配色`，更细腻的双向微阴影，温润马卡龙粉彩（鼠尾草/桃粉/薄荷） | `#EDF1F7` 柔光底，马卡龙低饱和粉彩枕垫（`#D7E3FC` 粉蓝、`#FDE2E4` 桃粉），高对比黑字 |
| **09** | **Dark Mode OLED** | **9.png** | dark theme | low light | high contrast | `muted white, high contrast accents, night viewing`，绝对真黑 `#000000`，低眩光柔和灰白字 `#D4D4D8`，荧光绿线框 | `#000000` 绝对纯黑底（0% 功耗），哑光墨黑卡，暗白护眼字，`#22C55E` 磷光绿，`#00E5FF` 青线 |
| **10** | **Hero-Centric Design** | **10.png** | large hero section | compelling headline | high-contrast cta | **每一页的英雄区要求使用渐变色，高科技质感**，顶部超大深蓝科技流动渐变统领卡片，高科技微光边框与珊瑚 CTA | `#F8FAFC` 浅底，首屏流动深蓝渐变 Hero 卡片（`#0F172A` $\to$ `#1E3A8A` $\to$ `#2563EB`），`#FF5722` 亮橙 CTA |
| **11** | **Feature-Rich Showcase** | **15.png** | multiple feature section | grid layout | benefit cards | **暖色系配色，渐变色按钮要更有光泽，更圆滑**，温暖琥珀/暖金/珊瑚暖橙，按钮采用高光泽琉璃光晕圆角药丸键 | `#FAF7F2` 暖白展厅底，`#F59E0B` 琥珀金，`#EA580C` 暖橙，圆滑光泽药丸按键（`border-radius: 999px`） |
| **12** | **Storytelling-Driven** | **17.png** | narrative flow | visual story progression | section transitions | **每一页像章节往前走，情绪画面带路，技术细节留有快速入口**，narrative sections, visual progression, chapter structure | `#FAF7F2` 编年史暖白，Chapter 01 章节递进架构，情绪画面旅程标头，技术细节抽屉，`#C05621` 陶土橙 |
| **13** | **Executive Dashboard** | **18.png** | high-level kpis | large key metrics | minimal detail | **需要对统计数据的 trend indicator 一目了然**，超大 KPI 配备鲜明升降箭头（▲ +18.4% / ▼ -4.2%），GROW/WATCH/ACT 决策分流 | `#F8F9FA` 极简行政白，大字度量 `$24.8M`（▲ +18.4%），GROW(绿)/WATCH(黄)/ACT(红) 三级决策标签 |
| **14** | **Data-Dense Dashboard** | **19.png** | multiple charts/widgets | data tables | KPI cards | `data-dense, compact UI, max throughput`，等宽字体性能矩阵表格，微型走势火花线，紧凑零内边距浪费 | `#0D1117` 极客深黑，等宽字体性能矩阵表格，微型走势火花线（`▂▃▄▅`），高频遥测网络 |
| **15** | **Organic Biophilic** | **28.png** | nature | organic shapes | green | **每个页面背景设为不同的绿色环境插图，加入半透明和渐变色按钮**，自然绿色环境插图，鹅卵石曲率，水滴半透磨砂与植物渐变 | `#F4F7F2` 浅砂底，绿色环境插图背景，非对称鹅卵石流体圆角卡，`#606C38` 鼠尾草绿，植物渐变半透按键 |
| **16** | **Memphis Design** | **29.png** | 80s | geometric | playful | **geometric shapes 每一部分都要有特点, playful pattern**，每个卡片与按钮带独立波普特征（波浪折线、黑白斑马斜纹、波点、彩纸屑） | `#FAF8F5` 底，波普撞色（`#FF69B4` 热粉、`#4361EE` 钴蓝、`#FFD166` 暖黄），波浪纹 `~~~`，波点图案 |
| **17** | **Vaporwave** | **31.png** | synthwave | retro-futuristic | 80s-90s | **每个页面插入一些不同的蒸汽波特色插图**，落日地平线网格山峰、复古石膏雕像、低多边形棕榈树、Win95 渐变标题栏、VHS 扫描线 | 暗夜紫黑渐变天幕，3D 视窗网格地板，Win95 渐变标题栏（`[_][□][✕]`），`#FF71CE` 热粉，`#01CDFE` 电光青 |
| **18** | **Aurora UI** | **32.png** | vibrant gradients | smooth blend | northern lights effect | `mesh gradient, soft blend, atmospheric`，多色网格液态渐变光幕流体，柔和晕染，深空极光氛围感 | `#0A0B14` 深邃子夜黑底，流动弥散北极光天幕（青蓝→紫罗兰→碧绿柔和过渡），半透明磨砂悬浮卡 |
| **19** | **Brutalism** | **36.png** | raw | unpolished | stark | **需要高对比度配色**，裸色建筑清水混凝土底搭配纯原色高对比度色块（原色深蓝 `#0000FF`、原色鲜红 `#FF0000`、纯亮黄 `#FFFF00`），3px 纯黑描边 | `#F4F4EE` 裸露清水混凝土浅灰，外露工程网格线，FUNCTION OVER FORM，严苛 0px 直角，三原色块 |
| **20** | **Skeuomorphism** | **37.png** | realistic | texture | depth | `more physical metaphor, more depth, more tactile control`，真实拉丝铝合金铆钉、缝线马鞍棕皮革背板、动圈 VU 机械表头、滚花精钢旋钮 | `#3A2312` 手工白线缝制马鞍棕皮革背板，高精拉丝黄铜旋钮，发光玻璃动圈 VU 机械表头（+1.7dB），金属拨动开关 |
| **21** | **PiPoC (官方暖白升级版)** | **真机 / 仓库原生** | warm editorial | literary craft | terracotta brand | **PiPocket 原生官方暖白版型（com.pipocket.pipoc）**，Claude 风格，暖米白画布，浅驼侧栏，赤陶橙强调，衬线正文，深色暖灰代码区 | `#FAF9F5` 原浆米白纸本底，`#F0EEE6` 浅驼米灰，`#D97757` 赤陶橙，`#BC5639` 深橙按键，`#262624` 暖灰代码舱 |
| **22** | **PiPoG (官方深灰极简版)** | **真机 / 仓库原生** | monochrome dark | graphite layering | chatgpt stark cta | **PiPocket 原生官方深色版型（com.pipocket.pipog）**，ChatGPT / Codex 风格，暗炭黑画布，极简单色，白底黑字主按钮，翠绿连通指示点 | `#212121` 聊天暗灰底，`#171717` 极暗侧栏，`#1E1E1E` 石墨卡片，`#FFFFFF` 纯白 ChatGPT 式主按钮，`#2FB684` 翠绿点 |

---

## 二、真实应用三大核心页面全要素架构（1:1 对齐真机）

### 1. 聊天与主工作区（Chat 4-Pane Workspace · 对齐 Image 1）
- **左侧导航 Rail**：π 标志，引擎、会话、聊天（激活）、设置，底部版本号 `v1.1.10`；
- **会话列表栏（Session Drawer）**：
  - 顶部会话标题与 `+` 新建按钮、搜索框（`搜索会话（标题 / 目录）`）；
  - 真实会话项（`hi` · 10-05 · 128 条 · $0.05 · 工作区；`say a few phrases...` · 09-27 · 13 条 · $0.04）；
  - **用户指令彻底落实**：会话栏最底侧的工作区内容已按要求彻底删除不要，保持纯粹清爽的会话索引流；
- **中间聊天主视窗**：
  - **彻底移走展板**：原置于聊天框正上方的风格特色视觉展板已彻底移走，对话流直接置顶无阻挡展开；
  - **正上方标头（严格两行排版架构 · 设备适配）**：
    - **第 1 行（会话与操作行）**：
      - 左侧（最左对齐）：会话名称（`新会话` `~/pi agent/default`）；
      - 右侧（全部右对齐，从最右到左排列）：更多设置图标（⋮）← 复制图标（📋）← 风格化「👥 智能体团队 (3)」交互按键；
    - **第 2 行（模型与指标行）**：
      - 左侧（从最左到右排列）：模型选择胶囊（`● deepseek · deepseek-v4-pro ▾`）→ 思考级别胶囊（`思考 关 ▾`）；
      - 右侧（全部右对齐，从最右到左排列）：会话条数（`[0 条]`）← 耗费金额（`[$0.00]`）← 上下文比例（`[上下文 0%]`）；
    - **设备适配**：平板横屏与手机竖屏保持统一的两行清晰层级，避免元素拥挤，兼顾操作便利与信息监控；
  - **消息流**：空白就绪态提示（`引擎已就绪: deepseek-v4-pro · off`，`输入问题开始对话。`）、用户气泡、深度思考推理折叠块、MCP 1.0.4 工具执行卡（入参/执行成功 1.7s ✓）、助手回复；
  - **Composer 输入条**：已彻底去除输入框上方的一行重复统计条，布局大幅释放空间，纯净呈现 `+` 附件按钮，圆角输入框（`输入消息，或继续输入命令...`），圆形发送键，底部完整保留提示行：`Enter 发送 · Shift+Enter 换行 · 「/」本地命令零费用，永不发送给模型`；
- **右侧引擎信息侧栏**：
  - 运行时卡片（pi **1.1.0**、Node 26.4.0 arm64、assetVersion **10**、前台保活白名单 ✓、自愈退避 1s/2s/4s ×3）；
    > 已更正（2026-10-11）：原「pi 1.0.4、assetVersion 6」→ 现「**pi 1.1.0、assetVersion 10**」（v1.3.0 / 240；前者为历史时点口径）。（依据：`pipocket/app/assets/engine/engine_manifest.json:1`；`pipocket/releases/VERSIONS-v1.3.0.md:16-28`）
  - 已加载卡片（扩展命令 ×1、工具 ×8、上次自检 1.7s ✓、MCP 活跃节点 ×2）；
  - 工作区卡片（路径与 GUI /cd 说明）；
  - **风格特色视觉展板（完美填充引擎栏空白处）**：将原红色毛刷圈起来的风格特色组件（Bento 模块、Hero 渐变卡、VU 表头等）优雅置于工作区卡片与底部按钮之间的空白区域，兼顾风格展示且不占用聊天视窗；
  - 操作按钮组（`连通性自检 (上次自检 1.7s ✓)` 高亮按钮、`导出 HTML`、`诊断包 (三层脱敏)`、`停止引擎`）。

### 2. 引擎运行时看板（Engine Dashboard · 对齐 Image 2）
- **标头与副标题**：`引擎`，`EngineService 只管进程生命周期 · JSONL 帧拆装 · RPC 关联；两条执行通道刻意分开`；
- **引擎运行中状态条**：`● 引擎运行中`，包含完整自愈/保活/自检信息，右侧 `连通性自检`、`停止引擎`、`强制重启` 按钮；
- **4 组 KPI 卡片**：pi 版本 (1.0.4)、Node (26.4.0)、上下文 (—)、本会话花费 (—)；
- **2 组核心功能卡**：
  - 已加载扩展与技能（扩展 ×0、扩展命令 ×1、工具 ×8、信任已开启、MCP 服务 ×2）；
  - 保活与自愈（电池白名单 ≈30min、崩溃自愈退避 1s/2s/4s、engine_active 标记、回前台对账）；
- **引擎日志视窗**：导出诊断包入口，时间戳实时启动日志，展开 400 行；
- **工作区管理**：当前目录、GUI /cd 说明、更换工作区按钮；
- **内嵌引擎自检**：沙盒 node 链路运行按钮；
- **供应商凭据**：私有目录安全说明，前往设置按钮。

### 3. 系统设置两级配置树（Settings Two-Column Tree · 对齐 Image 3）
- **左侧两级导航**：
  - 模型与推理（模型 4、内置工具 8、Shell 2）
  - 会话与上下文（会话 2、压缩与重试 5、消息队列 2、上下文与信任 3）
  - 扩展与生态（扩展与技能 5、扩展(启动)、供应商凭证 3、MCP 协议生态 NEW）
  - 体验与系统（网络 6、图片 2、外观 2、关于 2）
- **右侧详细设置卡片组**：
  - 模型配置（默认供应商/模型、默认思考档位、enabledModels 轮换、隐藏思考块开关、思考预算）；
  - 内置工具开关矩阵（read, bash, powershell, edit, write, grep, find, ls 共 8 个独立开关）；
  - 会话目录（sessionDir）与新会话初始名（--name）；
  - 供应商凭证安全录入与 MCP 服务器管理；
  - 关于卡片（PiPocket v1.1.10 构建号）。

---

## 三、渲染资产全量清单与走查指南

所有渲染图存放在 `UI-Design-Gemini/renders/`，共计 **22 套风格 × 10 种视口与页面 = 220 份完整真机渲染产物**：
1. `${style}_tablet_wide_4pane.png`（平板横屏四栏聊天与 MCP 主工作台）
2. `${style}_tablet_wide_engine.png`（平板横屏真实引擎中心看板）
3. `${style}_tablet_portrait.png`（平板竖屏监控与自检主视图）
4. `${style}_phone_landscape.png`（手机横屏双窗切分流）
5. `${style}_phone_portrait_chat.png`（手机竖屏核心聊天与工具执行）
6. `${style}_phone_portrait_engine.png`（手机竖屏真实引擎看板）
7. `${style}_phone_portrait_settings.png`（手机竖屏两级系统设置树）
8. `${style}_phone_portrait_mcp_hub.png`（手机竖屏 MCP 服务器协议管理）
9. `${style}_phone_portrait_mcp_drawer.png`（手机竖屏 MCP stdio/HTTP 配置抽屉）
10. `${style}_phone_portrait_mcp_oauth.png`（手机竖屏 OAuth 设备流授权弹窗）
