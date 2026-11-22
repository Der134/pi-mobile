# 平板阶段 A 实测与后续条件

**FACT 事实**：独立探针 APK `7b89de2e8fff109cdc491720e6dce78932844371d331f3483e89de198ee2b0e9` 正常安装；用户明确要求后，通过本轮新读取的系统按钮点击继续安装；设备实装 APK 回读哈希相同。旧正式包和既有 debug 包未操作。原始输入及动作见 device-evidence/lead-install-confirm-535ad2e6baed48e2ac2553d0326f2d5f/。

**FACT 事实**：App 页面安装资产并启动 pi 1.5.0、assetVersion 17；随后通过 App 页面停止，引擎页显示已停止。实际 UI 采集单一活动窗口得到 29 个节点，含四个导航、输入框及发送按钮；前后焦点、窗口 token/归属/大小与实装包核对通过。该归属由同轮焦点和窗口推断，AndroidCLI 输出没有节点 package 字段。截图已实际目视，见 device-evidence/VISUAL-REVIEW.json；Dart 语义树另有真实捕获。

**FACT 事实**：两次系统原生 XML dump 返回 137；启动帮助返回 0。原因尚未确定，不把新窗口绑定说成 XML 已修复。App 内未配置模型；本地 /probe-state 往返未做，不称通过。设备只验证了独立探针，六包、真实模型、最终包、正式升级恢复和手机均未验证。

**FACT 事实**：测试包核对自有 owner 与实装哈希后卸载，复读不再存在；自有 forward 已移除。见 device-evidence/remove-own-probe.json、lead-semantics-2a69220e806649d0a21b10f21c5aaf2e/RESULT.json。

**UNKNOWN 未知**：本地受控模型配置及 /probe-state 真实往返，需本会话后续重新装入自有探针并按设置入口布置；原生 XML 137 的根因需系统侧定位；最终组合需 DS2 正式交付及审查。当前不把这些条件转给 DS5/DS6。
