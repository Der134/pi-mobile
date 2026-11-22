FACT：当前 `ANALYSIS*` 冻结在已安装 673e APK，封存清单 SHA 为 `b973476136ce2af539dd2be33a7abac66a5e37f9ab02cb5911ed245ccbb57ed3`；第二次实际复跑应使用新目录与新输出名，不能把后续 APK 或新请求追加到这份已封存输入。

以下是给设备独占方执行的最短只读参数，不是本审计方执行过的设备命令；使用现成的 subprocess argv，stdout 按 bytes 保存，避免 shell 重写 JSONL 换行。

```python
# 1. 枚举当前独占 debug 数据区的真实 session 路径。
base = [adb, '-s', serial, 'exec-out', 'run-as', 'com.pipocket.pipoc.debug']
subprocess.run(base + ['find', 'files/pihome/sessions', '-type', 'f', '-name', '*.jsonl'],
               check=True, capture_output=True)
# 2. 把上一步实际返回的一个路径原样传入 cat；新会话用首行 id/cwd、用户 marker 对照。
subprocess.run(base + ['cat', actual_session_path], check=True, capture_output=True)
# 3. 独立复读实际 web 配置路径。
subprocess.run(base + ['cat', 'files/pihome/web-search.json'], check=True, capture_output=True)
```

FACT：既有 App 源码 `app/lib/session_manager.dart:507,525` 消费 `get_state.data.sessionFile`，这是当前会话文件的直接来源；`:627` 记录会话落在 `<pihome>/sessions/<slug(cwd)>/`。以上枚举法只在不能直接取得既有会话路径时使用，不能仅凭文件 mtime 将某文件认定为 App 当前会话，也不需要新开引擎进程。相同 cwd 可对应多个会话，实际首行 session.id 与实际用户 marker 必须保留。

FACT：673e 的 189/197 实际截图和语义布局有通用 footer：`「/」本地命令零费用，永不发送给模型`。本轮 server 原始记录实际有第五次模型请求；该请求的最后 user 是扩展生成的空 curator 结果，而非原始 `/websearch` 字符串。`/curator off` 的配置 custom_message 为 triggerTurn:false；固定 `/websearch` 返回结果的路径可 triggerTurn:true。详见冻结的 `ANALYSIS.md` 和 `route-source-review.md`。

INFERENCE：通用 footer 不能用作“扩展 slash 流程不会产生模型请求/费用”的验证依据。此轮 loopback 模型故意返回 usage=0，未发生真实供应商计费验证；不能由 mock 的零值对一般产品费用作保证。此边界不扩大为新产品功能，也不替代后续已要求提示修复的安装与同入口结果。

UNKNOWN：第二次最终 APK 的工具链、提示及模型选择结果仍需其实际设备输出；预计发生四次工具循环请求、再一次 websearch 后续请求只是复跑设计，不是已经发生的证据。
