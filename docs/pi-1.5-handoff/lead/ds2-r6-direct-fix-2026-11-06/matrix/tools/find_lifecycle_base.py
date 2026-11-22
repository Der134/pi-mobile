from pathlib import Path
import hashlib
root=Path('D:/PiAndroidTemp/workspaces')
for p in root.glob('*/app/lib/engine_service.dart'):
    h=hashlib.sha256(p.read_bytes()).hexdigest()
    if h=='93ae7c464c194ddcdd3a7d76704e935a11271de2c204d786881fbda0dad6fa93': print(p)
