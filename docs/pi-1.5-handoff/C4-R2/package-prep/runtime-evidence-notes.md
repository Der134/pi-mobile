# C4-R2：实际 App 扩展帧取证

**FACT**：本笔记只读工作区内 C3-R4/final-v2 源码归档、R2 脚本及 R1 主任务范围；没有设备调用、产品修改或任何 TEMP 访问。以下 App 行号均指 final-v2 `candidate-source.zip` 内成员，不沿用前代 R4 APK 身份。

| 绑定 | SHA256 / 来源 |
|---|---|
| FACT：final-v2 源码 ZIP，实际复算 | `9cba32139a092ecbfc1b577bafbbe310e8fe20942307ced23444d305d9c5da2c` |
| FACT：final-v2 APK 期望身份，来自 apk-binding.json | `c4e7e9683596b140eb8c998a3e3a2b2f3b711a3d49db97010c05e2b52ec88cc6`；该 JSON SHA 为 `510f5758b7981dd572caa3a5ba9708b848f335cef10c64319b3336efa2c50b96` |
| FACT：engine_service.dart | `2a6bb92d408d1debe894705a12fe651643655287fdd7b17c703ffb3710dd2317` |
| FACT：engine_log.dart | `91889caa139b5d28935cb0c4a073bc00a4b82118ae916ff8d3f5ed2fcf3bf80d` |
| FACT：engine_setup.dart | `f767612b76e88a6ec49dab7762efb05b89ef11c93bcfdbf2e985a4de78d08809` |
| FACT：local_commands.dart | `4cdb6137ec140ac744a68f805a33ed1ffb4b0529d87ac4df5d0f8dad7dc716b5` |
| FACT：chat_page.dart | `df3efee254bb090ae51ec8bd9b5a470da52b325761f56b3fd95ef4d6b51ff095` |
| FACT：extension_ui.dart | `acc82fefe759bc54041378f4e39e1357d66e3f623630cf1a35ebffea993f2312` |
| FACT：extension_ui_host.dart | `c53996c10a3833fea02eacf55d091c49c6c7fb0bd77a59a2d95c317f4330b3ee` |

**FACT**：R2 `files.py` 的 bind 分支从设备拉取 base.apk，并与 final-v2/apk-binding.json 比较，同时复读 13/1.5.0 及 pi.tgz。该脚本不是安装结果本身；root 仍须保留其实际 `tablet/INSTALLED-APK.json`、命令输出及拉回包 SHA。包内扩展另外由 R2 tar 部署，不能用 APK 哈希代替实际扩展文件 hash/sourceInfo 身份。

## 日志路径由源码确定

**FACT**：`engine_setup.dart:82-84` 定义 supportDir=getApplicationSupportDirectory、piHome=`<supportDir>/pihome`。`engine_service.dart:732-734` 把真实启动 spec 的 supportPath 交给 EngineLog。`engine_log.dart:36-43` 的路径规则是：

```text
<supportPath>/logs/engine-<设备本地 YYYY-MM-DD>.log
```

**FACT**：本轮 R2 绑定的 agent 为 `/data/user/0/com.pipocket.pipoc.debug/files/pihome`，按上述默认 EngineSetup 关系，对应的源导出日志目录是 `/data/user/0/com.pipocket.pipoc.debug/files/logs/`，run-as 相对路径为 `files/logs/`。应在这个明确目录只读列出实际文件名，再读取实际日期文件；文件名取设备 DateTime，不用宿主日期猜文件名，也不在整个私有目录搜索配置。

由 root 在自己的设备命令记录中执行以下只读操作；本笔记未执行：

```text
adb -s 02888C1205441540 shell run-as com.pipocket.pipoc.debug ls -l files/logs
adb -s 02888C1205441540 exec-out run-as com.pipocket.pipoc.debug cat files/logs/<实际列出的 engine-日期.log>
```

**FACT**：`engine_log.dart:50-54` 在当前文件超过 2 MiB 后改名为同名 `.log.1`，最多留一个轮转；若本轮有轮转也需保存 `.log.1`。日志每行带本地 HH:mm:ss。App 的 `tail` 只枚举以 `.log` 结尾的文件（`:94`），不能据该摘要代替轮转原文。

