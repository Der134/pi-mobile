from pathlib import Path

out=Path(__file__).parent
prior=out.parent/'ds-r1-receipt-2026-11-06/seal-deliver.py'
code=prior.read_text(encoding='utf-8')
code=code.replace('pi-1.5-r1-review-20261106','pi-1.5-ds12-r2-review-20261106')
code=code.replace('range(1,7)','(1,2,5,6)')
code=code.replace("['Verify-Environment.py','repro-ds3-r1b.py']","['Verify-Environment.py']")
if 'repro-ds3-r1b.py' in code:
    raise ValueError('Unexpected prior payload dependency')
(out/'seal-deliver.py').write_text(code,encoding='utf-8')
print('Prepared review payload sealing script')
