# 19 · Brutalism（经典粗野主义与建筑清水混凝土风格）

> **设计风格定义**：源自 20 世纪中期柯布西耶建筑粗野主义（Béton Brut）与重工业重载控制台哲学的真正经典粗野主义（Classic Architectural Brutalism）。**请严格区分于波普玩趣的新野兽派（Neubrutalism）**——经典粗野主义毫无任何糖果撞色或波普贴纸，而是以**冷峻裸露的清水混凝土质感（Raw Concrete Gray）**、**外露工程钢架骨骼（Exposed Steel Truss & Scaffolding）**、黑黄安全施工斑马线（Industrial Hazard Stripes）以及绝对诚实、不加粉饰的粗粝机器美学，展现硬核算力与工业级工具的原始崇高感。

---

## 一、视觉哲学与排版规则（严格对齐 36.png 规范）

- **[FACT]** 本方案严格对应《设计规范体系》第 36 页（`36.png`）所示规范：
  - **核心动作（Primary Move）**：`brutalism`（原始粗野与反装饰）
  - **表面行为（Surface Behavior）**：`unfiltered`（未经修饰的裸露结构）
  - **视觉特征（Visual Signature）**：`raw functionality`（纯粹机械功能主义）
  - **AI 关键词（AI Keywords）**：`raw HTML aesthetic, default styling, unapologetic, anti-design, functionalism`
- **[FACT]** 粗野、未经抛光，刻意呈现冷峻裸露。剥离一切装饰物，以最诚实的形式暴露结构与内容本身。永远功能优于形式（Function over form, always）。
- **[FACT]** 界面采用裸色建筑浅混凝土基底（`#F4F4EE`），所有容器与按键彻底为 `0px` 绝对直角（Radius 坚决 0px）；以纯黑 2.5px 粗实线界定边界，搭配高冲击力的纯原色色块（Raw Cobalt Blue `#0000FF`、Vermilion Red `#FF0000`），等宽打印字体 Courier New 与醒目的「FUNCTION OVER FORM」巨型标语。
- **[INFERENCE]** 在 PiPocket 中，Brutalism 塑造了无可撼动的工业巨兽稳定性，给予开发者一种「该系统绝不会崩溃、如同百年混凝土防空掩体般坚固」的极限工程信任感。

---

## 二、详细设计参数（Design Tokens）

### 1. 色彩与材质规范（Raw Architectural Concrete from 36.png）
- **Raw Concrete Canvas 底座**：`#F4F4EE`（裸色建筑浅混凝土）
- **Pane 构造面板**：`#EBEBE3`（预制浅灰水泥板）
- **Raw Block 卡片**：`#FFFFFF`（纯白石膏板）
- **Raw Cobalt Blue（核心功能块）**：`#0000FF`（绝对原色深海宝蓝）
- **Vermilion Red（急停/重要动作）**：`#FF0000`（高警示纯红）
- **Pure Yellow（三级警告）**：`#FFFF00`（工业警戒原黄）
- **Black Border 粗边框**：`2.5px solid #000000`，内部细线 `1.5px solid #000000`
- **Absolute 0px Corner**：所有卡片、输入框、按钮 `border-radius: 0px !important`
- **Zero Drop Shadow**：绝对无虚化投影 `box-shadow: none`
- **主文字颜色**：`#000000`（纯黑打字机墨迹）与 `#333333`（副文本）
- **Hazard Stripe 斑马纹**：
  `repeating-linear-gradient(45deg, #000, #000 12px, #FFCC00 12px, #FFCC00 24px)`

### 2. 字体与排版
- **工业机械字体**：IBM Plex Mono / Druk Wide / Akzidenz-Grotesk BQ
- **标题排版**：`FontWeight.w900`，字号 `18pt`，全大写字母紧缩，严苛左对齐，无任何平滑柔光
- **代码与参数**：Courier Prime / OCR-A，`12pt`，如同钢印冲压在混凝土标牌上的字符

