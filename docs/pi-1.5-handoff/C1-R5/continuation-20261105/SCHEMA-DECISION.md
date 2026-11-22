# schema-001：供leader直接判断的固定范围

**FACT**：本文件复用已交付的[SCHEMA001-SCOPE](../schema001/SCHEMA001-SCOPE.md)、[9个原始反例](../schema001/KNOWN-DIFFERENCES.json)及其固定源码/消费者材料，不新增执行。schema-001仍为FACT_PARTIAL、owner=C1；全表134行121／11／2保持。leader接收ai-016/schema-007不包含schema-001范围接受。来源：lead/C1-R5-review/REVIEW.md、REMAINING-13.json。

## 判断对象

**FACT**：固定对象是`@earendil-works/pi-schema@1.5.0`，官方提交`f9a26365568127461c47a07a37dcb42c140a3ac5`；W3 pi.tgz SHA为`65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c`，assetVersion13/pi1.5.0。固定README:7–8写core2222/2223，:178–186声明关键词范围及不支持vocabulary切换/content断言/2019-09递归引用；draft及formats是编译选项，单次编译按一个draft解释。来源：../schema001/SCAN.json、sources/official/packages/schema/README.md、src/types.ts:14–30、src/resolver.ts:36。

**FACT**：保留的9项实际差异中，2项是规范expected=true而actual=false（误拒），7项是expected=false而actual=true（漏拒）。这只是固定输入的真实结果；没有将预期失败倒算通过，也没有改写规范expected。本轮运行次数0；8426条旧断言、官方benchmark4204/4213均不等于规范零差异。来源：../schema001/KNOWN-DIFFERENCES.json的results[0..8]；完整前提与remote schema仍保存在原材料。

| 反例（原results序号从0起） | 实际schema/输入要点 | FACT：expected→actual | INFERENCE：若真实消费者依赖该语义，可能后果 |
|---|---|---|---|
| 0，跨draft | 2020-12根ref到2019-09 ignore-prefixItems；[1,2,3] | true→false | 误拒有效数组；同一draft输入不自动触发此反例 |
| 1，format策略 | 自定义meta-schema format-assertion:false；ipv4="not-an-ipv4" | false→true | 按该官方套件目标应拒而未拒；不能仅按“false”字样改expected。真实宿主另显式传formats，需看对应实际选项 |
| 2，format策略 | 自定义meta-schema format-assertion:true；相同无效ipv4 | false→true | meta-schema未自动启用断言导致漏拒；与编译选项formats是不同机制 |
| 3，vocabulary | meta-schema关闭validation vocabulary；numberProperty=1，minimum10 | true→false | 仍执行minimum而误拒；需实际使用自定义meta-schema才构成对应产品影响 |
| 4，可选content | contentMediaType=application/json；字符串`{:}` | false→true | 若依赖内容JSON语法断言，会漏拒；本轮不添加解析器 |
| 5，可选content | contentEncoding=base64；`eyJmb28iOi%iYmFyIn0K` | false→true | 若依赖编码有效性，会漏拒 |
| 6，可选content | base64+application/json；`ezp9Cg==`解码为无效JSON | false→true | 字符串通过不代表解码内容正确，会漏拒 |
| 7，可选content | 相同schema；`{}`是JSON文本但非有效base64 | false→true | 若依赖编码断言，会漏拒 |
| 8，跨draft | draft7根ref到2019-09 dependentRequired；foo存在、缺bar | false→true | 未采用被引用draft语义而漏拒 |

**FACT**：表中schema、data、errors及官方用例名的完整原件不复制改写，直接引用../schema001/KNOWN-DIFFERENCES.json；固定官方test/conformance.test.ts:9–22明列这9项。支持限制本来就在固定上游1.5.0中，不能默认改称本次移动迁移新增缺陷。

## 真实消费者与影响边界

