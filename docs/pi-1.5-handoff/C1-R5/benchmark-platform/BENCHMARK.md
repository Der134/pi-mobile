# schema-007：固定官方比较入口已完整实跑

**FACT**：本轮已具备完整比较器和机器条件，并在独立系统临时目录安装原锁开发依赖；没有把比较器加入 App 运行依赖或更换项目库。Windows 官方入口实际执行一次失败后，在适用的真实 WSL Linux x64 原样执行一次成功；没有再扩展重跑。依据：两份原始命令/日志、dependency-install.json、linux-dependency-install.json、linux-source-verify.json。

**INFERENCE（状态建议）**：schema-007 可由 UNKNOWN 改为 FACT_LOCAL，关闭范围仅为该固定官方比较入口在已记录机器/版本/默认工作量下能够完成全部六阶段。依据是退出 0、完整 JSON 的六个结果键及不变的输入哈希；若输入核验或任一阶段结果缺失，应撤销本建议。该建议不表示规范差异消失、所有输入更快或全局复杂度已证明。

**FACT**：官方入口 package.json:31，all.ts:15-22 的六阶段为规范比较、正常速度、禁止字符串代码生成时速度、设置成本、保留内存及浏览器打包体积。speed.ts:9-10 默认 15 轮、校准目标 30ms；每类速度 9 个真实上游样本，各分 valid/invalid，按官方轮换顺序取中位数。setup.ts:9 使用 1000 个 corpus schema；memory.ts:12 使用 3200 个，子进程强制 GC。固定 ATA_NO_NATIVE=1，未把 native buffer 路径混为 JS 验证比较。

**FACT**：Linux Node v24.21.0、npm 11.19.0、WSL2 Linux 6.18.33.2 / x64、Ryzen 9 7945HX、32 逻辑处理器、Linux 可见内存 7,891,300,352 B；完整机器记录见 linux-machine.json。官方一次运行 2026-11-05 03:59:48–04:04:30 UTC，time 报告 wall 4:41.87、user 317.47s、system 15.57s、最大常驻集 706728 KiB、退出 0（此 time 字段不是整个进程树同时内存之和）。源码原锁 SHA256 802adbf0a5e093830226723f37b8971ce42eee442181a1471e0b70b1396b244a；Linux 安装 71 包且版本全匹配、5532 个依赖文件有逐文件 SHA，两个平台各 2949 个原始源码文件与固定归档逐字节一致。

**FACT（版本）**：固定比较器为 @cfworker/json-schema 4.1.1、@oh-my-pi/omptype 18.13.3、ajv 8.20.0、ajv-formats 3.0.1、ata-validator 1.61.3、typebox 1.3.27、zod 4.6.7；schema 开发集另含 vitest 4.1.12，根打包器 esbuild 0.28.2。精确直接/传递版本、registry tarball 来源、integrity 与包声明 SHA 见 linux-dependency-install.json 和 upstream/package-lock.json。清理后以同一锁和 REPRO.md 重建；不假称这些临时比较器永久装在主机。

## 规范结果单列

**FACT（以下表格）**：官方 benchmark 内置套件共 4213 个输入/比较器；pi-schema 为 4204/4213，core 2222/2223，原 9 个已知差异仍保留。这里没有把官方已知失败预期倒过来算规范通过，也没有另跑那 9 例。其他比较器使用固定 candidates.ts 适配策略，不能将本表解释为所有库完整规范能力排名。来源：linux-official-result.json / conformance。

| 分区 | 输入数 | pi-schema | typebox | ajv | ata | ata interpreter | zod | cfworker | omptype |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| draft2020-12 core | 1298 | 1297 | 1276 | 1236 | 1298 | 1298 | 693 | 1249 | 863 |
| draft2020-12 optional | 162 | 159 | 159 | 152 | 139 | 139 | 101 | 154 | 97 |
| draft2020-12 format | 895 | 895 | 895 | 750 | 814 | 814 | 412 | 740 | 412 |
| draft7 core | 925 | 925 | 924 | 917 | 925 | 925 | 632 | 918 | 659 |
| draft7 optional | 118 | 113 | 112 | 109 | 108 | 108 | 77 | 111 | 79 |
| draft7 format | 815 | 815 | 815 | 673 | 734 | 734 | 371 | 666 | 371 |

## 性能与体积实测单列

**FACT（以下表格）**：表中设置成本是官方 corpus 的 compileUs，内存是强制 GC 后 3200 个编译器对象保留量，体积是官方浏览器 bundle 的 minified/gzip 字节。全部速度 valid/invalid 的未四舍五入中位数、no-eval 的实际无法编译项及其他比较结果保留在完整 JSON；正常/no-eval 的18行输出表分别在原 stdout。来源：linux-official-result.json / setup,memory,size,speed,speedNoEval。

| 比较器 | 编译 µs | 编译后 MB | 检查后 MB | minified B | gzip B |
|---|---:|---:|---:|---:|---:|
| pi-schema | 24.952 | 6.571 | 7.093 | 38862 | 11426 |
| typebox | 257.586 | 47.228 | 55.326 | 140097 | 36026 |
| ajv | 2461.153 | 30.800 | 59.687 | 134748 | 40654 |
| ata | 9.080 | 2.797 | 35.936 | 481771 | 137208 |
| ata interpreter | 3.819 | 2.943 | 51.196 | 481771 | 137208 |
| zod | 240.892 | 115.071 | 170.859 | 84892 | 24989 |
| cfworker | 33.690 | 7.024 | 7.527 | 21467 | 5917 |
| omptype | 54.890 | 8.366 | 19.950 | 139506 | 39686 |

**FACT**：体积列使用裸 Ajv 与 native Zod，对应 corpus 测量没有启用 formats / suite 的策略；ata 的两条执行策略使用同一个库导出体积，不是两份不同 bundle。官方另输出 pi-schema + formats、Ajv + ajv-formats、Zod + fromJSONSchema 和 typebox interpreter 内存，完整 JSON 均保留；Zod 的规范套件走 fromJSONSchema，其余性能样本走 native schema，不能把两条策略混为一个功能面的排名。

**FACT**：Windows 同一次官方入口前五阶段有真实输出，size 因 /C:/ URL 路径失败，退出 1，wall 378.356s；规范分区亦受反斜杠影响，不能当正确格式统计。失败原文未覆盖，详见 FAILURES.md。Windows 资源只在启动后采样窗口记录 290 次，本轮进程树 RSS 和采样峰 773402624 B，不是全程峰。Windows/Linux 时间有重叠，且共享机器有其他会话活动，因此不据此报告跨平台加速比或稳定排序。

**FACT（次数与改动）**：官方完整入口启动 2 次：Windows 1 次失败，Linux 1 次成功；npm ci 3 次（错误 cwd 1 次失败、实际 cwd 两平台各 1 次成功）；真实 ARM32/macOS 守卫执行 0；App analyze 0、完整逻辑 0、App/引擎产品改动 0。源码/包安装均仅在本轮新临时根。包管理器网络请求总数没有逐请求记录，不编造总量；本轮未发模型/计费请求。

**UNKNOWN**：033/038 仍缺真实 ARM32/macOS 输出，交 PLATFORM-TASKS.md 原 owner 执行。固定 schema 的9个规范差异仍由 schema-001 支持范围表核准。清理记录见 CLEANUP.json；旧审批拒绝目录不动，现有规则足够，不增永久规则。
