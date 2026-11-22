# 已验证的离线 LSP 材料

**FACT**：offline-lsp/包含官方typescript 5.9.3、typescript-language-server 5.3.0的tarball、锁文件、完整性记录和包自带许可证材料。两次真实Windows LSP执行均得到定义、三处引用、TS2322；其中一次从本归档包重新解压运行。完整边界见[REVIEW.md](REVIEW.md)。

在新会话先读取[C2续做提示词](C2-CONTINUE.md)。只复跑宿主LSP时执行：

```powershell
python F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/C2-R3-review/replay-lsp.py C:/Users/12648/AppData/Local/Temp/pi-c2-lsp-new-run
```

输出目录必须不存在且位于当前系统临时目录中。脚本校验归档SHA256及registry sha512，安全解压后使用已安装Node运行修正后的C2-R3/lsp_probe.cjs；无需npm或下载。输出目录含结果和JSONL，核验后归档，再按绝对路径范围规则清理本次目录。

**UNKNOWN**：此包未证明Android执行或完整分发许可闭包。Android不能调用Windows的npm启动垫片；应使用实际Node与服务器cli.mjs，并验证固定lens的服务发现与启动。
