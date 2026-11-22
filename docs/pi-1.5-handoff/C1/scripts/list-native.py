from run import *
import re
for p in (ROOT/'baseline/app/android/app/src/main/jniLibs').rglob('*'):
 if p.is_file():print(p.relative_to(ROOT/'baseline'),p.stat().st_size)
