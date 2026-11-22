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
| disabled -> queue cancel -> enabled has no nonempty widgets | FACT：本次值与预期不同 |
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
- Successful get_commands is not logged here; actual sourceInfo.path/command-cache evidence is separate.
- This report does not close cross-process configuration races, web-access, billing, phone tests or cleanup.
