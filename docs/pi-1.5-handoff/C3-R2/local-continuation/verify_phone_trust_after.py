import pathlib,subprocess,json,xml.etree.ElementTree as E,datetime
out=pathlib.Path(__file__).parent/'phone-case-trust-fixed'
summary=json.loads((out/'summary.json').read_text(encoding='utf8'))
pids={x['pid'] for x in summary['providerProcesses']}
adb=r'D:\Android\sdk\platform-tools\adb.exe'; base=[adb,'-s','3B1647011PA00000']
p=subprocess.run(base+['shell','ps','-A'],capture_output=True,text=True,encoding='utf8',errors='replace')
hits=[]
for line in p.stdout.splitlines()[1:]:
 fields=line.split()
 if len(fields)>1 and fields[1].isdigit() and int(fields[1]) in pids:hits.append(line)
packages=subprocess.run(base+['shell','pm','list','packages','com.pipocket.pipoc.debug'],capture_output=True,text=True)
ui=[]
for name in ('complete-chat.xml','complete-team.xml'):
 path=out/name
 if path.exists():
  root=E.parse(path)
  labels=[n.attrib.get('content-desc','') for n in root.iter('node') if n.attrib.get('content-desc')]
  ui.append({'file':name,'matching_labels':[v for v in labels if any(k in v for k in ('W4-CHILD-OK','parent done','background acknowledged','完成','失败'))]})
r={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'recorded_pids':sorted(pids),'ps_exit':p.returncode,'pid_matches':hits,'package_exit':packages.returncode,'debug_package_present':bool(packages.stdout.strip()),'ui_labels':ui,'limit':'PID absence after uninstall is an observation, not proof of complete descendant tree.'}
(out/'post-cleanup-processes.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf8')
print(json.dumps(r,ensure_ascii=False))
