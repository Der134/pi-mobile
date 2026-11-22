from pathlib import Path
p=Path('D:/PiAndroidTemp/workspaces/DS2-20261106-1247k3m9/work/runtime-fixtures/pi-tree/pi-apk/node_modules/jiti/lib/jiti.cjs')
s=p.read_text(encoding='utf8')
for term in ['function transform(', 'transformOptions', 'sourceMaps', 'fsCache']:
 print('\n',term)
 pos=0
 for _ in range(3):
  i=s.find(term,pos)
  if i<0:break
  print('at',i,s[max(0,i-250):i+650]);pos=i+len(term)
