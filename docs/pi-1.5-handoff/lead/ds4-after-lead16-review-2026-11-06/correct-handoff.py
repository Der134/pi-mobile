from pathlib import Path
import copy
import difflib
import hashlib
import json
import subprocess
import tempfile

out=Path(__file__).resolve().parent
project=out.parents[3]
delivery=project/'docs/pi-1.5-handoff/deepseek-workers/DS4-after-lead16'
work=Path(json.loads((out/'TEMP.json').read_text(encoding='utf-8'))['root'])
corrected=out/'corrected'
records=[];patch=[]
full={'7deca59b':'7deca59b387a33166145ebb2bc47a1e16ada78ca5eb5a9711f94ee2ef5349659','0b38ddf1':'0b38ddf132572fcaa4bfba1be1702f7687789d7d49e98a96b91b911b7ab3c505','cb7359b4':'cb7359b4d4caae2aca516b1345e2ffe32e5129fa915fa5c18f781f2588052866','31dfc95e':'31dfc95e5fae222818249f2de6f5b644784d276b7eb6c8a85b0d1bd7d79752a2','ffb03250':'ffb0325038f5052b9249c588e07b81134e06d084a016976331d34636d7f91973','17a0223e':'17a0223ec5f70606002ed433a48e86048ce8bd604d9267339bce94cca76afefd'}
for name in ['REPORT.md','DS5-NARROW-INCREMENT.md','DS6-DEVICE-STEPS.md','checks/SCHEMA-ROW-EVIDENCE-PATCH.json']:
    before=(delivery/name).read_bytes()
    eol='\r\n' if b'\r\n' in before else '\n'
    text=before.decode('utf-8')
    if name.endswith('.md'):
        text=text.replace('47 文件','50 文件').replace('47 个文件','50 个文件').replace('P7 13 项 checks','P7 14 项 checks')
        text=text.replace('被外部清除','发生文件缺失（原因未归属）').replace('外部清除事件','文件缺失事件（原因未归属）').replace('被该清除','因该文件缺失')
        for prefix,value in full.items():
            text=text.replace(prefix+'…',value).replace(prefix+'...',value)
    if name=='REPORT.md':
        text=text.replace('App 静态文案与实际 RPC 能力不一致（DS4A16-4 交 leader）。','当前资产16的 engine_page.dart:927 已明确“RPC 默认不发送活动组件，检索结果见工具卡”；DS4A16-4 为旧判断，应按现有源码撤销提示错误，不新增 RPC 功能。')
        text=text.replace('**跨进程写竞争不存在，不加锁**','**本轮审查路径未发现对同一 models.json 的第二写者，未增加锁**（不涵盖任意自定义扩展或外部编辑器）')
        text=text.replace('早期一次 P4 首跑因该清除缺 jiti','早期一次 P4 首跑在文件缺失后缺 jiti')
        text=text.replace('边界：MCP 线上无 meta-schema 通道，动态 MCP 工具仍覆盖不了原 1/2/3；扩展注册工具可达。','边界：现有pi的MCP转换未传外部元schema文档；本轮未验证文档传入约定，不能断言整个协议无法承载元信息。扩展注册工具的新接口仍须实际贯通验证。')
        note='> **FACT leader补注**：原P2/P4/P7/P8启动dist/cli.js，属于未打包入口；leader以原断言改用App实际dist/bundle/cli.js独立复跑，结果另归lead/ds4-after-lead16-review-2026-11-06/。不能把两种入口混称。注册表与format策略的实施决定以该复审SCHEMA-DECISION.md为准；显式formats是现有API策略，不直接判为产品缺陷。'+eol+eol
        at=text.index(eol)+len(eol)
        text=text[:at]+eol+note+text[at:]
    elif name=='DS5-NARROW-INCREMENT.md':
        text=text.replace('CLI 树不得混入六包。','六包不得放入 npm/node_modules 覆盖 CLI 的依赖；只使用 npm/pipocket-extensions/node_modules。')
        text=text.replace('原版 '+full['17a0223e']+'，也不得只用 C4 单补丁后像 006a9b6d...','原版 '+full['17a0223e']+'，也不得只用 C4 单补丁后像')
        text+=eol+'## leader复审补注'+eol+eol+'**FACT**：本轮leader已在实际bundled CLI独立复跑P2/P4/P7/P8和真实App桥接；原未打包入口证据保留，不串算。schema产品接口由DS4下一轮按复审SCHEMA-DECISION.md实施，DS5只接窄增量、重建真实bundle并按改变后的字节重冻结，不直接将试验shim合入。'+eol
    elif name=='DS6-DEVICE-STEPS.md':
        text=text.replace('断言前台包名：mCurrentFocus 含本轮独立 debug 包名；不是就中止，零输入。','用户已允许切换所需应用，可明确拉起目标包后开始本阶段；解析mCurrentFocus组件的完整包名并与本轮独立debug包名精确相等比较，禁止子串匹配。操作阶段不匹配时停止业务输入。')
        start=text.index('## 1. 资产身份读回（先做）')
        end=text.index('## 2.',start)
        replacement='''## 1. 资产身份读回（先做）
- 期望值来自DS5本次冻结的source/APK/asset清单；下面16仅是当前输入，最终字节改变后不得继续套旧16哈希。
- 先用pm path取得这个已核身份独立debug包的base.apk并拉回，核设备/交付/构建镜像三处SHA256与ZIP完整性；不读取其他App的数据。
- 从该APK的assets/flutter_assets/assets/engine/读取engine_manifest.json、pi.tgz、npm.tgz，逐项SHA256与冻结清单比对。安装器不保证在支持目录保留这些归档/manifest；不能要求那里有同名文件，更不能为凑判据写进去。
- 资产16时，manifest SHA256=31dfc95e5fae222818249f2de6f5b644784d276b7eb6c8a85b0d1bd7d79752a2，解析16/1.5.0；pi.tgz=0b38ddf132572fcaa4bfba1be1702f7687789d7d49e98a96b91b911b7ab3c505；npm.tgz=cb7359b4d4caae2aca516b1345e2ffe32e5129fa915fa5c18f781f2588052866。
- 另读支持目录的.engine-assets-active.json及实际pi-apk/dist/bundle/cli.js、npm/bin/npm-cli.js、npm/package.json与嵌套powerline/index.ts。核marker版本和文件后像；marker内部hash按源码既定算法解释，不把它当SHA256。实际文件SHA256应与同一冻结归档成员比对。
- powerline最终index.ts当前应为ffb0325038f5052b9249c588e07b81134e06d084a016976331d34636d7f91973。独立lens根和PIPOCKET_BUNDLED_PACKAGES_ROOT分别按DS5实际env/路径验证，不只看普通npm安装树。
- C3/fixed-npm.tgz只是扩展安装树，不替代真正npm CLI；CLI与嵌套六包依赖闭包均须保留。

'''.replace('\n',eol)
        text=text[:start]+replacement+text[end:]
        text=text.replace('## 5. pi-lens 4.4.8 / pi-subagents 0.84（归 DS2/DS3 主功能，DS6 只做设备层配合）','## 5. pi-lens 4.4.8 / pi-subagents 0.84（接DS2/DS3方案，由DS6执行设备层）')
        text=text.replace('只验证注册/命令可见、pi-lens-lsp 状态卡与 App 不崩；13 工具真实使用与 Android 原生闭包由 DS2 交证据，不能拿 guide 或静态文案代替。','本DS4清单列注册/命令、pi-lens-lsp状态卡与App稳定性作为交叉检查；不能缩减DS2交给DS6的最终13工具/LSP/诊断/defer/suppress/写入恢复/原生路径矩阵。由DS6在同一最终包实际执行，不能拿guide或静态文案代替。')
        text=text.replace('前后台/取消/父子界面终态由 DS3 交证据','DS3准备前后台/取消/父子界面终态方案，由DS6在最终设备执行')
    else:
        obj=json.loads(text)
        cases=[]
        for row in obj.pop('rows'):
            row=copy.deepcopy(row)
            row['counterexampleId']=row.pop('originalId')
            cases.append(row)
        assert [r['counterexampleId'] for r in cases]==list(range(9))
        obj['note']='Evidence only for existing coverage row schema-001. Counterexample IDs 0..8 below are subcases, not nine IDs/rows of the 134-row table; no owner/expected/status change.'
        obj['rowsCoveredHere']=1
        obj['targetCoverageRow']={'id':'schema-001','owner':json.loads((out/'COVERAGE-TARGET.json').read_text(encoding='utf-8'))['row']['owner'],'statusUpdate':None}
        obj['counterexampleCount']=9
        obj['counterexamples']=cases
        text=(json.dumps(obj,indent=2,ensure_ascii=False)+'\n').replace('\n',eol)
        for original,new in zip(json.loads(before)['rows'],cases):
            assert original['originalExpectedUnchanged']==new['originalExpectedUnchanged']
    after=text.encode('utf-8')
    assert before!=after,name
    p=corrected/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(after)
    patch.extend(difflib.unified_diff(before.decode('utf-8').splitlines(keepends=True),text.splitlines(keepends=True),fromfile='a/'+name,tofile='b/'+name,lineterm='\n'))
    records.append({'path':name,'beforeSha256':hashlib.sha256(before).hexdigest(),'afterSha256':hashlib.sha256(after).hexdigest(),'scope':'Documentation/evidence handoff only; sealed originals remain unchanged'})
patch_path=out/'ds4-handoff-corrections.patch'
patch_path.write_bytes(''.join(patch).encode('utf-8'))
check=Path(tempfile.mkdtemp(prefix='patch-check-',dir=work))
for row in records:
    p=check/row['path'];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes((delivery/row['path']).read_bytes())
commands=[]
for dry in [True,False]:
    argv=['git','-c','core.autocrlf=false','apply',*(['--check'] if dry else []),str(patch_path)]
    p=subprocess.run(argv,cwd=check,capture_output=True)
    commands.append({'argv':argv,'exit':p.returncode,'stderr':p.stderr.decode(errors='replace')})
    assert p.returncode==0,p.stderr
for row in records:assert hashlib.sha256((check/row['path']).read_bytes()).hexdigest()==row['afterSha256']
(out/'CORRECTIONS.json').write_text(json.dumps({'files':records,'patchSha256':hashlib.sha256(patch_path.read_bytes()).hexdigest(),'commands':commands,'allAfterImagesMatch':True,'productCodeChanged':False},indent=2),encoding='utf-8')
print(json.dumps({'correctedFiles':len(records),'checkApply':True,'coverageRowsTargeted':1,'counterexamples':9,'productCodeChanged':False}))
