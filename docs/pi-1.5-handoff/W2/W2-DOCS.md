# W2 文档阅读与明确发送：交给 W5 的研究基线

日期：2026-11-04。FACT：本交付仅研究与只读证据；未改 App、未安装依赖、未上传用户文件、未调用计费模型。输入副本在 `inputs/`，哈希见 `input-hashes.jsonl`；两仓 HEAD、完整工作状态分别见 `*-head.txt`、`*-status.txt`。副本是本任务隔离读取集，不是可构建分支；W5 从 W6-A 集成版本另开隔离副本，不覆盖本目录或其他任务。

FACT：根 HEAD `69ec483749f2139a548b6e2de4df968ca04e81b9`；pipocket HEAD `7182ed947b97aba909dd39858d0ac0455b53262f`。工作目录存在改动，因此证据绑定实际文件哈希，不能仅靠 HEAD 重现。项目约束为 Dart ^3.13.4、archive ^4.3.0（inputs/pubspec.yaml）；锁文件要求 Flutter >=3.44.0。SDK 缓存声明 Flutter 3.47.5 / Dart 3.13.4；命令行验证未成功，不能当作可构建证明。

## 1. 当前链路与必须修改的位置

FACT：以下为本轮源码复核，不是运行结果。

```text
chat_page.dart:1212 _pickAndAttach
 → MethodChannel pickFile
 → MainActivity.kt:192 ACTION_OPEN_DOCUMENT (*/*)
 → MainActivity.kt:345 SafePickedFile.copy(filesDir/uploads)
 → SafePickedFile.kt:11–36 限额流式复制；图片读 bytes
 → MainActivity.kt:350 图片转 base64；返回 name/path/mime/size
 → chat_page.dart:1224 validateAttachment
 → 图片能力提示 / File(path).readAsString
 → PendingAttachment → _pendingChip:2023 文件名、大小、移除
 → 用户 _send:1121 → composePrompt:1149
 → 非流式 SessionManager.runPrompt:147 → EngineService.rpc
 → 流式 _sendDuringStream:1372 → _sendQueued:1485（steer/follow_up）
 → message 文本 + images[{type:image,data:base64,mimeType}]
 → 引擎再交供应商；本轮没有供应商实测
```

FACT：`attach.dart` 的 validateAttachment 对 PDF 后缀明确拒绝，对 doc/docx/xls/xlsx/ppt/pptx 与压缩包拒绝；更早的 `SafePickedFile.MAX_FILE_BYTES=64KB` 会先拒绝大型非图片，修改 Dart 拒绝文案不能解除原生限额。图片当前为 6MiB，文本 64KiB；这些是既有发送约束，不是文档阅读容量目标。原生按 MIME 判图片，而 Dart 还按后缀判定，必须统一签名检测，避免 MIME/扩展名不一致。

FACT：待发送 chip 没有内容预览入口；`_clearPending` 只清列表，移除 chip 也只移列表。`composePrompt` 即使 imagesSupported=false 仍组装图片；聊天页 `_currentModelSupportsImages` 在目录为空或找不到模型时返回 true，纯函数 modelSupportsImages 的保守判断没有覆盖该路径（inputs/chat_page.dart:1258，inputs/attach.dart）。

INFERENCE：需要新增本地解析结果与阅读页，而不是把二进制转字符串。依据上述读取与组装链路；若 W6-A 已改附件结构，W5 必须回源重新定位。

## 2. 固定官方来源与候选比较

FACT：下列官方资料于本轮读取；精确包元数据保存为 `*-metadata.json`，包含 pubspec、归档 URL 与官方 SHA256。动态文档中的 latest 不等于版本锁，发布前必须按归档核对接口。官方宣称均非本机实测。

