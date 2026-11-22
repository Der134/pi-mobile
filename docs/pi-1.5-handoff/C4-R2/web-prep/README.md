# C4-R2：受控 web 设备用例准备

**FACT**：固定 web-access 0.46.0 运行依赖闭包在 `closure/probe-C4-web-runtime.tar`，SHA256 `779d114201662826a4ec8f3ccd9383a9e287eeb2f847cf0fca5cacfce8f178b0`。tar 解到 debug 的 `files/`，自带 pihome/npm/node_modules 前缀；不含 auth/models/settings/mcp，不覆盖已有 powerline，未改固定包源码。210 个已锁实际依赖包、10,677 文件的逐项绑定及缺失可选依赖边界见 closure/README.md。

**FACT**：本目录 server 只监听宿主 127.0.0.1，不向任何上游发请求；同一端口提供 OpenAI chat/completions SSE、受控 SearXNG `/search` 和 `/article`。模型的三轮工具名/参数复用 R1 本地样本：fetch_content 本地文章 → web_search 显式 searxng → source_check 显式 searxng/fetchContent=true，最后输出完成标记。既有 `openai` / `openai-completions` 与假模型 `probe-c4-r2-model` 使用该接口，没有新增产品 provider。

**FACT**：已从固定 pi 1.5.0 资产复用原 OpenAI 7.19.0 SDK，实际消费该 SSE 四轮，退出 0；记录见 wire-selfcheck/command.json、result.json、stdout/stderr。这个自检的 tool 消息是明确标注的占位，不执行 web 扩展或 App；它只证明 server SSE 能由该现成 SDK 解析，不能称 Android 或工具链通过。SDK副本仅为可复跑的宿主证据，不进入设备 tar，不安装新库。

## Root 执行

1. 用本轮独立 debug 包，先停止引擎。root 解上述固定闭包到 `/data/user/0/com.pipocket.pipoc.debug/files/`；复读成员 SHA，至少 index 应为 `5c29722416ef5dd2a6e075899f8bdeb8ef285ee32258ac5e9c61ac5f6bee31e6`，全部清单在 closure/PAYLOAD-SHA256.json。
2. 把本目录 `web-search.json` 仅部署为该假 agent 的 `pihome/web-search.json`。在现有 debug App 的扩展文件设置中，通过 SettingsManager 增加实际绝对入口 `/data/user/0/com.pipocket.pipoc.debug/files/pihome/npm/node_modules/pi-web-access/dist/index.js`；保留原 powerline fixture，不触碰正式用户配置。若 root 采用初始假配置引导，另行记录其范围和 SHA，不把引导写入冒充产品页面配置。
3. root 启动宿主服务，使用独立实际设备输出目录：

```text
python docs/pi-1.5-handoff/C4-R2/web-prep/controlled_server.py --port 18745 --output <本轮device-server输出绝对目录>
```

4. Root 只设置该平板的 `adb reverse tcp:18745 tcp:18745` 并记录结果；宿主仍只绑定 127.0.0.1。由现有 OpenAI 供应商页面走 SettingsManager 写 Base URL `http://127.0.0.1:18745/v1`，仍用自产假 key；保存并复读路由。不要把真实 OpenAI 地址或真实 key 用于本用例。
5. 启动 App 引擎并复读离线参数、实际命令来源和加载错误；选择现有 `openai/probe-c4-r2-model`。根布局截图、get_commands/piCommands与实际包文件身份分列。不调用新引擎进程，不运行 flutter attach，也不据静态依赖闭包宣称加载成功。
6. 路由、模型和 reverse 已复读后，发送一次普通测试消息 `probe-C4-web-run`。这是用户已授权的受控模型调用，不是 slash 本地命令；服务所有响应都在本地生成，无计费上游。先不要执行 `/websearch` curator 终端分支或真实供应商检索。
7. 收集 App 三个真实工具卡/图文、IDs、实际正文与引用；保留 device-server/requests.jsonl 中真实模型请求/响应、SearXNG/article 请求。server 最终标记是脚本生成的，不能代替逐个工具结果。source_check 仍可能正确返回 unclear/人工核对，不能据提取到段落宣称主张已证实。
8. 若继续验证 `/websearch` 的 Android 提示或 `/curator off`，必须先取实际 `sourceInfo.path`，保持 root 现有命令路由；本准备没有运行这些入口。随后保存本轮假配置/参数变化与复读，移除本轮 reverse、停止本轮宿主服务，按隔离 debug 基线恢复。R1 被拒 TEMP 不在此任务范围。

**FACT**：server 请求记录不保存 HTTP Authorization 等请求头。实际 server 输出应与 wire-selfcheck 目录分开；后者从未包含 App 请求。模型 usage=0 是受控协议值，不是实际模型计费/性能测量。

**UNKNOWN**：Android 的实际 web 扩展装载、可选 node:sqlite/optional peer、工具卡与来源路径、三工具往返及清理尚需 root 设备证据。PDF/视频/浏览器 cookie/真实搜索服务不属于这三个本地文本样本的通过范围。若加载或接口失败，保留真实输出和准确缺口，不补装新依赖或把 host SDK 自检当设备成功。
