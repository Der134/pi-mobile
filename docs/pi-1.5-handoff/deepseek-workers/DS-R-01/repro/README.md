# repro/：DS-R-01 用于 DS3-R3 审核的脚本（路径需按新会话适配）

这些脚本记录本轮真实执行过的探针，用于复现结论；它们不修改任何共享/作者交付。
脚本内的绝对路径指向本轮 D 根（DS-R-20261106130858-60f8）与固定输入位置，跨会话复用时只做路径适配，
不得降低/改写断言或 expected。

- 10-verify-delivery.py     通用交付清单双读核验（--dir/--twice）
- 02-dispatch-inputs.py     派发包清单、F 副本、candidate-source.zip 身份/ZIP 安全
- 20-ds3-inputs.py          DS3-R3 INPUTS.json 逐哈希回源
- 21-ds3-replay.py          DS3-R3 交付整树复制 + run_all_r3.py 独立重放
- 22-ds3-verify.py          作者证据与我的重放对比、K3/resume 实际值、清理路径、仓库状态
- 23-ds3-verify2.py         docs 补丁保真、SEAL 树哈希复现、manifest bytes、范围/破坏性操作扫描
- 24-ds3-correction.py      leader owned-directory 修正链 check/apply 与后像
- 25-ds3-testspatch.py      tests 补丁对修正基线的逐文件保真
- 26-final-env.py           工具版本、交付补丁树摘要、清理前可用空间
- 99-finalize.py            写本交付 SHA256.json 并两遍核验（本轮最后一步）

日志对应关系见 REPLAY.md 第 F 节。
