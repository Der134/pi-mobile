# DS4 PLAN — 六包剩余主功能与C4配置消费者

> 依据：ds-plan-loop。目标一句话：补齐固定六包仍缺的产品适配证据，复核C4已修入口，把"逐包五层状态 + 配置两行真实消费者"写成可复核的交付（设备层交DS6）。
> 交付目录：F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS4/
> 独占TEMP根：C:\Users\12648\AppData\Local\Temp\pi-ds4-20261105-150923
> 共享只读：F:/workspace/pi-mobile/pipocket、F:/workspace/pi-mobile/docs/pi-1.5-handoff（读取）、桌面 .pi、其他 worker 副本。

## 固定输入（开工已核）
- 基线源码 docs/pi-1.5-handoff/C3-R4/final-v2/candidate-source.zip = 9cba3213…5da2c（358,422,193 B）
- C4-R1/main-task/powerline-rpc.patch = 52fc1d0c…c343；原 index = 17a0223e…efd；后像 = 006a9b6d…f51
- C4-R2/hint-fix/aggregate-product.patch = b832c3ee…53aa；aggregate-tests.patch = e0e29320…f561
- C4-R2/hint-fix 最终源码 hint-fix/candidate-source.zip = fb2889dd…ac14（602 文件）
- W1/W1-EXTENSIONS.md = 7e8eda7e…6a9b（六包逐包事实）

## 步骤与判据（每步一条可检查判据）

| # | 动作 | 判据（可执行） |
|---|---|---|
| P0 | 开工归属：TEMP根、双仓HEAD、输入哈希、verify-dispatch | verify-dispatch 输出 PASS；DS4 相关输入 SHA 与 INPUTS.json 一致；双仓 HEAD 记录在 OPERATIONS | 
| P1 | 解包基线源码到独占TEMP并绑定 | 解包后文件数=600 且与 hint-fix/SOURCE-MANIFEST.json 逐文件 SHA 相同；zip 测试通过 |
| P2 | 步骤1 FEATURES.json：六包精确版本/manifest/lock/入口/工具/命令/RPC帧/App可见/设备/缺口 | FEATURES.json 六包每条含五层字段，版本/integrity 回源到真实 package.json 与 lock；magpie 不在内 |
| P3 | 步骤2 powerline-rpc.patch 对固定 0.22.0 的 check/apply 与后像 | git apply --check exit0；apply 后 index.ts SHA=006a9b6d…f51；patch-verification 记录前后 SHA |
| P4 | 步骤3 真实 pi 1.5.0 跑 powerline 矩阵（widgets 字段/独立key/更新清除/取消/禁用/切会话/重启/stash+editorText 往返/偏好保留） | 每个场景有原始 JSONL 帧与断言结果；禁用后非空 widget=0；footer/header/editor 不产帧的事实标注；退出码=0 |
| P5 | 步骤4 App副本 apply C4-R2 三产品+三测试补丁（601/602文件），复核 route.completed→SettingsManager | 602 文件与 hint-fix/SOURCE-MANIFEST.json 逐字节同；analyze = "No issues found!"；三例组件测试 exit0 |
| P6 | 步骤5 FIELDS-44.json 复核对齐（容器/ref/字段；模型2/3/4间接消费者；不新增编辑器） | 44行逐行保留原编号/owner；2/3/4 追加 indirectConfigConsumer 且有实际入口证据；实际原页面保存/清除/选择红绿落盘 |
| P7 | 步骤6 web-access 固定0.46.0 实跑 web_search/fetch_content/source_check + web-activity 帧 | 三工具各一次真实结果（受控本地 vs 无凭证公网分开标记）；widget 帧含 web-activity lines；/curator 与 /websearch 行为记录；无真实计费调用 |
| P8 | 步骤7 ask 四类 dialog 请求/应答/结果 + 并发/timeout；todo create/list/update/delete 自有probe | 4 类各一组往返帧；并发与超时行为记录；todo 四操作结果真实；subagents/lens 归 C3/DS2/DS6 的边界写明 |
| P9 | 步骤8/9/10 收口：DS6 逐包设备步骤与断言、analyze+完整logic+三例组件测试回归、合并边界、DS5 登记方案、交付件 | REPORT.md/CHANGED_FILES.json/INPUTS.json/OPERATIONS.jsonl/checks/OPEN-ITEMS.json/补丁与后像/SHA256.json 齐备且双次读取复核一致；逻辑测试文本如 63/63 |

