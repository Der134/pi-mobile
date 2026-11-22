# 主引擎进程启动跟踪：隔离诊断包

**FACT**：`pipocket-spawn-diagnostic-debug.apk` SHA256 `f423b9f1b0640a165f71bcac6a3660dcf3e359696b09d07121cd00574911ad6a`，包名 `com.pipocket.pipoc.codexlensv6.debug`，其证书 SHA256 `c79ec2feaf5456a8677d4c372ca82bc1780c79cc3429695c8c38097d124196ce` 与此前 v6 独立调试包的实测证书相同。证据：`APK-VERIFY.json`、`apksigner.stdout.log`、`oldsigner.stdout.log`、`aapt.stdout.log`。

**FACT**：从 v6 独立源码复制到独立 D 根，先核对已有源码清单、五项引擎资产及 debug 构建身份；唯一产品源差异见 `source-diff.patch`：为主 RPC 进程的启动环境追加 `--require`、设定私有跟踪目录；保留原有自定义 NODE_OPTIONS 的优先级及默认堆选项。构建前后 198 项源码和资产哈希一致，离线依赖解析、静态检查和 debug 构建均退出 0。APK 五个引擎资产及三个 arm64 原生库逐字节等于 v6；APK 和构建源双读相符、ZIP 检查通过。旧 APK 内核 `588679705bcb6c13f88a1b483d47aa90230ac1ed27fed86d2a0b2cf57b8dbd14`，本诊断包内核 `fc86cb29e332007464996fc88a688efba59db745822a8aef4804037fef722864`。

**FACT**：跟踪脚本独立交付：`preload.cjs` SHA256 `1e5877dcb7d6f302ddeb95b260bf54ffdfa80a4fc56460404a9168479fb3723b`；`trace-core.cjs` SHA256 `0a86068e21bb2f136bc35b4b36b10bb89753763f4d5b5e6341e2c56435060911`。先前 `matrix/spawn-preload/HOST-TEST-v2.json` 记录受控宿主行为与脱敏验证。本轮只读并逐字节复核这些脚本；未重新声称 Android 上跟踪已生效。

**FACT**：主引擎环境中 `NODE_OPTIONS` 可能被子进程继承，因此子 Node 也可能加载 preload；preload 仅在 Android、目标 debug 包安装路径和父进程包名同时符合时对主进程安装跟踪，子 Node 不满足父进程包名条件时不改内置方法。跟踪仅记录允许的命令名、少量安全标志、固定源码栈与 pid，不记录原始参数或环境。

## 设备操作者步骤

1. **ASSUMPTION**：目标为已授权的独占模拟器中的 `com.pipocket.pipoc.codexlensv6.debug`，且旧包与待安装包证书已确认一致；其他包和真实设备不纳入。
2. 使用应用的停止操作结束该 debug 包主引擎；逐个确认仅该调试包所有、身份已绑定的子进程已退出。若无法确认，停止；不向未知或共享进程发送信号。
3. 在该 debug 包私有 support 目录（设备上通常为该包 `files/`）创建独占目录 `probe-spawn-0a5c31e9b24d489cbf7e02a934c76d81`。复核目录确为新建、不是符号链接、属于该包 uid，且真实路径是 support 目录的直接子目录。已有同名目录或无法验证时停止。
4. 逐字节传入交付的两个 cjs 文件，回读两者内容并核对上述完整 SHA256；不要改写脚本、其内容或权限归属。目录需可供该 debug 包写入。
5. 以相同证书覆盖安装诊断 APK，并核对包名、实际安装 APK 哈希和签名。保持待测引擎关闭，直至步骤 3–4 的目录与文件均已准备。当前目录名称为固定诊断身份，脚本缺失会使引擎启动失败。
6. 在独立测试工作区和无真实凭据的受控条件下启动主引擎，确认仅目标包前台；检查私有目录出现 `spawn-*.jsonl` 且首帧 `installed`。然后复现一次目标动作，回读日志、时间和进程身份；对日志做隐私检查后再归档。
7. 测试结束后安全停止诊断引擎并确认自有进程状态；按精确目录核验归属后清理本次诊断文件。任何拒绝或身份不明均停止相关操作。

**UNKNOWN**：设备安装、主引擎加载、跟踪记录、与实际阻塞的因果关系均尚未验证。旧调试包的用户配置中若自行覆盖 HOME，私有目录身份检查会拒绝启动；需在独立测试配置下确认。此包只用于隔离诊断，非正式候选或发布包。

**FACT**：首轮静态检查发现重复 `NODE_OPTIONS` 键，原始错误保存在 `attempt1-analyze.stdout.log`；新独立副本中移除重复项后，检查和构建通过。两个本次独立 D 根已按绝对路径核验无重解析点后删除并复读不存在，见 `CLEANUP.json`。未对设备执行命令，未修改共享源码。
