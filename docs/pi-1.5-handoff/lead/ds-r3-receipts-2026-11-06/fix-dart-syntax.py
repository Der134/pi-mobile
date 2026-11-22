import difflib
import hashlib
import json
import os
import re
import subprocess
import tempfile
import zipfile
from pathlib import Path

out=Path(__file__).parent
project=Path('F:/workspace/pi-mobile')
delivery=project/'docs/pi-1.5-handoff/deepseek-workers/DS2-after-lead16-R3'
entry=str(project/'docs/pi-1.5-handoff/lead/disk-cleanup-2026-11-06/Use-ProjectTemp.cmd')
source=project/'docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/FINAL16/candidate-source.zip'
work=Path(tempfile.mkdtemp(prefix='lead-r3-syntax-',dir=os.environ['PI_ANDROID_WORKSPACE_ROOT']))
(work/'owner.json').write_text(json.dumps({'owner':'leader r3 receipt syntax checks','root':str(work)}),encoding='utf-8')
(out/'WORKSPACE.json').write_text(json.dumps({'root':str(work),'ownerMarker':'owner.json'},indent=2)+'\n',encoding='utf-8')
def apply(original,patch):
    lines=original.decode('utf-8').replace('\r\n','\n').splitlines(True)
    diff=patch.decode('utf-8').replace('\r\n','\n').splitlines(True)
    result=[]; pos=0; i=0
    while i<len(diff):
        match=re.match(r'@@ -(\d+),(\d+) \+(\d+),(\d+) @@',diff[i])
        if not match: i+=1; continue
        start,oldcount,_,newcount=map(int,match.groups()); start-=1
        result+=lines[pos:start]; pos=start; i+=1; consumed=produced=0
        while i<len(diff) and not diff[i].startswith('@@ '):
            row=diff[i]
            if row=='\n': break
            if row[0] in ' -':
                if lines[pos]!=row[1:]: raise ValueError('Patch context mismatch')
                pos+=1; consumed+=1
            if row[0] in ' +': result.append(row[1:]); produced+=1
            if row[0] not in ' +-': raise ValueError('Unexpected patch line')
            i+=1
        if (consumed,produced)!=(oldcount,newcount): raise ValueError('Hunk count mismatch')
    return ''.join(result+lines[pos:])
commands=[]; records=[]
def run(argv,cwd=None):
    actual=['cmd.exe','/d','/c',entry,*argv]
    p=subprocess.run(actual,cwd=cwd,capture_output=True,text=True,encoding='utf-8',errors='replace')
    commands.append({'argv':actual,'cwd':str(cwd or project),'exitCode':p.returncode,'stdout':p.stdout,'stderr':p.stderr})
    return p.returncode
with zipfile.ZipFile(source) as archive:
    for name,patchname in [('lens_assets.dart','0001-app-lens_assets-tools-symlinks.patch'),('engine_service.dart','0002-app-engine_service-heap.patch')]:
        target='app/lib/'+name
        original=archive.read(target)
        red=apply(original,(delivery/'patches'/patchname).read_bytes())
        fixed=red
        if name=='lens_assets.dart':
            marker='    // Android-only narrow fix (DS2-R3): ast-grep 0.51.0 cannot resolve its own\n'
            if fixed.count(marker)!=2: raise ValueError('Duplicate block changed')
            first=fixed.index(marker); second=fixed.index(marker,first+len(marker))
            fixed=fixed[:first]+fixed[second:]
            fixed=fixed.replace("final tools = Directory('${support.path}/tools');","final tools = Directory('${dest.path}/tools');")
            fixed=fixed.replace('        File(toolPath).deleteSync();',"        throw FileSystemException('lens 工具入口已被普通文件占用', toolPath);")
            if fixed.count('final tools =')!=1: raise ValueError('Unexpected tools declaration')
        else:
            if fixed.count('  static const _npmTgzAsset\n')!=1: raise ValueError('Dangling declaration changed')
            fixed=fixed.replace('  static const _npmTgzAsset\n\n','')
        eol='\r\n' if b'\r\n' in original else '\n'
        corrected=fixed.replace('\n',eol).encode('utf-8')
        patch=''.join(difflib.unified_diff(original.decode('utf-8').splitlines(True),corrected.decode('utf-8').splitlines(True),fromfile='a/'+target,tofile='b/'+target))
        candidate=out/('DS2-'+patchname)
        candidate.write_bytes(patch.encode('utf-8'))
        for stage,data in [('red',red.encode('utf-8')),('check',original)]:
            p=work/stage/target; p.parent.mkdir(parents=True,exist_ok=True); p.write_bytes(data)
        redExit=run(['F:/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe','format','--output=none',str(work/'red'/target)])
        if name=='engine_service.dart' and redExit==0: raise ValueError('Original syntax defect was not reproduced')
        for dry in [True,False]:
            if run(['git','-c','core.autocrlf=false','apply',*(['--check'] if dry else []),str(candidate)],cwd=work/'check'):
                raise ValueError('Corrected patch cannot apply')
        if (work/'check'/target).read_bytes()!=corrected: raise ValueError('Corrected post-image bytes differ')
        if run(['F:/flutter-sdk/bin/cache/dart-sdk/bin/dart.exe','format','--output=none',str(work/'check'/target)]):
            raise ValueError('Corrected Dart syntax still invalid')
        records.append({'target':target,'sourceSha256':hashlib.sha256(original).hexdigest(),'candidatePatch':candidate.name,
                        'postImageSha256':hashlib.sha256(corrected).hexdigest(),'redFormatExit':redExit})
(out/'DART-CORRECTIONS.json').write_text(json.dumps({'records':records,'commands':commands,
 'scope':'Syntax, known directory alignment and occupied-file refusal only; not a validated heap policy, full analyzer/build or tool/device pass.'},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'workspace':str(work),'correctedFiles':2,'checks':'git check/apply, byte post-images and Dart parsing only'}))
