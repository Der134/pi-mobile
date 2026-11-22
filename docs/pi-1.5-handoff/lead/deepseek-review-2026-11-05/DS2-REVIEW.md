# DS2 回源审查（leader汇总）
**FACT**：628清单成员双读匹配，原交付未改。以下是拒收证据，不代表Android实测；危险命令全部被内存transport拦截，未执行。

- **P1 恢复入口无效**：product/app/lib/engine_setup.dart:219–220的resetEngineAssets调用engine_asset_transaction.dart:328的forceResetBundle；后者只重置pi/npm。两份.pipocket-lens-assets-old-*且dest缺失时，原install在reset前后均拒绝；DS2-O4所称“显式重置”无当前可用入口。实际原方法反例exit0（证明缺口），见DS2-RESET-PROOF.json/.stdout与ds2-reset-proof.py。
- **P1 路径/PID**：ds6/ds6_lens_rpc.py:83–85、235–240直接拼rm -rf workspace，load_expect未校验归属/规范化边界；workspace='/'实际被接受并生成危险命令。本反例只记录字符串，未删除。138/239仅凭PID文本kill，没有本轮cmdline/UID/起始身份验证。
- **P1 安装身份**：ds6_preflight.py:55只算本机APK，不比设备base.apk；RPC/资产脚本main也不强制调用同一次preflight。另一已安装版本在受控transport反例中可PASS，见DS2-PROOFS.json.unrelated_installed_apk_accepted。
- **P1 新旧运行隔离**：rpc.py:95–144复用追加events，见旧fixture_final就结束；verify_fresh:172–192接受旧host日志，未绑定本轮nonce/新PID/session。真实归档host事件直接复用仍PASS。
- **P1 工具语义**：verify_matrix:147–168只检查若干事件/末尾摘要，所有真实tool_result改isError=true、正文error后仍PASS；不得由fixture_final自述替真实工具结果/文件变化。
- **P1 通道错配**：rpc.py:117–118通过run-as后台起Node且stdin=/dev/null，未走App EngineService。该单独CLI探针即使可用也只能列CLI证据，不能计最终App/宿主/设备页面通过。
- **边界**：LensAssets._removeStale在已验证树后清残留的健康路径有既有Linux断言；本轮没有证明任意并发安装下的回收安全，不把静态疑点当已复现。两备份+缺dest的恢复反例已实跑，需真实重置/修复路线。
- **边界**：Windows61/63与Linux两文件分开；许可文本“已归档”不等于root已认证全部原生链接输入/最终分发。Android13工具、资源、原生symlink/CLI仍待最终包DS6。

**FACT**：root另行复跑ds2-proof.py得到五类确定性反例。审查辅助Python曾写入原目录4个pyc，已按初始清单证明其为本轮新增后精确清理，原源码/清单成员未改。反例和修复合同详见RETURN-DS2.md。当前不接受原设备脚本，不批准恢复能力已闭环。

