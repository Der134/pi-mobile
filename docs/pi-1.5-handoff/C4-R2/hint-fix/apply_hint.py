from pathlib import Path
import difflib,hashlib,json,sys
OUT=Path(__file__).resolve().parent
meta=json.loads((OUT/'OWNERSHIP.json').read_text())
app=Path(meta['app']);phase=sys.argv[1]
assert phase in ['tests','product']
rel='test/logic/local_commands_test.dart' if phase=='tests' else 'lib/local_commands.dart'
p=app/rel;before=p.read_bytes();text=before.decode('utf8')
if phase=='tests':
 old="  check(hint.contains('xdg-open'), '提示回源到固定包实现（系统浏览器打开通道）');"
 new="  check(hint.contains('curator 浏览器页面') && hint.contains('App 尚未提供自动打开入口'),\r\n      '提示说明本地浏览器页面与 App 自动打开入口边界');\r\n  check(hint.contains('命令仍会转发给引擎，可能触发模型回复'),\r\n      '提示明确转发行为与可能触发模型回复');"
 assert text.count(old)==1;text=text.replace(old,new)
else:
 old="/// 依据（固定包/版本源码 + W4-PACKAGES §3.1/§5）：只对 **/websearch** 提示——它打开\r\n/// 终端 curator 搜索界面（RPC 下 custom() 返回 undefined ⇒ App 不可用），且非 win32/\r\n/// darwin 分支会 spawn xdg-open（Android 无此通道）。"
 new="/// 依据（固定包/版本源码 + C4-R2 实测）：/websearch 启动本地 curator 浏览器页面，\r\n/// Android 的 xdg-open 启动失败；命令仍转发，可能触发模型回复。"
 assert text.count(old)==1;text=text.replace(old,new)
 old="  return 'Android 降级提示：本机没有系统浏览器/终端交互通道（pi-web-access 0.46.0 的 '\r\n      '/websearch 打开终端 curator 搜索界面，非桌面分支用 xdg-open/open/cmd），'\r\n      '/websearch 的终端界面在 App 内不可用；联网检索请让模型直接调用 web_search / '\r\n      'fetch_content 工具。命令仍会转发给引擎。';"
 new="  return 'Android 提示：pi-web-access 0.46.0 的 /websearch 会启动本地 curator 浏览器页面，'\r\n      'App 尚未提供自动打开入口；命令仍会转发给引擎，可能触发模型回复。'\r\n      '直接检索可让模型调用 web_search / fetch_content。';"
 assert text.count(old)==1;text=text.replace(old,new)
after=text.encode('utf8');p.write_bytes(after)
(OUT/Path(rel).name).write_bytes(after)
patch=''.join(difflib.unified_diff(before.decode('utf8').splitlines(keepends=True),after.decode('utf8').splitlines(keepends=True),fromfile='a/app/'+rel,tofile='b/app/'+rel))
(OUT/('local-command-'+phase+'.patch')).write_bytes(patch.encode('utf8'))
print(hashlib.sha256(after).hexdigest())
