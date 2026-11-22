# C2-R4 leader复核（2026-11-05）

**INFERENCE（接收范围）**：接收continue-20261105的宿主补证、resume-20261105的候选构建与有限模拟器材料；C2继续开放。依据是下列清单、原始调用、ELF及文本补证。实际Android诊断、树解析、部署生命周期和完整矩阵仍可产生反例；本轮不据宿主通过或CLI存在签设备验收。

## 本轮回源结果

**FACT**：最新55项及resume的1,633项全部逐项匹配，见input-summary.json、continue-verification.json、resume-verification.json。9项宿主检查在复制的真实原始结果上独立重算为true；记录于host-evidence-recheck/与host-evidence-command.json。这是重新断言已有实际输出，本leader没有重新发起一轮lens宿主调用。

**FACT**：动态标记扩展先观察真实TS2322且文件确认数大于0，再从该结果生成诊断身份并执行defer/suppress；实际事件记录前者不改文件、后者插入规则，最后回读样本与原文本一致。原静态host-mark-input不是该动态调用顺序，报告已正确声明；没有把外层faux脚本当真实工具结果。

**FACT**：两份ast-grep构建产物各54,480,872字节，SHA256均0343c679206edbd146c12dba75528b11cb5d4fd3177db3aa58f60fa308b43866；APK实际native产物为ea4964fa237d3048fc8797c39d531de927ed4098ebb1d3a9f4183aac62235def。三个文件均为64位AArch64 ELF。依据：cli-verification.json。没有在本轮新环境重新执行这些Android二进制。

## 当前环境补证

**FACT**：leader原生执行入口与Desktop Commander在线设备Deviousness都能通过同一SDK的devices查询列出手机3B1647011PA00000；本轮未列出平板。两入口的accel-check均返回0、WHPX可用。依据：environment.json、adb-devices.stdout、emulator-accel.stdout、desktop-environment.json。没有重启/停止ADB、启动模拟器、安装或操作手机。

**INFERENCE**：当前存在可继续环境预检的授权入口；原worker所在环境失败不能扩大成全机无ADB或无加速。此结论只针对本轮检查时刻；设备断开或实际模拟器启动失败可推翻可用性判断。Desktop Commander显示在线本身没有被当成ADB证据，本轮实际在该入口执行了相同查询。加速检查通过不等于模拟器完整启动通过。

## 语法及初始化边界

**FACT**：Android夹具外层仅有fixed-npm.tgz及faux脚本，部署脚本会继续解包内层npm。内层固定归档SHA为44fdbe6273625af9f9a1abb1d112784686ba9fe1cf4aa0c14c2b09683ebf5dc5，包含18个WASM条目，其中有web-tree-sitter/tree-sitter.wasm和pi-lens/grammars/tree-sitter-typescript.wasm。依据：grammar-inventory.json及归档解包逻辑。不能根据外层看不到.wasm、或只看web-tree-sitter/grammars推断语法缺失。

**FACT**：固定lens源码的初始化过程分别加载模块、解析运行时WASM并调用Parser.init；它能在这些阶段返回false并在工具层给出统一初始化失败文本。源码参考为lens-index.reference.js:62217起；原Android工具结果没有完整定位到其中哪一分支。

**UNKNOWN**：真实设备上这些文件是否存在、实际解析路径、模块求值、WASM初始化或语法加载具体哪个阶段失败。需要在隔离Android环境记录resolved路径、文件哈希/权限、原始error与stack，再经真实lens工具验证；不能因包内有语法或Windows可解析而关闭Android。

## 已补齐的许可材料

**FACT**：从确切原始.crate中回读package元数据和.cargo_vcs_info，取得15个缺常见许可证文件的第三方crate的固定提交；按这些提交的官方仓库下载15份上游许可证文本候选，均保存原文、URL、SHA和crate SHA。crokey-proc_macros缺repository字段，通过同版本crokey归档且同VCS提交补出来源，不按名称猜仓库。依据：missing-crate-sources.json、fetch-notices.py、upstream-notices.json与upstream-notices/。

**FACT**：另7个已编译workspace包在固定ast-grep源码归档中声明MIT，已逐一映射其Cargo.toml与同归档根LICENSE，根文本与worker此前保存的ast-grep-LICENSE逐字节相同；见workspace-license-mapping.json。没有伪造许可证文本或仅拿SPDX名称当原文。

**UNKNOWN**：217个Compiling包包含宿主/build依赖；最终链接与实际分发哪些组件、上游根文本对特定子目录的适用性、第三方版权/notice及LSP bundle/Node/WASM语法的完整要求仍须对实际产物核对。本轮取回文本候选不等于确认分发闭包或提供法律结论。

## 直接修正和下一步

**FACT**：根REPORT/README此前首先展示“尚无Android产物”的首次阶段，易忽略后续已成功构建。已明确标为历史并指向resume与最新continue报告；continue报告补入本轮环境和许可文本索引，原报告及清单保存在before/，只更新相应清单条目。见document-fixes.json；产品、固定包和执行脚本均未改。

**UNKNOWN**：自动部署/升级/损坏恢复、Android lens真实诊断及defer/suppress、13工具矩阵、错误ABI/权限/服务缺失、资源测量、C3组合和两设备仍需实际运行。C2-CONTINUE.md给出完整步骤与验证条件。C3仍在修取消，设备按C3→C2→C4串行交接；不因leader查询到了手机就越过交接去操作。

## 收尾与复盘

**FACT**：本轮只创建归档证据文件，没有创建独立临时测试根；未触碰之前审批拒绝的目录。worker本轮cleanup目标的只读回查、共享App状态及最终交付哈希见FINAL-CHECKS.json。此前虚拟命名空间中的AVD临时位置仍缺跨命名空间清理证据，不据当前stat失败宣称已清理。

**INFERENCE（可复用教训）**：阶段入口标明历史，嵌套归档查到内层，执行环境以实际命令判断，许可证文件缺失与分发闭包分开核实。现有AGENTS的回源与事实分类规则已足够，本轮不新增永久规则。
