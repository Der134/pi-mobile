# 断言探针编码名更正

**FACT**：主执行者使用本轮实际设备pull的seed运行verify_models.py时，初版在 `raw.decode('utf8-sig')` 报 `LookupError: unknown encoding: utf8-sig`。这是本准备脚本的编码名错误，发生在JSON解码/断言前，不是App保存失败，也不是schema不通过。来源：主执行者本轮错误交接；原始失败输出由其设备证据保留。

**FACT**：仅将该字符串改为Python支持的 `utf-8-sig`，其余断言和fixture值未改。更正后使用已落盘真实 `tablet/models-before.actual.json` 做只读自检，结果写 `../review/seed-probe-selfcheck.json`；它只验证当前实际seed，不能代表尚未执行的UI saved/cleared结果。固定schema验证记录与所有fixture SHA不变；本目录SHA清单已刷新。
