# 本续做失败与复盘

**FACT**：最初source读取脚本命名inspect.py，遮蔽Python标准模块，导入发生AttributeError；该阶段尚无模型/引擎调用。原stdout/stderr及元数据在logs/import-v1.*；重命名为read-sources.py后修复。元数据初版cwd误记为临时根，已留原件并按工具执行环境更正为F:/workspace/pi-mobile。

**FACT**：HTML第一次DOM报告目标在视口内，但CLI截图未显示目标，不能判视觉通过。第二次尝试定位内部滚动容器后目标仍在视口外，Python断言失败，Chrome自身退出0不代表夹具成功。原HTML/DOM/PNG/命令保留。最终用专用Chrome CDP对原始HTML滚动、两帧后捕获视口，实际截图与rect一致且已目视。

**FACT**：交付准备脚本初版遗漏pathlib.Path引用，产物生成中途NameError；已保留原版脚本，v2修正后完整运行。它不涉及App或引擎实现。

**INFERENCE**：显式区分进程退出、DOM断言与实际截图，可以避免把夹具成功当作页面成功；若截图与DOM不一致，应以截图重新调查。现有AGENTS回源/截图/真实执行规则已覆盖这些教训，不新增永久规则。
