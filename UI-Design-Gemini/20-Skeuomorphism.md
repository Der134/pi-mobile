# 20 · Skeuomorphism（超精细拟物主义与复古硬件仪器风格）

> **设计风格定义**：源自史蒂夫·乔布斯与斯科特·福斯托尔（Scott Forstall）黄金时代的巅峰超拟物主义（Peak Skeuomorphism），与博朗（Braun）、瑞士高级腕表及专业录音室模拟机架（Analog Hardware Rack）的奢华硬件质感相结合。通过**精细拟真的拉丝铝合金面板（Brushed Aluminum）**、**温润手工缝线皮革（Stitched Leather Accents）**、**物理机械指针 VU 动圈表头（Mechanical VU Meters）**、真空辉光管与滚花金属旋钮，将数字 Agent 升华成为一台可触摸、可把玩、极具机械灵魂的顶级物理硬件仪器。

---

## 一、视觉哲学与排版规则（严格对齐 37.png 规范）

- **[FACT]** 本方案严格对应《设计规范体系》第 37 页（`37.png`）所示规范：
  - **核心动作（Primary Move）**：`skeuomorphism`（拟物主义物理隐喻）
  - **表面行为（Surface Behavior）**：`physical realism`（真实物理世界材质）
  - **视觉特征（Visual Signature）**：`tactile metaphors`（触觉隐喻与浮雕质感）
  - **AI 关键词（AI Keywords）**：`skeuomorphic, realistic textures, physical metaphors, embossed, drop shadows, tactile`
- **[FACT]** 模拟真实世界的物体与材质。使用真实投影、丰富质感与物理隐喻，构筑极高的熟悉感与令人爱不释手的触觉吸引力。
- **[FACT]** 界面采用马鞍棕手工缝线皮革基底（`#3A2312`），搭配模拟动圈音频 VU 表头（背光刻度盘与红色实体指针）、拉丝黄铜按键（`#D4AF37`）、背光琥珀仪表（`#FF7700`）以及高精细浮雕倒角投影。
- **[INFERENCE]** 在 PiPocket 中，Skeuomorphism 将代码补全、模型推理与 MCP 协议交互彻底实体化为专业录音棚调音台上的物理推子与金属开关，赋予触屏前所未有的机械操作快感。

---

## 二、详细设计参数（Design Tokens）

### 1. 色彩与材质规范（Hi-Fi Analog Hardware Palette）
- **Brushed Aluminum 机架底板**：
  `linear-gradient(180deg, #E2E4E8 0%, #C8CBD0 50%, #B8BCC2 100%)` 伴随微细水平金属拉丝发丝纹
- **Stitched Leather 皮革饰带**：`#3A241A`（温润手工马鞍棕皮革，带象牙色缝线针脚）
- **Nixie Amber（辉光管琥珀金）**：`#FF8800` 至 `#FFB700`（高仿真充气放电辉光，带玻璃管折射外晕）
- **VU Meter Face（表盘底色）**：`#F7F3E8`（经典发黄米色模拟刻度盘）
- **VU Needle（表针赤红）**：`#D01414`（极细红色金属动圈指针）
- **Metal Bevel 边缘倒角**：
  `box-shadow: inset 1px 1px 2px rgba(255,255,255,0.9), inset -1px -1px 2px rgba(0,0,0,0.5), 0 4px 8px rgba(0,0,0,0.35)`
- **Knurled Steel 旋钮高光**：`radial-gradient(circle, #EAEAEA 0%, #888888 60%, #333333 100%)`

### 2. 字体与排版
- **机架钢印字体**：Helvetica Neue Medium / DIN 1451 / Noto Sans SC
- **标题排版**：`FontWeight.w700`，字号 `14pt`，全大写字母内嵌阴影（`text-shadow: 0 1px 0 rgba(255,255,255,0.8)` 模拟金属冲压蚀刻字）
- **刻度字体**：Futura Condensed / Univers，`10pt`，精密刻度线旁标注
- **代码字体**：Monaco / Courier，`12pt`，内嵌在带弧度防眩光玻璃罩后方

