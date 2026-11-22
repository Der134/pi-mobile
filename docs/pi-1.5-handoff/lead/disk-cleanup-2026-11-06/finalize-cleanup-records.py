import datetime, hashlib, json, os, pathlib, shutil, subprocess
audit=pathlib.Path(r'F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\disk-cleanup-2026-11-06')
project=pathlib.Path(r'F:\workspace\pi-mobile')
def read(rel): return json.loads((audit/rel).read_text(encoding='utf-8-sig'))
def sha(b): return hashlib.sha256(b).hexdigest()
def write(rel,txt):
    raw=txt.encode('utf-8'); (audit/rel).write_bytes(raw); assert (audit/rel).read_bytes()==raw
def save(rel,obj): write(rel,json.dumps(obj,indent=2,ensure_ascii=True)+'\n')
for key in ['TEMP','TMP','TMPDIR']: assert os.environ.get(key)==r'D:\PiAndroidTemp\temp'
final=read('FINAL-VERIFY.json')
assert final['deletedRoots']==28
for row in final['pathChecks']: assert not os.path.lexists(row['path'])
final['priorMeasurementAt']=final['at']
final['priorDiskSnapshots']=final['diskSnapshots']
final['at']=datetime.datetime.now().astimezone().isoformat()
final['diskSnapshots']=[]
for drive in ['C:\\','D:\\','F:\\']:
    d=shutil.disk_usage(drive)
    final['diskSnapshots'].append({'drive':drive[:2],'totalBytes':d.total,'usedBytes':d.used,'freeBytes':d.free,'freeGiB':d.free/1024**3})
final['finalObservedNetIncreaseBytes']=final['diskSnapshots'][0]['freeBytes']-final['firstDeleteBeforeFreeBytes']
final['newProcessEnvironment']={k:os.environ.get(k) for k in ['TEMP','TMP','TMPDIR','PI_ANDROID_WORKSPACE_ROOT']}
owner=project/'docs'/'pi-1.5-handoff'/'deepseek-workers'/'DS2-after-lead16'
owner_refs=[]
for source,dest in [(owner/'TEMP.json','evidence/DS2-owner-TEMP.json'),(owner/'checks'/'TEMP-CLEANUP-RESULT.json','evidence/DS2-owner-TEMP-CLEANUP-RESULT.json')]:
    raw=source.read_bytes(); (audit/dest).write_bytes(raw)
    owner_refs.append({'path':str(source),'snapshot':dest,'sha256':sha(raw)})
for row in final['retainedKnownRoots']:
    row['existsAtFinalCheck']=os.path.lexists(row['path'])
    if 'ds2-after-lead16' in row['path']:
        row['decision']='NOT_TOUCHED_BY_THIS_CLEANUP'
        row['reason']='Owner independently completed cleanup; this root is absent and excluded from our 28 deleted roots.'
final['parallelOwnerCleanupEvidence']=owner_refs
final['parallelOwnerTimeCaveat']='DS2 owner recorded 03:57 with artifact-mtime/session-record provenance; result file was written at 04:10:04 +08. Do not present the owner minute as an independently captured system deletion event.'
execution=read('EXECUTION-RECORD.json'); execution.update(read('EXECUTION-ADDENDUM.json'))
execution['finalization']={'at':final['at'],'script':str(audit/'finalize-cleanup-records.py'),'launcher':str(audit/'Use-ProjectTemp.cmd'),'environmentAssertionsPassed':True}
save('EXECUTION-RECORD.json',execution)
p=audit/'PROJECT-TEMP.md'; raw=p.read_bytes(); text=raw.decode('utf-8-sig')
if '不改变当前工作目录' not in text:
    (audit/'evidence'/'PROJECT-TEMP.md.pre-final').write_bytes(raw)
    assert p.read_bytes()==raw
    write('PROJECT-TEMP.md',text+'\n**FACT**：入口只设置环境，不改变当前工作目录。实际命令仍须显式选择正确项目目录或本任务的唯一隔离目录；工作区变量只提供创建位置，不自动克隆仓库。\n')