**UNKNOWN**：实际 supportPath/日期文件是否已出现、日志写入是否成功，由 root 当前启动记录与上述目录复读确认。本笔记没有读取设备。若实际 agent/support 不符合本轮绑定，应先记录差异，而非改用猜测路径。

## 哪些帧确实落盘

| 入口 | final-v2 的实际写入行为 |
|---|---|
| FACT：扩展 UI 请求 | `engine_service.dart:1118-1125` 写 `[ext-ui <method>] <原始JSON>`；未知方法是 `[ext-ui unknown]` |
| FACT：扩展 UI 回复 | `:1147-1156` 由桥生成 `{type:"extension_ui_response",id,...payload}`，先写 `[ext-ui reply] <JSON>`，随后单独写 stdin |
| FACT：stderr / 非 JSON stdout | `:805-810` 写 `[stderr]`；`:1040-1047` 将非 JSON 输出落盘 |
| FACT：常规成功 JSON | `:1084-1105` 关联 pending，但成功 get_commands/get_state/prompt 默认不保存到普通日志 |
| FACT：diagCompactFrames | `:928-937`、`:1094-1103` 为 compact/abort 与失败帧诊断；扩展请求/回复的上述日志不依赖此开关，本轮取 ext-ui 不需要拨这个配置 |

**FACT**：`[ext-ui reply]` 写在 stdin 操作之前，之后的写异常被捕获；单凭这条日志只能证明宿主构造并尝试回复，不能证明引擎收到。Edit 的后续 `set_editor_text`、队列 sent 文件复读和实际输入框，才补足同入口往返证据。`EngineLog.append` 也捕获文件异常（`engine_log.dart:47-55`）；没有日志不是足以单独证明没有帧的反证。

**FACT**：日志原文未脱敏（`engine_log.dart:7-8`）；这里仅处理本轮独立 debug 假配置日志，保存原始字节和 SHA 到本轮设备证据。不要通过完整诊断导出来替代此读取：其代码还读取 auth/models 配置信息（`:216-225`），本轮读取扩展帧没有这个需要。

## 宿主本地只读解析示例

下面代码仅读取 root 已拉回的日志文件，输出扩展帧的必要字段，不写文件、不连设备。调用时按时间顺序传入 `.log.1`、`.log`；保留原文件，解析输出单独归档。

```python
import hashlib, json, pathlib, re, sys

pattern = re.compile(r"\[ext-ui ([^\]]+)\] (\{.*\})$")
keys = ("type", "id", "method", "title", "options", "widgetKey",
        "widgetLines", "widgetPlacement", "statusKey", "statusText",
        "text", "value", "cancelled", "message", "notifyType")
for argument in sys.argv[1:]:
    path = pathlib.Path(argument)
    raw = path.read_bytes()
    print(json.dumps({"source": str(path), "bytes": len(raw),
                      "sha256": hashlib.sha256(raw).hexdigest()}))
    for number, line in enumerate(raw.decode("utf-8", "replace").splitlines(), 1):
        match = pattern.search(line)
        if not match:
            continue
        try:
            frame = json.loads(match.group(2))
        except json.JSONDecodeError as error:
            print(json.dumps({"source": str(path), "line": number,
                              "parseError": str(error)}))
            continue
        output = {"source": str(path), "line": number, "tag": match.group(1),
                  "frame": {key: frame[key] for key in keys if key in frame}}
        if frame.get("method") == "setWidget":
            output["clear"] = frame.get("widgetLines") is None
        print(json.dumps(output, ensure_ascii=False))
```

**FACT**：`setWidget` 清空的判据是 widgetLines 缺省/null；空数组仍被 bridge 存为该 key 的空 widget，不与清除混用。依据：`extension_ui.dart:237-243`、`:262-267`，以及内嵌 `rpc-mode.js:123-133`。select 请求与回复必须按同一 `id` 关联；set_editor_text/setWidget 是 fire-and-forget，不要求为它们寻找 reply。

