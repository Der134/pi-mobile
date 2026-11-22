from pathlib import Path
base=Path('D:/PiAndroidTemp/workspaces/lead-readiness-a4efd541bafc4071a78cba00a8ec9d06/app/test')
for p in base.rglob('*.dart'):
    s=p.read_text(encoding='utf8')
    if 'EnginePage(' in s or 'EnginePane(' in s:
        print(p)
