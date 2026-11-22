# repro/：DS-R-03 的 DS6 阶段A 复核脚本

- 40/41-ds6-identity*.py：DS6 清单两遍/行级 bytes+sha 核验、未列文件检查
- 42-ds3r3b-check.py：accepted-scripts 51/51、fixtures、树哈希复现、静态扫描
- 43-ds3r3b-meta.py：SCRIPT-IDENTITIES 元数据、f1132e05 复现、过期内置清单 6 路径核对
- 44-ds6-evidence.py：source zip/APK 哈希与 ZIP、内资产、installed copy、归档 dump、R3b、temp dirs
- 45-ds6-evidence2.py：APK 五资产映射比对、raw layout 复算、delivery 哈希绑定搜索、DEBUG-SEMANTICS/latch/commands、operations/inputs/audit 摘要
- 46-ds6-evidence3.py：dump 数量、launch.png、operations 日志哈希映射、secrets、ACL report、scripts audit 摘要
- 47-ds6-evidence4.py：外部 layout dump 扫描、archive accessibility 缺口、App 可访问性定制检查
- apkcheck.ps1：aapt2 badging + apksigner verify（只读）
- abi.py：APK ABI 成员列表

所有脚本只读 F: 固定输入与作者交付；路径按本轮 D 根适配。
