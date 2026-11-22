# 本轮失败及复盘

**FACT**：Windows官方benchmark完整入口退出1，最后size阶段因固定URL.pathname产生`/C:/...`路径而不能解析；前段conformance另受Windows分隔符分类/format传参影响。原命令、错误、结果和资源采样全部保留，改用同一原样源码在真实Linux适用平台跑官方入口，未暗改比较器。来源：benchmark-platform/原始日志与BENCHMARK.md。首次npm --prefix未正确选择workspace，原失败亦保留；随后实际cwd的固定锁安装成功。

**FACT**：C1首次资产汇总只打印“23项匹配”，未同时检查总项数25，前述口头汇报因此不完整。较新C3绑定校验在全资产严格匹配断言处退出非零；回源发现2项JSON在前代C3就已是CRLF，与C1的LF字节不同。原记录仍含false，未改成true；补充完整25项C1/前代C3/较新C3三方哈希及仅CRLF→LF解释。来源：PRIOR-C3-SEVEN-ASSET-VERIFY.json、evidence/C3-latest-binding-first.log、C3-R4-LATEST-BINDING.json。两代C3源和APK身份各自保留，不伪称字节相同。

**FACT**：准备消费者源时，首个PowerShell命令用了其不支持的花括号路径写法，解析阶段失败、Python提取未运行；随后按`rg -g`执行。另一次functions编排少括号和一次apply_patch同路径delete/add在工具解析/校验时拒绝，随后用有效语法与Update完成；没有触发产品、账户或设备操作。

**INFERENCE**：可复用教训是同时记录总数、匹配数及完整差异，并将官方脚本平台问题、规范差异与产品失败分开。现有AGENTS回源、逐字节核验、范围及失败保留规则已足够；不增加永久规则。依据为上述真实失败及修正；若后续出现未覆盖的重复根因再按原生命周期处理。
