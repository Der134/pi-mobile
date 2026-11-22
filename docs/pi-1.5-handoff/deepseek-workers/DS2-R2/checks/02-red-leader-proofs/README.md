# R1 五红见证复现说明

- ds2-r1-script-proofs.py：lead 原脚本副本。与原件的唯一差异是 SOURCE 路径指向
  F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS2-R1、OUT 指向本临时 checks 目录；
  所有断言/输入/输出逻辑未改。
- DS2-R1-SCRIPT-PROOFS.json / DS2-R1-FRESH-INIT.stderr：在本机对 **R1 字节**重跑后的原样输出
  （5 witnesses、0 device actions、wrongParentPassed=true、normalPrepareCaptureRejected=true、freshStageUndefined=true）。
- 这不是产品/设备通过证据；它是 R2 修复前的红例基准。
