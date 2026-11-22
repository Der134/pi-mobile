$ErrorActionPreference = 'Stop'
$source = 'F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS1-after-lead16-R2\entry\Run-IsolatedHostCase.ps1'
$tokens=$null; $errors=$null
$ast=[Management.Automation.Language.Parser]::ParseFile($source,[ref]$tokens,[ref]$errors)
if ($errors.Count) { throw 'Original parser errors' }
$functions=$ast.FindAll({param($node) $node -is [Management.Automation.Language.FunctionDefinitionAst] -and $node.Name -in @('Add-OwnedDescendants','Get-OwnedAlive')},$true)
if ($functions.Count -ne 2) { throw 'Expected functions absent' }
foreach ($function in $functions) { Invoke-Expression $function.Extent.Text }
function Get-ProcRows { return $script:rows }
$old=[datetime]'2026-11-06T01:00:00'
$new=[datetime]'2026-11-06T02:00:00'
$owned=@{100=@{pid=100; parent=0; creation=$old; name='original-root'}}
$script:rows=@(
    [pscustomobject]@{ProcessId=100; ParentProcessId=1; CreationDate=$new; Name='unrelated-parent'; CommandLine='unrelated'},
    [pscustomobject]@{ProcessId=200; ParentProcessId=100; CreationDate=$new.AddSeconds(1); Name='unrelated-child'; CommandLine='unrelated'})
Add-OwnedDescendants $owned $script:rows
$adopted=$owned.ContainsKey(200)
$alive=@(Get-OwnedAlive $owned)
if (-not $adopted -or $alive.Count -ne 1 -or $alive[0].pid -ne 200) { throw 'Expected stale-parent defect not reproduced' }
$childGenerationMatches = $owned[200].creation -eq ($script:rows | Where-Object ProcessId -eq 200).CreationDate
$script:rows=@()
$emptyViewAlive=@(Get-OwnedAlive $owned)
$orphanOwned=@{100=@{pid=100; parent=0; creation=$old; name='original-root'}}
$script:rows=@([pscustomobject]@{ProcessId=300; ParentProcessId=250; CreationDate=$new; Name='owned-leaf'; CommandLine='controlled short-lived parent 250 not sampled'})
Add-OwnedDescendants $orphanOwned $script:rows
$orphanMissed=-not $orphanOwned.ContainsKey(300)
$result=@{staleParentAdoptsUnrelatedChild=$adopted; adoptedChildPassesKillCreationPredicate=$childGenerationMatches; emptyViewReportedAlive=$emptyViewAlive.Count; shortLivedIntermediateLeafMissed=$orphanMissed; scope='Exact original helper functions and controlled process-table rows; no CIM calls, process creation, taskkill, or device execution'}
[IO.File]::WriteAllText((Join-Path $PSScriptRoot 'OWNERSHIP-CHECK.json'),($result | ConvertTo-Json -Depth 4),[Text.UTF8Encoding]::new($false))
$result | ConvertTo-Json -Depth 4 -Compress
