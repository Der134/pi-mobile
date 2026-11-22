from pathlib import Path
for root in [Path('D:/PiAndroidTemp/workspaces/DS2-20261106-1247k3m9/work'),Path('D:/PiAndroidTemp/workspaces/lead-readiness-a4efd541bafc4071a78cba00a8ec9d06/app/assets/engine')]:
    for p in root.rglob('package.json'):
        if p.parent.name in ['pi-tui','pi-ai','pi-coding-agent']:
            print(p)
