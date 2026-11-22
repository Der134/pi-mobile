import io

ROOT = r'F:\workspace\pi-mobile'
N = [0]


def sub(path, old, new, tag, count=1):
    p = ROOT + '\\' + path
    s = io.open(p, encoding='utf-8').read()
    if old not in s:
        print('MISS  %-14s %s' % (path, tag))
        return False
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s.replace(old, new, count))
    print('HIT   %-14s %s' % (path, tag))
    N[0] += 1
    return True


ok = True
# 1) TODO 手机残余行：平板当前版应为 v1.2.20/209
ok &= sub('TODO.md',
          '  **残余（FACT，2026-10-10 五十八期登记）**：手机停在 **v1.2.13 / 202**，而平板已到 **v1.2.19 / 208** ⇒ 手机侧**尚未复测**',
          '  **残余（FACT，2026-10-10 五十八期登记；平板口径已于 v1.2.20/209 更正）**：手机停在 **v1.2.13 / 202**，而平板已到 **v1.2.20 / 209** ⇒ 手机侧**尚未复测**',
          'TODO 手机残余口径')

# 2) CHANGELOG 五十七期两处「当时交付物」标注
ok &= sub('CHANGELOG.md',
          '**用户指令**：「都做」⇒ 批次 D 剩余项（MCP HTTP 真实端点、克隆/分叉逐项跑到底）。',
          '**用户指令**：「都做」⇒ 批次 D 剩余项（MCP HTTP 真实端点、克隆/分叉逐项跑到底）。\n\n'
          '> 注：本条写于 v1.2.19 / 208 时期，「当前交付」指**当时**；现行交付见文首版本总表（v1.2.20 / 209）。',
          'CHANGELOG 五十七期 时点标注')

ok &= sub('CHANGELOG.md',
          '   交付物仍为 **v1.2.19 / 208**（`A2788CD5…4DC9`，三处哈希一致，已于 phase-137 复核）。',
          '   交付物**当时**为 **v1.2.19 / 208**（`A2788CD5…4DC9`，三处哈希一致，已于 phase-137 复核）；现行交付 = v1.2.20 / 209。',
          'CHANGELOG 五十七期 交付物时点')

# 3) CHANGELOG 五十八期同样标注
ok &= sub('CHANGELOG.md',
          '### 2026-10-10（五十八期）— **steer / followUp 真机抽样**（≈$0.004；无代码改动 ⇒ 无版本变更）',
          '### 2026-10-10（五十八期）— **steer / followUp 真机抽样**（≈$0.004；无代码改动 ⇒ 无版本变更，**当时交付 v1.2.19 / 208**）',
          'CHANGELOG 五十八期 时点')

# 4) CHANGELOG 五十六期「当前交付仍 v1.2.19/208」措辞
ok &= sub('CHANGELOG.md',
          '**无代码改动 ⇒ 无版本变更**，当前交付仍 v1.2.19 / 208）',
          '**无代码改动 ⇒ 无版本变更**，**当时**交付 v1.2.19 / 208）',
          'CHANGELOG 五十六期 时点')

print('\n共 %d 处命中' % N[0])
if not ok:
    print('!! 有 MISS')
