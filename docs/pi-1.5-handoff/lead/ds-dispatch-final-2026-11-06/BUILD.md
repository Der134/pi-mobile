# 最终DS派发包构建说明

以新版本完整提示词取代历史版；历史封存保留原样。D盘执行约定来自根AGENTS.md §5.8及 `docs/pi-1.5-handoff/lead/disk-cleanup-2026-11-06/Use-ProjectTemp.cmd`。

- 每次新命令/工具进程都必须通过：`F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\disk-cleanup-2026-11-06\Use-ProjectTemp.cmd` 启动；脚本把当前及子进程TEMP/TMP/TMPDIR设为 `D:\PiAndroidTemp\temp`。
- 每个worker在 `D:\PiAndroidTemp\workspaces\<worker>-<unique-id>` 下建独立工作目录；大型解包、构建镜像、日志、Python/Node临时文件必须落该目录或D盘专属temp。禁止用操作系统默认temp或硬编码C盘temp。
- 若工具不能由cmd入口直接启动，先使用入口启动wrapper，再由wrapper `subprocess` 启动所需程序；每个新shell重新经入口启动。记录子进程实际TEMP和临时文件canonical path；启动后核验未落C盘。
- 汇总和最终交付仍放原计划 `F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\...`，不把D盘临时路径当交付物。
- 清理只针对本人本轮在D盘新建、已核验的精确工作目录；先核绝对路径及owner，遇审批拒绝或占用依新AGENTS停止并记录，不换工具、路径或方式规避。

DS1/DS2/DS3/DS4/DS5/DS6最终提示词见各自文件。每份都附含以上D盘执行入口与路径的完整共用规范，可单独复制派发。
