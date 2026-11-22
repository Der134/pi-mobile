# _scratch/ —— 一次性证据区

> **定位**：AI 会话产生的临时证据、探针脚本、一次性命令输出、真机截图/XML、构建日志。
> **纪律**：**只增不删**（用户 2026-10-06 拍板）。
> **结论必须外迁**：本目录只作为**证据出处**被引用；任何结论、教训、规则都要写进工作区根目录的十文档
> （见 [../AGENTS.md](../AGENTS.md) §5.5），不要只躺在 `_scratch/` 里。
> **2026-10-06 变更**：已**物理分区打包**（用户要求）——30,029 个文件 / 2.07 GiB → **9 个归档包 + 索引 + 审计链**（实测 29 个文件 / 1.28 GiB；**数字随新增而变，不硬编码**）。**寻址看 [PARTITION-MAP.md](PARTITION-MAP.md)**。

---

## 目录地图（打包后）

| 路径 | 内容 | 备注 |
|---|---|---|
| [PARTITION-MAP.md](PARTITION-MAP.md) | **打包后寻址表**：9 个归档包清单 + 寻址方法 + 校验记录 | 引用历史证据**先看这里** |
| `archives/`（9 个 `.zip`） | 按用途分区的归档：`evidence-packs` / `extracted-trees` / `loose-screenshots` / `loose-binaries` / `loose-logs` / `loose-ui-dumps` / `loose-probes` / `loose-misc` / `loose-notes` | **包内成员名 = 原相对路径**（正斜杠）；精确查 `archives/FILELIST.tsv` |
| `archives/FILELIST.tsv` | 30,020 行 `原相对路径 <TAB> 所在包` | 精确寻址索引 |
| `standards-reorg/` | 2026-10-06 文档规范整理的 SPEC、事实审计、最终复核记录、打包脚本 | `00-SPEC.md` / `VERIFY-STALE.md` / `VERIFY-STALE-ADDENDUM.md` / `VERIFY-FINAL.md` / `notes-*.md` / `pack-scratch.ps1`（**保持解包**，活动审计链） |
| `archives/loose-probes.zip` | 可复用探针脚本 | `probe-kimi.mjs`：改 argv 的 provider/model 可测任意供应商；**假 key 即可复现多数问题**。`verify-*.dart`：`flutter test` 在本机起不来时的替代断言脚本 |
| `archives/evidence-packs.zip` | 各轮真机验收证据包（报告 + XML + 截图 + 量化数据） | `tb81/`、`tb86/`、`ph*/`、`ph-takeover/`、`iss076/` 等；引用时给到具体成员 |

## 引用纪律

- **引用格式不变**：仍写 `_scratch/<原相对路径>`（必要时带行号），十文档中同时给出**结论**，不能只给路径。
  打包后该路径**仍可解析**——按 [PARTITION-MAP.md](PARTITION-MAP.md) §3 定位到包并取出即可。
- **取文件必须用正斜杠**：`tar.exe -xf _scratch\archives\<包>.zip -C <目录> -- <原/相对/路径>`；用反斜杠会报 `Not found in archive`。
- 本目录**不是**文档权威源：与新十文档冲突时，一律以根目录十文档为准。
- 删除豁免：无。确需清理时由用户拍板，且先确认不破坏证据链（引擎资产/构建环境相关的证据尤其不能动）。
