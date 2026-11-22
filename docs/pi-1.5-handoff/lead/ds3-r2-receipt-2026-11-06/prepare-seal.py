from pathlib import Path

root=Path(__file__).parent
source=(root.parent/'ds-r3-receipts-2026-11-06/seal-dispatch.py').read_text(encoding='utf8')
source=source.replace('D:/PiAndroidDispatch/pi-1.5-r3-receipts-20261106','D:/PiAndroidDispatch/pi-1.5-final-dispatch-20261106-r2')
needle='dest.mkdir(parents=True)\n'
if source.count(needle)!=1:raise ValueError('Seal insertion point changed')
extra=r'''
payload += ['DS3-INPUT-VERIFY.json','PREVIOUS-REVIEW.md','METADATA-REVIEW.md',
            'CORRECTION.json','DS3-repro-owned-directory.patch','repro_r2-corrected.py']
independent=[]
expected_seals={'independent-code':'b0fab56f1a37fc9f90ca76b9d370515909c17476b7a43d62e8481c06d441f333',
               'independent-tests':'786a660812c0372d7427646d70dbe04142605b245a8ca0c27cbe33938fe0857c'}
for name,expected in expected_seals.items():
    d=root/name
    if sha(d/'SHA256.json')!=expected:raise ValueError('Independent review seal changed: '+name)
    m=json.loads((d/'SHA256.json').read_text(encoding='utf8'))
    for reading in range(2):
        for rel,row in m['files'].items():
            p=(d/rel).resolve();p.relative_to(d.resolve())
            value=row['sha256'] if isinstance(row,dict) else row
            if sha(p)!=value:raise ValueError('Independent review byte mismatch: '+rel)
    actual={p.relative_to(d).as_posix() for p in d.rglob('*') if p.is_file()}
    excluded=set(m.get('excludes',['SHA256.json']))
    if actual-set(m['files'])-excluded:raise ValueError('Unexpected review files')
    independent.append({'directory':name,'manifestSha256':expected,'listed':len(m['files']),'actual':len(actual),'doubleRead':'MATCH'})
    payload += [name+'/'+rel for rel in sorted(actual)]
dump(root/'INDEPENDENT-VERIFY.json',independent)
payload.append('INDEPENDENT-VERIFY.json')
dest.mkdir(parents=True)
'''
source=source.replace(needle,extra,1)
(root/'seal-current.py').write_text(source,encoding='utf8')
print('Current publisher prepared; independent final seals are hard requirements.')