| 本轮操作 | 需要组合核对的证据 |
|---|---|
| 取消 queue | 操作步骤：select 请求、同 ID cancelled=true 回复、输入框未被回填、inbox 仍 queued；日志缺 editorText 仅是其中一项 |
| queue Edit | 操作步骤：先选队列条目再选 Edit 的两个 select/reply；随后 text=`probe-C4-queued-text` 的 set_editor_text、queue key clear、inbox sent、实际输入框截图 |
| stash Insert | 操作步骤：Prompt history → Stash history → Insert 的 select/reply，随后 set_editor_text 与实际输入框；只写草稿，不发送草稿 |
| 关闭后再打开 queue | 操作步骤：关闭时 status/queue clear；关闭状态再打开并取消 queue 后没有新的非空 widget；重新开启才恢复。按 R2 README 的操作次序执行可避免提前编辑清掉条目 |
| 停止/重启 | 操作步骤：保存启动/退出分隔线、时间、原始帧及截图；旧代帧过滤由源码 `_owns/_publishes` 守卫决定，不能从本日志臆造没有记录的 generationId |

## web-access 的 sourceInfo.path 从哪里来

**FACT**：内嵌 pi.tgz 的 `dist/modes/rpc/rpc-mode.js:540-547` 对真实注册命令返回 `name=command.invocationName`、`source="extension"`、`sourceInfo=command.sourceInfo`；`:566` 返回 `{commands}`。`dist/core/extensions/loader.js:254-256` 让命令继承扩展来源，`:498-504` 从实际 extensionPath 建立 sourceInfo。因此必须读取真实条目，不能把期望安装目录拼成实测路径。

**FACT**：App 在 `engine_service.dart:404-412` 发 get_commands 后原样保存在 `EngineService.instance.piCommands`，新引擎发布时先清空（`:736`），成功响应本身不默认落普通日志。资源页刷新同一缓存，但 `resource_catalog.dart:65-72` 仅展示 skill/prompt，过滤 extension；不能从该资源页取 web 命令的来源。

若 root 已有连接**该 debug App** 的调试会话，可在实际加载的 `package:pipocket/engine_service.dart` library 中只读求值以下表达式，并保存完整字符串（不要只留截断预览）及同时的状态/缓存版本；本笔记没有建立或执行这个调试连接：

```dart
jsonEncode(EngineService.instance.piCommands)
EngineService.instance.commandsVersion.value
EngineService.instance.status.value.toString()
```

**FACT**：该 library 已导入 dart:convert，piCommands 是公开原始条目列表（`:399`）；上面是读取已有缓存。实际数据应检查每个目标命令的 `name`、`source`、`sourceInfo.path`、`sourceInfo.scope`，并与设备该路径文件 SHA、加载版本和 APK 绑定分列。如果 root 没有这个现存调试入口或成功返回记录，来源字段保持 UNKNOWN，不为取字段另起一个冒充 App 常驻引擎的 RPC 进程。

**FACT**：App 的路径路由为 `local_commands.dart:113-120` 优先读取 sourceInfo.path，仅缺失时回退顶层 path；`chat_page.dart:1012-1026` 把命中的真实条目交给 webAccessAndroidHint。提示要求 Android、路径包含 pi-web-access、命令名恰为 websearch（`local_commands.dart:137-140`）；`/curator` 不触发它。提示后命令仍经 SessionManager.runPrompt 转发（`chat_page.dart:1027-1032`），不是硬拦截。

**FACT**：当前 R2 powerline 夹具 settings 只有一个 powerline 绝对 extensions 入口，且 packages=[]；该文件 SHA 为 `3f1bff5cc5fe521a72c20616bb329845113c8057a96e399b549f8fa583a63f34`。此夹具没有部署 web-access，不能默认 get_commands 含 websearch/curator。若本轮需要验证 web 路由，先按原 C4 范围另行绑定固定 web-access 0.46.0 及其依赖闭包，再从同一实际 App 读取命令表；缺命令时先记录加载范围，不直接判为 App 路由缺陷。

**FACT**：上游源码身份为本轮内嵌 RPC SHA `631697cd35928fc827f4a423538c43ff227b8cbf63c2a2f11060616f55eba6db`，loader SHA `82ca38a32024bdb2fbbe96120b8cfcdd67de037f5764018d42cf8ca7172cf104`，均从 final-v2 ZIP 内 pi.tgz 直接读取复算。

**UNKNOWN**：本笔记未读取当前设备日志、command cache 或实际前台页面；运行结果仍须 root 的实际 APK/文件哈希、完整日志、同 ID 回执、截图、假配置写回复读及清理记录。原 C4 主任务的 web 公网/受控工具链与跨进程配置协调不能因这份取证说明而升级状态。
