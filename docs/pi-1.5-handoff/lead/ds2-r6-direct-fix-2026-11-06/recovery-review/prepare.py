from pathlib import Path
import shutil
root=Path((Path(__file__).parent.parent/'lifecycle/ROOT.txt').read_text(encoding='utf-8'))
source=root/'app'
target=root/'recovery-review/app'
target.mkdir(parents=True)
for name in ['lib','assets']:
    shutil.copytree(source/name,target/name)
for name in ['pubspec.yaml','pubspec.lock','analysis_options.yaml']:
    shutil.copyfile(source/name,target/name)
(target/'.dart_tool').mkdir()
for name in ['package_config.json','package_graph.json']:
    shutil.copyfile(source/'.dart_tool'/name,target/'.dart_tool'/name)
(target/'test').mkdir()
print(target)
