# DS6 设备验收步骤（只基于 16 组合，DS4 零设备操作）

**FACT**：本文件由 DS4-after-lead16 交给 DS6；DS4 本轮没有任何 adb/设备/安装/输入操作。所有期望值来自真实 pi 1.5.0 + 固定扩展树的主机 RPC 证据（P1/P2/P4/P7/P8/P9/P10）。设备层结论仍为 UNKNOWN，直到 DS6 按本文件实际采集。

## 0. 门禁（每阶段都做，失败即停）
- 用户已允许切换所需应用，可明确拉起目标包后开始本阶段；解析mCurrentFocus组件的完整包名并与本轮独立debug包名精确相等比较，禁止子串匹配。操作阶段不匹配时停止业务输入。
- 断言截图实际尺寸（方向只信截图，不用 wm size 作为唯一依据）；截图后先实际目视再继续。
- 每次点击前重新 dump，坐标只从 dump 取；禁用系统 BACK 键，页间切换用应用内导航。
- 只用自产假配置：probe- 前缀、假 key；不读用户 auth.json、不真实付费、不 OAuth、不输密码。
- 设置类写操作：先枚举再拨，写后复读，收尾逐项还原并复读空态。
- 同一轮清理：删除设备配置/夹具/独立包/转发并复读；不改系统 IME，需改则记录原值并还原。

## 1. 资产身份读回（先做）
- 期望值来自DS5本次冻结的source/APK/asset清单；下面16仅是当前输入，最终字节改变后不得继续套旧16哈希。
- 先用pm path取得这个已核身份独立debug包的base.apk并拉回，核设备/交付/构建镜像三处SHA256与ZIP完整性；不读取其他App的数据。
- 从该APK的assets/flutter_assets/assets/engine/读取engine_manifest.json、pi.tgz、npm.tgz，逐项SHA256与冻结清单比对。安装器不保证在支持目录保留这些归档/manifest；不能要求那里有同名文件，更不能为凑判据写进去。
- 资产16时，manifest SHA256=31dfc95e5fae222818249f2de6f5b644784d276b7eb6c8a85b0d1bd7d79752a2，解析16/1.5.0；pi.tgz=0b38ddf132572fcaa4bfba1be1702f7687789d7d49e98a96b91b911b7ab3c505；npm.tgz=cb7359b4d4caae2aca516b1345e2ffe32e5129fa915fa5c18f781f2588052866。
- 另读支持目录的.engine-assets-active.json及实际pi-apk/dist/bundle/cli.js、npm/bin/npm-cli.js、npm/package.json与嵌套powerline/index.ts。核marker版本和文件后像；marker内部hash按源码既定算法解释，不把它当SHA256。实际文件SHA256应与同一冻结归档成员比对。
- powerline最终index.ts当前应为ffb0325038f5052b9249c588e07b81134e06d084a016976331d34636d7f91973。独立lens根和PIPOCKET_BUNDLED_PACKAGES_ROOT分别按DS5实际env/路径验证，不只看普通npm安装树。
- C3/fixed-npm.tgz只是扩展安装树，不替代真正npm CLI；CLI与嵌套六包依赖闭包均须保留。

## 2. pi-powerline-footer 0.22.0（本轮主机已 PASS，设备要复现同一出口）
前置：隔离 home/cwd；模型用自产 faux 或本地假 provider，禁止真实计费。
- 状态组件：打开会话/发一轮本地 faux 消息后，引擎页扩展卡应出现按 widgetKey 隔离的组件，其中 powerline-status 四行 = model 行、context/cost 行（含 /128000 与 cost）、cwd 行、git 行；App 自带会话统计不能当作该组件证据。
- 独立 key：powerline-queue-preview 与 powerline-status 同时存在，清除一个不得清掉另一个。
- 队列/stash：/queue 与 /stash-history 应出现 5 次真实选择弹层；editorText 依序回填 probe-C4-queued-text / probe-C4-stashed-text；队列落盘状态 sent。
- 取消/切会话/重启：取消后队列仍 queued；new_session 后同 key 不再弹 select，提示 No queued items，按 key 清除；重启后无旧会话条目。
- 禁用不复活：/powerline 禁用后打开 /queue，不得再发布非空 widget（启动期已发出的清除帧不算内容）。
- 偏好保留：powerline.welcome=false 与 workingVibes.enabled=false 在以上操作后原样保留。
- 事实边界：footer/header/editor/custom 在该固定版本 RPC 下从不发帧（本轮 0 帧），不要期待终端样式内容；App 已有固定版本静态说明。

