import json
from pathlib import Path
out=Path(__file__).resolve().parent
events=[json.loads(x) for x in (out/'lens-engine-events.stdout').read_text(encoding='utf-8').splitlines() if x]
by={}
for e in events:
 if e.get('type')=='tool_result':by.setdefault(e['data']['toolName'],[]).append(e['data'])
names=['pi_lens_activate_tools','ast_grep_outline','ast_grep_search','ast_grep_replace','lsp_navigation','lens_diagnostics','lens_diagnostic_mark','symbol_search','module_report','project_report','read_symbol','read_enclosing','effective_config']
lines=['# Android lens 首轮工具矩阵','', '**FACT**：专用 API 36 x86_64 模拟器通过 arm64 转译运行 debug APK；真实 EngineService、pi 1.5.0、lens 4.4.8 和 faux。结果是首次 HOME 根目录条件，不代表修复候选。逐项完整输入和输出见 lens-engine-events.stdout。','','| 工具 | 实际调用次数 | 观察 |','|---|---:|---|']
for n in names:
 r=by.get(n,[])
 if not r: desc='**UNKNOWN**：未调用；尚缺真实诊断 ID。' if n=='lens_diagnostic_mark' else '**UNKNOWN**：未调用。'
 else:
  txt=r[0].get('content',[{}])[0].get('text','').splitlines()[0].replace('|','\\|')
  desc=('错误：' if r[0].get('isError') else '返回：')+txt[:180]
  if n=='lens_diagnostics':desc+='；目标 0 箮认、1 未确认，不是零问题。'
  if n=='project_report':desc+='；初始索引尚未就绪。'
  if n=='ast_grep_replace':desc+='；预览与写入均报 CLI 缺失，未产生修改。'
 lines.append(f'| {n} | {len(r)} | {desc} |')
lines += ['','**UNKNOWN**：第二轮仅保存工具激活返回，后续未在有界等待内返回，见 lens-engine2-events.stdout；第三轮候选补丁及受控项目结果以实际后续记录为准。','',
'**UNKNOWN**：缺 CLI、错误 ABI/执行权限、缺语言服务的独立故障注入；真实诊断 ID 的 defer/suppress 及回滚；手机和平板测试；每项均需专用设备、输入和原始证据。']
(out/'TOOL_MATRIX.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
print('matrix rows',len(names),'observed distinct',len(by))