### 3. 按钮特效与微交互（Spring Latch Click & Specular Glint）
- **默认态**：沉重金属按键或翘板开关（Rocker Switch），具有真实的上下两段光泽与侧面投射暗影。
- **悬停态（Hover）**：金属表面流转一道圆弧形反光（Specular Sweep），旋钮边缘泛起微弱金属偏振光。
- **按压态（Pressed）**：**真实的物理按键机械行程（Physical Spring Travel）** —— 按键整体向下深沉压入 `3px`，顶部高光减弱，伴随如同高端 Hi-Fi 功放继电器吸合的清脆「咔嗒」触觉震动。
- **交互动作特效**：
  - 启动引擎：扳动带保护盖的金属重型开关，红色指示灯泡从内壁逐渐升温发光（模拟灯丝预热渐亮）。
  - Token 消耗与推理速率：机械指针在物理刻度盘上随 Token 流动真实左右摇摆跳动（Ballistic VU Needle）。

---

## 三、各界面排版与要素规格

### 1. 引擎界面（Engine Hi-Fi Rack Chassis）
- **顶部机架把手与拉丝饰板（Rack Ears & Brushed Faceplate）**：
  - 两侧带有四个内六角金属固定螺栓，中央金属刻蚀铭牌 `PiPocket Analog Computing Console // MODEL 26.4`。
- **双联动态 VU 表头（Dual Analog VU Meters）**：
  - **左表头 [TOKEN CONSUMPTION]**：米黄弧形刻度盘，红色指针随上下文实时生成弹力抖动。
  - **右表头 [CORE RUNTIME STABILITY]**：指示引擎与 Node 运行时压力，超过阈值进入红色过载刻度区。
- **琥珀色辉光管计数器（Nixie Tube Counters）**：
  - 三根真实的玻璃真空辉光管，内部橙黄灯丝发光显示会话耗时（如 `04:12`）。
- **重型金属开关控制排（Toggle Switchbank）**：
  - `[ POWER ON/OFF ]`（金属长拨杆开关）、`[ RESTART RELAY ]`（弹簧复位金属旋钮）。

### 2. 会话管理界面（Sessions Tape Cassette Deck）
- **磁带盒式会话列（Cassette Tape Slices）**：
  - 每个会话呈现为一个精致的复古透明卡式录音带（Cassette Tape），磁带视窗内可见正在转动的供带轮与卷带轮，手写风格便签标签标注项目名称。

### 3. 聊天与执行界面（Chat Analog Recording Stream）
- **物理磁带纸带记录流**：
  - 对话流仿佛从精密实验室心电图打印机上缓缓吐出的卷纸，用户输入为蓝色油墨打字机字体，助手输出为清晰的黑铅印刷字。
  - 思考过程收纳在一个带玻璃观察窗的避震模块内，内部真空管微弱发亮。
- **底部调音台推子输入区（Mixing Console Composer）**：
  - 底部控制台表面为拉丝金属，右侧发送键为一枚带有凹槽防滑纹路的大号金属滑动推子（Fader Knob），推至顶端瞬间完成触发发射。

### 4. ★ MCP UI 体系（MCP Patchbay & Switchboard）
- **MCP 物理跳线插孔盘（Analog Patchbay Matrix）**：
  - 将各个 MCP 服务器呈现为专业录音棚的 6.35mm 音频跳线插孔（Jack Sockets）：
    - `stdio` 为黄铜螺母紧固的接地实体插孔；
    - `http` 为带有金属防护帽的镀金平衡插孔。
  - 状态指示为复古螺口圆形指示灯泡（Jewel Indicator Lamps），正常连接散发温和绿宝石光泽。
- **stdio / HTTP 配置抽屉**：
  - 展开为精密仪器的校准金属侧板，参数调整为带刻度的金属电位器旋钮（Rotary Potentiometers）。
- **OAuth 设备认证流**：
  - 正中弹出带有镀铬边框的复古翻页时钟（Flip-Clock）卡片，数字翻牌动态呈现验证码，下附带金属护圈的两枚拨钮。
- **聊天中 MCP 专属工具卡（`mcp__<server>__<tool>`）**：
  - 带有金属铭牌烫印徽记 `[ANALOG MCP PATCH // BUS 01]`，破坏性写操作上方带有红色翻转式保护盖（Safety Flip-Cover）。

---

## 四、界面结构布局图解（Visual Layout Schema）

