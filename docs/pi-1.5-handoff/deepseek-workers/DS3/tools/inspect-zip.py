import json, os, sys, zipfile, datetime
Z = r"F:/workspace/pi-mobile/docs/pi-1.5-handoff/C3-R4/final-v2/candidate-source.zip"
out = {}
with zipfile.ZipFile(Z) as z:
    infos = z.infolist()
    bad = []
    for i in infos:
        n = i.filename
        if n.startswith('/') or n.startswith('\\') or '..' in n.split('/') or ':' in n.split('/')[0]:
            bad.append(n)
        # symlink detection: unix external attr mode
        mode = (i.external_attr >> 16) & 0xFFFF
        if mode and (mode & 0o170000) == 0o120000:
            bad.append('SYMLINK:' + n)
    dirs = [i for i in infos if i.is_dir()]
    files = [i for i in infos if not i.is_dir()]
    out['entryCount'] = len(infos); out['dirCount'] = len(dirs); out['fileCount'] = len(files)
    out['unsafe'] = bad[:20]
    out['totalUncompressed'] = sum(i.file_size for i in files)
    out['gitEntries'] = len([i for i in files if i.filename.startswith('.git/')])
    out['top'] = {}
    for i in files:
        top = i.filename.split('/')[0]
        out['top'][top] = out['top'].get(top, 0) + 1
    byname = {i.filename: i for i in infos}
    probes = ['README.md','app/pubspec.yaml','app/lib/engine_service.dart','app/lib/session_manager.dart','app/lib/chat_reducer.dart','app/lib/chat_page.dart','app/lib/ui/chat.dart','tools/run-logic-tests.ps1','app/test/logic']
    out['probes'] = {p: (p in byname, byname[p].file_size if p in byname else None) for p in probes}
    # first 15 names
    out['firstNames'] = [i.filename for i in files[:15]]
print(json.dumps(out, indent=1))
