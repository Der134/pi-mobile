from pathlib import Path
base=Path('D:/PiAndroidTemp/workspaces/lifecycle-400147f3f34e448d8175b9ea29fa2484/app')
terms=['PIPOCKET_LENS_PACKAGE_ROOT','PIPOCKET_BUNDLED_PACKAGES_ROOT','pipocket-lens-assets','pipocket-extensions','npm:pi-lens','pi-lens@']
for p in (base/'lib').rglob('*.dart'):
 for i,line in enumerate(p.read_text(encoding='utf8').splitlines(),1):
  if any(x in line for x in terms): print(f'{p.relative_to(base)}:{i}: {line.strip()}')
