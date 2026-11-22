# C4-R2 本地原始帧与页面核对

**FACT**：只分析 root 已归档的平板文件；实际帧、ID、行号和完整输入 SHA 见 ANALYSIS.json。

| 核对项 | 结果 |
|---|---|
| final-v2 source identity | FACT：本次证据满足 |
| root installed APK binding record | FACT：本次证据满足 |
| local deployed-package input identity | FACT：本次证据满足 |
| 34 deployed package hashes and original collector stdout | FACT：本次证据满足 |
| cwd aliases have same observed dev:inode | FACT：本次证据满足 |
| ext-ui log JSON parsing | FACT：本次证据满足 |
| queue cancelled reply has same request id | FACT：本次证据满足 |
| queue item then Edit selected with same-ID replies | FACT：本次证据满足 |
| Edit followed by exact editorText | FACT：本次证据满足 |
| queue widget key cleared after Edit | FACT：本次证据满足 |
| stash same-ID selection chain then exact editorText | FACT：本次证据满足 |
| 71-queue-editor | FACT：本次证据满足 |
| 71-queue-editor recorded screenshot PNG size | FACT：本次证据满足 |
| 75-draft-remount | FACT：本次证据满足 |
| 75-draft-remount pre-action dimension-gate PNG size | FACT：本次证据满足 |
| 85-stash-editor | FACT：本次证据满足 |
| 85-stash-editor recorded screenshot PNG size | FACT：本次证据满足 |
| 115-engine-change-draft | FACT：本次证据满足 |
| 115-engine-change-draft pre-action dimension-gate PNG size | FACT：本次证据满足 |
| queue-after-cancel file reread | FACT：本次证据满足 |
| queue-after-edit file reread | FACT：本次证据满足 |
| powerline-status raw text also present in 56 semantics | FACT：本次证据满足 |
| powerline-queue-preview raw text also present in 56 semantics | FACT：本次证据满足 |
| disabled -> queue cancel until next enable setup has no nonempty widgets | FACT：本次证据满足 |
| disabled clears both status and queue keys | FACT：本次证据满足 |
| 97-disabled actual widget markers in semantics | FACT：本次证据满足 |
| 104-off-after-cancel actual widget markers in semantics | FACT：本次证据满足 |
| 111-enabled actual widget markers in semantics | FACT：本次证据满足 |
| 97/104/111 root action order | FACT：本次证据满足 |

**UNKNOWN**：以上不扩大为完整 C4 验收；缺失/范围限制如下。

- This is local analysis of root-captured artifacts; no independent ADB or visual judgment.
- Missing frames mean UNKNOWN for this capture, not proof of product absence or a reply reaching the engine.
- The source identity row checks workspace inputs and the root-installed-APK record, not a fresh device pull.
- 75 and 115 are semantics dumps with dimension-gate PNGs, not separately saved or visually reviewed screenshots by this script.
- 115 records the surviving draft after the root stop/start action sequence; no session-ID switch is inferred from a later page title.
- 34-file and cwd equivalence results refer to the root collector stdout and its captured binding record; this script made no device calls.
- The command journal contains reseeding stages, including after 88; sent after Edit does not imply that the final reseeded queue remains empty.
- Enable calls setupCustomEditor before its enabled notice. The off interval ends at the observed next setup clear burst, not at that later notice.
- Successful get_commands is not logged here; actual sourceInfo.path/command-cache evidence is separate.
- This report does not close cross-process configuration races, web-access, billing, phone tests or cleanup.

**FACT**：首个新增 off 窗口检查把 enabled 通知错误当作实际启用起点，误计启用 setup 提前发布的两帧；该初稿保留在 ANALYSIS-before-enable-window-correction.json。现按固定源码的 setup→发布→通知顺序、实际 clear burst 与 97/104/111 语义树共同核对，未修改原始设备日志。

**FACT**：采集命令表保留第一次含空格 stat 格式的退出 1 与后续无空格格式退出 0；同名 stdout/stderr 已被后次采集覆盖，原第一次 stderr 文本未保留，本报告不认定其具体错误原因。最终目录同一性取自当前 stat 原始 stdout 的相同 dev:inode，完整命令快照与 SHA 已归档。
