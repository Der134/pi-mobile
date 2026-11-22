from pathlib import Path
import difflib,hashlib,json
root=Path(__file__).parent
src=Path('F:/workspace/pi-mobile/docs/pi-1.5-handoff/deepseek-workers/DS1-after-lead16-R4')
(root/'files/scripts').mkdir(parents=True,exist_ok=True)
(root/'files/entry').mkdir(exist_ok=True)
records=[]
def put(rel,before,after):
    p=root/'files'/rel;p.write_bytes(after.encode('utf8'))
    patch=''.join(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile='a/'+rel,tofile='b/'+rel))
    (root/('fix-'+Path(rel).stem+'.patch')).write_bytes(patch.encode('utf8'))
    records.append({'target':rel,'beforeSha256':hashlib.sha256((src/rel).read_bytes()).hexdigest(),
                    'afterSha256':hashlib.sha256(p.read_bytes()).hexdigest(),'scope':'Test tooling only; original seal unchanged'})

helper=r'''# Observation only: candidates are never killed by a command-line scan.
function Get-DS1ResidualCandidates([object[]]$Rows, [string]$Root, [int]$ObserverPid) {
  $byId = @{}
  foreach ($row in $Rows) { $byId[[int]$row.ProcessId] = $row }
  if (-not $byId.ContainsKey($ObserverPid)) { throw 'Observer missing from current process snapshot' }
  $protectedIds = @{}
  $cursor = $ObserverPid
  while ($cursor -gt 0 -and $byId.ContainsKey($cursor) -and -not $protectedIds.ContainsKey($cursor)) {
    $protectedIds[$cursor] = $true
    $cursor = [int]$byId[$cursor].ParentProcessId
  }
  $base = [IO.Path]::GetFullPath($Root).Replace('\','/').TrimEnd('/').ToLowerInvariant()
  $prefixes = @(($base+'/probes/'), ($base+'/entry/'), ($base+'/checks/'), ($base+'/ops/'))
  foreach ($row in $Rows) {
    if ($protectedIds.ContainsKey([int]$row.ProcessId) -or -not $row.CommandLine) { continue }
    $line = ([string]$row.CommandLine).Replace('\','/').ToLowerInvariant()
    foreach ($prefix in $prefixes) {
      if ($line.Contains($prefix)) { $row; break }
    }
  }
}
'''
(root/'files/scripts/Get-DS1ResidualCandidates.ps1').write_text(helper,encoding='utf8')

