import hashlib
import json
from pathlib import Path

out=Path(__file__).parent
prior=out.parent/'ds-r1-receipt-2026-11-06'
dest='D:/PiAndroidDispatch/pi-1.5-ds12-r2-review-20261106'
tasks={
1:'''输出DS1-after-lead16-R3唯一新交付，R2原封存只读。已接收清单绑定与八场景局部证据，不重跑原数字/缓存归因调查。入口仍未批准作DS5标准调度。
1. 先复现本包check-ownership.ps1与check-root-exit.ps1。根exit99仍Emit0的小门已由leader另存DS1-root-exit.patch/候选，Parser0及相同尾部99/null→6、0→0；你须check/apply到R2副本并用真实根进程非零/缺值验证，不能只靠事件成功。
2. 修Add-OwnedDescendants的首次所有权判断：必须核父PID当前CreationDate与登记同代，且子代时序可证；历史PID在字典中不等于当前父是同一个进程。复现旧父PID复用+无关新子进程，证明既不纳入owned也不对其kill；保留无关哨兵及PID重用反例。
3. 进程查询失败、根创建时间缺失、空/不完整观察与确实消失必须分开。Get-ProcRows不能吞错后当空进程表，获取身份失败不得cleanupVerified=true；失败要非零和明确证据，异常路径也收尾自身已启动进程，不能直接throw后遗留活根。
4. 补“短命中间父在轮询间隔内退出、子仍存活”的受控真实进程场景，证明终止自身子树或明确拒绝未受控的运行范围。优先评估Windows已有Job Object/等价生命周期控制，不加第三方依赖；若需挂起或握手直到进程纳管，保持最小实现。不能只加快轮询就宣称所有后代受控，也不要求对任意恶意逃逸程序无限保证。
5. 根/后代身份和清理不明时不得调用范围不明的taskkill /T；PID检查与实际终止之间的竞态应有明确控制。仅处理自己创建、同代可证的进程；保护自己、祖先和无关进程。
6. 旧八场景原结果保留，新加root非零、查询失败/身份缺失、父PID复用、短父/叶子存活、cleanup失败出口7；断言确切原因和进程状态，不能任意异常算绿。+8秒写入观察要归档被观察文件/前后哈希与采样时刻，而非仅stdout自述。原120秒门、真实资产单例与后续新进程受害者保持，整套/单例分列。
7. 小文案更正：矩阵受害者原machine为67ms，173ms另一次真实资产受害者；七个启动场景cleanup真，空名未启动为null，八场景不等于出口5/7均覆盖。R2清单绑定已正确，不重复制造中间封存；最终写完后重新绑定最终清单。
8. 交仅测试工具窄补丁、后像、完整argv/原始进程/门检查与DS5使用范围；不要因需要新一轮改动而只回调查建议，也不要改共享App/设备/原封存。''',
2:'''输出DS2-after-lead16-R3唯一新交付。当前根因、直接CLI能力、夹具归档和文本收集已局部接收；实际pi-lens调用仍未修。
1. 你已获在自己D盘副本修复本任务产品路径的授权，无需再为是否能改隔离代码请求确认。先读本包REVIEW.md及R2原始证据；不是要求重复给两条建议。优先验证既有PIPOCKET_LENS_TOOLS_DIR受管路径是否真被SgRunner消费；若现有链能用，做最小安装/路径接入；若不读取，做仅Android范围的绝对路径窄适配，沿用现有tools目录和安装链，不新增通用配置UI、全局env、依赖或旁路引擎。
2. 必须从实际pi主入口→lens工具层复现bare名红例，修后同schema/data下ast_grep_search、replace预览不写、真实apply/回读/恢复、outline有实际预期结构输出都绿。直接shell命令成功不能代替工具绿，outline空数组不能冒称已过；不存在/不可执行/不信任项目范围保留原安全负例。
3. 先在自己App workspace根内创建合法项目并用应用内选择器或/cd进入，回读真实cwdOverride/会话cwd和持久状态；在该cwd布置run-id/nonce/sample再加载原未预激活夹具。目录不存在拒绝和run-id缺失exit3是测试前置问题，不拿作产品故障或成功证明；不绕过WorkspaceManager/EngineService/SessionManager链。
4. 运行完整13工具，等待word index及review graph实际终态，原definition请求与documentSymbol fallback分列。定位运行中激活后loop未恢复：原未预激活夹具、diag帧、实际请求/响应/agent事件关联，保持绑定门；不能用session_start预激活关闭。异常/中止也要finally恢复样本并有restored、fixture_final及settled或相应明确终态。
5. 默认堆606MB OOM仍开放。基于真实六包冷启/加载与进程内存证据实施必要的App局部策略，限定引擎子进程及所有实际CLI/RPC通道；不做全局NODE_OPTIONS，不直接把R2内存分档建议视为获批规格。1536MB+4GB只作诊断条件，资源不足应有准确结果，不以降功能/隐藏OOM称可用。向DS5/DS6交测量与实际代码，不只方案。
6. leader决定：将已按实际分发路径核实的grammar NOTICE加入对应候选分发，交DS5最终核验/统一版本。不新增运行依赖；每个wasm hash→实际来源/版本/许可文本/notice位置明确，区分tree-sitter-wasms构建条目与bash/yaml override，17/18不能凭未使用lock条目凑数。全APK非lens仍归DS5。没有最终包NOTICE就不称打包闭合。
7. 隔离改动形成App/扩展源码、生成运行包、NOTICE资产的分开窄补丁与后像。DS5负责最终assetVersion>16，不是阻止你构造和验证候选的理由；你不自行同号替换共享资产、不正式装机。若改pi bundle相关模块列清官方重建输入；若仅独立lens资产单列版本/manifest/hash。
8. 探针把外层ADB退出码与实际二进制子码分开，禁止管道吞错。R2 red_search报错却打印exit0须标采集限制，原raw保留，补原始argv/子码/文件前后hash。所有最终夹具耐久归档，完整工具/工作区/激活/恢复和资源结果按行报告。
9. 专用模拟器由你独占，实体平板/手机只交DS6。只能取必要官方来源；不读真实凭证、不调用付费模型、不操作用户文件。若遇实质环境阻塞，保留具体错误并完成其余独立实现，不再仅封存调查就声称实现完成。''',
5:'''继续DS5自己的唯一新交付，不把DS1 R2的八类出口/封存通过当标准入口接收。
1. DS1仍有父PID误归属、空进程视图假清理及根exit非零仍成功；根exit小门候选已另存，但标准调度等DS1-R3完整修复与leader接收。原整套/单例和120门不混。
2. DS2 R2根因和直接CLI搜索/修改/恢复接收为局部证据，没有产品修复补丁；绝对路径工具发现、合法工作区/13工具、动态激活/恢复、默认内存交DS2-R3实现。不要把只有建议当已合入，也不要自行绕开实际工具层。
3. leader已选择候选grammar NOTICE补齐；DS2构造按分发路径映射和候选增量，你核最终包NOTICE及全APK其他成员闭包。新增运行字节或资产由你统一高于16的新assetVersion，记录source/runtime/manifest所有前后hash，不同号换字节。
4. 可继续已接收的DS4运行字节隔离集成和构建准备；DS3/DS4已有补证任务按其最新leader接收状态处理，本轮未收到其新结果就不提升。正式冻结等必要实现/宿主接收，设备后补，保留原SDK/类型/协议边界及恢复配对门。
5. 你原完整App/host/runtime/真实bundle、双闭包、签名/ABI/失败交换与同签名高code/asset恢复包要求全部有效。候选/恢复方案经leader接收前不授权正式覆盖；最终身份交DS6逐项实测。''',
6:'''继续你自己的平板采集准备，当前阶段B仍等最终冻结包和合格脚本。
1. DS1 R2入口未获标准调度接收；DS2 R2只是直接CLI证据和根因，不能给实体设备13工具盖章。等DS2-R3真正产品候选及DS5统一新冻结，按实际source/APK/assets/签名/ABI/脚本身份切换。
2. 阶段A可按原安全门做采集/本地身份往返；实际进入合法项目工作区后核当前cwd/nonce，拒绝目录不存在/绑定缺失，不向模型误发本地命令。仅你可操作实体设备，不触正式用户数据。
3. 最终验证AST工具而非仅裸二进制、完整13工具/LSP和索引graph、运行中惰性激活/中止恢复、默认内存与六包冷启；1536MB模拟器条件不当手机规格。所有样本恢复hash、终态及实际页面分别绑定同包。
4. 原DS3新C/D/E尚需合格版本接收，旧代晚帧/图片取消/生命周期/真实status.json及512K开销按原门保留。DS3/4本轮未报新结果不提升状态。
5. 当前仅平板条件，手机UNKNOWN；debug不代表正式覆盖/恢复。每次点按前新dump/精确前台/真实截图尺寸及目视等门不变；最终正式覆盖仍等待leader接受实际恢复配对和范围。'''
}
sources=[]
for i,task in tasks.items():
    path=prior/f'DS{i}.md'
    body=path.read_text(encoding='utf-8').replace('D:/PiAndroidDispatch/pi-1.5-r1-review-20261106',dest).replace('D:\\PiAndroidDispatch\\pi-1.5-r1-review-20261106',dest.replace('/','\\'))
    head=f'''# DS{i}：DS1/DS2 R2复审后的完整续做提示词（2026-11-06）

本节是最新任务与接收决定，覆盖下文已完成范围和旧阶段判断；继承任务中的其余硬门继续有效。原封存只读，不自批、不另派worker。建议DeepSeek V4.1 Flash 1017，思考开启，有档位时最高可用，实际不可见记UNKNOWN；DS6须能看真实截图。

本次审核见本包REVIEW.md与INPUT-VERIFY.json。每条实际命令经 `{dest}/Run-DS{i}.cmd`，内部调用AGENTS §5.8指定Use-ProjectTemp.cmd。先用本包Verify-Environment.py核当前及子进程落点。TEMP/TMP/TMPDIR=D:/PiAndroidTemp/temp，隔离任务根=D:/PiAndroidTemp/workspaces/DS{i}-<唯一nonce>；F盘输入/历史证据只读，最终交付归F盘各worker新handoff。复杂命令写D盘自有脚本再经入口启动，原命令/期望值不得随路径迁移改变。

## 当前步骤与验收

{task}

## 继承的完整任务和共用规范（当前接收状态以首部为准）

'''
    (out/f'DS{i}.md').write_text(head+body,encoding='utf-8')
    (out/f'Run-DS{i}.cmd').write_bytes((prior/f'Run-DS{i}.cmd').read_bytes())
    sources.append({'worker':i,'path':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
(out/'Verify-Environment.py').write_bytes((prior/'Verify-Environment.py').read_bytes())
for name in ['tests-host-fresh-budget.patch','tests-host-first-save-budget.patch','TEST-PATCH-VERIFY.json']:
    (out/name).write_bytes((prior/name).read_bytes())
(out/'PROMPT-SOURCES.json').write_text(json.dumps(sources,indent=2)+'\n',encoding='utf-8')
print('Four complete follow-up prompts generated; DS3/DS4 tasks not reissued.')
