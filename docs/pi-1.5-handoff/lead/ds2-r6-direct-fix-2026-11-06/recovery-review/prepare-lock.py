from pathlib import Path
import shutil
out=Path(__file__).parent
root=Path((out.parent/'lifecycle/ROOT.txt').read_text(encoding='utf-8'))
source=root/'recovery-review/app'
target=root/'recovery-lock-review/app'
target.mkdir(parents=True)
for name in ('lib','assets','test'):shutil.copytree(source/name,target/name)
for name in ('pubspec.yaml','pubspec.lock','analysis_options.yaml'):shutil.copyfile(source/name,target/name)
(target/'.dart_tool').mkdir()
for name in ('package_config.json','package_graph.json'):shutil.copyfile(source/'.dart_tool'/name,target/'.dart_tool'/name)
print(target)