for name in ('run-gates-fault-r4','run-kill-on-close-r4','run-gates-real-r4'):
    rel='scripts/'+name+'.ps1';before=(src/rel).read_text(encoding='utf8');after=before
    after=after.replace("param([string]$Root = 'D:/PiAndroidTemp/workspaces/DS1-20261106R4-a7f3')", "param([Parameter(Mandatory)][string]$Root)")
    mark="$ErrorActionPreference = 'Stop'"
    if after.count(mark)!=1:raise ValueError('Error marker changed')
    after=after.replace(mark,mark+"\n$suiteStartedAt = [DateTimeOffset]::Now\n$suiteClock = [Diagnostics.Stopwatch]::StartNew()",1)
    if name!='run-gates-real-r4':
        after=after.replace(mark,mark+"\n. (Join-Path $PSScriptRoot 'Get-DS1ResidualCandidates.ps1')",1)
        start=after.index('$residual = @(Get-CimInstance')
        end=after.index('\nChk ' if name=='run-gates-fault-r4' else '\n$rec.residual',start)
        block="""$residual = @(Get-DS1ResidualCandidates -Rows @(Get-CimInstance Win32_Process -ErrorAction Stop) -Root $Root -ObserverPid $PID)
$residualKills = @()
$residualAfter = $residual
"""
        after=after[:start]+block.rstrip()+after[end:]
    if name=='run-gates-fault-r4':
        after=after.replace("finishedAt = (Get-Date).ToString('o')","startedAt = $suiteStartedAt.ToString('o'); finishedAt = [DateTimeOffset]::Now.ToString('o'); elapsedSeconds = $suiteClock.Elapsed.TotalSeconds",1)
        after=after.replace("beforeCleanup = $residual; kills = $residualKills; afterCleanup = $residualAfter","beforeCleanup = $residual; kills = $residualKills; afterCleanup = $residualAfter; scope = 'observation-only candidates; no inferred ownership or scan-driven kill'")
    if name=='run-gates-real-r4':
        after=after.replace("startedAt = (Get-Date).ToString('o'); finishedAt = (Get-Date).ToString('o')","startedAt = $suiteStartedAt.ToString('o'); finishedAt = [DateTimeOffset]::Now.ToString('o'); elapsedSeconds = $suiteClock.Elapsed.TotalSeconds")
        expected={'gate-empty-name':2,'gate-wrong-name':3,'gate-duplicate':4,'gate-failure':1,'gate-exit-inside-test':1,'gate-success-victim':0,'gate-external-kill':6,'gate-hard-timeout':124,'r4-root-exit-99':6,'r4-root-exit-0':0,'r4-leftover-leak':0,'r4-cleanup-fault':7,'r4-process-query-fault':8,'r4-shortparent-job':124,'r4-nojob-refusal':9}
        exp='$expectedExits = @{'+ '; '.join("'"+k+"'="+str(v) for k,v in expected.items())+'}\nforeach ($row in $script:rows) { $row[\'expected\'] = $expectedExits[$row.id] }\n'
        after=after.replace("$outPath = Join-Path $Root 'checks/RUN-GATES-REAL-R4.json'",exp+"$outPath = Join-Path $Root 'checks/RUN-GATES-REAL-R4.json'")
    if name=='run-kill-on-close-r4':
        after=after.replace("$snapBefore = [ordered]@{ at = (Get-Date).ToString('o'); sha256 = (Get-FileHash -LiteralPath $leafLog -Algorithm SHA256).Hash.ToLower(); bytes = (Get-Item -LiteralPath $leafLog).Length }", "$snapBefore = [ordered]@{ at = (Get-Date).ToString('o'); sha256 = $null; bytes = (Get-Item -LiteralPath $leafLog).Length; scope = 'live writer metadata only; no stable pre-kill digest claimed. The no-write proof uses post-death and plus8s digests.' }")
        # Target only the entry launched by THIS wrapper, not another mention of the path.
        after=after.replace("$_.Name -eq 'pwsh.exe' -and", "[int]$_.ParentProcessId -eq $wrapper.Id -and $_.Name -eq 'pwsh.exe' -and",1)
        after=after.replace("if ($entryProc.Count -lt 1) { Fail ('entry pwsh process not found; cannot force-kill the holder'); }", "if ($entryProc.Count -ne 1) { throw 'Exactly one owned wrapper child entry is required before the intentional kill' }")
        after=after.replace("beforeCleanup = $residual; kills = $residualKills; afterCleanup = $residualAfter", "beforeCleanup = $residual; kills = $residualKills; afterCleanup = $residualAfter; scope = 'observation only; no scan-driven kill'")
        point='$rec.ok = ($rec.failures.Count -eq 0)'
        checks="""$rec.checks = @(
  @{ check='entry kill exit zero'; ok=($rec.entryKill.exit -eq 0) },
  @{ check='leaf alive before kill'; ok=[bool]$rec.aliveBeforeKill },
  @{ check='leaf died after holder kill'; ok=(-not $rec.leafAliveAfter) },
  @{ check='no writes after death and plus8'; ok=[bool]$rec.noWritesAfterKill },
  @{ check='no residual candidates'; ok=($residualAfter.Count -eq 0) },
  @{ check='entry hash matches current file'; ok=($rec.entrySha256 -eq (Get-FileHash -LiteralPath $entry -Algorithm SHA256).Hash.ToLower()) }
)
foreach ($check in $rec.checks) { if (-not $check.ok) { Fail $check.check } }
$rec.elapsedSeconds = $suiteClock.Elapsed.TotalSeconds
"""
        after=after.replace(point,checks+point)
    put(rel,before,after)

rel='scripts/debug-flags.ps1';before=(src/rel).read_text(encoding='utf8')
after=before.replace("$ErrorActionPreference = 'Stop'", "param([Parameter(Mandatory)][string]$Entry)\n$ErrorActionPreference = 'Stop'",1)
after=after.replace("$entry = 'D:/PiAndroidTemp/workspaces/DS1-20261106R4-a7f3/entry/Run-IsolatedHostCase-R4.ps1'", "$entry = (Resolve-Path -LiteralPath $Entry).Path",1)
put(rel,before,after)

rel='entry/Run-IsolatedHostCase.ps1';before=(src/rel).read_text(encoding='utf8');after=before
old="""[ordered]@{ rootPid = $rootPid; rootCreation = ('' + $rootCreation); startedAt = $summary.startedAt; machineLog = $outLog; launcher = $launcher; phase = $Phase; runNonce = $nonce } |
  ConvertTo-Json -Compress | Set-Content -LiteralPath $runInfoPath -Encoding utf8
$summary.runInfo = $runInfoPath"""
if after.count(old)!=1:raise ValueError('Run info block changed')
new="try {\n"+old+"\n} catch {\n  $writeError = $_.Exception.Message\n  try {\n    if (-not $proc.HasExited) {\n      $proc.Kill()\n      if (-not $proc.WaitForExit($CleanupGraceSec * 1000)) { throw 'unassigned root did not exit within cleanup grace' }\n    }\n    Invoke-BoundedOwnedCleanup 'run-info-write-failed'\n  } catch {\n    $summary.cleanupVerified = $false\n    $summary.unexpectedError = $_.Exception.Message\n  }\n  Emit-And-Exit 8 ('run-info could not be written before assignment; business was not started: ' + $writeError)\n}"
after=after.replace(old,new)
after=after.replace('success 0 and handled-timeout 124 require TerminateJobObject to have returned true and the','success 0 and handled-timeout 124 require any necessary termination to succeed and the')
put(rel,before,after)
(root/'FIXES.json').write_text(json.dumps(records,indent=2)+'\n',encoding='utf8')
print(json.dumps(records,indent=2))
