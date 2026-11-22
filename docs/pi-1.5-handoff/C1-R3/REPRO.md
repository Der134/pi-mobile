# C1-R3 离线重建与重跑

**FACT**：正式交付依赖本目录、相邻归档C1/R2/W3/W4/lead stable，以及核对过的共享跟踪输入和Dart包缓存；不依赖任何旧临时目录。使用新系统临时目录，不复用旧输出。主App仍为R2候选，不自动并入C3/startup/C2。

```powershell
$packet = 'F:/workspace/pi-mobile/docs/pi-1.5-handoff/C1-R3'
$task = Join-Path ([IO.Path]::GetTempPath()) ('pipocket-c1r3-replay-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $task | Out-Null
Copy-Item -LiteralPath "$packet/scripts/bootstrap-r3.py" -Destination "$task/bootstrap-r3.py"
python -X utf8 "$task/bootstrap-r3.py" 'F:/workspace/pi-mobile/docs/pi-1.5-handoff/C1' 'F:/workspace/pi-mobile' 'F:/workspace/pi-mobile/docs/pi-1.5-handoff/C1-R2' $packet
if ($LASTEXITCODE -ne 0) { throw '基线不同，先比较，不覆盖' }
python -X utf8 "$task/rerun-probes-r3.py"
if ($LASTEXITCODE -ne 0) { throw '检查失败，保留新目录原始日志' }
```

**FACT**：bootstrap逐项验证共享源hash、输入归档/SRI、manifest13/1.5.0、七结果文件，并逐步check/apply；自己建立home/agent/cwd/tmp与固定W1 npm、解包W3/旧1.3引擎，放置faux扩展。launch.py清除继承的敏感凭证环境，设置W4_ROOT/W4_CLI/W4_NODE，只使用假值。

**FACT**：rerun-probes-r3.py仅列成功版本入口：local、sessions-v2、filesystem-v2、workers-v2、exec-default、instructions、recovery-v3、mcp-cli、retry、stream-state、adapter-extra、类型正负例、独立SDK、官方生成器和最终App检查。每一步外层检查退出码；已存在输出目录拒绝覆盖。worker有一次真实65秒hold/60秒等待超时，exec会产生约258MiB假文本，属于指定边界实验。不要自动运行名字相近的历史失败脚本，尤其recovery-r3.mjs。

**FACT**：单项入口为 `python -X utf8 <新目录>/launch.py <全新日志名> <脚本文件>`；类型入口为rerun-types-r3.py，预期依次0/0/1/0/1，其中红例必须TS2322、主SDK负例必须TS2305。final-checks-r3.py冻结App源码、跑6案/空目录/analyze/63文件，外部协议不混算。重新核验旧证据可运行audit-existing-r3.py，不发送模型请求。

**FACT**：REPRO-VALIDATION.json与logs/fresh-*记录本轮第二个全新临时副本的bootstrap、全部类型正负例和SDK实际执行；没有再次批跑已充分验证的整套协议。模型/资源输入源码见各冻结JSON，官方来源为upstream-r3/SOURCE.json固定commit。

**UNKNOWN**：跨机器需要对应Windows Node/TypeScript native和Flutter/Dart依赖；package_config/graph或共享输入hash变化会停止。设备最终组合、真实OAuth不在本地重跑入口内。压缩失败日志按COMPRESSED-RAW.json解压后必须校验原始SHA，不重跑其失败夹具。
