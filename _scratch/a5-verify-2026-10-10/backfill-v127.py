import io, sys, pathlib

ROOT = pathlib.Path(r'F:\workspace\pi-mobile')

EDITS = [
 ('CHANGELOG.md',
  "- **代码 HEAD = `a2d2a26`**（2026-10-09：**F6 Pi Packages 选型 + 安全评估** —— 安装确认框安全提示（ISSUE-086））；\n  上一里程碑 = `a4bd3b8`（F5 输出侧图片渲染）、`dbf2e19`（F4 资源管理 UI）、`dbee316`（F3 会话命令面补齐）、",
  "- **代码 HEAD = `309a4a8`**（2026-10-10：**A5 会话类 RPC 补成功位校验**（ISSUE-075 同族）+ A1 真机收尾）；\n  上一里程碑 = `a2d2a26`（F6 Pi Packages 选型 + 安全评估）、`a4bd3b8`（F5 输出侧图片渲染）、`dbf2e19`（F4 资源管理 UI）、`dbee316`（F3 会话命令面补齐）、"),
 ('CHANGELOG.md',
  "  **当前交付产物 = v1.2.6 / 195**（**单包** `pipocket-v1.2.6-arm64-release.apk` · 72,280,350 B · sha256 `0641E481…486B6`，\n  见 [pipocket/releases/VERSIONS-v1.2.6.md](pipocket/releases/VERSIONS-v1.2.6.md)），\n  **构建于工作区状态 = `a2d2a26` 之前的工作区同一份 `app/lib`**（构建先行、提交紧随，代码逐字节一致）；\n  其后 `4f0d98e`（ISSUE-086 验收回填 + INDEX/progress/acceptance + 交付记录）**未触碰 `app/lib`** ⇒ 产物与代码里程碑一致。",
  "  **当前交付产物 = v1.2.7 / 196**（**单包** `pipocket-v1.2.7-arm64-release.apk` · 72,280,498 B · sha256 `6CE5DA19…B839AE`，\n  见 [pipocket/releases/VERSIONS-v1.2.7.md](pipocket/releases/VERSIONS-v1.2.7.md)），\n  **构建于工作区状态 = `309a4a8` 之前的工作区同一份 `app/lib`**（构建先行、提交紧随，代码逐字节一致）；\n  其后 `94045db`（A5/A1 文档回填 + 交付记录）**未触碰 `app/lib`** ⇒ 产物与代码里程碑一致。"),
 ('CHANGELOG.md',
  "- **口径区分**：phase/交付基线 = **phase-123 / v1.2.6 / 195**；**代码基线 = HEAD `a2d2a26`**\n  （历史口径：phase-122 / v1.2.5 / 194 / `a4bd3b8`；phase-121 / v1.2.4 / 193 / `dbf2e19`；",
  "- **口径区分**：phase/交付基线 = **phase-124 / v1.2.7 / 196**；**代码基线 = HEAD `309a4a8`**\n  （历史口径：phase-123 / v1.2.6 / 195 / `a2d2a26`；phase-122 / v1.2.5 / 194 / `a4bd3b8`；phase-121 / v1.2.4 / 193 / `dbf2e19`；"),
 ('CHANGELOG.md',
  "## 版本总表（当前交付 = **v1.2.6 / 195**）",
  "## 版本总表（当前交付 = **v1.2.7 / 196**）"),
 ('CHANGELOG.md',
  "产物体积（**当前版 = v1.2.6，单包**）：`pipocket-v1.2.6-arm64-release.apk` **72,280,350 B**（sha256 见",
  "产物体积（**当前版 = v1.2.7，单包**）：`pipocket-v1.2.7-arm64-release.apk` **72,280,498 B**（sha256 见"),
 ('CHANGELOG.md',
  "`pipocket/releases/VERSIONS-v1.2.6.md`）；历史各版见",
  "`pipocket/releases/VERSIONS-v1.2.7.md`）；历史各版见"),
 ('CHANGELOG.md',
  "（v1.2.5 为 72,280,826 B；v1.2.4 为 72,248,402 B；",
  "（v1.2.6 为 72,280,350 B；v1.2.5 为 72,280,826 B；v1.2.4 为 72,248,402 B；"),
 ('PROJECT.md',
  "- 当前交付 **v1.2.6 / 195**（phase-123，2026-10-09；**F6 Pi Packages 选型 + 安全评估**——安装确认框安全提示，ISSUE-086；\n  上一版 v1.2.5 / 194 = F5 输出侧图片渲染；v1.2.3/192 为中间构建已删除），minSdk 24 / targetSdk 36。\n  （pubspec.yaml:19；[pipocket/releases/VERSIONS-v1.2.6.md](pipocket/releases/VERSIONS-v1.2.6.md)）",
  "- 当前交付 **v1.2.7 / 196**（phase-124，2026-10-10；**A5 会话类 RPC 成功位校验**——消五类假成功，ISSUE-075 同族；\n  上一版 v1.2.6 / 195 = F6 Pi Packages 选型 + 安全评估；v1.2.3/192 为中间构建已删除），minSdk 24 / targetSdk 36。\n  （pubspec.yaml:19；[pipocket/releases/VERSIONS-v1.2.7.md](pipocket/releases/VERSIONS-v1.2.7.md)）"),
 ('PROJECT.md',
  "- 代码基线 = HEAD `a2d2a26`（2026-10-09：**F6 Pi Packages 选型 + 安全评估** + 升版 v1.2.6/195）；此前 `a4bd3b8`（F5 输出侧图片渲染）、`dbf2e19`（F4 资源管理 UI）、`dbee316`（F3 `/import`+`/tree`）、`4f5290d`（F2 工具暴露管理）、",
  "- 代码基线 = HEAD `309a4a8`（2026-10-10：**A5 会话类 RPC 成功位校验** + 升版 v1.2.7/196）；此前 `a2d2a26`（F6 选型+安全评估）、`a4bd3b8`（F5 输出侧图片渲染）、`dbf2e19`（F4 资源管理 UI）、`dbee316`（F3 `/import`+`/tree`）、"),
 ('PROJECT.md',
  "**v1.2.6/195 构建于 `a2d2a26` 之前的工作区同一份 `app/lib`**（构建先行、提交紧随）；",
  "**v1.2.7/196 构建于 `309a4a8` 之前的工作区同一份 `app/lib`**（构建先行、提交紧随）；"),
 ('PROJECT.md',
  "→「v1.2.4 / 193」→「v1.2.5 / 194」→ 现「**v1.2.6 / 195**」；代码基线「HEAD `f5133a4`」→「`8b06297`」→「`50ee57b`」→「`4f5290d`」→「`dbee316`」→「`dbf2e19`」→「`a4bd3b8`」→ 现「**`a2d2a26`**」（依据",
  "→「v1.2.4 / 193」→「v1.2.5 / 194」→「v1.2.6 / 195」→ 现「**v1.2.7 / 196**」；代码基线「HEAD `f5133a4`」→「`8b06297`」→「`50ee57b`」→「`4f5290d`」→「`dbee316`」→「`dbf2e19`」→「`a4bd3b8`」→「`a2d2a26`」→ 现「**`309a4a8`**」（依据"),
 ('PROJECT.md',
  "- 交付装机（2026-10-09 **v1.2.6/195** 本轮 `adb` 实测）：**平板** `com.pipocket.pipoc` **v1.2.6/195** ✅（覆盖升级，**数据保留**：引擎就绪 `deepseek-v4-pro`）；",
  "- 交付装机（2026-10-10 **v1.2.7/196** 本轮 `adb` 实测）：**平板** `com.pipocket.pipoc` **v1.2.7/196** ✅（覆盖升级，**数据保留**：引擎就绪 `deepseek-v4-pro`）；"),
 ('PROJECT.md',
  "  （本轮 `adb -s 02888C1205441540 shell dumpsys package`；`_scratch/f6-verify-2026-10-09/README.md`；\n  上一版平板装机 v1.2.5/194 的取证见 `_scratch/f5-verify-2026-10-09/README.md`）",
  "  （本轮 `adb -s 02888C1205441540 shell dumpsys package`；`_scratch/a5-verify-2026-10-10/README.md`；\n  上一版平板装机 v1.2.6/195 的取证见 `_scratch/f6-verify-2026-10-09/README.md`）"),
 ('RESEARCH.md',
  "> 当前交付 **v1.2.6 / 195**（**单包**；",
  "> 当前交付 **v1.2.7 / 196**（**单包**；"),
 ('MEMORY.md',
  "- 当前交付 **v1.2.6 / 195**（phase-123，2026-10-09，**F6 Pi Packages 选型 + 安全评估**——安装确认框安全提示，ISSUE-086；",
  "- 当前交付 **v1.2.7 / 196**（phase-124，2026-10-10，**A5 会话类 RPC 成功位校验**——消五类假成功，ISSUE-075 同族；"),
 ('MEMORY.md',
  "  上一版 v1.2.5 / 194 = F5 输出侧图片渲染；v1.2.3/192 为中间构建已删除）；minSdk 24 / targetSdk 36；内嵌资产 **assetVersion 7 / pi 1.0.4**。",
  "  上一版 v1.2.6 / 195 = F6 Pi Packages 选型 + 安全评估；v1.2.3/192 为中间构建已删除）；minSdk 24 / targetSdk 36；内嵌资产 **assetVersion 7 / pi 1.0.4**。"),
 ('MEMORY.md',
  "→「v1.2.4 / 193」→「v1.2.5 / 194」→ 现「**v1.2.6 / 195**」（v1.2.3/192 为中间构建，依据",
  "→「v1.2.4 / 193」→「v1.2.5 / 194」→「v1.2.6 / 195」→ 现「**v1.2.7 / 196**」（v1.2.3/192 为中间构建，依据"),
 ('MEMORY.md',
  "**当前三处一致 = v1.2.6 / 195，无漂移（2026-10-09 F6 实测：",
  "**当前三处一致 = v1.2.7 / 196，无漂移（2026-10-10 A5 实测："),
]

miss = []
for fname, old, new in EDITS:
    p = ROOT / fname
    t = p.read_text(encoding='utf-8')
    if old not in t:
        miss.append((fname, old[:50]))
        continue
    p.write_text(t.replace(old, new, 1), encoding='utf-8')

print('applied =', len(EDITS) - len(miss), '/', len(EDITS))
for m in miss:
    print('MISS', m[0], '|', m[1].replace('\n', '\\n'))
