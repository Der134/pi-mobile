import json,pathlib,hashlib
OUT=pathlib.Path(r'F:\workspace\pi-mobile\docs\pi-1.5-handoff\C3-R2\local-continuation')
HAND=pathlib.Path(r'F:\workspace\pi-mobile\docs\pi-1.5-handoff')
dest=OUT/'device-fixtures'
dest.mkdir(exist_ok=False)
fake=(HAND/'C3-R2/probe-faux.ts').read_text(encoding='utf8')
needle="  const child = !!(process.env.PI_SUBAGENT_CHILD || process.env.PI_SUBAGENT_RUNNER_PID);"
assert fake.count(needle)==1
addition=needle+"""
  const trace = {pid:process.pid, ppid:process.ppid, uid:process.getuid?.(), cwd:process.cwd(),
    node:process.version, path:process.env.PATH, tmpdir:process.env.TMPDIR,
    subagentsTemp:process.env.PI_SUBAGENTS_TEMP_ROOT, child,
    runnerPid:process.env.PI_SUBAGENT_RUNNER_PID ?? null};
  fs.appendFileSync(process.env.HOME + '/probe-c3-faux-processes.jsonl', JSON.stringify(trace)+'\\n');
"""
(dest/'probe-faux.ts').write_text(fake.replace(needle,addition),encoding='utf8')
settings={'packages':['npm:pi-subagents'],'defaultProvider':'w4faux','defaultModel':'w4-model','defaultThinkingLevel':'off'}
args={'args':['--offline'],'env':{'W4_FAUX_SCRIPT_FILE':'/data/user/0/com.pipocket.pipoc.debug/files/probe-c3-script.json','PI_SUBAGENTS_TEMP_ROOT':'/data/user/0/com.pipocket.pipoc.debug/cache/probe-c3-subagents'}}
script=[{'toolCall':{'name':'subagent','arguments':{'agent':'probe','task':'Reply W4-CHILD-OK','async':True}}},{'text':'parent done'}]
for n,v in [('settings.json',settings),('engine_args.json',args),('probe-c3-script.json',script)]:
 (dest/n).write_text(json.dumps(v),encoding='utf8')
(dest/'probe.md').write_text('---\nname: probe\ndescription: Local zero-cost compatibility probe\nmodel: w4faux/w4-model\ntools: read\n---\nReply W4-CHILD-OK.\n',encoding='utf8')
files=[{'path':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(dest.iterdir())]
(OUT/'device-fixture-hashes.json').write_text(json.dumps(files,indent=2),encoding='utf8')
print('prepared controlled device fixtures',flush=True)
