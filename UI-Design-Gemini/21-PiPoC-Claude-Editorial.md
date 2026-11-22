# 21 · PiPoC · Claude Code Warm Editorial（官方暖白典雅升级版）

> **设计风格定义**：源自 PiPocket 官方项目原生内置的旗舰版型 **PiPoC**（`com.pipocket.pipoc`），深度致敬 Anthropic Claude 桌面端与 Claude Code CLI 的温润学术编年设计哲学。以**暖米白羊皮纸画布（Warm Off-White Canvas `#FAF9F5`）**为底座，搭配**浅驼米色侧边控制坞（Soft Camel Rail `#F0EEE6`）**、**标志性赤陶橙品牌主色（Terracotta Orange `#D97757` / 高对比按钮 `#BC5639`）**、深色暖调等宽代码舱（`#262624`）以及精美衬线正文点缀，在移动端构筑出极富人文温存、深度沉浸与学术工匠质感的移动 AI 编程殿堂。

---

## 一、视觉哲学与排版规则（严格对齐官方 PiPoC 与 1.0.4 升级体系）

- **[FACT]** 本方案严格基于 PiPocket 仓库原生组件架构（见 `pipocket-ui-redesign/version-b-claude-code.html` 与真机运行包 `com.pipocket.pipoc`），并全面升阶至 1.0.4 全功能标准：
  - **核心动作（Primary Move）**：`warm editorial & literary craft`（温润文人书卷感）
  - **表面行为（Surface Behavior）**：`paper-like comfort`（如纸张般低刺激舒缓视觉）
  - **视觉特征（Visual Signature）**：`terracotta brand & warm dark slate code`（赤陶橙与暖灰代码舱）
  - **AI 关键词（AI Keywords）**：`claude code style, terracotta orange, warm off-white, literary serif, humanistic developer tool`
- **[FACT]** **彻底解决视觉疲劳**：不同于冷色调工业蓝与刺目深黑，PiPoC 画布为 `#FAF9F5`（反射光谱接近原浆米纸），文字为深暖黑炭色 `#1F1E1D`（对比度 > 11:1 AAA 级认证），长时间长篇代码阅读不产生视觉眩光。
- **[FACT]** **四栏同屏全功能工作台**：在平板横屏下依次排布：
  1. **左侧 Rail 导航**：赤陶橙 π Logo，引擎、会话、聊天、设置，底部标记版本号 `v1.1.10`；
  2. **会话列表栏（Session Drawer）**：包含会话搜索、会话卡片流，并在栏目下方直接挂载当前绑定工作区（`/storage/emulated/0/pi agent/default`）与一键换区入口；
  3. **聊天主视窗（Chat Main Pane）**：顶部展示会话名、模型切换 Chip（`● deepseek-v4-pro`）与思考档位 Chip，底部配备实时上下文统计条与圆润 Composer；
  4. **右侧引擎侧栏（Engine Sidebar）**：完整展示 Node 26 运行时、已加载工具、上次自检耗时、MCP 活跃节点与四大功能动作键（连通性自检、导出 HTML、三层脱敏诊断包、停止引擎）。

---

## 二、详细设计参数（Design Tokens）

### 1. 色彩规范（Warm Editorial & Terracotta Palette）
- **Canvas 画布基底**：`#FAF9F5`（温润原浆米白纸本色）
- **Rail 导航与底板**：`#F0EEE6`（浅驼米灰）
- **Panel 面板次级底色**：`#F3F1E9`（浅燕麦色）
- **Card 卡片纯白背景**：`#FFFFFF`（纯净亮白卡片）
- **Terracotta Brand（赤陶橙图形/大标）**：`#D97757`
- **Terracotta Strong（深赤陶橙主按钮）**：`#BC5639`（高辨识度，确保文字对比度通过 WCAG AA）
- **Terracotta Soft（柔和淡橙标签）**：`#F6E9E2`
- **Success Mint（就绪状态绿）**：`#4E7A54`（温和草木绿，底衬 `#E9EFE4`）
- **Warm Code Slate（暖深灰代码区）**：`#262624`（亮色主题内嵌高对比深色代码舱）
- **Code Header（代码顶栏）**：`#30302C`，代码文字 `#EDEBE4`
- **Card 暖边框**：`1px solid #E5E1D6`，次级边框 `1px solid #ECE8DD`
- **主文字颜色**：`#1F1E1D`（深暖炭墨黑）与 `#6B6862`（副文本温和灰）
- **极轻微暖调投影**：`0 1px 3px rgba(31, 30, 29, 0.05), 0 6px 16px rgba(31, 30, 29, 0.04)`

### 2. 字体与排版
- **界面正文字体**：Noto Sans SC / Plus Jakarta Sans / Roboto
- **标题与文人点缀**：Noto Serif SC / Georgia（在重大里程碑与标头引入衬线细节）
- **代码字体**：JetBrains Mono / Cascadia Code，`11.5pt`，暖色调语法高亮

### 3. 按钮特效与微交互
- **默认态**：圆角 `8dp`，实心深赤陶橙填充 `#BC5639`，文字纯白加粗。
- **悬停态（Hover）**：背景明度轻微提升至 `#C75E40`，伴随柔和向外漫射暖影 `0 4px 12px rgba(188, 86, 57, 0.25)`。
- **按压态（Pressed）**：轻微下沉 `transform: translateY(1px) scale(0.98)`，阴影收敛，带来如同打字机按键落下的实体确认感。

---

## 三、各页面真实功能要素对齐（与 1.0.4 升级同源）

### 1. 聊天与执行中枢（Chat & MCP Workspace）
- 完美呈现平板四栏工作区，聊天框顶部展示会话路径与模型切换胶囊，底部显示 `上下文 0% · $0.00 · 0 条 · 上次自检 1.7s ✓`，Composer 支持 `/` 本地命令零费用执行。
- 右侧引擎栏直观展示前台保活、崩溃自愈策略（退避 1s/2s/4s ×3）、8 个工具状态与 MCP 1.0.4 直通指示。

### 2. 引擎运行时看板（Engine Dashboard）
- 1:1 还原真机引擎页：包含 EngineService 生命周期副标题、运行中状态横条、4 组 KPI（pi 1.0.4、Node 26.4.0、上下文、花费）、已加载扩展与保活自愈卡片、400 行日志视窗、沙盒自检与工作区热切换。

### 3. 系统设置两级配置树（Settings Two-Column Tree）
- 1:1 还原真机设置页：左侧二级树形导航（模型与推理、会话与上下文、扩展与生态、体验与系统），右侧包含模型轮换、内置 8 工具开关矩阵、供应商凭证私有沙盒录入及 MCP 服务器连接管理器。
