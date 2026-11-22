# C4-R2：现有 OpenAI Base URL 写回复读夹具

**FACT**：本准备只写此新目录，未改R1冻结交付、产品或上游资产，没有操作设备、读取用户配置或触碰旧拒绝TEMP。源直接取自C3-R4/final-v2/candidate-source.zip，SHA256为 `9cba32139a092ecbfc1b577bafbbe310e8fe20942307ced23444d305d9c5da2c`；5份原始消费者源码及行号摘录见 `SOURCE-BINDING.json`、`SOURCE-EXCERPTS.json`。

**ASSUMPTION**：主执行者使用本轮新安装、与正式包隔离的debug包，并只在该包新建的假pihome中部署夹具，保存前停止引擎以避免无关写者；本目录不假定设备当前路径/配置。若包名、来源或假配置marker不匹配，停止该次写回核验，保留原文件；本准备没有可回滚的产品修改。

**FACT**：供应商使用现有 `openai`，不是新增provider（`sources/app/lib/providers.dart:34`）。`models.seed.json`含一个明显标注为probe的假模型、一组modelOverrides、provider/model/override各自compat，以及根sentinel和header；URL为不可用的本机回环端口，不用于模型调用。`gpt-4o-mini`在此只是override配置键，未据此验证该模型当前可用。自产 `auth.seed.json`只含一条假OpenAI凭证，不来自用户文件。

**FACT**：三份models夹具（seed、expected-saved、expected-cleared）均已用已安装VS Code 1.144.1真实JSON语言服务对固定官方schema验证，三次 `json/validate` 均返回 `[]`；schema SHA为 `c9ed21414935bab8de93347970d035f997b5f8f28a2a4e5e0b501820fbb35f75`，服务只由客户端接收该URI并返回固定本地字节，无额外schema请求。原始协议、样本归档、退出0及专属TEMP清理见 `SCHEMA-VALIDATION.json` 和 schema-validation 文件。它证明这些准备实例符合该schema，不是设备结果或模型API可用性证据。

## 实际入口与准备值

**FACT**：设置→供应商凭证→供应商目录进入ProviderCatalogPage（`sources/app/lib/settings_page.dart:1162-1169`）。OpenAI目录行的“更新/配置”调用 `_openForm`（`sources/app/lib/ui/providers_page.dart:195-212`）；已配置行本身只有删除按钮，不能把整行中心当成更新按钮。实际坐标由主执行者每次重新dump并结合截图确定。

**FACT**：每次打开表单都新建空key/baseUrl控制器（providers_page.dart:261-268），不会把seed URL预填回来。key非空即可保存，保存时trim后走SettingsManager（:280-289）。固定Key占位来自ProviderSpec，Base URL只在“高级设置”展开后出现（:375-405）。请直接输入下列自产ASCII假key，不使用依赖真实Key格式识别的“剪贴板导入”按钮。

| 阶段 | 主执行者在实际UI中的动作 | 预期models结果 |
|---|---|---|
| seed复读 | 在本轮隔离假pihome部署models.seed.json和auth.seed.json；先pull一次证明部署实例 | FACT：与models.seed.json语义相同；OpenAI有seed Base URL |
| saved | 打开OpenAI“更新”→输入假key `synthetic-c4-r2-openai-saved`→展开高级设置→Base URL填 `http://127.0.0.1:1/c4-r2-ui`→保存；重新进入供应商页并pull | FACT：仅providers.openai.baseUrl改为该UI值，其余models字段应保留；参照expected-saved |
| cleared | 再打开OpenAI“更新”→再次输入假key `synthetic-c4-r2-openai-cleared`→Base URL保持空白→保存；重新进入供应商页并pull | FACT：只删providers.openai.baseUrl，其余models字段应保留；参照expected-cleared |

**FACT**：清除URL必须仍输入非空假key，否则保存函数直接返回（providers_page.dart:280-283）。即使高级设置没有展开，新建baseCtrl也是空，所以保存空URL会清除既有route；本流程明确执行该动作，不把空白控件当成已复读文件中的URL。

**FACT**：SettingsManager保存key写auth.json，再由 `_setProviderBaseUrl`修改models.json（`sources/app/lib/settings_manager.dart:325-362`）；该分支先读原对象，只改/删 `providers.openai.baseUrl`。由于fixture仍有models/modelOverrides/compat等键，清除URL不会删掉provider对象。应完整保留根sentinel/$schema、name/api/headers/compat、models数组所有嵌套字段、modelOverrides对象及其compat。

**FACT**：UI“删除”是另一入口，删除auth中的OpenAI键并清除Base URL（settings_manager.dart:366-373），不删除非空provider中的models/modelOverrides/compat。`configuredProviders`还会列出仅存在于models的provider（:286-302）；因此删除凭证后仍有OpenAI行不能当成fixture没清理，也不能仅凭models文件推断auth已删。最终恢复和空态复读由主执行者针对本轮隔离debug基线执行，不能写入正式用户配置。

## 只接受实际pull的断言

1. 主执行者保存各阶段实际包名/版本/源码/资产绑定、截图尺寸、每次点击前dump及截图；不用系统BACK。
2. 将本轮隔离debug包的实际models文件pull成独立证据文件，勿把expected复制成结果。
3. 对seed/saved/cleared分别执行，例如：

```powershell
python F:\workspace\pi-mobile\docs\pi-1.5-handoff\C4-R2\consumer-prep\verify_models.py <本轮实际pull的models文件> --stage saved --output <本轮设备证据目录>\models-saved-verification.json
```

**FACT**：断言脚本只读取指定models文件，不读auth、不操作设备；它拒绝把本目录预生成的三份expectation路径作为观测输入，先校验本轮假配置marker，再比较完整JSON值，记录真实文件字节数/SHA。App使用jsonEncode写回，空白排版变化可导致实际SHA与expected SHA不同；语义比较不据此误判。没有提供实际pull前，本准备不运行该脚本冒称写回通过。

**UNKNOWN**：实际设备保存/清除/再次进入页面、假auth变化及最终恢复尚由主执行者执行；需要同包入口截图、实际pull与该脚本输出才能判定。夹具中的models/modelOverrides/compat由外部预置并被要求保留，不是GUI创建/编辑这些字段的证据，也不把schema验证当成App消费schema。44条边界保持为具体消费者核对，不转成44个App控件或44个错误。

**FACT（复跑准备）**：`prepare.py`重取相同源码并生成expected；`validate_schema.py`只在新的专属系统TEMP中验证三份假配置并归档后清理。R1及旧拒绝目录均不作为写入目标；没有新GUI、依赖或产品修改，也没有需要提升为永久规则的新失败。
