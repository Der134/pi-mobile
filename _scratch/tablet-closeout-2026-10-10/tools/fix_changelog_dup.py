import io

p = r'F:\workspace\pi-mobile\CHANGELOG.md'
s = io.open(p, encoding='utf-8').read()
dup = ('  上一里程碑 = `c3b76e2`（ISSUE-090 收口（手机短副串 + 步口径自述）+ A10 横屏补测）、`33ddb3e`（ISSUE-090 会话统计状态条 + 面板）、'
       '`675c859`（ISSUE-089 诊断包脱敏漏口）、`c439849`（ISSUE-088 重复气泡 + B12 图片附件）、`1c43d82`（ISSUE-087 工具卡失败态徽标）、'
       '`309a4a8`（A5 会话类 RPC 成功位 + A1 真机收尾）、`a2d2a26`（F6 Pi Packages 选型 + 安全评估）、`a4bd3b8`（F5 输出侧图片渲染）、'
       '`dbf2e19`（F4 资源管理 UI）、\n')
n = s.count(dup)
print('duplicate occurrences =', n)
if n == 2:
    i = s.find(dup)
    j = s.find(dup, i + 1)
    s = s[:j] + s[j + len(dup):]
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
    print('duplicate removed')
elif n == 1:
    print('only one occurrence -> nothing to do')
else:
    print('unexpected count, abort')
