# 更正 A17 第 3 条（MCP 比对用错页面）+ 记录 hub 未打开
import io

P = r'F:\workspace\pi-mobile\TODO.md'
s = io.open(P, encoding='utf-8').read()

old = """3. **MCP 页**：稿标题 `MCP 服务器管理` + 右上 **`＋ 添加 Server`** 实底按钮；真机是 `MCP 协议生态` + `管理 →` ⇒ 按稿改；
   服务器卡形态（名称 + `stdio`/`http` 徽标 + 命令行 / URL + `暴露策略: direct（直通）` + `已连接 (0.18ms)` / `等待 OAuth 认证`）待按稿。"""

new = """3. ~~**MCP 页**：稿标题 `MCP 服务器管理` + 右上 `＋ 添加 Server`；真机是 `MCP 协议生态` + `管理 →`~~
   **【已更正 · 本条作废】**：该结论来自**拿错页面比对**——我截的是「设置 → MCP 协议生态**分组**」，
   而稿 `pipoc_phone_portrait_mcp_hub.png` 是**独立的 MCP hub 页**（经 `管理 →` 进入）。两者不是同一个页面，
   因此「标题/按钮不符」**不成立**，予以撤回。**未验证**：hub 页是否与稿一致——
   本轮 4 次尝试（`(770,2091)`、`(900/950/860,1708)`）**都没打开 hub**（页面差异均 ≤0.0013）⇒
   下一步应**先 dump 定位 `管理 →` 真实坐标**（或滚动设置内容后再定位），再比对。"""

assert old in s, 'anchor not found'
io.open(P, 'w', encoding='utf-8', newline='\n').write(s.replace(old, new, 1))
print('A17 第 3 条已更正')
