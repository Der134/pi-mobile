from pathlib import Path
import hashlib,json,shutil,subprocess,sys,zipfile
root=Path(__file__).parent
base=Path('D:/PiAndroidDispatch/pi-1.5-ds3-r3b-receipt-20261106')
dest=Path('D:/PiAndroidDispatch/pi-1.5-ds5-ds6-prep-20261106')
archive=dest.parent/(dest.name+'.zip')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(name,t):(root/name).write_text(t.strip()+'\n',encoding='utf8')
if dest.exists() or archive.exists():raise ValueError('Refusing to overwrite an existing dispatch')
expected='782c32170ce49722ea032b907266ccd507a0d451c2bafb891d501af4d99f2cc6'
if sha(base/'SHA256.json')!=expected:raise ValueError('Prior receipt manifest changed')
m=json.loads((base/'SHA256.json').read_text(encoding='utf8'))
for rel,value in m['files'].items():
    if sha(base/rel)!=value:raise ValueError('Prior receipt changed: '+rel)
fixed=json.loads((base/'FIXED-INPUTS.json').read_text(encoding='utf8'))
for dep in fixed['readOnlyDependencies']:
    if sha(Path(dep['path']))!=dep['sha256']:raise ValueError('Required prior input changed')
extras={
'DS5':r'''
## 本轮立即执行：DS5阶段A，不等DS2完成

以下阶段安排覆盖旧正文中对“何时开始”的表述；旧正文中的安全边界和最终验收门保持。按自己唯一的新任务目录交阶段A，不覆盖既有交付；如果本会话已有同字节成果，核来源后复用，不重复做耗时构建。

1. 核输入和当前工作归属：读本包REVIEW/INPUT-VERIFY/FIXED-INPUTS/SCRIPT-IDENTITIES、DS1接收、DS4接收和DS3接收；记录每项源、补丁、实际bundle、测试后像完整hash及各自已接收范围。DS2可能已有在制/阶段材料；无作者正式交接与leader复审不得将其称为已接收。验收：先check再apply，冻结16基线不叠旧累计补丁；列出DS2待接收的具体文件、缺口、冲突点及责任人。
2. 在自己的D隔离树准备DS4已接收增量：固定两窄补丁与82成员运行包，按原任务的官方构建入口、43 schema、4个本地模块及外部依赖规则核验；确认npm CLI和六包独立闭包、powerline共同锁后像。验收：源码与实际dist/bundle/cli.js映射、前后文件hash及保留项可回源；已验证且字节相同的旧结果引用原证据，不重新声称执行。
3. 对已变更字节执行必要宿主入口：实际CLI/schema、涉及的SDK consumer、锁/配置及受影响runtime。DS1采用已接收Job-required工具后像，一安装用例一进程；不要把该入口通过当完整九文件/产品性能通过。验收：原判据、退出码、日志、失败和UNKNOWN分列；不缩120秒单用例门、不用240秒预算冒充产品性能。
4. 准备真实构建和最终组合：在自己的D任务根检查SDK/JDK/pub缓存、构建配置、候选证书/ABI及现有签名材料是否可用（只读签名材料，不输出口令/密钥）；设计最终APK内engine/lens/NOTICE/manifest/证书与源码的逐项绑定检查。验收：命令、参数、必要输入与缺失项可运行/可复核；不用正式设备，不覆盖共享构建镜像。
5. 若上述输入已足以提供新的有价值证据，可前台构建明确标记的隔离预检debug包，记录真实源码、所有资产、ABI、包名、签名、构建成功与ZIP/hash。任何引擎资产字节变化分配高于16的临时唯一assetVersion，避免重用版本号；预检身份保留在自己的任务树，不能交DS6作最终包或覆盖正式包。失败保留原日志，不复制旧残留APK冒充新包。无需仅为消磨等待构建重复包。
6. 用自产隔离canary准备失败交换、会话/配置保全和恢复方案的可执行骨架，核现有版本/证书；恢复配对的确切最终字节、版本、签名和实际失败交换必须等DS2和最终组合后重验。验收：可审的输入/步骤/证据表与目前未证项，不读用户auth或真实配置，不声称最终恢复包已完成。
7. 阶段A交REPORT/INPUTS/OPERATIONS/OPEN-ITEMS/完整hash与可复跑增量，清理自己独立D根并复读；产品补丁如无就明示。输出给leader/DS-R后暂停依赖DS2的冻结步骤，不阻塞已能做的工作。

## 阶段A后的依赖门

DS2正式交付后，由leader/DS-R回源复核其具体源码、资产与设备/宿主证据；只有必要修复与宿主门经leader接收，才能逐补丁check→apply、处理EngineService/资产重叠、完成最终源/资产/版本冻结。DS2的13工具或资源项若仍未闭环，逐项记录其实际状态与是否阻断，不可自行改为PASS/N/A。DS5完成最终构建与具体恢复配对并由leader接收后，交DS6唯一最终身份；不要等DS6全部验收后才冻结，避免循环依赖。
''',
'DS6':r'''
## 本轮立即执行：DS6平板阶段A，不等DS2完成

以下阶段安排覆盖旧正文中对“何时开始”的表述；旧正文的安全边界和最终同包验收门保持。你是唯一实体设备操作者。若本会话已完成相同身份的准备，核源后复用，避免重复装包或改用户设置。只将目前平板作为可用条件，手机保持UNKNOWN；实时检查不推断断开。

1. 检查当前设备可见性及独占/使用状态：用户已允许切换到目标应用；只操作已核身份的平板，自有任务包和自有端口。验收：明确设备标识、前台精确包名、当前方向的截图实际尺寸和任务包归属；发现设备由别的worker使用或目标包归属不明时停该动作、记录，不抢设备、不重启共享ADB。
2. 核FINAL16阶段A debug的路径、hash/ZIP/ABI/包名，作为采集探针的旧身份。仅在目标独立包不存在或确为自己任务所有时使用；不卸载/覆盖不明debug或正式包。若需要安装自己的测试包，安装后立即force-stop，再布置自己的假配置、owner/nonce，确认未启动引擎/业务后明确启动。验收：实装base.apk回读hash与输入一致；全部结果标旧身份/阶段A。
3. 解决真实UI采集链：沿现有AndroidCLI/uiautomator与Flutter语义桥定位只有5个节点的问题；每次点击前新dump、精确前台相等，截图用实际尺寸并目视；禁系统BACK/目测坐标/伪造节点/VM直接触发业务。验收：真实dump同时可识别引擎导航、composer、发送控件，提供原始dump/截图/观察。模型若不能实际看图，暂停该图像判据并将原图与hash交leader，不把OCR当目视；其他离线准备继续。
4. 采集可用后，在自有独立包中做本地/probe-state新nonce往返：核本地faux provider/model、session/leaf、空自有会话和无旧草稿，再做受控输入；工作区只走应用内选择器或/cd并回读真实cwd。验收：localProbe与modelSend分列，斜杠命令不外发，凭证/真实用户配置/付费模型不读不触碰。
5. 提前在自己的D根核已接收DS3 R3b 51脚本后像和accepted-fixtures，复制到自己树并审查脚本的设备、输出与清理路径；按SCRIPT-IDENTITIES和DS6-RUNBOOK-R3准备可执行的逐项检查表。验收：新旧脚本/ID、expected、截图审批与case轮次一致；early仍只可OPEN，工具已完成后的follow-up截断不冒称运行中取消。旧R1b/R2 C/D/E停用。
6. 整理阶段B实际取证模板：DS1页面首保存/共同锁/失败可见及恢复；DS2真实pi入口的13工具、LSP/诊断及reset canary；DS3 512000三卡/图片/取消/生命周期/status.json；DS4六包与配置重开消费。验收：每行需最终source/APK/assets/证书/ABI/会话/原始帧/截图/真实状态来源和失败/UNKNOWN关闭条件，手机与平板分列。
7. 同轮只清自己新增的探针配置、测试包、文件与端口并复读，若改IME则还原复读；不清别人的配置/历史/正式App。交REPORT/INPUTS/OPERATIONS/逐步原图与hash/OPEN-ITEMS/完整manifest，阶段A只声明采集可达性；未到的步骤写明确阻断与下一动作。

## 阶段A后的依赖门

DS2正式交付且关键实现经leader/DS-R复审，DS5将其与已接收输入合并并产生唯一最终source/APK/assets/证书/ABI及恢复配对；leader接收该冻结清单后，DS6才切换全套身份启动阶段B。重新核实包、session/leaf、脚本、截图和设备归属；旧16/preflight或DS2 R3重打包结果不转为最终包证据。正式覆盖及恢复依照既有同签名、高版本恢复配对门；缺手机时手机项目保持UNKNOWN，不阻塞在平板上能安全进行的独立采集。
'''}
for worker in ('DS5','DS6'):
    text=(base/(worker+'.md')).read_text(encoding='utf8').replace(base.as_posix(),dest.as_posix())
    marker='## 当前任务、步骤及每步验收\n'
    if text.count(marker)!=1:raise ValueError('Task heading changed')
    write(worker+'.md',text.replace(marker,extras[worker]+'\n\n## 原完整任务：阶段A后按依赖门继续\n',1))
