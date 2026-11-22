# 公开重置隔离保留范围

**FACT**：既有 `pipocket/app/lib/asset_quarantine.dart` 的入口约定为替换安装成功后才裁剪，并只保留时间最新的一份隔离。DS2-R1 的公开重置先隔离 pi/npm、再隔离 lens，成功重新解包 pi/npm 后才调用裁剪。`pihome` 不在组件隔离范围内。DS2-R2 的公开组合 Linux 日志如实记录 `kept=lens`、`trimmed=engine-pi/npm`；本轮没有把它改写为保留两份。

**FACT｜本轮 leader 决定**：父任务已接受现有范围：已成功替换组件的旧隔离可裁剪，保留最新待恢复 lens 隔离；前提是最终组合的公开入口测试及假 pihome 保全实证通过，正式恢复 APK 另验。因此不新增保留策略、开关或产品代码。

**UNKNOWN**：本子任务未重跑 Linux Dart 重资产公开组合测试或签名恢复包，也未操作手机/平板。最终组合由父任务统一运行，不能据 DS2-R2 继承日志写为本轮新设备通过。

来源：`docs/pi-1.5-handoff/deepseek-workers/DS2-R2/checks/dart/public-reset-linux.log`、`test-post-image/app/test/runtime/lens_public_reset_test.dart`；父任务 2026-11-06 的范围决定。