fmt=lambda v:f'{v/1024**3:.2f}'
before=fmt(final['firstDeleteBeforeFreeBytes']); after=fmt(final['diskSnapshots'][0]['freeBytes']); delta=fmt(final['finalObservedNetIncreaseBytes'])
groups={'DELETE-14':'C1、C3、C3-R4 及 11 个设备副本','DELETE-SECOND':'direct-closeout / runtime 等收尾副本','DELETE-THIRD':'DS1、DS3、C1 后续及 leader 复核副本','DELETE-FOURTH':'C4 provider / model / hint 副本'}
rows='\n'.join(f"| {groups[b['id']]} | {b['count']} | {fmt(b['BeforeFreeBytes'])} | {fmt(b['AfterFreeBytes'])} | {fmt(b['NetIncreaseBytes'])} | [{b['id']}-SUMMARY.json]({b['id']}-SUMMARY.json) |" for b in final['batches'])
targets='# 已清理的 28 个精确临时根\n\n**FACT**：每项原生删除均返回 REMOVED、ExistsAfter=false，最终复查全部不存在。来源：DELETE-*-RESULTS.jsonl、FINAL-VERIFY.json、FINAL-REPORT.json。未使用前缀通配符。\n\n'
targets+='\n'.join(f"{i}. `{r['path']}`" for i,r in enumerate(final['pathChecks'],1))+'\n'
write('DELETED-TARGETS.md',targets)
report=rf"""# Pi Android C 盘清理 — 2026-11-06

## 结果

**FACT**：按用户“按照你的建议做”的明确授权，四批清理了 **28 个**已核验项目临时根，全部返回 `REMOVED`、`ExistsAfter=false`，最终逐路径复查全部不存在。完整路径见 [DELETED-TARGETS.md](DELETED-TARGETS.md)。

**FACT**：首批实际删除前 C 盘可用 **{before} GiB**；最终可用 **{after} GiB**，期间净增加 **{delta} GiB**。最终采样时间：**{final['at']}**。精确字节数及 C/D/F 快照见 [FINAL-REPORT.json](FINAL-REPORT.json)。

**UNKNOWN**：后台任务与系统活动的精确空间贡献未分别计量，因此这是磁盘可用空间净变化，不是逐文件独占物理释放量。最早约 5.21 GiB 的诊断值不作为清理基线；开始删除前自行增加的空间不计入本次净增。DS2 原任务并行清理单独记录，未计入本轮 28 根。

| 批次 | 根数 | 删除前可用 GiB | 删除后可用 GiB | 窗口净增 GiB | 记录 |
|---|---:|---:|---:|---:|---|
{rows}

**FACT**：四个删除窗口的变化合计 {fmt(final['sumBatchWindowIncreasesBytes'])} GiB，与总体净变化不同，因为批次间及最后复测间也有空间变化。均从原始字节计算后四舍五入；1 GiB = 1,073,741,824 字节。

## 依据、保全与例外

**FACT**：删除前核对了精确 TEMP 父目录、重解析点、归属、源码及交付归档，并检查当时可读取的进程命令行与工作目录。受保护系统进程有部分字段不可读，相关工作进程未出现同类盲点。该检查不等于穷尽所有系统文件句柄。证据见各 `*PREDELETE-GATE.json` 和 review 目录的进程检查记录。

**FACT**：C1/C3/C3-R4 历史拒绝记录保持原样；本轮依据新的明确授权，原生 PowerShell 按有限精确路径删除，四批均成功。没有改用替代删除器规避当前拒绝。授权及完整命令见 [AUTHORIZATION.json](AUTHORIZATION.json)、[EXECUTION-RECORD.json](EXECUTION-RECORD.json)。

**FACT**：关键源码 ZIP、APK 和补丁已核验；额外源码、脚本、配置和证据另存 F 盘 ZIP，并逐项 CRC/SHA 回读。恢复时在 D 盘创建新的唯一工作目录，按各 `SOURCE-PRESERVATION.json` 的原路径及 ZIP 成员映射取用。

| 范围 | 保全与核验索引 |
|---|---|
| C1 / C3 / C3-R4 | [ARCHIVE-VERIFY.json](ARCHIVE-VERIFY.json)、[SOURCE-PRESERVATION.json](SOURCE-PRESERVATION.json)、[APK-COPY-VERIFY.json](APK-COPY-VERIFY.json) |
| C1 后续及 leader 复核 | [older-review/FINAL-REVIEW.json](older-review/FINAL-REVIEW.json)、[older-review/RESULTS.json](older-review/RESULTS.json) |
| direct-closeout / runtime | [stage2-review/TARGET-DECISIONS.json](stage2-review/TARGET-DECISIONS.json) |
| DS1 / DS3 | [stage2-review/ds1-ds3/DECISIONS.json](stage2-review/ds1-ds3/DECISIONS.json) |
| C4 三个修复副本 | [stage2-review/c4-review/DECISIONS.json](stage2-review/c4-review/DECISIONS.json)、[HANDOFF-DEPENDENCY.json](stage2-review/c4-review/HANDOFF-DEPENDENCY.json) |

**FACT — 核验例外**：C3-R4 的 `MATRIX.md`、`REPORT.md` 当前大小与旧清单不符，现存两份文档和原清单已单独保全于 `evidence/C3-R4-current-*`。历史清单未改写，未声称恢复文档旧版本。凭据路径、`auth.json` 和受保护 `.pi` 内容未纳入内容读取与备份，排除项在各核验记录中列出。因此不将所有原清单条目表述为全量通过。

## D 盘后续入口

**FACT**：项目入口 [Use-ProjectTemp.cmd](Use-ProjectTemp.cmd) 对当前命令及新子进程设置：

- `TEMP/TMP/TMPDIR=D:\PiAndroidTemp\temp`。
- `PI_ANDROID_WORKSPACE_ROOT=D:\PiAndroidTemp\workspaces`；每个任务在此创建唯一隔离目录。

**FACT**：Python、Node、PowerShell 新子进程解析路径和实际目录创建、读回、清理已通过实测，见 [ENV-VERIFY.json](ENV-VERIFY.json)。本最终记录脚本也通过同一入口运行，并断言了实际环境。

在 CMD 或工具的 CMD shell 中运行：

```bat
call "F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\disk-cleanup-2026-11-06\Use-ProjectTemp.cmd" powershell -NoProfile
```

**FACT**：每次新建工具 shell 均须从该入口启动，已有后台进程不会自动继承。入口不改变工作目录，不自动克隆仓库，也未修改注册表或用户/系统全局环境。实际命令仍须选择项目目录或唯一隔离目录。规则已写入根 `AGENTS.md` §5.8，详见 [PROJECT-TEMP.md](PROJECT-TEMP.md)。

## 本轮未删除的范围

**FACT**：DS4 根 `C:\Users\12648\AppData\Local\Temp\pipocket-ds4-lead-review-20261106-w87iz23t` 因两处 `Content.IE5` 重解析目录目标未可靠确定而保留，见 `stage2-review/TARGET-DECISIONS.json`。

**FACT**：以下两处取证／未完全确认归属的根仍保留：

- `C:\Users\12648\AppData\Local\Temp\pipocket-bundle-v2-20261106-8f6i23ik`。
- `C:\Users\12648\AppData\Local\Temp\pipocket-bundle-v2-recovery-20261106-oo8f6e5m`。

**FACT**：DS2 根 `C:\Users\12648\AppData\Local\Temp\pipocket-ds2-after-lead16-f1ca5672` 本轮未操作；原任务已自行清理，最终复查不存在。其 `TEMP.json`、`checks/TEMP-CLEANUP-RESULT.json` 明确记录清理及退出码，快照与源 SHA 保存在 [FINAL-REPORT.json](FINAL-REPORT.json) 和 `evidence/DS2-owner-*`。不把它加入本轮 28 根。原任务的 03:57 是会话/文件时间来源的记录，不作为独立系统审计的精确事件时间。

**FACT**：其他未逐一确认的 TEMP 目录未批删；此次清理没有关闭 C4 pending、产品、正式发布或设备验收条件。

## 项目状态及证据

**FACT**：根仓库 HEAD 保持 `69ec483749f2139a548b6e2de4df968ca04e81b9`，App HEAD 保持 `7182ed947b97aba909dd39858d0ac0455b53262f`，App 已跟踪工作树干净。来源：[GIT-BEFORE.json](GIT-BEFORE.json)、[GIT-AFTER.json](GIT-AFTER.json)。

**FACT**：本轮只增补根 `AGENTS.md`、`CHANGELOG.md`、`TODO.md` 及本审计目录。原有文档内容和既有工作区改动保留。窄范围文档变更前副本、SHA 与可逆文本校核见 [DOCUMENTATION-CHANGES.json](DOCUMENTATION-CHANGES.json) 和 `evidence/`。

**FACT**：验证范围为归档、清理、磁盘、临时入口与仓库状态；没有运行 App 功能测试，也没有作出新的产品通过结论。关键审计文件完整性清单为 [AUDIT-SHA256-FINAL.json](AUDIT-SHA256-FINAL.json)，ZIP 成员校核仍以各保全记录为准。
"""
write('README.md',report)
link='docs/pi-1.5-handoff/lead/disk-cleanup-2026-11-06/README.md'
changes=[]
def edit(name,transform):
    p=project/name; raw=p.read_bytes(); txt=raw.decode('utf-8-sig'); eol='\r\n' if '\r\n' in txt else '\n'; txt=txt.replace('\r\n','\n')
    out,reverse=transform(txt); assert reverse(out)==txt
    new=out.replace('\n',eol).encode('utf-8'); new=(b'\xef\xbb\xbf'+new) if raw.startswith(b'\xef\xbb\xbf') else new
    (audit/'evidence'/(name+'.pre-final')).write_bytes(raw)
    assert p.read_bytes()==raw,'Concurrent doc change'
    p.write_bytes(new); assert p.read_bytes()==new
    changes.append({'path':str(p),'beforeSha256':sha(raw),'afterSha256':sha(new),'originalTextRecoveredByReversingOnlyOurEdits':True})