write('README.md',r'''
# DS2未交接时：DS5与DS6可并行的工作

**FACT 事实**：DS1宿主调度与DS3宿主脚本范围已接收；DS4已测范围条件接收。DS2-R4本地已有报告，但其报告写明13工具矩阵未执行，且本轮未收到正式交接/leader复核，故仍不能作为最终组合已接收输入。

1. 并行发[DS5完整提示词](D:/PiAndroidDispatch/pi-1.5-ds5-ds6-prep-20261106/DS5.md)与[DS6完整提示词](D:/PiAndroidDispatch/pi-1.5-ds5-ds6-prep-20261106/DS6.md)。DS5做隔离集成、检查、构建/恢复准备；DS6做平板采集链和同包验收准备。两者先交各自阶段A，已做且字节相同的工作可按证据复用。
2. DS2正式交接 → leader/DS-R审查必要源码、资产及证据 → DS5逐步组合、最终冻结和准备恢复配对 → leader接收最终身份 → DS6按同包执行阶段B。DS5不等设备先全通过；DS6不拿阶段A旧包为新包盖章。

**INFERENCE 推断｜模型建议**：两位均DeepSeek V4.1 Flash 1017，思考开启、最高可用档；实际不可见写UNKNOWN。DS6必须能实际查看图片。

每条命令经本包对应Run-DS*.cmd，先Verify-Environment.py；输入和本包只读，带输出脚本复制到自己唯一D任务根。完整共用约束已包含于每份提示词。依赖其他已封存D包/F固定源码/SDK，不是离线源码镜像。手机、最终设备与正式恢复状态保持UNKNOWN。
''')
for name in ('Run-DS5.cmd','Run-DS6.cmd','Verify-Environment.py','REVIEW.md','INPUT-VERIFY.json','FIXED-INPUTS.json','SCRIPT-IDENTITIES.json','DS6-RUNBOOK-R3.md','leader-tests-exception.patch'):
    shutil.copyfile(base/name,root/name)
