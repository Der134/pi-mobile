# C4-R2 独立只读复核

FACT：本复核零设备输入，直接检查 root 留下的原始协议、截图、实际 models pull、候选源码与实际实装绑定；没有以准备的 expected 作为已发生的设备写入。证据在 `FINAL-PROVIDER-VERIFY.json`、`DEVICE-SAFETY.json` 和 `../consumer-fix/FINAL-SOURCE-DIFF.json`。

FACT：当前 `device.py` 在输入前检查目标包、截图实际尺寸、完整 layout；tap 从本次 layout 找唯一可点节点与 bounds。type 在任何替换按键前校验文本，且要求唯一已聚焦 EditText；替换目前采用 END 与按实际文字长度删除。`commands.review-snapshot.jsonl` 快照中的全部 input 均具有本操作先前的 focus/dimension/layout 门、前台 debug 包和允许尺寸，未出现系统 BACK；数量及快照 SHA 在 DEVICE-SAFETY.json。`review_device_safety.py` 仅解析已有记录，不调用设备。最初“非法文本校验在替换按键之后”的问题已经修正；不列为当前缺陷。

FACT：实际最终保存 pull `models-final-saved-exact.actual.json` SHA `63d703aa1915523f4919db81eca3f72e75953f80152baec58e773157c69abc36`，清除 pull `models-final-cleared.actual.json` SHA `2ad2b9212625b4e6fb54cb0bf9dddd9ace963002ab66711f57800a8a5d855b65`。二者各自等于对应 run-as debug cat stdout 原始字节，命令 exit 0；整份 JSON 等于相应预期值。root sentinel、$schema、provider name/api/headers/compat、models 数组及 modelOverrides 均保留，差异仅是 provider baseUrl 设置或删除。

FACT：145 与 151 原图均由本 reviewer 目视：完整供应商页，无红屏；保存图 OpenAI 卡显示 Base URL 覆盖，清除图该提示消失。截图 SHA、尺寸、debug 前台包与实际 pull 分别记录。它们证明已有 BaseURL 入口，没有把 schema 容器、ref 或自描述 type/enum 转成额外 App GUI 需求。手机、宿主语言服务器与编辑器 GUI 不由本轮平板结果替代。

FACT：原 29/47 红屏属于真实已有表单缺陷。主机在实际 ProviderCatalogPage/SettingsManager 和隔离假配置上复现首个 controller-disposed 错误，最终仅 provider 文件等待 route.completed 后回收控制器。同一测试两例修后通过，analyze exit 0、原完整 logic 63/63 exit 0；独有 TEMP 镜像前台构建成功。完整源码归档只改该产品文件、只加回归测试；SettingsManager、依赖、引擎资产和版本字节未改。

FACT：最终 debug APK SHA `673e72061ef92d4b983bf95227bb5f25a1fa0f54e336ea0ad668d6afca638008` 同交付与实际设备拉回 base.apk 四次读取；源码归档 SHA `676459fa773b416da2452e637322be8d1c0ff03cf5f6164e0c3c10e9fc6c74e9`，manifest13/pi1.5.0，固定 pi.tgz SHA `65fb4a06d0fd716f1f7d3a8cf4ae023b3798d1e66ee576102ae4e2fb7baf8b8c`。`INSTALLED-FINAL-APK.json` 的 read-only completion 只补安装脚本缺失的元数据键，不是第二次安装或新 APK。

FACT：以下历史验证问题分别保留而未当产品缺陷：verify_models 的 utf8-sig codec 拼写错误；无 test-assets 时 shader 错误与异步准备错误；iFlyIME/Gboard 中文输入造成 URL 不等，140 保存被 exact-field guard 拦住，144 修正后才保存；成功安装后 metadata KeyError。完整 logic 实际自然 exit 0，早期“可能超时”的担忧不再是最终 UNKNOWN。

FACT：provider-fix 自有主机 TEMP 已归档 20 个自产假文件，删除被自动 approval review 拒绝（blocked by policy）；目录残留，停止重试。首次只读 cleanup preflight 的 Split-Path 错误无删除，随后 native PowerShell 有界删除命令在启动前被 policy 拒绝。没有接触旧 R1 拒绝目录或请求 root 代删。原始拒绝和残留核验见 `../consumer-fix/CLEANUP-RESIDUAL.json` 与 cleanup 记录。

UNKNOWN：设备/IME 最终还原、debug 卸载、正式包基线复读由 root 最后完成；需要 root 的 closeout 原始输出才能判定，本 review 不替代该验收。R1 固定44路径表与编辑器边界保持冻结；本轮不改 C1 计数，不把新生命周期修复擅自归成44个说明错误。

INFERENCE：当前没有从本次 provider 保存/清除证据中发现尚未修复的字段保留缺陷；该判断仅覆盖这个实际入口和本轮假配置。新的 provider/复杂配置或同一最终 APK 出现不同回读会推翻该范围内判断。
