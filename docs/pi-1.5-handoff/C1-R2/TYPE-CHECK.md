# 类型与参数校验

**FACT**：固定上游f9a26365568127461c47a07a37dcb42c140a3ac5，官方root package固定TypeScript7.0.2。npm声明/编译器/native包metadata与tar已归档并校验SHA512 integrity；SHA256见types/lock.json和总清单。声明只补入独立types目录，未改运行包。

**FACT**：host.ts以真实extension compat view声明映射pi-ai，schema.ts实际编译；Static/TSchema、StringEnum、AgentToolParams、createReadTool用严格类型等式与负例避免退化成any。直接SDK三个named import负例为3条TS2305、预期退出1。skipLibCheck只跳第三方声明内部，样例保持strict。实际命令/结果见types/RESULT.json与logs/types-*。

**FACT**：schema-runtime把固定官方166探针接到真实1.5 validateToolArguments；schema-paired-r2-v2把83个相同输入跑真实1.3/1.5。custom-format-r2-v2分别注册各引擎自身TypeBox registry并记录回调，1.3调用拒绝、1.5不调用；Void/字段名/additionalProperties另成对。早稿注册到另一模块实例的结果留存，不作该注册行为证据。

**FACT**：schema-options-r2实际调用15组builder样例（obj/opt同案）、基本draft7/2020-12、禁止eval/Function编译、coerce结构共享、无选项缺coerce/parse、悬空引用默认throw/可选reject、url与json-pointer-uri-fragment格式选项。

**UNKNOWN**：底层draft全量conformance、全部TypeBox kinds/prepareArguments/outputSchema推导、六包全部消费者类型编译仍未完成；旧host/独立SDK导入证据单列，不以类型擦除称兼容。