section=f"""## 2026-11-06 — C 盘项目临时清理与 D 盘入口

- **FACT**：按用户明确授权，核验后分四批清理 28 个精确临时根，均复读不存在。C 盘实际删除前 {before} GiB 可用，最终 {after} GiB，期间净增 {delta} GiB；这是含后台活动影响的磁盘净变化。[清单、保全及原始证据]({link})。
- **FACT**：额外源码、脚本和证据已保全回读；C3-R4 两份与旧清单不符的文档保留现存副本与原清单。DS4 联接与两处取证根保留，DS2 原任务自行清理不计入 28 根。
- **FACT**：D 盘项目入口经 Python/Node/PowerShell 子进程与实际目录创建验证，规则见 AGENTS §5.8；不改全局环境。App HEAD 与已跟踪工作树状态不变，产品验收不升级。

"""
def changelog(txt):
    marker='# CHANGELOG.md\n\n'; assert txt.startswith(marker) and section not in txt
    return marker+section+txt[len(marker):], lambda s:s.replace(marker+section,marker,1)
edit('CHANGELOG.md',changelog)
note=f"""> **FACT（临时目录状态，2026-11-06）**：本次用户授权后，28 个精确历史临时根已清理并复读不存在；清单及例外以[本轮记录]({link})为准。下文旧 TEMP 保留表述对清单内路径属于历史状态，清单外不扩大清理。后续按 AGENTS §5.8 在 D 盘新建隔离副本，产品开放条件保持原判据。

"""
old='旧审批拒绝目录保留，不绕过。'
replacement=f'**FACT**：相关历史 TEMP 最新状态见[本轮精确清理记录]({link})；已清理路径从固定归档恢复至新的 D 盘隔离目录，清单外仍按原归属规则处理。'
def todo(txt):
    marker='## 0. 当前阻塞\n'; assert txt.count(marker)==1 and txt.count(old)==1 and note not in txt
    new=txt.replace(marker,note+marker,1).replace(old,replacement,1)
    return new, lambda s:s.replace(note+marker,marker,1).replace(replacement,old,1)