### 3. 按钮特效与微交互（Hydraulic Press Slam & Mechanical Clank）
- **默认态**：沉重方正的厚重混凝土块或机械冲压钢制按键，直角边缘带 45° 倒棱（Chamfered Edges 0px）。
- **悬停态（Hover）**：无任何花哨渐变，四周亮起安全施工警示黄色边框（`2px solid #FFCC00`）。
- **按压态（Pressed）**：**液压冲床猛烈砸落（Hydraulic Slam）** —— 按钮直降 4px（`translateY(4px)`），并伴随如同重型机械开关咬合的低频重击触觉反馈（Heavy Industrial Impact Haptic），毫无拖泥带水的弹性形变。
- **交互动作特效**：
  - 急停（Emergency Stop）：红色巨型蘑菇状工业安全钮，按下后整个界面边缘显现一圈黑黄警示斜纹闪烁。

---

## 三、各界面排版与要素规格

### 1. 引擎界面（Engine Monolith Bunker）
- **顶部工业重型桁架（Steel Truss Header）**：
  - 纯黑钢梁横贯屏幕，粗体黑漆钢印 `PI-POCKET HEAVY SYSTEM // UNIT-01`，右侧带粗重的红黑警示标牌 `[ STATUS: ENGAGED ]`。
- **混凝土主控巨石（Concrete Monolith Core）**：
  - 巨大的一体浇筑混凝土面板，表面带细腻的水泥砂孔纹理，中央安装一枚工业级带锁保护罩的启停按键 `[ ENGAGE RUNTIME ]`。
- **铆接钢板指标舱（Riveted Metrics Bay）**：
  - 四角带有明显沉头螺栓与铆钉图案的钢板舱体，刻印 `NODE: 26.4.0` 与 `LOAD: 18.2%`。
- **重载暗舱终端（Industrial Raw Terminal）**：
  - 厚重下凹的水泥排渣槽式代码窗口，绿色粗字体打印底层 RPC 与进程状态。

### 2. 会话管理界面（Sessions Monolith Archives）
- **混凝土档案馆抽屉（Steel Filing Cabinet）**：
  - 会话被组织为重工业档案铁柜中的抽屉阵列，每一个抽屉正面带有钢制拉手柄与冲压铭牌标签，拉出抽屉伴随沉重的钢珠滑动音效。

### 3. 聊天与执行界面（Chat Raw Structural Conduit）
- **钢构管道会话流**：
  - 用户输入与助手回复被安置在坚硬的水泥沟槽式通道内，左侧为竖直贯穿的重型黑色角钢导轨（Steel Guide Rail）。
  - 思考过程折叠栏标注为纯机械警告标语 `// HYDRAULIC REASONING CYCLE ACTIVE //`。
- **底部重型操作台（Bunker Composer）**：
  - 犹如工业机床的实体控制面板，厚重粗糙的防滑钢板表面，发送键为一枚带有斜纹防滑滚花（Knurled Steel）的正方形工业推杆键。

### 4. ★ MCP UI 体系（MCP Industrial Power Grid）
- **MCP 重载电力网络配电盘（Switchgear MCP Matrix）**：
  - 将所有 MCP 服务具象化为高压变电站配电箱（High-Voltage Switchgear Racks）：
    - `stdio` 为带有粗重电缆接入符号的本地电机舱（Local Generator）；
    - `http` 为带有避雷针天线符号的远程变压节点（Remote Substation）。
- **stdio / HTTP 配置面板**：
  - 如同工业设备配线图的严密表格，参数配置为金属旋钮与带防护杠的拨动开关（Toggle Switches）。
- **OAuth 设备认证牌**：
  - 呈现为一块带有螺栓紧固的黄色工业警示铁牌，正中以巨大的粗黑等宽体打印验证码，配有粗重的黑黄警示按钮。
- **聊天中 MCP 专属工具调用**：
  - 带有粗重的工业警示黄色横条 `[!] MCP HEAVY EXPOSURE: FILESYSTEM.WRITE`，破坏性操作带纯红安全锁挂牌标记（Lockout-Tagout Symbol）。

---

## 四、界面结构布局图解（Visual Layout Schema）

