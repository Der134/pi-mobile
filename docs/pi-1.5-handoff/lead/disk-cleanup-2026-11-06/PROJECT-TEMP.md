# Pi Android 项目临时目录入口

**FACT**：本入口已通过 `ENV-VERIFY.json` 中的实测：新 Python、Node 和 PowerShell 子进程解析到 D 盘临时目录，实际临时目录创建与清理成功；工作副本测试目录也落在 D 盘。

## 使用方法

在 CMD 或工具的 CMD shell 中，把实际工作命令接在入口之后：

```bat
call "F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\disk-cleanup-2026-11-06\Use-ProjectTemp.cmd" python your-script.py
```

打开一个继承本项目临时设置的新 PowerShell：

```bat
call "F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\disk-cleanup-2026-11-06\Use-ProjectTemp.cmd" powershell -NoProfile
```

- `TEMP/TMP/TMPDIR`：`D:\PiAndroidTemp\temp`。
- `PI_ANDROID_WORKSPACE_ROOT`：`D:\PiAndroidTemp\workspaces`；每个 worker 在此新建唯一目录，把独立构建镜像和专用模拟器放入自己的目录。
- 每次工具开启新的 shell 都必须从此入口启动。仅在上一次 shell 设置变量不会影响下一次独立进程。
- 已有后台进程不自动继承；不停止共享进程。已有 SDK、Gradle、AVD 默认配置仍由原配置管理。
- 项目根 `AGENTS.md` §5.8 已记录这一工作规则。

## 范围及初次尝试记录

**FACT**：仅修改当前 CMD 进程及其新子进程的环境，不改注册表、用户全局或系统全局环境。初版 PowerShell 文件入口被现有脚本签名策略拒绝；保留该失败记录，当前使用原生 CMD 环境入口，不变更签名策略。详见 `EXECUTION-RECORD.json`。

**FACT**：C 盘历史目录清理按清单逐项执行，未设自动定期清理任务，也不按 `pipocket-*` 通配符删除。

**FACT**：入口只设置环境，不改变当前工作目录。实际命令仍须显式选择正确项目目录或本任务的唯一隔离目录；工作区变量只提供创建位置，不自动克隆仓库。
