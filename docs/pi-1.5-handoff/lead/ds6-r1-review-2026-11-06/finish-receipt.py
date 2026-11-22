import hashlib
import json
import shutil
import zipfile
from pathlib import Path

base = Path(__file__).resolve().parent
evidence = base / "device-evidence"
manifest_path = evidence / "SHA256.json"
manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
for name in ("lead-tablet-ui-78cf5ddd84814076b2965649a5a89ef4", "lead-tablet-ui-b1d85d951a1045cc8c1dab7300770bc8"):
    root = Path("D:/PiAndroidTemp/workspaces") / name
    for source in root.rglob("*"):
        if not source.is_file() or source.name in ("installed.apk", "installed-base.apk"):
            continue
        target = evidence / name / source.relative_to(root)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        sha = hashlib.sha256(target.read_bytes()).hexdigest()
        assert sha == hashlib.sha256(source.read_bytes()).hexdigest()
        manifest["files"].append({"source": str(source), "path": target.relative_to(evidence).as_posix(), "sha256": sha, "bytes": target.stat().st_size})
manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
visual = {"classification": "FACT", "result": "VISUALLY_REVIEWED", "nonce": "b03d39f4e4bf4fa887079993d8bc0f55", "screenshot": "lead-tablet-collection-20261106-b/logs/07-screenshot.stdout.png", "sha256": "dc03f420efb38b70fd78ed1cbc91afcc115785210afa3fc7aaa14d9775634535", "observed": "聊天页实际显示导航、输入区及发送按钮；尺寸2136x3200。模型未配置；不构成模型或工具通过。"}
assert hashlib.sha256((evidence / visual["screenshot"]).read_bytes()).hexdigest() == visual["sha256"]
(evidence / "VISUAL-REVIEW.json").write_text(json.dumps(visual, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
readme = base / "DEVICE-RESULT.md"
readme.write_text("""# 平板阶段 A 实测与后续条件

**FACT 事实**：独立探针 APK `7b89de2e8fff109cdc491720e6dce78932844371d331f3483e89de198ee2b0e9` 正常安装；用户明确要求后，通过本轮新读取的系统按钮点击继续安装；设备实装 APK 回读哈希相同。旧正式包和既有 debug 包未操作。原始输入及动作见 device-evidence/lead-install-confirm-535ad2e6baed48e2ac2553d0326f2d5f/。

**FACT 事实**：App 页面安装资产并启动 pi 1.5.0、assetVersion 17；随后通过 App 页面停止，引擎页显示已停止。实际 UI 采集单一活动窗口得到 29 个节点，含四个导航、输入框及发送按钮；前后焦点、窗口 token/归属/大小与实装包核对通过。该归属由同轮焦点和窗口推断，AndroidCLI 输出没有节点 package 字段。截图已实际目视，见 device-evidence/VISUAL-REVIEW.json；Dart 语义树另有真实捕获。

**FACT 事实**：两次系统原生 XML dump 返回 137；启动帮助返回 0。原因尚未确定，不把新窗口绑定说成 XML 已修复。App 内未配置模型；本地 /probe-state 往返未做，不称通过。设备只验证了独立探针，六包、真实模型、最终包、正式升级恢复和手机均未验证。

**FACT 事实**：测试包核对自有 owner 与实装哈希后卸载，复读不再存在；自有 forward 已移除。见 device-evidence/remove-own-probe.json、lead-semantics-2a69220e806649d0a21b10f21c5aaf2e/RESULT.json。

**UNKNOWN 未知**：本地受控模型配置及 /probe-state 真实往返，需本会话后续重新装入自有探针并按设置入口布置；原生 XML 137 的根因需系统侧定位；最终组合需 DS2 正式交付及审查。当前不把这些条件转给 DS5/DS6。
""", encoding="utf-8")
packet = Path("D:/PiAndroidDispatch/pi-1.5-lead-ds56-fixes-20261106")
packet.mkdir(parents=True, exist_ok=False)
ds5 = base.parent / "ds5-phase-a-review-2026-11-06"
copies = {"README-DS5.md": ds5 / "README.md", "FIXES.md": ds5 / "FIXES.md", "OPEN-ITEMS.json": ds5 / "OPEN-ITEMS.json", "README-DS6.md": base / "RECEIPT.md", "DEVICE-RESULT.md": readme, "scripts/recovery_skeleton.py": ds5 / "files/scripts/recovery_skeleton.py", "scripts/verify_final_apk.py": ds5 / "files/scripts/verify_final_apk.py", "scripts/ops.py": ds5 / "files/scripts/ops.py", "scripts/collect-focused.py": base / "files/scripts/collect-focused.py", "patches/recovery-plan.patch": ds5 / "patches/recovery-plan.patch", "patches/verify-final-apk.patch": ds5 / "patches/verify-final-apk.patch"}
for rel, source in copies.items():
    target = packet / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)
    assert source.read_bytes() == target.read_bytes()
(packet / "README.md").write_text("# DS5/DS6 本会话修复包\n\n只读包；复制脚本到自己 D 任务根再通过 F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/disk-cleanup-2026-11-06/Use-ProjectTemp.cmd 执行。原始交付与完整证据位于 F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds5-phase-a-review-2026-11-06/ 和 F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds6-r1-review-2026-11-06/。本包不含最终 APK 或正式恢复配对；不是发布通过包。后续 DS5/DS6 工作由本会话执行。\n", encoding="utf-8")
files = {p.relative_to(packet).as_posix(): {"sha256": hashlib.sha256(p.read_bytes()).hexdigest(), "bytes": p.stat().st_size} for p in sorted(packet.rglob("*")) if p.is_file()}
(packet / "SHA256.json").write_text(json.dumps({"algorithm": "SHA256", "selfIncluded": False, "files": files}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
for name, meta in files.items():
    assert hashlib.sha256((packet / name).read_bytes()).hexdigest() == meta["sha256"]
print(json.dumps({"deviceEvidenceFiles": len(manifest["files"]), "packet": str(packet), "packetFiles": len(files), "manifestSha256": hashlib.sha256((packet / "SHA256.json").read_bytes()).hexdigest()}, ensure_ascii=False))