for folder in ('accepted-scripts','accepted-fixtures','files'):
    shutil.copytree(base/folder,root/folder)
selected=[p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file() and p.name!='create.py']
dest.mkdir(parents=True)
for name in selected:
    (dest/name).parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(root/name,dest/name)
entries=[]
for worker in ('DS5','DS6'):
    args=['cmd.exe','/d','/c',str(dest/('Run-'+worker+'.cmd')),sys.executable,'-X','utf8','-B',str(dest/'Verify-Environment.py')]
    r=subprocess.run(args,capture_output=True,text=True,encoding='utf8')
    entries.append({'worker':worker,'argv':args,'exit':r.returncode,'stdout':r.stdout,'stderr':r.stderr})
    if r.returncode:raise ValueError('Environment verification failed')
write('ENTRY-VERIFY.json',json.dumps(entries,indent=2));shutil.copyfile(root/'ENTRY-VERIFY.json',dest/'ENTRY-VERIFY.json');selected.append('ENTRY-VERIFY.json')
values={name:sha(root/name) for name in sorted(selected)}
write('SHA256.json',json.dumps({'algorithm':'SHA256','excludes':['SHA256.json'],'fileCount':len(values),'files':values},indent=2))
shutil.copyfile(root/'SHA256.json',dest/'SHA256.json')
for _ in range(2):
    for name,value in values.items():
        if sha(root/name)!=value or sha(dest/name)!=value:raise ValueError('Byte drift: '+name)
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
    for name in [*values,'SHA256.json']:z.write(dest/name,name)
with zipfile.ZipFile(archive) as z:
    if z.testzip() is not None:raise ValueError('ZIP invalid')
    for name,value in values.items():
        if hashlib.sha256(z.read(name)).hexdigest()!=value:raise ValueError('ZIP member drift')
delivery={'directory':str(dest),'archive':str(archive),'archiveSha256':sha(archive),'manifestSha256':sha(dest/'SHA256.json'),
 'listedFiles':len(values),'zipMembers':len(values)+1,'F_D_doubleRead':'MATCH','zipIntegrity':'PASS','entryRuns':2,
 'scope':'Phase A dispatch only; DS2 acceptance, final freeze and device validation remain open'}
if sha(archive)!=delivery['archiveSha256']:raise ValueError('ZIP second read mismatch')
write('DELIVERY.json',json.dumps(delivery,indent=2));(dest.parent/(dest.name+'-DELIVERY.json')).write_bytes((root/'DELIVERY.json').read_bytes())
print(json.dumps(delivery,ensure_ascii=False,indent=2))
