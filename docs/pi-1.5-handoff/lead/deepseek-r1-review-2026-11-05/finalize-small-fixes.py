from pathlib import Path
import difflib
import hashlib
import json
import subprocess
import tempfile

out = Path(__file__).resolve().parent
project = out.parents[3]
work = Path(json.loads((out / 'TEMP.json').read_text(encoding='utf8'))['root'])
original = project / 'docs/pi-1.5-handoff/deepseek-workers'
wrapper = work / 'ds3/tools/run-ds3r1-cases.ps1'
before = (original / 'DS3-R1/tools/run-ds3r1-cases.ps1').read_bytes()
eol = '\r\n' if b'\r\n' in before else '\n'
text = before.decode('utf8')
assert "[string]$OutPath" not in text
text = text.replace("  [string]$Config = 'device-config.json',", "  [string]$Config = 'device-config.json'," + eol + "  [string]$OutPath = '',")
text = text.replace('Set-Location $toolDir' + eol, '')
text = text.replace("$py = 'python'", """if ($Action -in @('negatives','archived-probe')) {
  if (-not $OutPath -or -not [IO.Path]::IsPathRooted($OutPath)) {
    throw 'OutPath must be an absolute path outside the delivery directory.'
  }
  $OutPath = [IO.Path]::GetFullPath($OutPath)
  $sealedRoot = [IO.Path]::GetFullPath($toolDir).TrimEnd('\\') + '\\'
  if ($OutPath.StartsWith($sealedRoot, [StringComparison]::OrdinalIgnoreCase) -or (Test-Path -LiteralPath $OutPath)) {
    throw 'OutPath must be new and outside the delivery directory.'
  }
}
$py = 'python'""".replace('\n', eol))
text = text.replace("'negatives','--out','checks/NEGATIVES.json'", "'negatives','--out',$OutPath")
text = text.replace("'archived-probe','--out','checks/ARCHIVED-UI-SHAPES.json'", "'archived-probe','--out',$OutPath")
text = text.replace("& $py @argsList" + eol + "exit $LASTEXITCODE", """$previousLocation = Get-Location
$previousPythonPath = $env:PYTHONPATH
try {
  Set-Location $toolDir
  $env:PYTHONPATH = $PSScriptRoot
  if ($previousPythonPath) { $env:PYTHONPATH += [IO.Path]::PathSeparator + $previousPythonPath }
  & $py @argsList
  $resultCode = $LASTEXITCODE
} finally {
  $env:PYTHONPATH = $previousPythonPath
  Set-Location $previousLocation
}
exit $resultCode""".replace('\n', eol))
text = text.replace('-Action negatives' + eol, '-Action negatives -OutPath C:\\own-temp\\NEGATIVES.json' + eol)
text = text.replace('-Action archived-probe' + eol, '-Action archived-probe -OutPath C:\\own-temp\\ARCHIVED-UI-SHAPES.json' + eol)
wrapper.write_bytes(text.encode('utf8'))
negative_path = work / 'ds3/tools/ds3r1/negatives.py'
if not (original / 'DS3-R1/tools/ds3r1/negatives.py').read_bytes().endswith(b'\n'):
    negative_path.write_bytes(negative_path.read_bytes().rstrip(b'\r\n'))

changed = {
    'DS2-R1': [('app/lib/engine_setup.dart', original / 'DS2-R1/product/app/lib/engine_setup.dart', work / 'app-copy-fixed-entry/app/lib/engine_setup.dart')],
    'DS3-R1': [(p, original / 'DS3-R1' / p, work / 'ds3' / p) for p in [
        'tools/ds3r1/session_probe.py', 'tools/ds3r1/archived_probe.py',
        'tools/ds3r1/negatives.py', 'tools/run-ds3r1-cases.ps1']],
}
rows, commands = [], []
for owner, files in changed.items():
    base = Path(tempfile.mkdtemp(prefix='final-patch-' + owner + '-', dir=work))
    patch_text = ''
    for relative, src, fixed in files:
        old, new = src.read_bytes(), fixed.read_bytes()
        assert old != new, relative
        target = out / 'small-fixes/files' / owner / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(new)
        check_file = base / relative
        check_file.parent.mkdir(parents=True, exist_ok=True)
        check_file.write_bytes(old)
        patch_text += ''.join(difflib.unified_diff(old.decode('utf8').splitlines(True), new.decode('utf8').splitlines(True), fromfile='a/' + relative, tofile='b/' + relative))
        rows.append({'owner': owner, 'path': relative, 'beforeSha256': hashlib.sha256(old).hexdigest(), 'afterSha256': hashlib.sha256(new).hexdigest()})
    patch = out / 'small-fixes' / (owner + '-small.patch')
    patch.write_bytes(patch_text.encode('utf8'))
    for option in [['--check'], []]:
        argv = ['git', '-c', 'core.autocrlf=false', 'apply', *option, str(patch)]
        result = subprocess.run(argv, cwd=base, capture_output=True)
        commands.append({'argv': argv, 'cwd': str(base), 'exit': result.returncode, 'stderr': result.stderr.decode('utf8', errors='replace')})
        assert result.returncode == 0, result.stderr
    for relative, src, fixed in files:
        assert (base / relative).read_bytes() == fixed.read_bytes(), relative
(out / 'small-fixes/VERIFICATION.json').write_text(json.dumps({'scope': 'Root small corrections only; original sealed deliveries unchanged', 'files': rows, 'patchCommands': commands}, indent=2, ensure_ascii=False), encoding='utf8')
print(json.dumps({'files': len(rows), 'checkApplyAndBytes': True}))
