"""verify-archives-full.py — _scratch 归档全量校验（2026-10-06）

两类检查，覆盖全部 30,020 个文件条目：
  A. 完整性（每个条目的 CRC32）：zipfile.testzip() 逐条读全并核对中央目录 CRC
  B. 完备性（与打包前普查对账）：成员集合 vs %TEMP%\\scratch-pack\\plan.tsv 的 30,029 条原始路径
     —— 期望 = plan.tsv 去掉「保持解包」的 8 个 standards-reorg 文件与 _scratch/README.md ⇒ 30,020
  C. 分区分账：8 个类别的 *.pre-pack.list 与对应归档包的成员集合逐区比对

用法：python verify-archives-full.py
"""
import os
import sys
import zipfile

ARC = r'F:\workspace\pi-mobile\_scratch\archives'
PLAN = os.path.join(os.environ.get('TEMP', ''), 'scratch-pack', 'plan.tsv')
KEEP_CAT = 'KEEP-standards-reorg'
KEEP_PATH = 'README.md'


class _Tee:
    """同时写 stdout 与 UTF-8 日志文件（避免控制台代码页把中文写坏）。"""

    def __init__(self, path: str):
        self._stdout = sys.stdout
        self._f = open(path, 'w', encoding='utf-8', newline='\n')

    def write(self, s):
        try:
            self._stdout.write(s)
        except Exception:
            pass
        self._f.write(s)
        return len(s)

    def flush(self):
        try:
            self._stdout.flush()
        except Exception:
            pass
        self._f.flush()


sys.stdout = _Tee(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'verify-archives-full.log'))


def norm(p: str) -> str:
    return p.replace('\\', '/').strip().lstrip('/')


def read_list(path):
    out = []
    with open(path, 'r', encoding='utf-8-sig') as f:
        for line in f:
            line = line.rstrip('\r\n')
            if line.strip():
                out.append(norm(line))
    return out


