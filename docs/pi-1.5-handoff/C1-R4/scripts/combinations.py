import pathlib,subprocess,json,shutil,re,hashlib,zipfile
r=pathlib.Path(__file__).parent;h=pathlib.Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff');out=r/'evidence';base=r/'repro/baseline';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();records=[]
stages=[h/'C3-R2/status-tests.patch',h/'lead/W4-followup/startup-candidate.patch',h/'C3-R2/local-continuation/startup-retry-experimental.patch']
for name,patches in [('status',[stages[0]]),('lead-startup',[stages[1]]),('status-lead-experimental',stages)]:
 dest=r/('combo-'+name);dest.mkdir();paths=set()
 for p in patches:
  for x in re.findall('^--- a/(.+)$',p.read_text(),re.M):paths.add(x.rstrip('\r'))
 for rel in paths:
  p=base/rel
  if p.exists():q=dest/rel;q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,q)
 for p in patches:
  cmds=[]
  for action in ['check','apply']:
   args=['git','-c','core.autocrlf=true','apply']+(['--check']if action=='check'else[])+[str(p)];x=subprocess.run(args,cwd=dest,capture_output=True);cmds.append({'args':args,'exitCode':x.returncode,'stdout':x.stdout.decode(errors='replace'),'stderr':x.stderr.decode(errors='replace')});assert x.returncode==0
  records.append({'combination':name,'patch':str(p),'sha256':sha(p),'commands':cmds,'runtimeTested':False})
(out/'COMBINATIONS.json').write_text(json.dumps(records,indent=2));official=r/'official/pi-f9a26365568127461c47a07a37dcb42c140a3ac5';patch=h/'lead/C1-R3-review/codemode-readme-minimal.patch';cmds=[]
for action in ['check','apply']:
 x=subprocess.run(['git','-c','core.autocrlf=false','apply']+(['--check']if action=='check'else[])+[str(patch)],cwd=official,capture_output=True);cmds.append({'action':action,'exitCode':x.returncode,'stdout':x.stdout.decode(errors='replace'),'stderr':x.stderr.decode(errors='replace')});assert x.returncode==0
(out/'README-PATCH.json').write_text(json.dumps({'patch':str(patch),'bytes':patch.stat().st_size,'sha256':sha(patch),'commands':cmds,'afterSha256':sha(official/'packages/codemode/README.md'),'scope':'SDK documentation only; no engine asset change'},indent=2))
zpath=h/'C3-R3/final-ui/candidate-source.zip';z=zipfile.ZipFile(zpath);names=z.namelist();rows=[]
for row in json.loads((h/'C1-R3/SEVEN-FILES-VERIFY.json').read_text()):
 matches=[n for n in names if n.endswith(row['path'])];assert len(matches)==1;actual=hashlib.sha256(z.read(matches[0])).hexdigest();rows.append({'path':row['path'],'expected':row['afterSha256'],'actual':actual,'match':actual==row['afterSha256']})
(out/'C3-LATEST-BINDING.json').write_text(json.dumps({'archive':str(zpath),'sha256':sha(zpath),'rows':rows,'zipError':z.testzip(),'runtimeCopied':False,'C3ReportSha256':sha(h/'C3-R3/REPORT.md'),'C2R4Interface':{'path':str(h/'C2-R4/resume-20261105/C3-INTERFACE.md'),'sha256':sha(h/'C2-R4/resume-20261105/C3-INTERFACE.md')},'C2ReplacementIncluded':False},indent=2));print('combinations, minimal README and current C3 binding',[(x['path'],x['match']) for x in rows])