```text
[///////////////////////// HEAVY HAZARD STRIPES /////////////////////////]
| PIPOCKET INDUSTRIAL BUNKER // SPEC: B1-LOCAL NODE // REVISION 26.4.0   |
[========================================================================]
| ┌── PRECAST CONCRETE SLAB 01: ENGINE CORE ───────────────────────────┐ |
| │ [!] POWER GRID ACTIVE   RPM: 100%   CORE TEMP: NOMINAL             │ |
| │ [ STEEL PLATE: RIVETED ]              [ LOCKOUT-TAGOUT: VERIFIED ] │ |
| │                                                                    │ |
| │ +--------------------------+       +-----------------------------+ │ |
| │ | [ EMERGENCY STOP ] (RED) |       | [ HYDRAULIC RESTART ] (YEL) | │ |
| │ +--------------------------+       +-----------------------------+ │ |
| └────────────────────────────────────────────────────────────────────┘ |
|                                                                        |
| ┌── SWITCHGEAR MCP GRID 02: HIGH-VOLTAGE CONDUITS ───────────────────┐ |
| │ [BUS-A] mcp-filesystem (stdio)   // LOCAL MOTOR ACTIVE   [ ENGAGED]│ |
| │ [BUS-B] mcp-remote-api (http)    // HIGH-VOLTAGE FEEDER  [ ONLINE ]│ |
| └────────────────────────────────────────────────────────────────────┘ |
|                                                                        |
| ┌── INDUSTRIAL CONSOLE TROUGH ───────────────────────────────────────┐ |
| │ >>> STRUCTURAL SCAN EXECUTING ON WORKSPACE: /storage/emulated/0    │ |
| │ >>> 24/24 HEAVY CONCRETE TESTS CRUSHED WITH PASS                   │ |
| └────────────────────────────────────────────────────────────────────┘ |
|                                                                        |
| [ HEAVY STEEL KEYBOARD ]  _TYPE INDUSTRIAL COMMAND...   [ ◼ ENGAGE ]  |
[////////////////////////////////////////////////////////////////////////]
```

---

## 五、界面渲染设计图（多端形态与全级菜单渲染）

以下为 Brutalism（经典建筑粗野主义与重工堡垒）在全设备规格与各级核心菜单下的完整像素级渲染图：

### 1. 平板横屏四栏全景架构（Tablet Wide 1280×854 - Heavy Industrial Four-Panes Bunker）
清水混凝土质感、警示黑黄斑马条、重工机械构件四栏工作台：侧轨 PiRail + 会话列表 SessionsPane + 聊天与 MCP 工具卡 ChatPane + 引擎中枢 EnginePane：
![Brutalism 平板横屏四栏全景](renders/brutalism_tablet_wide_4pane.png)

### 2. 平板竖屏大屏工作台（Tablet Portrait 854×1280 - Concrete Bunker Hub）
高分辨率平板竖屏下的预制混凝土板构件卡片与重型电力母线拓扑：
![Brutalism 平板竖屏工作台](renders/brutalism_tablet_portrait.png)

### 3. 手机横屏操作流（Phone Landscape 792×360 - Heavy Industry Horizon）
移动端横屏适配的工业钢轨问答流与重工机械工具卡：
![Brutalism 手机横屏执行流](renders/brutalism_phone_landscape.png)

### 4. 手机竖屏核心页面与 MCP 各级菜单（Phone Portrait 360×792）

| 页面 / 菜单层级 | 渲染视图 | 核心要素说明 |
|---|---|---|
| **对话与 MCP 工具调用** | ![手机竖屏聊天流](renders/brutalism_phone_portrait_chat.png) | 钢制铆接卡片、工业警示黄色横条、防爆急停开关质感 |
| **MCP 服务器管理中心** | ![手机竖屏MCP看板](renders/brutalism_phone_portrait_mcp_hub.png) | 预制混凝土质感底板、高压配电母线风格开关、工业重载标签 |
| **stdio / HTTP 配置抽屉** | ![手机竖屏表单抽屉](renders/brutalism_phone_portrait_mcp_drawer.png) | 工业防爆接线箱样式、金属沉孔固定框、大面积工业黄动作键 |
| **OAuth 设备流授权弹窗** | ![手机竖屏OAuth授权](renders/brutalism_phone_portrait_mcp_oauth.png) | 钢板刻印授权铭牌、粗体钢印验证码、重型机械控制按键 |

