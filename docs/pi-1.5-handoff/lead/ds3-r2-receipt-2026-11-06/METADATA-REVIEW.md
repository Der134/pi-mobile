# DS3-R2 faux检查范围

**FACT 事实**：只读回源原交付 tests/build_fixtures.py 第20–37行的固定替换，可从封存FINAL16源逐字节得到 fixtures/faux-server-r2.mjs。派生SHA256=931d38f6a5061f7de0c9ff89050e110fe28265d101fa90e9bfee3e1f9f52652d；源SHA256=0ea05fed09947cbb6d01598e9e65708c99232358a398adf5be0054ee94572c07。此为源码生成链核验，不是重新执行设备或SDK。

**FACT 事实**：tests/faux-metadata-check.mjs 第17–22行收取status/字节，43–56行checks没有核客户端status/响应hash/DONE，仅核服务端行的flags及hash形状。原 checks/faux-metadata-check.json 五次status实际均200；未发现本轮500通过。派生fixture第11行写metadata，然后第12行发送，第13行捕获异常返回500，预写日志不能作为客户端收妥证据。

**FACT 事实**：tests/faux-equivalence-check.mjs 第42–43行只比较两端status及text相同；耐久 checks/faux-equivalence/equivalence.json 没保存逐对status/bytes/hash。**INFERENCE 推断**：两边同500会满足原表达式；这是表达式检查，不是实际运行故障服务器的结果。需DS3-R3补HTTP200、实际收取字节/hash/DONE及明确故障对照。

**FACT 事实**：两Node测试导入 ../work/fixtures，耐久包仅有 fixtures；先复制到本轮D自有根生成work，不能直接原地复跑。二者还对argv目录直接rmSync，必须按本轮归属收紧，不能让“复跑测试”删旧根或任意路径。本轮未执行这两份带删除动作的原入口。
