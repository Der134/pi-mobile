import hashlib
import json
import re
from pathlib import Path

root = Path('F:/workspace/pi-mobile')
out = Path(__file__).parent
lead = out.parent
droot = Path('D:/PiAndroidDispatch/pi-1.5-final-20261106')
v2 = lead / 'ds1-ds3-review-v2-2026-11-06'
ds4 = lead / 'ds4-after-lead16-review-2026-11-06'
original = lead / 'direct-closeout-2026-11-06/DS-RETURN'
sources = {1: v2/'DS1-TASK.md', 2: original/'DS2.md', 3: v2/'DS3-R1-TASK.md',
           4: ds4/'DS4-R1.md', 5: v2/'DS5-TASK.md', 6: v2/'DS6-TASK.md'}
entry = root/'docs/pi-1.5-handoff/lead/disk-cleanup-2026-11-06/Use-ProjectTemp.cmd'
def text(path):
    return path.read_text(encoding='utf-8-sig').replace('\r\n','\n')
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
common = text(original/'COMMON.md')
common = common.replace('自己新建的系统 TEMP', '自己在 D:/PiAndroidTemp/workspaces 下新建的唯一任务目录')
common = common.replace('严格在自有系统TEMP内', '严格在 D:/PiAndroidTemp/workspaces 下本任务唯一目录或已登记的D:/PiAndroidTemp/temp自有临时项内')
common += '''
19. 按AGENTS §5.8执行D盘环境规则：每次新工具命令/新shell都通过本worker的D盘Run-DS入口（其调用官方Use-ProjectTemp.cmd）；TEMP/TMP/TMPDIR固定D:/PiAndroidTemp/temp，任务根固定在PI_ANDROID_WORKSPACE_ROOT=D:/PiAndroidTemp/workspaces下唯一目录。不改全局环境，不把TMPDIR误套到Android/WSL；Android仍用该独立App私有可写目录，WSL只给本轮自有Linux路径并记录映射。
20. 从历史脚本复跑时，先复制到本轮D盘工作区，逐项检查C盘Temp、旧已清理目录、自动覆盖TEMP/TMP、镜像路径和输出路径；只做必要路径/env适配、单列差异，保留安全门和原判据。历史C盘路径只作来源，不执行、不重建旧目录。每次运行记录argv/cwd/env、实际Python/Node临时目录及子进程落点。既有SDK/JDK/只读归档/证据/签名材料仍按原位置读取，不擅自移动。
21. 源码16及common中的检查数字仅是初始固定基线/历史结果。DS5经leader接收后产生的新冻结清单用于最终重跑和DS6阶段B，完整记录旧→新映射，禁止同assetVersion换运行字节；DS5只等待必要实现及宿主交付，不等待设备先全关闭。
22. cmd入口有自己的参数解释规则：含管道、百分号、重定向或复杂引号的命令不要直接拼成内联字符串穿过cmd；先写到本轮D盘自有脚本，再由Run-DS入口按脚本路径启动，或由已启动的脚本用subprocess参数列表启动子程序并继承/核验D盘环境。不要通过尝试不同引号改变业务参数或泄露环境内容。
'''
inputs = []
for worker, path in sources.items():
    body = text(path)
    # Remove duplicate inherited common blocks while preserving task-specific blocks.
    body = re.sub(r'## 共用执行规范（本提示词已完整包含）[\s\S]*?(?=\n## |\Z)', '', body)
    body = body.replace('自有系统 TEMP', '自有D盘任务目录').replace('自有系统TEMP', '自有D盘任务目录')
    body = body.replace('自己新建的系统 TEMP', 'D:/PiAndroidTemp/workspaces 下本轮唯一任务目录')
    body = body.replace('新建自有TEMP', '在D:/PiAndroidTemp/workspaces下新建本轮唯一任务目录')
    body = body.replace('新建自有TEMP', '新建自有D盘任务目录')
    body = body.replace('本目录DS3-R1-TASK.md', str(droot/'DS3.md').replace('\\','/'))
    body = body.replace('本目录DS3-R1-TASK.md', str(droot/'DS3.md').replace('\\','/'))
    body = body.replace('本目录 REVIEW.md', str(v2/'REVIEW.md').replace('\\','/'))
    body = body.replace('本目录的 `REVIEW.md`', str(v2/'REVIEW.md').replace('\\','/'))
    # Pin relocated relative evidence references to their actual original directories.
    for token in ['REVIEW.md','CORRECTIONS.json','SCHEMA-DECISION.md','REGISTRY-MAIN-RED.json',
                  'SOURCE-DETAILS.json','probe-registry-main.py']:
        origin = ds4 if worker == 4 else v2
        if token != 'REVIEW.md':
            origin = ds4
        body = re.sub(r'(?<![A-Za-z0-9_/\\.-])'+re.escape(token), str(origin/token).replace('\\','/'), body)
    body = body.replace('BUNDLE-V2/BUILD.json', str(lead/'direct-closeout-2026-11-06/BUNDLE-V2/BUILD.json').replace('\\','/'))
    body = body.replace('其他App和旧拒删TEMP不碰', '不写入或清理其他App数据，旧拒删TEMP不碰；必要前台切换按用户既有授权')
    if worker == 5:
        body = body.replace('先核F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds4-after-lead16-review-2026-11-06/SHA256.json，再读'+str(v2/'REVIEW.md').replace('\\','/'),
                            '先核F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds4-after-lead16-review-2026-11-06/SHA256.json，再读'+str(ds4/'REVIEW.md').replace('\\','/'))
    if worker == 1:
        body = body.replace('`HANDOFF-VERIFY.json`', '`F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds1-ds3-review-2026-11-06/HANDOFF-VERIFY.json`')
    if worker == 2:
        body = body.replace('**任务输出目录**：F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-after-lead16/', '**任务输出目录**：F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-after-lead16-R1/')
    if worker == 5:
        body = body.replace('F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/ds4-after-lead16-review-2026-11-06/DS4-R1.md', droot.as_posix()+'/DS4.md')
    if worker == 6:
        body = body.replace('等'+droot.as_posix()+'/DS3.md交付', '等按'+droot.as_posix()+'/DS3.md执行的worker交付修正版脚本')
    body = re.sub(r'(?<![A-Za-z0-9_/\\.-])corrected/', ds4.as_posix()+'/corrected/', body)
    body = body.replace('ds4-handoff-corrections.patch', ds4.as_posix()+'/ds4-handoff-corrections.patch')
    header = f'''# DS{worker} 最终派发版（2026-11-06，D盘执行）

**INFERENCE｜模型建议**：DeepSeek V4.1 Flash 1017，开启思考；有档位时用最高可用，实际不可见写UNKNOWN。DS6须具备真实图像查看能力。

## 先执行的路径与身份规则

本文件为DS{worker}当前完整执行提示词。D盘耐久派发目录：`{droot.as_posix()}`。每个新命令使用 `D:\\PiAndroidDispatch\\pi-1.5-final-20261106\\Run-DS{worker}.cmd <实际程序及参数>`；该入口调用AGENTS §5.8指定的 `{entry.as_posix()}`。每次新shell也通过入口启动，不能假定前一次设置会传给另一个工具进程。

首次用 `Run-DS{worker}.cmd python -X utf8 -B D:\\PiAndroidDispatch\\pi-1.5-final-20261106\\Verify-Environment.py` 核验当前及Python/Node/PowerShell子进程落点。之后在 `D:/PiAndroidTemp/workspaces/DS{worker}-<唯一nonce>` 创建隔离任务根，解包、构建镜像、专用模拟器数据、测试输出均在其下；TEMP/TMP/TMPDIR为 `D:/PiAndroidTemp/temp`。不要新建C盘临时工作树，不覆盖共享构建镜像。

F盘项目/只读固定输入/既有SDK和最终证据位置保留；它们不属于要迁移的临时工作目录。下文所有TEMP/系统临时/隔离镜像均按本节解释。根AGENTS固定F盘镜像规则在本轮隔离工作中按更新的§5.8落实为D盘任务镜像，签名材料只读原位置，不移动或清理。

本文件的本目录测试补丁与TEST-PATCH-VERIFY.json均指D盘派发目录；原审核证据见 `{v2.as_posix()}/REVIEW.md`，DS4证据见 `{ds4.as_posix()}/REVIEW.md`。重复叙述的旧目录仅作历史来源。执行中需复用旧脚本时，复制至自己的D盘任务根，去除C盘Temp及覆盖TEMP/TMP的旧赋值，保留原断言并归档精确差异。

## 当前增量与优先级

'''
    if worker == 2:
        header += f'''已收到 `{(root/'docs/pi-1.5-handoff/deepseek-workers/DS2-after-lead16').as_posix()}`。先核完整清单身份 `17540e3a4530288c8926324308091b0db18714f4419749905f30920a569357a1` 并回源；其自述关闭不等于leader已接受。
新输出DS2-after-lead16-R1唯一目录。下文原1/2/3/6只核来源与必要缺口，不重复已取得证据的整套调查；当前重点为专用模拟器实际pi主入口/RPC早退的原始日志及包选择范围，再完成固定本地faux下全部13工具、真实LSP/TS2322/defer/suppress和AST/WASM。不要把这项整体推给DS6；DS6只接最终冻结包的实体平板层。补12+2个实际分发语法wasm来源/版本/hash/许可证映射，lens范围归DS2，APK非lens总闭包交DS5。Windows1314仍保留，Linux/Android逻辑绿只在已测范围接收，不宣称Windows全支持。复跑REPLAY脚本时其旧TEMP/TMP赋值必须适配本节D盘统一值，其他合同不改。
Android隐藏old/staging保留及installedAt更新的原始回读不足，按本包DS2-RECEIPT.md补证或更正文案；不能拿Linux日志或文件修复成功推断Android隐藏目录/marker更新时间。历史报告仅追加勘误，不改封存。
许可映射按实际分发路径逐项核，不继承旧compileSetCount=0、inquire既linked又notLinked等中间字段。14个待回源语法应分清：pi-lens中10个来自tree-sitter-wasms，web-tree-sitter额外c/cpp两个，bash/yaml两个override；不能写成pi-lens12个再加override两个，避免漏c/cpp并重复算override。另有运行时3项及vendor cue独立来源，以原grammars.json路径/hash为准，详见本包勘误。

'''
    elif worker == 3:
        header += '''封存脚本基线固定为 F:/workspace/pi-mobile/docs/pi-1.5-handoff/lead/direct-closeout-2026-11-06/DS3/candidate-script-source.zip，SHA256=37aeed0d5450afa9d41016414a1586eb6eee902303083c464e884253391356fd；解到本轮D盘任务根，原文件不改。新补丁可对隔离基线作必要窄修正，旧C/D/E仍禁用于设备验收，待leader接收。

'''
    elif worker == 5:
        header += '''DS2新交付无产品补丁/无bundle增量的自述先回源核验，不能因此关闭13工具。DS2-R1继续专用模拟器证据；你可准备集成，但最终运行缺口不能被checksum通过代替。APK非lens分发成员的许可总闭包由你对最终包登记；不能把DS2的lens范围闭包扩成全APK通过。

'''
    elif worker == 4:
        header += f'''本任务仍为schemaDocuments完整消费者链，不重复已接收六包调查。所有更正文件均从 `{ds4.as_posix()}/corrected/` 读取，所有本复审probe和JSON均从 `{ds4.as_posix()}/` 读取，不从D盘新工作目录猜相对路径。DS2负责自身lens语法WASM来源缺口，非lens全APK闭包归DS5。

'''
    else:
        header += '''下文已知缺陷及门禁继续有效；D盘迁移不提升任何功能或设备验收状态。最终身份切换及依赖顺序以本提示词及最新DS5清单为准。

'''
    if worker == 6:
        header += 'DS2交接中的安装前grep pipocket全空仅是专用模拟器前置，不能移给平板；只核自己精确目标包及归属，不卸载/清理其他pipocket正式包来制造空态。DS2未完成RPC/13工具的模拟器实现由DS2-R1先补，你负责最终同包平板，证据范围见DS2-RECEIPT.md。\n\n'
    (out/f'DS{worker}.md').write_text(header+body+'\n\n'+common, encoding='utf-8')
    launcher = f'@echo off\r\nrem DS{worker}: every invocation enters project-scoped D-drive environment.\r\nif "%~1"=="" (\r\n  echo Usage: Run-DS{worker}.cmd program arguments\r\n  exit /b 2\r\n)\r\ncall "{entry}" %*\r\nexit /b %errorlevel%\r\n'
    (out/f'Run-DS{worker}.cmd').write_bytes(launcher.encode('ascii'))
    inputs.append({'worker':f'DS{worker}', 'source':str(path), 'sha256':sha(path)})
for filename in ['tests-host-fresh-budget.patch','tests-host-first-save-budget.patch','TEST-PATCH-VERIFY.json']:
    (out/filename).write_bytes((v2/filename).read_bytes())
(out/'INPUTS.json').write_text(json.dumps({'agentsSha256':sha(root/'AGENTS.md'), 'canonicalEntrySha256':sha(entry),
    'sources':inputs, 'dDelivery':str(droot)},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Generated six complete prompts and six D-entry launchers; no historical file rewritten.')
