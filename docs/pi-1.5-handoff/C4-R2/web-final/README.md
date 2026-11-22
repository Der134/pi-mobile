FACT：本目录用于最终 a0ea APK 的独立复跑；旧 `web-device/ANALYSIS*` 保持冻结。`analyze_final.py` 只读本地原始文件，没有设备、VM、引擎、网络调用。当前 `prepare-check.json` 只证明 Python 语法和缺输入时 exit 2/UNKNOWN，不证明产品复跑。

准备步骤：以 `REPLAY.template.json` 建立 `REPLAY.json`，填入 root 实际采集的文件名和阶段 prefix。路径相对 `C4-R2/`；phase/action 填 `tablet/` 下不带目录与后缀的真实 prefix。`runtimeStartLine` 填最新升级后本轮引擎启动在该原始日志中的实际 1-based 行号。marker 必须出现在本轮新会话和受控模型首请求；不能复用旧 marker 来猜选择记录。

执行：`python docs/pi-1.5-handoff/C4-R2/web-final/analyze_final.py`。退出 0 表示脚本所列机械核对满足，1 表示存在差异，2 表示缺少证据；截图仍需单独目视。脚本保留逐字节输入快照。缺核心文件时仅输出 PENDING；部分真实输入存在时另存带内容哈希的 partial 报告，不冻结未齐输入；证据齐全后写 INPUTS，之后复跑绑定原快照。

FACT：实际 full63 结束/最终页面结果尚未由本目录分析。最新源码的独立三文件审查及输入哈希在 `../hint-fix/CODE-REVIEW.md` 和 `CODE-REVIEW-EVIDENCE.json`；现有主功能分项证据在 `MAIN-FUNCTIONS.md`，宿主与各实装版本分列。后续新结果需按实际范围回填，不能把旧帧标成最终绿色。
