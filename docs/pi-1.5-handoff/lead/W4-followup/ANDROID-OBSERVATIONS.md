# Android观察记录（来源：本会话工具输出转录）

**FACT**：第一次debug包安装后，App内点击安装资产、启动引擎；通过`adb -s emulator-5580 shell run-as com.pipocket.pipoc.debug cat files/probe-env.json`实际取得：

```json
{"platform":"android","version":"v26.4.0","tmpdir":"/data/user/0/com.pipocket.pipoc.debug/files/../cache","tmpdirEnv":"/data/user/0/com.pipocket.pipoc.debug/files/../cache","content":"ok"}
```

**FACT**：同一次引擎日志观察到启动17:11:03、probe-env状态17:11:40、subagent widget17:11:42（模拟器时钟）；这支持冷加载超过原8/10秒等待时间。该输出为会话转录，未保存当时原始adb字节日志，证据强度低于完整归档；C3须复测。

**FACT**：首个debug包SHA=0a7d2bcaae707357be674320ef781004763906b9d7c00670a4f03c6141c0f4be；后续startup候选SHA=6d24e5bc3c71dd6b93cb2c61bc16e5cd487b4a72fcec44a5437d110acf58a22d，第二包安装成功，但界面刷新尚未取得完成证据。

**UNKNOWN**：后续复核时模拟器已不在线，退出原因没有记录；不可宣称本轮完成卸载和配置清理。独立AVD w4_e3_20261104可能保留com.pipocket.pipoc.debug测试包和probe夹具。下一位使用该AVD时先检查并只清理本轮debug包、/data/local/tmp/probe-npm.tgz、probe-transfer等测试物；不要碰com.pipocket.pipoc正式包。手机和平板本轮只读核验并按用户授权切到PiPocket，未覆盖安装、未修改设备配置。