edit('TODO.md',todo)
save('DOCUMENTATION-CHANGES.json',{'at':datetime.datetime.now().astimezone().isoformat(),'documents':changes,'agentsPolicy':'POLICY-CHANGE.json'})
git=[]
for repo in [str(project),str(project/'pipocket')]:
    for args in [['rev-parse','HEAD'],['status','--porcelain=v1','--untracked-files=no']]:
        r=subprocess.run(['git','-C',repo,*args],capture_output=True,text=True,encoding='utf-8',errors='replace')
        assert r.returncode==0
        git.append({'repo':repo,'argv':args,'rc':r.returncode,'stdout':r.stdout,'stderr':r.stderr})
base=read('GIT-BEFORE.json'); assert all(git[i]['stdout']==base[i]['stdout'] for i in [0,2]); assert git[3]['stdout']==''
(audit/'evidence'/'GIT-AFTER.initial.json').write_bytes((audit/'GIT-AFTER.json').read_bytes())
save('GIT-AFTER.json',git)
final['gitHeadsUnchanged']=True; final['appTrackedWorktreeClean']=True; final['documentationVerificationAt']=datetime.datetime.now().astimezone().isoformat()
save('FINAL-REPORT.json',final)
names=['README.md','DELETED-TARGETS.md','FINAL-REPORT.json','FINAL-VERIFY.json','SPACE-AFTER.json','GIT-BEFORE.json','GIT-AFTER.json','DOCUMENTATION-CHANGES.json','AUTHORIZATION.json','EXECUTION-RECORD.json','EXECUTION-ADDENDUM.json','PROJECT-TEMP.md','Use-ProjectTemp.cmd','verify-project-temp.py','ENV-VERIFY.json','POLICY-CHANGE.json','ARCHIVE-VERIFY.json','SOURCE-PRESERVATION.json','APK-COPY-VERIFY.json','finalize-cleanup-records.py','older-review/FINAL-REVIEW.json','older-review/RESULTS.json','stage2-review/TARGET-DECISIONS.json','stage2-review/ds1-ds3/DECISIONS.json','stage2-review/c4-review/DECISIONS.json','stage2-review/c4-review/HANDOFF-DEPENDENCY.json','evidence/DS2-owner-TEMP.json','evidence/DS2-owner-TEMP-CLEANUP-RESULT.json']
for b in ['DELETE-14','DELETE-SECOND','DELETE-THIRD','DELETE-FOURTH']:
    names += [b+'-ATTEMPT.json',b+'-RESULTS.jsonl',b+'-SUMMARY.json']
names += [p.name for p in audit.glob('*PREDELETE-GATE.json')]
paths=[audit/n for n in names]+[project/n for n in ['AGENTS.md','CHANGELOG.md','TODO.md']]
manifest=[]
for p in paths:
    raw=p.read_bytes(); manifest.append({'path':str(p),'bytes':len(raw),'sha256':sha(raw)})
save('AUDIT-SHA256-FINAL.json',{'at':datetime.datetime.now().astimezone().isoformat(),'scope':'Key audit files and changed project documents; archived ZIP member checks remain in preservation records. Manifest excludes itself.','files':manifest})
for row in manifest: assert sha(pathlib.Path(row['path']).read_bytes())==row['sha256']
print(json.dumps({'status':'FINAL_RECORDS_VERIFIED','at':final['at'],'deletedRoots':28,'allAbsent':True,'beforeFreeGiB':before,'afterFreeGiB':after,'netIncreaseGiB':delta,'appHeadUnchanged':True,'appTrackedClean':True,'keyFilesReadbackVerified':len(manifest),'report':str(audit/'README.md'),'finalizerDEnvironmentVerified':True},ensure_ascii=True))