| 消费面 | FACT：真实路径（均在原SCHEMA001-SCOPE回源） | INFERENCE／UNKNOWN：范围接受时必须保留的影响 |
|---|---|---|
| 实际agent工具参数 | agent-loop.ts:737→pi-ai/utils/validation.ts:15，compile带formats、coerce:true、unresolvedRefs:"reject" | formats策略不能直接套用“未传formats”反例；外部MCP/扩展动态schema仍可能依赖content/vocabulary/跨draft。UNKNOWN：具体运行schema及其调用结果 |
| pi-web-access、ask-user-question、todo、lens | TypeBox构造并注册的工具参数进入宿主校验；web内部另有Value.Check，lens规则/配置schema另有消费者 | 固定源码不是完整动态输入集；两个draft文件并存不等于已使用跨draft引用。UNKNOWN：最终C2资产及远端输入是否含对应语义 |
| pi-subagents0.84.0 | extension/schemas.js:37–46接收任意object-root outputSchema；structured-output.js:143–151嵌入工具参数，:157–164/:381–391另用TypeBox Compile | 有实际任意schema入口，不能说“从不使用这些关键词”；宿主与后续TypeBox结果必须分开。UNKNOWN：实际传入outputSchema |
| powerline0.22.0 | 固定源码已读footer/命令注册，未找到pi-schema直接入口 | 未找到不能说永远不使用；当前没有此包触发9反例的实际证据 |
| models.json及App配置页 | 引擎model-config.ts:5,134,193走TypeBox Compile/Check；App SettingsManager写Base URL，供应商表单写key/env/baseUrl | 这不是pi-schema直接compile消费；9差异不自动等于App配置页缺陷。098/115真实字段/提示另归C4，不能相互代替 |

**FACT**：六包904个文本文件的既有哈希核验及静态范围已在../schema001/SIX-INPUT-CHECK.json、SIX-KEYWORD-AUDIT.json；未出现关键词不证明动态对象永远不包含它。原App源绑定是C3-R3，当前C3-R4新源/主包身份已有R5绑定；运行消费者和设备证据仍须按各owner最新组合回交，不能由静态表升级。

## 保持固定1.5.0或要求修复的代价

| 处理 | FACT：已有材料／当前操作 | INFERENCE：结果与必要代价 | UNKNOWN：不能预先保证的项 |
|---|---|---|---|
| 保持上游1.5.0 | 本轮不改源、不加库、不换pi.tgz/manifest，不重建 | 9差异继续存在；本次迁移的支持声明须精确限定，保留外部任意schema风险及既有误拒/漏拒清单。接受记录可作为schema-001范围审议依据 | 接受者、日期和明确目标范围尚缺；没有记录前保持部分 |
| 要求修复指定反例 | 先指定表中编号及实际消费者/期望；原输入保留红例 | 选择确切上游修复版本/commit，更新相关锁及W3运行依赖闭包；若自持补丁须单独身份和来源，不能暗改同名固定资产 | 新版本号、补丁内容、新依赖/许可/体积、对其他schema的兼容影响尚无实际补丁，均未知 |
| 替换运行资产 | 原pi.tgz/manifest和源/依赖SHA保留为恢复输入 | 重打并更新资产身份、哈希和来源，复核W4/C1/C2/C3补丁组合；最终冻结源上执行受影响专项/analyze/完整逻辑及对应设备消费验证 | 新assetVersion/APK版本、构建字节增量、设备性能不能在补丁前编造；本轮不分配这些值 |
| 恢复 | W6-A仍负责正式候选→恢复包和数据 | 验证同签名更高versionCode及更高assetVersion的恢复APK，旧资产/会话/配置兼容；只保留旧tar不等于设备可恢复 | 可恢复设备证据、配置迁移和最终分发依赖审核尚缺；不宣称已有可回滚能力 |

**INFERENCE（建议供判断）**：若本次目标是迁移固定1.5.0已声明的能力，可考虑接受其有限支持，并明确保留上述9差异和动态schema风险；若目标包含这些反例的完整语义，则保留部分并指定需修编号/消费者后走上游处置。依据是固定声明、9个真实结果及真实消费者；更宽的产品承诺或实际受支持输入的反例可推翻前一建议。本文件不替leader或用户作范围决定，也不为清空计数新增content解析或全规范实现。

## 可回填的判断记录

**UNKNOWN**：当前未取得范围接受或要求修复的明确记录。关闭材料须同时写明：判断人、日期、迁移目标、选择保持1.5.0的精确支持范围（并确认9差异仍在），或指定反例编号/消费者/所需期望与上游版本策略；附可回源消息或决策文档路径。单独写“已看过”“建议接受”或接收本说明不足以改变状态。

**FACT**：本文件只整理原材料，9例新执行0、GC0、benchmark0、产品/资产修改0；完整诊断预算与schema-001无合并关系，原134行不增删。来源：本轮操作记录及BASELINE-CHECK.json。
