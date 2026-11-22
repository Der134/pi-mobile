# 本轮文件和基线

- 未改共享 pipocket 跟踪源码；旧 C3 和 C3-R2 的原有报告与日志保持原样。本目录是新增续做记录。
- candidate-source.zip：实际通过主组合测试的完整文件快照，其清单及 SHA256 在 candidate-before.json；相对共享跟踪基线应用的 W3、W4、stable、C3、C1 与 replay guard 补丁及逐步退出码见 commands.jsonl 和 input-hashes.json。基线使用原共享 pubspec.lock。
- pipocket-C3-local-debug.apk：仅对应主组合，不包含 startup-retry-experimental.patch；构建、安装哈希和已测试的文件对照见 apk-binding.json、mirror-verification.json。
- startup-retry-experimental.patch：相对额外应用 lead/W4-followup/startup-candidate.patch 的 EngineService，仅实验使用。验证文件 startup-retry-engine_service.dart 以及 startup_auto_retry_test.dart、startup_real_retry_test.dart；不作为已验收产品补丁。
- startup_late_test.dart、startup_timeout_test.dart 及 *_analyzed.dart：前后的独立测试夹具，原始失败、分析告警和后续成功日志均保留。
- device-fixtures/：手机 debug 包使用的受控 faux provider、假设置、agent 和脚本；没有用户凭证。
- prepare_local.py、run_checks.py、build_local.py、build_gradle.py、startup_experiment.py：本轮历史命令记录，部分使用本轮临时路径，直接运行可能拒绝覆盖或覆盖本目录日志；不要对原证据直接重跑。
- replay_checks.py：从归档在新的系统临时目录重跑主组合测试，必须传不存在的新结果目录；当前构建缓存、Flutter 和 SDK 路径见 toolchains.json。重跑会产生新临时目录，结束后须遵守相同清理核验。
- phone_probe_attempt1.py、phone_probe_retry.py、phone_probe_attempt3.py：三次设备尝试与相应日志。phone_probe_diagnostic.py 是在清理前增采隔离 debug 引擎日志的诊断版本；调用时会安装 debug 包并操作手机，应先核对设备和此目录输出不存在。
- REPORT.md、SHA256.json 和各 JSON/log：事实、已知差异、命令、校验及未闭环条件。SHA256.json 不包含其自身哈希。

完整验收仍缺其他手机委派及生命周期、平板委派、六包启动和内存；不可用这些文件声称 C3 完成。

- device-fixtures-followup/、phone_probe_followup.py、phone_probe_trust_fixed.py 和 phone-case-followup/、phone-case-trust-fixed/：三响应假模型及后续手机证据，保留信任对话框超时与独立成功运行。

- tablet-case*/、tablet-install-observation/、tablet-install-confirmed/：平板三次安装尝试、系统倒计时提示、正常继续安装点击和失败结果；平板无运行链通过证据。
