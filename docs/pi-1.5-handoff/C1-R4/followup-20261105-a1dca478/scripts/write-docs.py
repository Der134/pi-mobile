from init import *
def doc(name,text):(out/name).write_text(text.strip()+'\n',encoding='utf8')
doc('REPORT.md','''# C1-R4 续做核验与本地补证

**FACT**：接手时已有C1-R4完整交付和TODO登记。先核验C1-R3当前736项、C1-R4原482项，全部逐字节匹配；leader已记录的17条历史前缀与4条invalid.tags修正作为当前输入，没有判为产品漂移。原R4完成了原52行中的37行本地关闭条件；本续做保留134编号、119本地/12部分/3未知及原owner，剩余15行。没有覆盖已有R4报告、清单、原日志或并发成果。依据：MANIFEST-CHECK.json、INPUTS.json、COVERAGE-ROWS.json、INCREMENT-52.json。

**FACT**：本次新增6次真实pi-messages本地HTTP400请求（3独立Node进程，各1KiB预热+16MiB响应），没有厂商/计费发送。保留完整diagnostics时，heapUsed+external增量17,323,448 bytes；仅保留有界details时544,552 bytes；不保留结果时527,096 bytes。随后丢弃引用、8轮GC，结果/诊断/error/details的WeakRef全部不可达，增量约528KB。依据：lifetime-{whole,details,none}/result.json、transport.json、logs。响应由实际本机HTTP服务逐块发送，调用真实候选stream，未自行重写分类器。

**FACT**：这项补证区分了截短详情、完整诊断的主动保留和最终释放；它没有把完整diagnostics改成有界对象。固定实现会将完整error.message/stack交给调用者；ai-016继续部分状态。**UNKNOWN**：若要求完整诊断具备预算，仍需明确预算、堆栈/错误展示契约及对应上游处置。本次不擅自截掉这些数据，也不以单机采样宣称全局内存界限。

**FACT**：另实际执行9个官方已知失败输入：3个自定义meta-schema vocabulary/format策略、2个跨draft引用、4个可选content断言。逐项保存原schema、data、官方expected、真实actual及errors；没有将反向预期算作规范通过。固定README明确说明2222/2223 core通过，以及不支持vocabulary切换、content断言。schema-001继续部分状态，保留原关闭判据；没有开展文档解析器或增加这些特性。依据：schema-boundaries/result.json、固定commit f9a26365568127461c47a07a37dcb42c140a3ac5的packages/schema/README.md:7、178-186及conformance.test.ts。

**FACT**：对现有真实引擎导出的原HTML新增一次CJK视口核验。专用Chrome CDP截取1400×1000，中文strong和em位于y493，computed weight700/italic，截图已目视看到实际文本；网络记录只有本地file。原1000条目DOM/系统消息/reload证据沿用已验证R4，不机械重做。前两次CLI截图夹具的不充分/失败证据保留，详见FAILURES.md、html-viewport-v3/。这不是Flutter页面或设备验收。

**FACT**：发现现有REPRO示例指向工作区外的F:/codex输出目录。已提供仅替换该路径的可应用补丁，隔离副本check/apply均0，字节验证一致；本目录REPRO使用当前F:/workspace交付路径。未判定旧外部路径是否存在，未读取它或覆盖原交付。该补丁为重跑说明，不是App/引擎产品修复。SDK README继续选leader652字节最小补丁，和原大补丁二选一。依据：PATCHES.json、logs/repro-path-v2-*。

**FACT**：全新系统临时副本逐步check/apply七阶段，每阶段复读manifest13/1.5.0及资产完整hash；七文件匹配，App284文件和引擎6418文件全部匹配R3。主归并器仍为24e216cdbf946eb60dde15bee7b5f6f55444710919107d5243e5d21c89d33391。纯API补证只用W3内置依赖，W1扩展集成证据沿用原R4；不重复整套框架调用。无App/引擎产品修改，复用R3实际零问题analyze与63/63，本次新增Dart检查0，未冒充本轮执行。依据：BASELINE-CHAIN.json、SEVEN-FILES.json、SOURCE-DEPENDENCY-VERIFY.json、FINAL-SOURCE.json、FINAL-ENGINE.json。

**FACT**：当前C3 final-ui归档的七个C1文件再次匹配。C3状态/startup、C2替换资产保持独立组合，原R4文本相容检查不是最终运行通过；本次没有App UID、APK、物理设备或新外部OAuth证据。C3接口和完整绑定见C3-INTERFACE.md、C3-BINDING.json。设备排程仍由C3→C2→C4。

**UNKNOWN**：剩余15行逐条在OPEN-ITEMS.json：C3最终组合/渲染/Android进程；真实ARM32/macOS；外部OAuth完整授权材料；C4编辑器/页面消费；完整诊断预算契约；schema9个已知差异；无可靠基准的schema-007。每项保留具体入口/缺失材料/负责方，没有删除目标或改成不适用。原52行已有实际执行或明确依赖；本续做新增证据仅覆盖上列边界，旧调用新计数为0。

**FACT**：所有新材料单列本续做目录；原R4 Windows清理被拒目录及C1/C1-R2/C3旧拒绝目录未读取/重试/改名。只在本次新临时根工作，未改共享App、桌面.pi或feature-book；未做设备/外部OAuth，不提交git。收尾双仓/input比较及本次清理见END-STATE.json、CLEANUP.json。现有规则足够，复盘不新增永久规则。
''')
doc('C3-INTERFACE.md','''# C1-R4 续做 → C3

**FACT**：产品、测试与资产没有新增差异。七阶段与patch完整hash见BASELINE-CHAIN.json，七文件见SEVEN-FILES.json；归并器24e216cdbf946eb60dde15bee7b5f6f55444710919107d5243e5d21c89d33391，W3 pi.tgz65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c，manifest13/1.5.0。

**FACT**：C3-BINDING.json再次从较新final-ui/candidate-source.zip读取七文件并核对，均匹配。不得重复叠C1或覆盖回旧候选。C3额外UI代码、状态/startup和C2替换资产仍独立；文本相容检查复用../evidence/COMBINATIONS.json，主63文件不含这些组合。

**FACT**：可直接执行的faux/SSE夹具继续使用../../C1-R3/c3/及../../C1-R3/C3-INTERFACE.md的命令和预期画面；本轮未改夹具。pending关联、每id一次完成、stop/restart、旧代末帧隔离、partial图文、500KiB/abort/断流后新请求、6MiB/回显/放大仍由C3/W6完成；接口文字不关闭设备UNKNOWN。

**UNKNOWN**：最终组合运行须绑定实际源码、依赖、资产、APK和截图；C4负责生成schema在实际编辑器/页面上的字段、容器和ref提示。当前宿主HTTP/HTML补证不替代这些验收。未操作设备或授权账户，队列C3→C2→C4，正式覆盖恢复归W6-A。
''')
doc('REPRO.md','''# 本续做独立重跑

**FACT**：原完整R4的可执行入口为F:/workspace/pi-mobile/docs/pi-1.5-handoff/C1-R4/scripts/rerun.py；原说明路径修正补丁见patches/C1-R4-repro-path.patch。只有要重跑完整52行时才用它，不以重复旧套件增加覆盖。

本续做单独重跑：

```powershell
$packet = Split-Path -Parent $PSCommandPath # 在交付目录外运行时，将此值设为本续做目录的绝对路径
$newRoot = Join-Path ([IO.Path]::GetTempPath()) ('pipocket-c1-r4-followup-replay-' + [guid]::NewGuid().ToString('N'))
python -X utf8 "$packet/scripts/replay.py" $newRoot
```

**FACT**：replay.py拒绝已有临时目录，校验本续做清单，调用已归档init.py核对当前R3/R4已列输入，解包固定官方/W3归档，重建七阶段并核对13/1.5.0/七文件；建立独立home/agent/cwd/tmp，设置W4_ROOT/W4_CLI/W4_NODE，只用假凭证。仅执行3个HTTP生命周期进程、9个已知schema输入及1个HTML视口；不自动运行历史失败脚本、不重跑App套件。每个命令保存cwd/退出码和stdout/stderr，失败立即停止。

**FACT**：输入与源码来自当前工作区的只读交付归档，不依赖任何旧临时目录；模块依赖在固定W3归档内部。Node24.21.0/Windows x64条件见PREFLIGHT.json；Chrome来自已验证安装路径，专用profile建在新根。不同平台/浏览器/GC的结果须重新观察，不能把本机预算当全局保证。运行者归档并校验后仅清理自己新根；旧审批拒绝目录不可重试。
''')
doc('FAILURES.md','''# 本续做失败与复盘

**FACT**：最初source读取脚本命名inspect.py，遮蔽Python标准模块，导入发生AttributeError；该阶段尚无模型/引擎调用。原stdout/stderr及元数据在logs/import-v1.*；重命名为read-sources.py后修复。元数据初版cwd误记为临时根，已留原件并按工具执行环境更正为F:/workspace/pi-mobile。

**FACT**：HTML第一次DOM报告目标在视口内，但CLI截图未显示目标，不能判视觉通过。第二次尝试定位内部滚动容器后目标仍在视口外，Python断言失败，Chrome自身退出0不代表夹具成功。原HTML/DOM/PNG/命令保留。最终用专用Chrome CDP对原始HTML滚动、两帧后捕获视口，实际截图与rect一致且已目视。

**FACT**：交付准备脚本初版遗漏pathlib.Path引用，产物生成中途NameError；已保留原版脚本，v2修正后完整运行。它不涉及App或引擎实现。

**INFERENCE**：显式区分进程退出、DOM断言与实际截图，可以避免把夹具成功当作页面成功；若截图与DOM不一致，应以截图重新调查。现有AGENTS回源/截图/真实执行规则已覆盖这些教训，不新增永久规则。
''')
# Preserve corrected metadata, do not silently rewrite the first record.
p=out/'logs/import-v1.json';shutil.copyfile(p,out/'logs/import-v1.original.json');j=json.loads(p.read_text(encoding='utf-8-sig'));j.update(cwd=str(shared),correction='actual functions.exec working directory was workspace root; original metadata retained');save('logs/import-v1.json',j)
save('VISUAL-REVIEW.json',{'classification':'FACT','image':'html-viewport-v3/session.png','dimensions':[1400,1000],'visibleText':'初始这是测试。后面和斜体。后面','strongAndEmAtY':493,'readBy':'assistant view_image after capture','v1VisualPass':False,'v2HarnessPass':False,'v3VisualPass':True})
print('documents written; pending archive and owned-root cleanup')
