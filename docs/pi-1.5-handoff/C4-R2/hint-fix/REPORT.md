# C4-R2 最终三处 App 修复

FACT：本目录最终候选在原 C3 final-v2 的600文件基线上，仅修改三个产品文件：供应商表单 `providers_page.dart`、聊天模型选择器 `chat_page.dart`、命令提示 `local_commands.dart`。新增两个 runtime 测试文件（供应商保存/清除两例、实际聊天模型选择一例），调整原 local_commands 纯测试，共602文件。SettingsManager、EngineService、依赖、版本与25个引擎资产字节均未变；`SOURCE-MANIFEST.json` 覆盖全部602文件。三产品及三测试的聚合补丁可独立应用到原字节，六个变动/新增文件与最终源码相等（`AGGREGATE-PATCH-VERIFY.json`）。

FACT：供应商修复沿用已冻结 `../consumer-fix/` 的实际红绿证据和最小路由完成等待；其实际provider页面源码 SHA `76be957033228a6ca417ca85a7671a6f7226a6775848dc4e02cfa99b803f6478` 未再修改。模型选择器原有 controller 过早释放经673e真机184红屏、原实际ChatPage的主机首个 controller-disposed错误与同一6281断言复现；仅等待实际 route.completed 后保留原 finally dispose，最终 chat SHA `21f5729bbc6d929d0a4fb07150bb58ec1f3eb062eaa22c3501ca3f94c70a6b8e`。中间版完整63与APK另在 `../model-fix/` 保留，不把中间版当本目录最终实装。

FACT：`/websearch` 原提示误称“终端 curator 界面”。固定 pi-web-access 源 `fixed-index.js:28799` 启动本地curator server，`27280` 使用 xdg-open，`28790–28796` 的后续结果可 triggerTurn。实际Android日志 `engine-web-provider-build.log:137–138` 报出本地浏览器页面URL与 xdg-open EACCES。新提示说明浏览器页面、App尚无自动打开入口、命令仍转发且可能触发模型回复，并给 web_search/fetch_content 现有检索入口。没有新增浏览器、编辑器、命令路由或引擎流程。固定源及原始日志 SHA/行原文见 `HINT-SOURCE-EVIDENCE.json`。

FACT：必要原纯测试在同字节测试下修前两项失败、exit1，修后全部通过、exit0（`before-pure*`、`after-pure*`）。sourceInfo.path、顶层path回退、非Android/其他包/空路径、/curator不提示等原检查仍通过。原ChatPage转发入口仍在 `chat_page.dart:1026–1037` 调hint并通过现有runPrompt发送；1023历史源码注释仍沿用“终端”称呼，但不进入App文本或行为，本次未为该无运行效果注释改已冻结APK。

FACT：最终源码上的三例实际组件测试 exit0、26.830秒；analyze stdout为 `No issues found!`、exit0，43.112秒。widget使用原页面/原EngineService和SettingsManager，自产本地JSONL进程仅是明确受控测试边界，不认证真实上游模型registry或模型请求；普通prompt被fixture拒绝。主机实际默认模型写回与命令原始输出在 `host-evidence/`，设备证据另外绑定，不能互相代替。

FACT：最终ZIP SHA `fb2889dd533be2862c390bc0d09204fa88885686dbee30b84119a4f6a889ac14`，最终debug APK SHA `a0ea70a13f3b89b46b3c163ef16b3493e3dd7a2eb658a9b3aca4cd5aebe0cab6`，提示产品文件 SHA `b1e39c29c48176870295a80eb21c0305b7714e00291dc556a6c77309276a2294`。独有TEMP镜像前台构建成功、源APK与交付四读相同、ZIP完整；25引擎资产同源，manifest13/pi1.5.0，固定pi.tgz SHA `65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c`。`APK-BINDING.json` 记录主机检查与实际完成状态；完整最终63与设备结果须按各自最终原始输出判定，不能从上述定向测试或中间候选继承完整PASS。

FACT：本轮 model-fix-c9d8o2y8 与 hint-fix-ep9glkoh 均是新建独有系统TEMP。两个旧拒绝目录未访问，未写共享pipocket/共享镜像，未读用户真实auth/models/mcp或项目配置，未停共享Java/Gradle，零设备操作。各TEMP归档/清理状态单列；若自动审批拒绝，记录残留并停止，不能换工具或由其他agent代删。

UNKNOWN：初发APK时完整最终63与设备同入口复跑尚未结束；最终验收以本目录后续 `FINAL-STATUS.json`、root实装绑定及实际截图/配置pull为准。旧673e证据保留原范围，手机与编辑器GUI不由本次平板结果替代；44行仍不增加，只有2/3/4获得间接模型列表消费补证，name/id为44以外观察。

重跑：在新的系统TEMP解压最终602源码，用归档fixture-engine.js和consumer-prep/models.seed.json准备自有假路径；按 `prepare_hint.py`、`run_aggregate_widget.py`、`run_pure.py`、`run_check.py` 记录的隔离参数执行。构建遵循 `build_final.py` 的独有镜像与前台方式。不要直接重用旧脚本中的已封存TEMP路径；设备由root排队，按实际dump/package/截图尺寸及exact-field门走原供应商、模型picker与命令入口后复读，并完成清除/还原。
