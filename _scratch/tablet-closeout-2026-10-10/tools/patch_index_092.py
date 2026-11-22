import io

p = r'F:\workspace\pi-mobile\pipocket\issues\INDEX.md'
s = io.open(p, encoding='utf-8').read()
old = '🟡 **已定性、未修（需拍板）**'
new_status = ('✅ **已修复 + 真机 A/B（2026-10-10，v1.2.15/204；用户拍板「切换会话应同步工作区」）**')
if old in s:
    s = s.replace(old, new_status, 1)
    old_block = '**阻塞 = 需拍板**；代码侧无技术阻塞。'
    new_block = ('**已落地**：`session_manager.switchSession` 末尾（成功位校验后、`sessionChanged++` 前）调 '
                 '`_syncWorkspaceForSession`（纯函数 `workspaceToSync` 判据 → 写 `setCurrentPath`+`cwdOverride`+`_enteredPath`）；'
                 '`engine_page` 订阅 `sessionChanged` 并新增 `refreshWorkspace()`；`importSessionFile` 回执判据改用切换前的值。'
                 '**真机 A/B**：`/cd` default / `/cd` Download / **工作区=Download 时切到 default 组会话 ⇒ 两处同变 default** / 还原 '
                 '—— 四阶段 PASS（`op18`）。闸门：analyze 0 / 逻辑测试 **34/34**（+`session_workspace_sync_test`）/ 单包构建 / 装机 1.2.15。'
                 '残余：引擎进程实际 cwd 无零成本回读、renameSession 跨工作区双切样本、手机侧装机。')
    if old_block in s:
        s = s.replace(old_block, new_block, 1)
    else:
        print('WARN: 阻塞短语未命中（状态已改）')
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
    print('INDEX updated')
else:
    print('pattern not found')
