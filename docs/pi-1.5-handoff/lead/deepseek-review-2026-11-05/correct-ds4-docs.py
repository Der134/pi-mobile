from pathlib import Path
import difflib,hashlib,json,subprocess
out=Path(__file__).resolve().parent;project=out.parents[3]
source=project/'docs/pi-1.5-handoff/deepseek-workers/DS4'
target=out/'corrected-docs/DS4';target.mkdir(parents=True,exist_ok=True)
rows=[];patch=[]
for name in ['REPORT.md','MERGE-BOUNDARIES.md']:
    original=(source/name).read_bytes();text=original.decode('utf8')
    if name=='REPORT.md':
        text=text.replace('六包全部加载/注册（34 tools / 44 commands，逐包归因）','六包全部加载；宿主合计注册34 tools / 44 commands，其中内建基线10 / 2，六包新增24 tools / 42 commands（逐包差集归因）')
        text=text.replace('六包同时加载 34 tools / 44 commands，','六包同时加载时宿主合计34 tools / 44 commands，扣除内建10 / 2后六包新增24 tools / 42 commands，')
        text=text.replace('已接受','冻结待审核')
        text=text.replace('逻辑套件两个重量资产文件因此被 exit -1 杀死；同命令在无人竞争窗口 63/63。该现象只作环境事实记录（DS4-O11），不改变任何源码结论。',
            '逻辑套件两个重量资产文件出现exit -1；后续同命令重跑记录63/63。终止者及确切原因仍UNKNOWN。\n**INFERENCE**：并发资源竞争可能有关，但并发存在与重跑通过不能单独证明杀死原因（DS4-O11）。')
    else:
        text=text.replace('已接受候选','冻结待审核候选')
        text=text.replace('DS1 的 `config-settings-common-lock.patch` 是本轮唯一的共同 writer 方案（未验证草稿，DS4 不合并）。',
            'DS1后续交付为 `product-app-settings-lock.patch` 与 `product-powerline-common-writer.patch`；leader已发现启动失败退路绕过共同锁和锁拒绝后helper不退出的反例，当前不批准合并。旧 `config-settings-common-lock.patch` 只作历史草稿，不作为最终实现。')
        text=text.replace('DS5 先合 DS3 的 chat_page 改动，再 apply DS4 交付的 `aggregate-product.patch` 中 chat_page 段（或反向）；',
            'DS3本轮明确无产品补丁；先保留DS4/C4模型选择器修复。仅当后续DS3另有经leader接受的产品增量，才按其前置哈希逐块合并，不虚构当前存在的chat_page补丁；')
        text=text.replace('DS5 重打 pi.tgz 时，powerline 后像必须来自 DS4 的 patch+after-image（或 DS1 合并后的新后像），不能只改 manifest；',
            'powerline属于独立npm扩展资源，不在W3 pi.tgz内。DS5从DS4后像加经leader接受的DS1 writer增量生成实际扩展消费资源，交该资源摘要与运行入口；引擎pi.tgz另以真实schema14为基础合route等增量，两类资产不能混同；')
        text=text.replace('真实 pi.tgz 打包：DS4 的验证引擎是 W3 candidate `pi.tgz`（SHA 65fb4a06…c8），DS5 重打时以该输入为基线，不换引擎版本；',
            '引擎pi.tgz必须以已核真实schema14资产（SHA256 `b1d98f425c34cae3787c32bfb82c9cf57b3c1071971771949512e9b8661c6801`）为基，合经接受的局部route等补丁后真实重打新assetVersion。DS4原W3输入只绑定其历史实验，不能覆盖schema九反例修复；')
        text=text.replace('包内 powerline index SHA（=DS4 后像或 DS1 合并后像）、pi.tgz SHA、assetVersion，三者与 DS6 设备读回一致。',
            '引擎pi.tgz/manifest/assetVersion与schema provenance；独立扩展资源SHA和实际powerline入口SHA；资源选择/安装路径与设备运行时读回。原C3/fixed-npm.tgz只读，不能整包覆盖用户npm目录或误换提供npm CLI的app/assets/engine/npm.tgz。三组来源分别验证，改文档不等于已完成部署。')
    data=text.encode('utf8');assert data!=original
    (target/name).write_bytes(data)
    patch.extend(difflib.unified_diff(original.decode('utf8').splitlines(True),text.splitlines(True),fromfile='a/DS4/'+name,tofile='b/DS4/'+name))
    rows.append({'path':'DS4/'+name,'beforeSha256':hashlib.sha256(original).hexdigest(),'afterSha256':hashlib.sha256(data).hexdigest()})
p=out/'corrected-docs/ds4-documentation.patch';p.write_bytes(''.join(patch).encode('utf8'))
work=Path(json.loads((out/'TEMP.json').read_text(encoding='utf8'))['root'])/'doc-check'
for name in ['REPORT.md','MERGE-BOUNDARIES.md']:
    f=work/'DS4'/name;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes((source/name).read_bytes())
commands=[]
for option in [['--check'],[]]:
    cmd=['git','-c','core.autocrlf=false','apply',*option,str(p)]
    r=subprocess.run(cmd,cwd=work,capture_output=True);assert r.returncode==0,r.stderr
    commands.append({'argv':cmd,'exit':r.returncode})
for row in rows:assert hashlib.sha256((work/row['path']).read_bytes()).hexdigest()==row['afterSha256']
(out/'corrected-docs/VERIFICATION.json').write_text(json.dumps({'scope':'Auditor corrected copies only; original DS4 archive unchanged; not a product merge','files':rows,'patchSha256':hashlib.sha256(p.read_bytes()).hexdigest(),'commands':commands},ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps({'correctedCopies':2,'patchCheckApply':True,'originalArchiveUnchanged':True}))