## 3. pi-web-access 0.46.0
- /websearch：Android 无浏览器打开通道，应看到 App 的降级提示；/curator 只读写 workflow 配置，无浏览器依赖，不应被降级。
- web-activity 组件：RPC 下不应期待任何非空帧（本轮两轮实测 0 帧）；若出现反而是异常，需记录。
- 真实 web_search/fetch_content/source_check：设备侧需要可用的模型/provider 驱动工具调用；如无自产 faux 通道则记 UNKNOWN，不能拿工具注册当功能通过。若可用，受控本地源与无凭证公网站点分别记录结果与失败（openai 无凭证应是 unavailable 失败，不得写成通过）。

## 4. @juicesharp/rpiv-ask-user-question 2.15.0 + @juicesharp/rpiv-todo 2.15.0
- ask：真实调用需要 provider 驱动；有 faux 时验证单选、多选（RPC 退化为 input）、取消三类弹层与回执。无 provider 时只验证对话框宿主：四类协议（select/confirm/input/editor）可用自产 probe 扩展在设备上触发，必须区分包级与协议级，不把协议验证冒充包功能。
- todo：/todos 是本地命令，无 provider 也应显示 No todos yet；有 faux 时 create/list/update/delete 四个工具结果与工具卡真实出现，状态 entry_appended 可见。编辑区 overlay 在 RPC 下只有清除帧，不应期待内容。

## 5. pi-lens 4.4.8 / pi-subagents 0.84（接DS2/DS3方案，由DS6执行设备层）
- lens：本DS4清单列注册/命令、pi-lens-lsp状态卡与App稳定性作为交叉检查；不能缩减DS2交给DS6的最终13工具/LSP/诊断/defer/suppress/写入恢复/原生路径矩阵。由DS6在同一最终包实际执行，不能拿guide或静态文案代替。
- subagents：只验证工具卡与异步任务视图读取 run 目录/status.json；DS3准备前后台/取消/父子界面终态方案，由DS6在最终设备执行；PI_SUBAGENT_ASYNC_JSON 前缀帧 App 不解析，不要等它。

## 6. C4 两行模型字段的设备复测
- 供应商页：用 probe- 假 key 保存一个自产 baseUrl（如 http://127.0.0.1:9/ds4-probe），保存后 models.json 有该 baseUrl，卡片出现“Base URL 已覆盖”；清除后该键消失、卡片不再显示覆盖；落盘文件保留 sentinel/模型/override 其他字段。
- 模型选择：选择自产假模型后 settings.json 的 defaultProvider/defaultModel 更新；杀进程重开 App，聊天页/模型选择器消费新值（重开消费，不只看内存）。
- 语料只用自产假 provider/model 字段，测试物 probe- 前缀，收尾删除并复读空态。

## 7. 跨进程配置写者检查（对应 P9）
- 引擎运行中打开设置页，改一个设置（如自动压缩开关），同时让 powerline 触发一次设置写（/powerline 切换）；复读 settings.json：两边的键都应保留（共同锁生效），不能出现丢字段。
- 再改一个 MCP exposure 并复读 mcp.json，确认其他服务器条目与 url/env/headers 未被整体替换（App 直写语义）。

## 8. 收尾
- 还原设备配置基线并复读空列表；删除 probe- 配置、夹具、独立包与端口映射；记录 IME 原值/还原。
- 证据：逐阶段截图（实际尺寸）+ 前台包名 + 关键 dump + 原始帧/日志 + 哈希读回；失败保留原样，不删失败项。
