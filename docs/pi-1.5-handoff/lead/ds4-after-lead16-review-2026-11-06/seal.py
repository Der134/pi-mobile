from pathlib import Path
import hashlib
import json

out=Path(__file__).resolve().parent
meta=json.loads((out/'TEMP.json').read_text(encoding='utf-8'))
cleanup={'classification':'FACT','action':'Native PowerShell Remove-Item -LiteralPath -Recurse -Force after exact path and root reparse check','target':meta['root'],'toolResult':'CreateProcess rejected: blocked by policy','processCreated':False,'deletionExecuted':False,'existsAfterRejectedCall':Path(meta['root']).exists(),'retryAlternateShellToolOrDelegation':False,'oldDeniedRootsTouched':False,'durableEvidence':'Raw replays, adapted scenarios, source snapshots, corrections, full worker prompts and final checks already archived'}
(out/'CLEANUP.json').write_text(json.dumps(cleanup,indent=2),encoding='utf-8')
p=out/'REVIEW.md'
text=p.read_text(encoding='utf-8')
text+='\n**FACT 事实｜本轮TEMP清理**：原生PowerShell删除自建唯一TEMP根被自动审批拒绝，原因仅blocked by policy；CreateProcess未启动、删除未执行，复读仍存在。已登记CLEANUP.json，不换方式/改名/委托重试，旧拒删根未碰。所有交付已耐久化，不依赖保留TEMP。\n'
p.write_text(text,encoding='utf-8')
manifest=out/'SHA256.json'
rows=[]
for path in sorted(out.rglob('*')):
    if not path.is_file() or path==manifest:continue
    assert not path.is_symlink() and path.resolve().is_relative_to(out.resolve())
    rows.append({'path':path.relative_to(out).as_posix(),'bytes':path.stat().st_size,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
for repeat in range(2):
    for row in rows:
        path=out/row['path']
        assert path.stat().st_size==row['bytes'] and hashlib.sha256(path.read_bytes()).hexdigest()==row['sha256']
    assert {r['path'] for r in rows}=={p.relative_to(out).as_posix() for p in out.rglob('*') if p.is_file() and p!=manifest}
obj={'algorithm':'SHA256','selfExcluded':True,'members':len(rows),'bytes':sum(row['bytes'] for row in rows),'verificationPasses':2,'files':rows}
manifest.write_text(json.dumps(obj,indent=2),encoding='utf-8')
assert json.loads(manifest.read_text(encoding='utf-8'))==obj
print(json.dumps({'members':len(rows),'bytes':obj['bytes'],'manifestSha256':hashlib.sha256(manifest.read_bytes()).hexdigest(),'doubleReadMatch':True,'temporaryRootRetainedByAutomaticRejection':cleanup['existsAfterRejectedCall']}))