def main() -> int:
    print('=' * 78)
    print('_scratch 归档全量校验')
    print('=' * 78)

    # ---------- 基准：打包前普查 ----------
    if not os.path.exists(PLAN):
        print(f'[FAIL] 基准文件不存在：{PLAN}')
        print('       没有它就无法做「完备性」对账（只能做 CRC 检查）。')
        return 2
    plan = {}
    with open(PLAN, 'r', encoding='utf-8-sig') as f:
        for line in f:
            line = line.rstrip('\r\n')
            if not line:
                continue
            parts = line.split('\t')
            if len(parts) < 2:
                continue
            plan[norm(parts[0])] = parts[1]

    expected = {p for p, c in plan.items() if c != KEEP_CAT and p != KEEP_PATH}
    kept = sorted(p for p, c in plan.items() if c == KEEP_CAT or p == KEEP_PATH)
    print(f'基准 plan.tsv 总路径      = {len(plan)}')
    print(f'  其中「保持解包」         = {len(kept)}')
    for k in kept:
        print(f'      KEEP: {k}')
    print(f'  期望进入归档             = {len(expected)}')

    # ---------- A + 成员集合 ----------
    print('-' * 78)
    print('A. 逐包 CRC 全量校验（testzip 读全每个条目）')
    print('-' * 78)
    actual = {}
    per_archive = {}
    crc_bad = []
    zips = sorted(f for f in os.listdir(ARC) if f.endswith('.zip'))
    for z in zips:
        p = os.path.join(ARC, z)
        with zipfile.ZipFile(p) as zf:
            bad = zf.testzip()
            if bad is not None:
                crc_bad.append((z, bad))
            names = [i.filename for i in zf.infolist() if not i.is_dir()]
            per_archive[z] = names
            for n in names:
                actual[norm(n)] = z
        print(f'  {z:28s} entries={len(per_archive[z]):6d}  CRC={"OK" if bad is None else "BAD:" + str(bad)}')

    print(f'\n  归档文件条目合计 = {len(actual)}')
    print(f'  CRC 失败条目     = {len(crc_bad)}')

    # ---------- B 完备性 ----------
    print('-' * 78)
    print('B. 完备性对账（归档成员集合 vs 打包前普查）')
    print('-' * 78)
    missing = sorted(expected - set(actual))
    extra = sorted(set(actual) - expected)
    print(f'  期望 {len(expected)}  实际 {len(actual)}')
    print(f'  缺失（在普查里、不在归档里） = {len(missing)}')
    for m in missing[:30]:
        print(f'      MISSING: {m}')
    if len(missing) > 30:
        print(f'      ... 另 {len(missing) - 30} 条')
    print(f'  多出（在归档里、不在普查里） = {len(extra)}')
    for e in extra[:30]:
        print(f'      EXTRA  : {e}')
    if len(extra) > 30:
        print(f'      ... 另 {len(extra) - 30} 条')

    # ---------- C 分区分账 ----------
    print('-' * 78)
    print('C. 分区分账（*.pre-pack.list vs 对应归档包）')
    print('-' * 78)
    cat_map = {
        'evidence-packs': 'evidence-packs.zip',
        'loose-screenshots': 'loose-screenshots.zip',
        'loose-binaries': 'loose-binaries.zip',
        'loose-logs': 'loose-logs.zip',
        'loose-ui-dumps': 'loose-ui-dumps.zip',
        'loose-probes': 'loose-probes.zip',
        'loose-misc': 'loose-misc.zip',
        'loose-notes': 'loose-notes.zip',
    }
    cat_ok = True
    for cat, zname in cat_map.items():
        lp = os.path.join(ARC, f'{cat}.pre-pack.list')
        if not os.path.exists(lp):
            print(f'  {cat:20s} [SKIP] 无清单文件')
            continue
        lst = set(read_list(lp))
        mem = {norm(n) for n in per_archive.get(zname, [])}
        only_l = sorted(lst - mem)
        only_m = sorted(mem - lst)
        ok = not only_l and not only_m
        cat_ok = cat_ok and ok
        print(f'  {cat:20s} list={len(lst):6d} zip={len(mem):6d}  {"OK" if ok else "MISMATCH"}')
        for x in only_l[:10]:
            print(f'      only-in-list: {x}')
        for x in only_m[:10]:
            print(f'      only-in-zip : {x}')

    # ---------- 唯一性 ----------
    print('-' * 78)
    print('D. 成员名唯一性（撞名会让解压互相覆盖）')
    print('-' * 78)
    dup = []
    for z, names in per_archive.items():
        seen = set()
        for n in names:
            if n in seen:
                dup.append((z, n))
            seen.add(n)
    print(f'  包内撞名 = {len(dup)}')
    for d in dup[:10]:
        print(f'      DUP: {d[0]} :: {d[1]}')
    cross = len(actual) - len(set(actual))
    print(f'  跨包同名（同一路径出现在多包）= {cross}')

    # ---------- 判定 ----------
    ok = (not crc_bad) and (not missing) and (not extra) and cat_ok and (not dup) and (len(actual) == len(expected))
    print('=' * 78)
    print('判定:')
    print(f'  CRC 全量校验         : {"PASS" if not crc_bad else "FAIL"} ({len(actual)} 条目)')
    print(f'  完备性（对账普查）   : {"PASS" if not missing and not extra else "FAIL"}')
    print(f'  分区分账             : {"PASS" if cat_ok else "FAIL"}')
    print(f'  成员名唯一性         : {"PASS" if not dup and cross == 0 else "FAIL"}')
    print(f'  条目数守恒           : {"PASS" if len(actual) == len(expected) else "FAIL"} ({len(actual)}/{len(expected)})')
    print(f'\n  FULL VERIFICATION: {"PASS" if ok else "FAIL"}')
    print('=' * 78)
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
