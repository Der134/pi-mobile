from pathlib import Path
import datetime
import hashlib
import json

out = Path(__file__).resolve().parent
project = out.parents[3]
record = []
entries = {
    'CHANGELOG.md': ('# CHANGELOG.md\n\n', '''## 2026-11-05 — leader 复审 DS1-R1 / DS2-R1 / DS3-R1

- **FACT**：725项输入成员独立核验；DS1原修复保留，但实际piCli版本不匹配仍可在真实旧pi持锁时无锁写并丢字段；DS2/DS3脚本新增无设备误判通过与身份反例，三组仍须R2。[审查、证据与完整返工提示词](docs/pi-1.5-handoff/lead/deepseek-r1-review-2026-11-05/README.md)。
- **FACT**：小修补丁保留lens原始错误栈，修DS3整数时间戳/随包样本/wrapper；实际入口红绿与analyze零问题、18项离线负例及9项归档断言已验。未修改共享App/原封存交付，未构建或操作设备；wrapper仅AST及相应Python动作验证。[小修](docs/pi-1.5-handoff/lead/deepseek-r1-review-2026-11-05/small-fixes/README.md)。
- **UNKNOWN**：R2核心合同、最终组合和手机/平板未关闭；DS5只作隔离准备，DS6暂不执行当前DS2/DS3脚本，按[新验收门](docs/pi-1.5-handoff/lead/deepseek-r1-review-2026-11-05/GATE-DS5-DS6.json)继续。旧TEMP保留，本轮清理/未归属残留范围见交付CLEANUP.json。

'''),
    'TODO.md': ('## 0. 当前阻塞\n\n', '''- [ ] **UNKNOWN：DS1/DS2/DS3 R2复审门**：DS1须关闭已有资产版本不匹配/不完整异常触发的无锁写退路；DS2须修实际App主入口全链路、ownership与真实fixture合同；DS3须修跨运行身份、暂停后安装身份及当前会话绑定。判据和完整可派发提示词见[最新leader复审](docs/pi-1.5-handoff/lead/deepseek-r1-review-2026-11-05/README.md)。保留各自已验局部证据，不靠总数否定红例；当前DS2/DS3脚本不得上机，DS5只可隔离组合。最终仍需schema14与同一APK的手机/平板实证；本轮未归属TEMP残留详见交付清理记录，禁止按前缀批删。

'''),
}
for name, (anchor, insert) in entries.items():
    path = project / name
    before = path.read_bytes()
    eol = '\n' if anchor.encode('utf8') in before else '\r\n'
    needle = anchor.replace('\n', eol).encode('utf8')
    addition = insert.replace('\n', eol).encode('utf8')
    assert before.count(needle) == 1
    assert addition not in before
    after = before.replace(needle, needle + addition, 1)
    path.write_bytes(after)
    record.append({'path': name, 'beforeSha256': hashlib.sha256(before).hexdigest(), 'afterSha256': hashlib.sha256(after).hexdigest(), 'insertedBytes': len(addition), 'allOtherBytesPreserved': after.replace(needle + addition, needle, 1) == before})
(out / 'PROJECT-RECORD-CHANGES.json').write_text(json.dumps({'at': datetime.datetime.now().astimezone().isoformat(), 'changes': record}, ensure_ascii=False, indent=2), encoding='utf8')
print(json.dumps({'paths': [r['path'] for r in record], 'otherBytesPreserved': all(r['allOtherBytesPreserved'] for r in record)}))