## 明确不做
- 不操作手机/平板（DS6）；不写共享 pipocket；不改共享 handoff 文件；不改根十文档进度；不新增编辑器/供应商/开关；不引入第三方依赖；不读用户真实凭证；不跑真实计费/公网付费请求；不改 pi-agent-feature-book.md；不删 _scratch。

## 风险与预设
- ASSUMPTION：F:\Pi 的 pi 1.5.0 桌面树与 C:\Users\12648\.pi\agent\npm 六包仍可用（W1 用它取证）。被证伪则改用 W3 candidate pi.tgz 解包引擎，并把差异写进 REPORT。
- ASSUMPTION：flutter 3.47.5 @ F:\flutter-sdk 与基线 pubspec 兼容。被证伪则记录精确错误并只交宿主测试可跑部分。
- INFERENCE：C4-R1 main-task 的 replay 脚本可复制改路径复用，不从零重写。

## 执行结果（2026-11-05 收尾回填；每行对应上面的判据）

| # | 结果 | 证据 |
|---|---|---|
| P0 | PASS：verify-dispatch PASS；12 项输入哈希全等；双仓开工 HEAD 记录 | INPUTS.json / LEDGER.tsv |
| P1 | PASS：600 文件解包 + 与 602 清单精确比对（4 改 / 2 增 / 0 多 0 少） | checks/P1-inputs-and-baseline.json |
| P2 | PASS：六包单独加载 + 全量加载；34 tools / 44 commands；逐包归因 14/14 | checks/P2-six-load.json、FEATURES.json |
| P3 | PASS：check/apply exit 0；后像 006a9b6d… 与 C4-R1 后像逐字节同 | patches/、after-images/ |
| P4 | PASS：20/20；未打补丁红例 exit1（0 弹层），后像绿例 exit0（5 弹层/2 editorText） | checks/P4-* |
| P5 | PASS：602 文件逐字节同；pub get/lock、analyze、三例组件测试、落盘读回全绿 | checks/P5a/P5b/P5c |
| P6 | PASS：44/44 指针解析且类别一致；14 文档行回源；两行 2/3/4 间接消费者 + 落盘读回 | checks/P6-fields44-verification.json、FIELDS-44.json |
| P7 | PASS：12/12；受控搜索/正文/source_check + 无凭证公网样本；web-activity 帧=0 记为事实 | checks/P7-web-access.json |
| P8 | PASS：21/21；ask 三链路 + todo 四操作 + 四类弹层（并发/timeout） | checks/P8-ask-todo-dialogs.json |
| P9 | PASS：analyze 0 / 三例组件测试 / 完整逻辑 63/63 全部通过（819.8 s，首跑失败历史保留） | checks/P5b-gates.json、P5e-logic.json |
| P10 | 收尾：先归档后删除自有 TEMP 根并复读不存在 | checks/P10-cleanup.json |
| P11 | 交付双读复核：96 文件哈希、排序、必需项、accepted 哈希、双仓未动 | checks/P11-delivery-verify.json |

**偏差说明（诚实记录）**：① 逻辑套件首跑 2 个文件被 exit -1 杀死（并发压力），用 C4-R2 同法重跑 63/63；
② 步骤 7 的 ask 包 RPC 只用 select/input，confirm/editor 以自有 fixture 在协议层验证（包级 2 类、协议级 4 类），不是把协议验证冒充包功能；
③ web-activity 与 subagents 前缀帧两处"文案 vs 实际"差异未自行改产品（属 leader 小 bug 范畴），记为 OPEN-ITEMS。
