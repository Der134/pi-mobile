# 本续做独立重跑

**FACT**：原完整R4的可执行入口为F:/workspace/pi-mobile/docs/pi-1.5-handoff/C1-R4/scripts/rerun.py；原说明路径修正补丁见patches/C1-R4-repro-path.patch。只有要重跑完整52行时才用它，不以重复旧套件增加覆盖。

本续做单独重跑：

```powershell
$packet = 'F:/workspace/pi-mobile/docs/pi-1.5-handoff/C1-R4/followup-20261105-a1dca478'
$newRoot = Join-Path ([IO.Path]::GetTempPath()) ('pipocket-c1-r4-followup-replay-' + [guid]::NewGuid().ToString('N'))
python -X utf8 "$packet/scripts/replay.py" $newRoot
```

**FACT**：replay.py拒绝已有临时目录，校验本续做清单，调用已归档init.py核对当前R3/R4已列输入，解包固定官方/W3归档，重建七阶段并核对13/1.5.0/七文件；建立独立home/agent/cwd/tmp，设置W4_ROOT/W4_CLI/W4_NODE，只用假凭证。仅执行3个HTTP生命周期进程、9个已知schema输入及1个HTML视口；不自动运行历史失败脚本、不重跑App套件。每个命令保存cwd/退出码和stdout/stderr，失败立即停止。

**FACT**：输入与源码来自当前工作区的只读交付归档，不依赖任何旧临时目录；模块依赖在固定W3归档内部。Node24.21.0/Windows x64条件见PREFLIGHT.json；Chrome来自已验证安装路径，专用profile建在新根。不同平台/浏览器/GC的结果须重新观察，不能把本机预算当全局保证。运行者归档并校验后仅清理自己新根；旧审批拒绝目录不可重试。

**FACT**：组合replay.py仅完成语法和执行顺序复核，未再次批跑。各实际组成入口本轮已执行；不能把组合入口检查当成第二次协议执行。
