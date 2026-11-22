from run import *
p=SHARED/'pipocket/app/.dart_tool/package_graph.json';assert p.is_file();q=ROOT/'baseline/app/.dart_tool/package_graph.json';shutil.copyfile(p,q);save('flutter-package-graph-input.json',{'path':str(p),'sha256':digest(p),'copySha256':digest(q)})
exec((ROOT/'settings-smoke.py').read_text(encoding='utf-8-sig').replace("'settings-host-smoke'","'settings-host-smoke-graph'"))
