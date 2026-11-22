from pathlib import Path
import hashlib
import json
import shutil

out=Path(__file__).resolve().parent
project=out.parents[3]
device=out/'FINAL16/tablet'
fixture=json.loads((device/'FIXTURE.json').read_text())
dst=device/'fixture-source'
dst.mkdir(exist_ok=True)
server=Path(fixture['serverScript'])
assert hashlib.sha256(server.read_bytes()).hexdigest()==fixture['serverScriptSha256']
shutil.copyfile(server,dst/'faux-server.mjs')
for p in Path(fixture['transferOwner']['localRoot']).iterdir():
    assert p.is_file()
    shutil.copyfile(p,dst/p.name)

progress=out/'PROGRESS.md'
data=progress.read_bytes()
prefix=b'**FACT FINAL OVERRIDE 2026-11-06**: Completed asset16 assembly, final checks and verification APK. Candidate is NOT release-accepted: host30/34, public reset Windows1314 and device UI collection remain open. See README.md, FINAL16/REPORT.md, FINAL16/GATE.json and DS-RETURN/README.md. Earlier notes below are historical process records, including abandoned asset15 and old delegation mode. Device own package/fixtures/ports/server have been removed and read back absent. Do not use the older proposed asset15 sequence.\n\n'
assert prefix not in data
progress.write_bytes(prefix+data)

entries={
'CHANGELOG.md':'''## 2026-11-06 — leader资产16组合与DS续做交接

- **FACT**：已完成实际CLI重建、共同锁/首次建文件与helper修正、npm CLI和固定六包分树打包，冻结资产16及独立debug验证包；原无效15归档作废。[完整报告](docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/REPORT.md)。共享App及原worker封存交付保持只读，未提交或正式覆盖。
- **FACT**：最终analyze零问题、原完整logic64/64（1098.3秒）、runtime163/163、实际CLI4/4和schema相关11/11；后者不覆盖外部meta注册表三项，原九项包级证据与消费者范围分列。最终host30成功/2失败/2错误，公开reset Windows1314，均保留未通过。
- **FACT**：平板独立包安装/拉回哈希一致、实际页面已目视；dump仅5外层节点，安全门阻止业务点按，未启动引擎或发送模型。自有包/夹具/转发/server已清理复读，正式与原debug包未覆盖。当前仅有平板条件。
- **UNKNOWN**：首次安装时限、真实reset/13工具、large取消与生命周期、六包/配置消费、schema注册表边界、正式恢复与手机仍按[开放条件](docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/OPEN-ITEMS.json)补证；[DS1—DS6完整提示词](docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/DS-RETURN/README.md)已按新共同源码和分工修订。文档第二期目标保留。

''',
'TODO.md':'''- [ ] **UNKNOWN：资产16最终验收门**：本轮leader已完成组合/验证包，但不是发布通过；host30/34、Windows公开reset1314、平板仅5节点的采集阻塞、外部meta注册表及其余设备/消费者条件须逐项关闭。当前共同源码与同包身份、证据、[开放项](docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/OPEN-ITEMS.json)、[DS1—DS6续做提示词](docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/DS-RETURN/README.md)为最新接续入口；下列旧R2/13/14/15条目保留历史来源，不据此重叠旧累计补丁。DS6阶段A可先恢复平板采集，最终阶段B等待DS5冻结及leader接收，正式覆盖/恢复仍不准执行。

'''}
changes=[]
for name,entry in entries.items():
    p=project/name
    data=p.read_bytes()
    if name=='CHANGELOG.md':
        needle=b'## 2026-11-05 '
        index=data.index(needle)
    else:
        needle='## 0. 当前阻塞'.encode()
        index=data.index(b'\n',data.index(needle))+1
        if data[index:index+2]==b'\r\n':index+=2
        elif data[index:index+1]==b'\n':index+=1
    eol=b'\r\n' if b'\r\n' in data[:index+len(needle)+2] else b'\n'
    inserted=entry.replace('\r\n','\n').encode().replace(b'\n',eol)
    after=data[:index]+inserted+data[index:]
    p.write_bytes(after)
    assert after[:index]==data[:index] and after[index+len(inserted):]==data[index:]
    changes.append({'path':name,'beforeSha256':hashlib.sha256(data).hexdigest(),'afterSha256':hashlib.sha256(after).hexdigest(),'scope':'New current handoff entry only; all existing bytes preserved'})
(out/'ROOT-DOCUMENT-CHANGES.json').write_text(json.dumps(changes,indent=2),encoding='utf8')
print(json.dumps({'durableFixtureFiles':len(list(dst.iterdir())),'rootDocuments':changes}))