| 候选 / 固定版本 | 官方证据、能力 | Android / Flutter、离线与代价 |
|---|---|---|
| Android PdfRenderer：API 21 渲染；API 35 文本 | FACT：[Renderer](https://developer.android.com/reference/android/graphics/pdf/PdfRenderer)、[Page](https://developer.android.com/reference/android/graphics/pdf/PdfRenderer.Page)。页面 render 与 getTextContents 是不同接口，后者 API 35 才加入。 | FACT：系统接口，无新增 Dart 包；本地文件描述符。INFERENCE：旧 Android 只能靠该接口预览/发送页面图，不能证明文本提取。系统 API 无独立商业 SDK 采购；不能把 Android 系统内全部组件统称某一种许可证。 |
| pdfrx 2.11.0 | FACT：[包](https://pub.dev/packages/pdfrx/versions/2.11.0)、[PdfPage API](https://pub.dev/documentation/pdfrx/latest/pdfrx/PdfPage-class.html)；页面渲染、loadText、structured text；MIT 包许可。 | FACT：元数据要求 Dart ^3.13.0 / Flutter >=3.47.0；Android 支持，PDFium 经 native assets 打包。INFERENCE：SDK 缓存版本满足下限，仍须实际构建。离线本地打开路径可用；构建期原生资产下载与运行期不联网要分别检查。 |
| syncfusion_flutter_pdf 35.1.43 | FACT：[包及文本抽取](https://pub.dev/packages/syncfusion_flutter_pdf/versions/35.1.43)，非 UI PDF 库；可读取、提取文本、处理密码。它不是 PDF 页面查看器。 | FACT：Dart ^3.7.0 / Flutter >=3.35.1；Android 声明支持。页面显示需另配 PdfRenderer 或单独评估 viewer。INFERENCE：本地 bytes 处理可离线；http 依赖存在，须断网验证所走路径。商业或社区许可，不能直接视为免费开源。 |
| Office 候选 A：excel 4.0.6 | FACT：[官方包](https://pub.dev/packages/excel/versions/4.0.6)有 decodeBytes 与逐 sheet/cell 读取接口，MIT。公式计算、图表、图片、加解密列在路线图，不能当作已有完整能力。 | FACT：Dart >=3.0 <4，Android 声明支持；archive ^3.6.1、xml >=5 <7、collection ^1.15、equatable ^2。与项目 archive ^4.3.0 无交集。INFERENCE：适合作独立探针或经过源码移植的备选，不能直接加入当前工程。 |
| Office 候选 B：docx_to_text 1.0.1 | FACT：[官方包](https://pub.dev/packages/docx_to_text/versions/1.0.1)提供 docxToText(bytes)，明确 text only；MIT。 | FACT：Dart >=2.18 <4，Android 声明支持；archive ^3.3.6、xml ^6.2.2；同样与 archive 4.x 冲突。INFERENCE：可做文本基准候选，不能承担表格、图片、分页和原版式承诺。 |

FACT：两个 Office 候选都有公开实际读取接口，不是只有“生成 Office”的库；本轮未执行其解析，因此“本项目已可用”仍为 UNKNOWN，需固定包独立解析样本和构建才能判断。

FACT：[Syncfusion 社区条件](https://www.syncfusion.com/products/communitylicense)包括年总收入低于 100 万美元、开发者不超过 5、员工不超过 10，外部资本不得曾超过 300 万美元；须申请资格验证，开源项目须先联系注册；客户所有权/分发另有条件。UNKNOWN：本项目资格、商业报价、授权范围，缺主体资料和许可确认，不以研究者推断代替许可。MIT 候选仍须保留版权与许可声明；PDFium 的第三方许可需要随实际二进制归档审核。

FACT：pdfrx 直接依赖为 pdfrx_engine ^0.9.0、pdfium_flutter ^0.4.1、url_launcher ^6.3.2、web ^1.1.1、material_ui ^1.0.0，以及 collection/crypto/flutter/path/path_provider/rxdart/synchronized/vector_math/yaml（未约束项见元数据）。Syncfusion 直接依赖 flutter、intl >=0.18 <0.21、xml >=7.0.1 <8、crypto >=3 <4、convert >=3 <4、http ^1.2.1、syncfusion_flutter_core ^35.1.43。

UNKNOWN：全部传递依赖最终精确版本、原生 PDFium 版本/ABI 闭包及许可全集，尚无独立 pub get 锁文件；不能把上面的范围称为已锁定依赖。W5 在隔离工程固定直接版本、不使用 dependency_overrides 掩盖冲突，保存 pubspec.lock、pub deps --json、Gradle dependencies、native assets 和 LICENSE/NOTICE 哈希，才能解除此闸门。

UNKNOWN：各方案 release APK 增量、首次打开耗时、峰值内存、退出残留，本轮没有构建或设备测量。不得预设 5MB。验证方法：同一 W6-A 基线、同 ABI/签名/压缩配置，分别构建候选与基线，记录字节差；用同一组样本测冷/热打开与翻页，记录 Android dumpsys meminfo 峰值及关闭后稳定值。ARGB 位图最低像素数据量为宽×高×4，另计解码与拷贝；这只是预算计算，不是 RSS 实测。

## 3. 推荐与完整格式矩阵

INFERENCE：优先做 pdfrx 2.11.0 的 PDF 本地预览/按页文本抽取探针，Office 用项目已有 archive 4.x 加固定 XML 解析器实现受限 OOXML 内容读取；理由是避免两个旧 Office 包的依赖冲突，也能明确控制图片关系与表格结构。若 PDFium 体积、构建或中文样本失败，则转 PdfRenderer + 经许可确认的 Syncfusion 文本抽取；只用 PdfRenderer 的 API 35 分支不能覆盖旧系统文本需求。推荐是待探针验收的实施方向，不是已通过选型。

UNKNOWN：XML 包精确版本及与现有依赖的可解析闭包尚未固定；在此完成前不允许 W5 宣称依赖锁定完成。PPTX 没有在本轮验证的现成 Dart 全功能候选，需实现关系驱动内容解析并实测。结构依据：[Microsoft Open XML 幻灯片文本](https://learn.microsoft.com/en-us/office/open-xml/presentation/how-to-get-all-the-text-in-a-slide-in-a-presentation)；该文的 .NET 示例不是 Android 可直接集成证明。

下表均为 **ASSUMPTION：W5 的目标契约**，影响阅读页与发送结果；若样本推翻能力，必须展示缺失项并继续补实现或转换方案，不能把目标改成仅纯文本。

| 格式 | App 页面显示 | 文本 / 表格 / 文内图 | 发给模型与原版式边界 |
|---|---|---|---|
| PDF 文本型 | 原页面翻页/缩放，独立提取内容页 | 按页文字；表格不自动保证行列重建；页内图优先通过整页图保留，独立原图提取未验证 | 可选文本、选定页面图；页图不是原始嵌入图片。双栏/字体映射错误须标注，不宣称阅读顺序完全正确 |
| PDF 扫描型/混合型 | 可渲染页仍可看 | 无文本页标“未检出文字，可能为扫描页”，不是“空白文件”；OCR 未实现 | 用户选页图交视觉模型；无视觉能力则保留本地预览并提示。OCR 路径需另评离线中文识别模型、许可/体积与置信度，不伪称本轮已提取 |
| 图片 | 缩放、方向校正 | 不默认 OCR；动画/多帧明确帧选择 | 发送用户选原图或压缩图，显示分辨率/压缩情况；只支持供应商接受的 MIME，不把 BMP/GIF 普遍视为可接收 |
| TXT/Markdown | 可复制正文，Markdown 可读视图与原文 | 明确编码；本地相对图片仅在已授权范围读；远程图片不自动获取 | 选定文本与可选图片；无固定物理页，用行号；编码失败提示选择/转换编码，不能替换乱码后称成功 |
| DOCX | 段落、列表、表格、关联内嵌图片的内容视图 | document.xml + relationships；页眉脚/脚注需明确覆盖；图形、公式、SmartArt 缺失需列项 | 按段落/表格编号发文字及图片；不伪造 Word 页码。字体、浮动对象与分页不能保证；需原版式时用户本地导出 PDF 再导入 |
| XLSX | sheet 切换与虚拟表格、图片区 | sharedStrings/inlineStr/数值/日期/合并格、drawing relationships；公式与缓存值分开标记 | 带 sheet!A1 范围的表格文字，图片按锚点归属；不执行公式，不保证缓存最新；图表缺失明确提示；打印分页不等于 sheet |
| PPTX | 每张幻灯片的内容页、文字/表格/图片 | 按 presentation relationships 得到 slide 顺序，读取文本、表格、图片；母版/备注独立覆盖状态 | 真实 slide 编号；缺母版图/图表/SmartArt 必须警告；内容卡不能标“原幻灯片预览”。原版式解决路径为本地导出 PDF 或另评商业渲染 SDK |
| 旧 DOC/XLS/PPT | 明确暂未解析 | 不按 ZIP/XML 读取；需二进制格式专用解析器 | 提示本地转换为 OOXML/PDF；后续可单独评 Apache POI Android 移植，当前未验证，不用服务器转换绕过不上传目标 |
| 加密 / 损坏 | 密码需求、格式损坏、解析不支持分别显示 | PDF 密码仅内存；旧 API 失败不得误报损坏；加密 Office 尚不支持 | 提示本地解密副本后重新选择；不暴力解密、不泄露密码；失败无“提取成功”空内容附件 |

## 4. 实施责任、文件入口与释放

实施步骤（独立验收标准见括号）：

1. W5 在 W6-A 后读取实际版本，划定 `attach.dart`、`chat_page.dart`、`MainActivity.kt`、`SafePickedFile.kt` 所有权；新建解析结果结构及阅读页。（复核 diff，每行对应需求。）
2. Kotlin 保持系统文件选择，检查 MIME+签名，按实际流量计数、复制到本次附件私有缓存；Dart 不接收整份文档 base64。（未知 size、伪造 MIME、慢流和中途异常均用真实 provider 验证。）
3. pdfrx 路线由 Dart 管文档与页面生命周期，Office 在可取消 isolate 解析 ZIP/XML；原生备选必须实现 MethodChannel open/render/text/close，以文档 ID 定位，Kotlin 后台串行管理 renderer、page、descriptor，API 35 才调用文本接口。（原生功能用真机截图与文本结果分别验证。）
4. 阅读结果保留来源、页/slide/sheet、文本、表格、图片索引及警告，状态区分成功/部分/无文本/加密/损坏/超限/取消。（不能仅以字符串非空判成功。）
5. 预览进入待发送前展示选中内容；用户确认后才组装现有 message/images。发送时重新检查实际 provider+model 的视觉能力、MIME、数量与上下文预算；未知能力提示，不写“已作为视觉输入”。（本地受控接收端逐字段核对；无自动真实调用。）
6. 退出阅读页取消任务并释放页图、controller、PdfDocument、isolate；原生 finally 关闭 page→renderer（按 API 所有权关闭 descriptor），不可留当前页句柄阻塞后续。待发送条目仍持有的缓存不早删，移除/取消/成功发送后按引用清理本任务文件；失败允许重试。重启清理仅限可证明属于本任务的过期缓存，不删用户文件。（打开关闭 20 次测内存/句柄，缓存回到基线。）

ASSUMPTION：初始安全预算建议为输入 32MiB、ZIP 总展开 128MiB/单条目 32MiB/5000 条目、最多索引 500 页或 slide、单张解码不超过 16M 像素、预览页图不超过 4M 像素且最多缓存 3 页、解析 30 秒可取消；这些是探针参数，不是测得支持上限。发送沿用现有每图 6MiB/文本 64KiB作为兼容起点，并加总消息预算和供应商更小限制；不能拿这些值限制全部本地阅读。W5 需边界±1与低内存机测量后固定，失败时调整参数并记录依据。

ASSUMPTION：所有预算超限显示“已处理范围/未处理范围/原因”，默认停止，不静默截断；经用户选择范围后可继续。拒绝 ZIP 路径逃逸、外部关系自动请求、宏执行；ZIP 中重复路径/超高压缩比需要真实累计字节闸门。文件内容只当用户数据，不执行其指令。

ASSUMPTION：模型消息头示例：`来源: 合同.pdf；文本: 第1–3页；图像: 第2页页面图1张；未发送: 第4–20页；警告: 第2页无文字层`。DOCX 用段落索引、XLSX 用 sheet 与单元格、PPTX 用 slide，严禁虚构页码。发送原图、页面图、提取文本分别列明，用户可取消；预览中任何操作都不触发网络。

## 5. 样本清单与独立验证（待准备，不冒充已运行）

UNKNOWN：本轮没有经哈希固定的真实文档样本与手机/平板结果。以下是 W5 必须收集的样本清单，不是样本已经存在的声明；使用公开许可文档或经授权本地文件，不上传用户文件。每份记录来源 URL/本地来源、许可、SHA256、字节、生成软件版本、预期页数/段落/单元格/图片与人工标注，不能拿解析器自己的输出当正确答案。

| 编号 | 实际文件要求 | 独立判据 |
|---|---|---|
| P01/P02 | 中文多页双栏 PDF，含表格、嵌入图；纯扫描及混合 PDF | 原查看器逐页截图比对；人工文字与页码；无文字页明确状态 |
| P03/P04 | 已知密码 PDF（正确/错误/取消）、截断损坏 PDF | 不泄露密码；状态有区别；无空白成功 |
| I01/I02 | 中文截图、大尺寸照片、旋转照片、动画 GIF、实际超限图 | 缩放/方向/帧说明；发送 MIME 与真实编码一致 |
| T01/T02 | UTF-8 中文 Markdown（表格、本地/远程图）；UTF-16/GB18030 TXT | 编码提示正确；不自动联网；选中范围逐字一致 |
| D01 | 多页中文 DOCX，合并表格、页眉脚、内嵌/浮动图片、公式 | 与桌面阅读器人工对照；缺失结构逐项列明；不能伪造页码 |
| X01 | 多 sheet XLSX，中文、合并格、日期、公式缓存、图表、图片 | 单元格地址/值/类型对照；不把公式文本当结果；缺图可见 |
| S01 | 多 slide PPTX，非顺序文件编号、中文、表格、母版图、备注、SmartArt | slide 顺序按关系；每页文字/图计数对照；缺图提示 |
| O01/O02 | 真实旧 DOC/XLS/PPT、真实加密 OOXML、损坏 ZIP/缺关系 OOXML | 可辨别的失败分类与本地转换路径，不崩溃、不假成功 |
| L01 | 各限额下/等于/上边界、ZIP 高压缩比、超多单元格/页面 | 实际读入量受限；取消可用；关闭后磁盘/内存回收 |

W5 独立验收次序：

1. 固定候选包与真实样本，先验证文本/表格/图片，再决定格式矩阵中哪些已实现；保存原始输出与人工差异，不仅给通过数。
2. 本地无网络打开每类文件，记录截图和解析统计；模拟接收端验证“选择→预览→取消”为零发送，只有明确发送才有一条正确 message/images。覆盖非流式、steer/follow_up、发送失败重试、切换模型和会话。
3. 记录测试端性质为受控本地响应，不能写真实模型已理解图片；供应商视觉目录只是能力声明，真实服务验证必须另行授权。
4. dart analyze 与项目逻辑测试；Android 真机打开、翻页、旋转、缩放、退出重开，两设备独立留证。设备安全门/每次 dump/尺寸断言遵守 AGENTS；设备占用则停止，不抢屏。
5. W6-B 负责集成包、恢复验证与安装。W5 交依赖闭包/许可、样本 manifest、原始输出、截断缺图记录和未验证项；本研究不能替代设备验收。

## 6. 证据与遗留闸门

FACT：现有消息图片已由 `lib/ui/chat.dart:22` PiImageStrip 显示，并在 :101 的 _openFull 用 InteractiveViewer 放大至 6 倍；它消费消息图片块，不是待发送附件预览。W5 应复用适合的显示行为，保留坏图/超限可见提示，不能把发送后显示当作发送前预览（副本 `inputs/ui-chat.dart`）。

FACT：四个候选归档的实际 SHA256 均匹配官方元数据，见 `package-hashes.txt`；包内许可证已逐个保存。压缩源包分别为 pdfrx 3,350,838 B、excel 174,385 B、docx_to_text 18,635 B、Syncfusion 924,609 B；这些绝非安装包增量。Syncfusion 包内 LICENSE 写开发者“少于 5”，官网社区页写“不超过 5”，存在边界差异；资格必须以取得的有效授权条款为准，不据官网单页自行判断。完整商业合同仍需确认。

FACT：已完成的是源码读取、官方页面读取、四个固定版本元数据下载；详细操作与真实错误见 `OPERATIONS.md`。未执行 App 功能、文档解析、构建、设备或模型验证。

UNKNOWN：进入正式 W5 实现前仍需补齐：完整传递依赖锁和许可闭包、实际 Office/PPTX 样本探针、XML 精确版本、资源预算实测。W5 可按本设计做隔离探针，不能把此文当成“所有候选已验证通过”。W6 集成人统一合并，本任务不写共享 TODO/CHANGELOG；请 W6 将这些开放项登记到 TODO，进度登记到 CHANGELOG。

INFERENCE：本轮可复用教训是“先查原生入口限额”和“读取候选精确 pubspec 再称可集成”；依据原生 64KB 与 archive 版本冲突。现有 AGENTS 的回源/无证据不写 PASS 已覆盖，暂不增设重复规则。
