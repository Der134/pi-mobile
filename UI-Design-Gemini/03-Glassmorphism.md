# 03 · Glassmorphism（毛玻璃拟态与流光穿透风格）

> **设计风格定义**：源自 visionOS 与现代 macOS 的次世代光学界面设计语言。依托物理模拟的半透明毛玻璃材质（Frosted Glass）、多层折射率混叠、高光微边框（Specular 1px Sheen）以及底层透出的深空极光弥散网格渐变，赋予移动端开发工具空灵、前沿且富有纵深空间的未来科技感。

---

## 一、视觉哲学与排版规则（严格对齐 3.png 规范）

- **[FACT]** 本方案严格对应《设计规范体系》第 03 页（`3.png`）所示规范：
  - **核心动作（Primary Move）**：`layered transparency`（分层透明）
  - **表面行为（Surface Behavior）**：`frosted blur`（磨砂模糊）
  - **视觉特征（Visual Signature）**：`luminous depth`（发光纵深）
  - **AI 关键词（AI Keywords）**：`frosted glass, transparent cards, blurred background, thin border`
  - **用户改进特化**：**打破死板对称网格，引入稍微重叠且交错的不同背景色（Overlapping Interleaved Luminous Planes）**，通过错落位移（Offset Layers）与交织流彩背光打造轻盈动感的折射纵深。
- **[FACT]** 毛玻璃拟态最迷人的地方，在于半透明卡片叠在背景上的轻盈感。背景一乱文字易糊，因此必须对模糊度、细亮边框与文本对比度进行严格控制。
- **[FACT]** 所有卡片均具备透光亮边（`1.5px solid rgba(255, 255, 255, 0.85)`），在天青浅蓝紫交错的弥散渐变底色上构建出多层错落重叠的物理纵深。

---

## 二、详细设计参数（Design Tokens）

### 1. 色彩与材质规范（Interleaved Luminous & Frosted Glass Palette）
- **交错背光画布**：`linear-gradient(135deg, #C7D2FE 0%, #E0E7FF 30%, #FBCFE8 70%, #F5D0FE 100%)` 搭配局部高光彩斑
- **重叠浮层 01（主卡）**：`rgba(255, 255, 255, 0.65)`（高通透白玻璃，边框 `1.5px solid rgba(255, 255, 255, 0.9)`）
- **交错重叠层 02（偏移副卡）**：`rgba(255, 255, 255, 0.45)`（偏移微下沉，错落覆盖，`transform: translate(-12px, 14px)`）
- **Glass Panel 深色对比层（Code Console）**：`rgba(15, 23, 42, 0.75)`（75% 暗晶黑，半透终端）
- **Specular Border 边框**：`1px solid rgba(255, 255, 255, 0.22)`（上高光渐变）
- **Backdrop Blur 模糊系数**：主卡片 `blur(24px)`，浮动底栏 `blur(36px)`，弹窗抽屉 `blur(48px)`
- **Luminescent Accent 荧光亮点**：
  - 思考光芒与活动指示：`#00F5D4`（荧光薄荷蓝绿）
  - MCP 连接成功指示：`#10B981`（高亮晶莹祖母绿）
  - 运行错误警示：`#FF4365`（荧光珊瑚粉红）
- **Glow Shadow 漫反射投影**：`0 16px 40px 0 rgba(0, 0, 0, 0.35), inset 0 1px 1px 0 rgba(255, 255, 255, 0.2)`

### 2. 字体与排版
- **主要字体**：SF Pro Display / Plus Jakarta Sans，`FontWeight.w500~w600`，字号 `14pt`，具有精致的抗锯齿发光字感
- **字色层级**：主文本 `#FFFFFF`，副文本 `rgba(255, 255, 255, 0.68)`，次要元数据 `rgba(255, 255, 255, 0.42)`
- **代码字体**：JetBrains Mono，`12pt`，字符间距 `0.4px`，带有微微外发光效果

### 3. 按钮特效与微交互（Liquid Specular Press & Inner Prism Glow）
- **默认态**：晶莹透亮玻璃胶囊（Glass Pill），圆角 `999dp` 或 `16dp`，内部包裹柔和的棱镜光泽（Prism Sheen）。
- **悬停/聚焦（Hover）**：卡片内部产生 **45° 角度的高光掠影（Specular Sweep）**，边框亮度提升至 `rgba(255, 255, 255, 0.6)`。
- **按压态（Pressed）**：`scale(0.96)`，卡片向深层内凹，同时毛玻璃模糊半径瞬时提高 `+8px`，背景不透明度提至 `0.30`，释放时伴有类似液体果冻弹性质感（Elastic Damping）。
- **交互动作特效**：
  - 发送与启停按钮：点击在接触点向四周迸发环形微光涟漪（Radial Photon Wave）。
  - MCP 服务活跃态：玻璃卡片四角带有流动型霓虹折射边缘。

---

## 三、各界面排版与要素规格

### 1. 引擎界面（Engine Crystal Pane）
- **头部玻璃胶囊条**：透光玻璃药丸外壳，内嵌 PiPocket 晶体 π 徽章，右侧为系统负载芯片（Memory / Uptime）。
- **Hero 核心运转晶体（Hero Crystal Card）**：
  - 半透磨砂主面板，中央浮动环形脉冲能量环（Cyan Pulse Ring），动态展示引擎运行转速。
  - 「停止 / 启动」控制键由整块高折射率玻璃雕琢而成，内置微光呼吸灯。
