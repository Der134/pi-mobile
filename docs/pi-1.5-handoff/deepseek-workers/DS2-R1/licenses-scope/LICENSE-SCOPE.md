# 许可范围（R1 复核）——只写实际验证过的范围

> **FACT**：本文件复核的是**封存 DS2 交付**的许可产物，不重新做本轮闭包计算。
> 复核结果：10/10 许可 JSON/文本产物与 DS2 SHA256 清单逐字节匹配（checks/license-artifacts-r1.json）。

## 覆盖范围（与 DS2 NOTICE.md 一致）

- 固定 lens 分发包 lens-assets.tgz（1678 文件 / 68,185,168 B，sha256 de3ce946…a563）+ native CLI libast_grep.so（51,954,736 B，sha256 ea4964fa…5def）。
- grep 了 4 类清单：17 个 npm 包（官方 tarball integrity 全部匹配，pi-lens dist/index.js 的 Android 补丁单独列出）、18 个 tree-sitter WASM、typescript-language-server 内嵌 25 项、Rust crate 编译输入 290 项（279 项 crate 归档 hash 与 crate-integrity 记录一致）。

## 明确不成立/未验证的表述（禁止写「全部闭包完成」）

1. **FACT**：290 条 crate 是**编译输入清单**，不是链接进二进制的那一子集；DS2 NOTICE 亦已更正「此前报过的 217 Compiling」不是同一口径。
2. **UNKNOWN**：真实 link set（最终 ELF 实际链接的 crate 集合）本轮**没有**重算；不能声称已覆盖。
3. **FACT**：r-efi@6.0.0 与 winapi-*-gnu@0.4.0 属 Windows/UEFI-only，不在 Android AArch64 构建里，且 crate 与 pin 的上游提交都不带许可文件：记录其声明许可，未伪造文本。
4. **FACT**：许可结论不构成法律意见；发布审核仍由 leader/用户决定。

## 与产品改动的关系

- **FACT**：R1 产品改动全部在 app/lib Dart 侧（事务隔离/重置/UI），**没有**改变 lens-assets.tgz、manifest、libast_grep.so、route 后镜像的字节（三方哈希均与封存/overlay 一致，见 REPORT `5）。因此许可范围不受 R1 影响。
