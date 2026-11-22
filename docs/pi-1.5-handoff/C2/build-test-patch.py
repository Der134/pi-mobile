import difflib, json, os, pathlib, shutil, subprocess
root=pathlib.Path(r'F:\workspace\pi-mobile'); out=pathlib.Path(os.environ.get('C2_OUTPUT',str(root/'docs/pi-1.5-handoff/C2')))
w=pathlib.Path(json.loads((out/'work-location.json').read_text())['work'])/'test-patch'
w.mkdir(); src=root/'docs/pi-1.5-handoff/W4/packages/evidence/repro'; chunks=[]
for name in ('p4c-lens.mjs','p4d-lens.mjs'):
 original=(src/name).read_text(encoding='utf-8'); new=original
 if name=='p4c-lens.mjs':
  new=new.replace('const script = [', 'const script = [\n  { toolCall: { name: "pi_lens_activate_tools", arguments: { tools: ["ast_grep_replace", "lsp_navigation", "lens_diagnostic_mark"] } } },',1)
 new=new.replace('replacement: "alpha2($$$ARGS)", dryRun: true','rewrite: "alpha2($$$ARGS)", apply: false')
 new=new.replace('replacement: "alphaRenamed($$$ARGS)"','rewrite: "alphaRenamed($$$ARGS)", apply: false')
 new=new.replace('action: "definition"','operation: "definition"')
 path='sample.ts' if name=='p4c-lens.mjs' else 'sample2.ts'
 new=new.replace('id: "w4-missing", disposition: "defer"',f'path: "{path}", line: 2, message: "C2 fixture: not a real diagnostic", disposition: "defer"')
 assert original!=new
 (w/name).write_bytes(original.encode('utf-8'))
 chunks.extend(difflib.unified_diff(original.splitlines(keepends=True),new.splitlines(keepends=True),fromfile='a/'+name,tofile='b/'+name))
patch=out/'test-fixture.patch'; patch.write_text(''.join(chunks),encoding='utf-8',newline='\n')
results=[]
for label,args in [('check',['git','apply','--check',str(patch)]),('apply',['git','apply',str(patch)])]:
 p=subprocess.run(args,cwd=w,stdout=subprocess.PIPE,stderr=subprocess.PIPE);results.append({'step':label,'cwd':str(w),'argv':args,'exit':p.returncode,'stdout':p.stdout.decode(errors='replace'),'stderr':p.stderr.decode(errors='replace')})
 if p.returncode: break
(out/'logs/test-patch-check.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
if len(results)!=2 or results[-1]['exit']:raise SystemExit(1)
print('check and apply exit 0')
