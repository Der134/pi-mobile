from pathlib import Path
base=Path('D:/PiAndroidTemp/workspaces/DS2-20261106-1247k3m9/work/runtime-fixtures/pi-tree/pi-apk')
terms=['PIPOCKET_LENS_PACKAGE_ROOT','PIPOCKET_BUNDLED_PACKAGES_ROOT','pipocket-extensions','pi-lens']
for p in (base/'dist').rglob('*.js'):
 try: text=p.read_text(encoding='utf8')
 except (OSError,UnicodeError):continue
 for i,line in enumerate(text.splitlines(),1):
  if any(x in line for x in terms):print(f'{p.relative_to(base)}:{i}: {line[:320]}')