- **运行指标四宫格（Translucent Glass Badges）**：
  - 上下文 Token 进度条采用半透明液柱槽，内部填充渐变光流。
- **诊断日志视窗**：半透深蓝黑水晶暗室，终端文本如同投射于 HUD 玻璃上的全息字符。

### 2. 会话管理界面（Sessions Floating Slabs）
- **悬浮玻璃晶片序列**：每个会话为一片漂浮于极光流形之上的独立玻璃薄片，层层叠压带有微小垂直位移（Z-Index Stacking）。
- **选中态反馈**：选中的会话晶片向外投射出带颜色的环境泛光（Ambient Cyan Drop Shadow），边框流转高光。

### 3. 聊天与执行界面（Chat Luminescent Flow）
- **用户气泡**：右浮动半透明青蓝玻璃晶片（`rgba(0, 242, 254, 0.18)`），边缘带有淡青色高光。
- **助手气泡**：左浮动纯净雪白磨砂晶片（`rgba(255, 255, 255, 0.10)`）。
- **思考链路（PiThinkingTile）**：内嵌荧光薄荷绿星芒（✦），展开时如同一块通透的水晶折光镜，展示结构化思维图谱。
- **内置工具执行卡（Glass Tool Pod）**：
  - 磨砂半透暗舱，顶部为极细的高光细线标明 `terminal: bash`，右侧带闪动的荧光执行计时器（`0.4s`）。
- **底部输入底栏（Floating Island Composer）**：
  - 悬浮于屏幕底边之上 `16dp` 的独立玻璃胶囊岛（Floating Glass Island），两端完全圆弧封边，背景极光在输入岛下方自然穿透与模糊流淌。

### 4. ★ MCP UI 体系（MCP Prism Deck）
- **MCP 服务器列表看板（Prism Server Pods）**：
  - 每一个已连接的 MCP 服务器呈现为一块独立的晶莹玻璃卡，右上角镶嵌着发光的宝石绿点状态珠（Glowing Emerald Bead）。
  - `stdio` 服务器标注微光金色标签 `[STDIO: LOCAL]`，`http` 服务器标注霓虹青标签 `[HTTP: REMOTE]`。
- **stdio / HTTP 配置抽屉（Glass Drawer）**：
  - 从底部优雅滑出的全屏磨砂高折射率玻璃幕墙（Backdrop Blur 48px），输入框为内嵌凹槽式半透明微光槽位（Inset Glass Field）。
- **OAuth 授权弹窗（Prism Device Flow Card）**：
  - 悬浮在屏幕正中的全息认证晶片，居中激光刻蚀般的超大设备码，点击「复制」按钮触发晶体折射光斑爆发。
- **聊天中 MCP 专属工具卡（`mcp__<server>__<tool>`）**：
  - 拥有独特的双重高光外框（Double-contour Glass Glow），左侧带有彩色棱镜光条指示该工具来自外部 MCP 节点生态，破坏性操作呈现半透明警示绯红。

---

## 四、界面渲染设计图（多端形态与全级菜单渲染）

以下为 Glassmorphism（磨砂玻璃拟态）在全设备规格与各级核心菜单下的完整像素级渲染图：

### 1. 概念视觉全景（Visual Concept Overview）
![Glassmorphism 概念视觉全景](renders/glassmorphism_ui_1791340900734.jpg)

### 2. 平板横屏四栏全景架构（Tablet Wide 1280×854 - Glassmorphism Multi-Panel Central）
深邃星空极光弥散下的四栏玻璃幕墙：侧轨 PiRail + 会话列表 SessionsPane + 聊天与 MCP 工具卡 ChatPane + 引擎中枢 EnginePane：
![Glassmorphism 平板横屏四栏全景](renders/glass_tablet_wide_4pane.png)

### 3. 平板竖屏大屏工作台（Tablet Portrait 854×1280 - Frosted Glass Hub）
高分辨率平板竖屏下的毛玻璃悬浮卡片与微光状态指示：
![Glassmorphism 平板竖屏工作台](renders/glass_tablet_portrait.png)

### 4. 手机横屏操作流（Phone Landscape 792×360 - Neon Horizon）
移动端横屏适配的极光毛玻璃问答流与工具执行卡：
![Glassmorphism 手机横屏执行流](renders/glass_phone_landscape.png)

### 5. 手机竖屏核心页面与 MCP 各级菜单（Phone Portrait 360×792）

| 页面 / 菜单层级 | 渲染视图 | 核心要素说明 |
|---|---|---|
| **对话与 MCP 工具调用** | ![手机竖屏聊天流](renders/glass_phone_portrait_chat.png) | 双层玻璃微光轮廓、极光青光晕、半透明思考折叠卡与代码高亮 |
| **MCP 服务器管理中心** | ![手机竖屏MCP看板](renders/glass_phone_portrait_mcp_hub.png) | 独立晶莹玻璃卡片、宝石绿微光状态指示、`[STDIO]` / `[HTTP]` 标签 |
| **stdio / HTTP 配置抽屉** | ![手机竖屏表单抽屉](renders/glass_phone_portrait_mcp_drawer.png) | 48px 高斯模糊幕墙、内嵌微光凹槽输入框、玻璃胶囊保存按钮 |
| **OAuth 设备流授权弹窗** | ![手机竖屏OAuth授权](renders/glass_phone_portrait_mcp_oauth.png) | 全息认证晶片、激光刻蚀验证码、晶体折射光斑交互按键 |