```text
╔════════════════════════════════════════════════════════════════════════╗
║ (O) PIPOCKET PRECISION COMPUTING RACK // UNIT 26.4.0               (O) ║
╠════════════════════════════════════════════════════════════════════════╣
║ ┌─ DUAL BALLISTIC VU METERS ─────────┐  ┌─ VACUUM NIXIE TUBES ───────┐ ║
║ │   TOKEN FLOW       SYSTEM HEALTH    │  │  [ 0 ] [ 4 ] : [ 1 ] [ 2 ] │ ║
║ │  ╭──────────╮     ╭──────────╮     │  │  (AMBER GLOWING FILAMENTS) │ ║
║ │  │   \      │     │    /     │     │  │  CURRENT SESSION DURATION   │ ║
║ │  ╰──────────╯     ╰──────────╯     │  └─────────────────────────────┘ ║
║ └────────────────────────────────────┘                                 ║
║                                                                        ║
║ ┌─ HARDWARE MCP PATCHBAY (6.35mm JACK CONNECTORS) ───────────────────┐ ║
║ │ [O] BUS-1: mcp-fs-server      (● JEWEL GREEN: ONLINE)  [ROTARY: MAX]│ ║
║ │ [O] BUS-2: mcp-network-cloud  (● JEWEL GREEN: ONLINE)  [ROTARY: MID]│ ║
║ │ [O] BUS-3: mcp-db-pipeline    (○ JEWEL AMBER: STANDBY) [ROTARY: MIN]│ ║
║ └────────────────────────────────────────────────────────────────────┘ ║
║                                                                        ║
║ ┌─ CRUSH-RESISTANT ANALOG CONSOLE ───────────────────────────────────┐ ║
║ │ > TAPE HEAD SCAN: EXECUTING REPO DISCOVERY                         │ ║
║ │ > RELAY SWITCH: CALLING PATCHBAY BUS-1 (mcp-fs-server)             │ ║
║ │ > SIGNAL AUDIT: 24/24 METERS PEAK IN OPTIMAL GREEN RANGE           │ ║
║ └────────────────────────────────────────────────────────────────────┘ ║
║                                                                        ║
║ [ ▤ BRUSHED FADER COMPOSER ]  Type prompt...          [ 🎚 PUSH FADER ]║
╠════════════════════════════════════════════════════════════════════════╣
║ (O) STITCHED SADDLE LEATHER CHASSIS // ALL HARDWARE OPERATIONAL    (O) ║
╚════════════════════════════════════════════════════════════════════════╝
```

---

## 五、界面渲染设计图（多端形态与全级菜单渲染）

以下为 Skeuomorphism（超精细拟物硬件与发烧级机架）在全设备规格与各级核心菜单下的完整像素级渲染图：

### 1. 平板横屏四栏全景架构（Tablet Wide 1280×854 - Precision Analog Studio Four-Panes Central）
拉丝铝合金面板、缝线鞍皮底衬、发光电子管四栏工作台：侧轨 PiRail + 会话列表 SessionsPane + 聊天与 MCP 工具卡 ChatPane + 引擎中枢 EnginePane：
![Skeuomorphism 平板横屏四栏全景](renders/skeuomorphic_tablet_wide_4pane.png)

### 2. 平板竖屏大屏工作台（Tablet Portrait 854×1280 - Hardware Rack Hub）
高分辨率平板竖屏下的真实物理机架、硬件拨动开关与旋钮矩阵：
![Skeuomorphism 平板竖屏工作台](renders/skeuomorphic_tablet_portrait.png)

### 3. 手机横屏操作流（Phone Landscape 792×360 - Analog Console Horizon）
移动端横屏适配的复古录音室问答流与推子式工具执行卡：
![Skeuomorphism 手机横屏执行流](renders/skeuomorphic_phone_landscape.png)

### 4. 手机竖屏核心页面与 MCP 各级菜单（Phone Portrait 360×792）

| 页面 / 菜单层级 | 渲染视图 | 核心要素说明 |
|---|---|---|
| **对话与 MCP 工具调用** | ![手机竖屏聊天流](renders/skeuomorphic_phone_portrait_chat.png) | 真实拉丝铝框、发光辉光管状态显示、阻尼感拨动开关与旋钮 |
| **MCP 服务器管理中心** | ![手机竖屏MCP看板](renders/skeuomorphic_phone_portrait_mcp_hub.png) | 6.35mm 插孔式跳线盘造型、宝石绿发光工作指示灯、步进电位器 |
| **stdio / HTTP 配置抽屉** | ![手机竖屏表单抽屉](renders/skeuomorphic_phone_portrait_mcp_drawer.png) | 金属拉丝仪表箱抽屉、沉头螺钉锁紧边框、复古按键音实体键 |
| **OAuth 设备流授权弹窗** | ![手机竖屏OAuth授权](renders/skeuomorphic_phone_portrait_mcp_oauth.png) | 琥珀色辉光管大字号验证码展示、铝合金刻字复制与跳转按键 |

