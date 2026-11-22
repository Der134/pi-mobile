param([string]$Source = (Join-Path (Split-Path -Parent $PSScriptRoot) 'entry\Run-IsolatedHostCase-R3.ps1'), [string]$OutJson = (Join-Path (Split-Path -Parent $PSScriptRoot) 'checks\OWNERSHIP-R3.json'))
$ErrorActionPreference = 'Stop'
$tokens = $null; $errors = $null
$ast = [Management.Automation.Language.Parser]::ParseFile($Source, [ref]$tokens, [ref]$errors)
if ($errors.Count) { throw 'R3 entry has parser errors' }
$functions = $ast.FindAll({ param($n) $n -is [Management.Automation.Language.FunctionDefinitionAst] -and $n.Name -in @('Add-OwnedDescendants','Get-OwnedAliveStates') }, $true)
if ($functions.Count -ne 2) { throw ('expected 2 functions, found ' + $functions.Count) }
foreach ($f in $functions) { Invoke-Expression $f.Extent.Text }
function Row([int]$procId, [int]$ppid, [datetime]$creation, [string]$name) {
  return [pscustomobject]@{ ProcessId = $procId; ParentProcessId = $ppid; CreationDate = $creation; Name = $name; CommandLine = $name }
}
$old = [datetime]'2026-11-06T01:00:00'
$new = [datetime]'2026-11-06T02:00:00'
$protected = @{}
# A. stale generation: historical root pid 100 has been reused by an unrelated parent
$ownedA = @{ 100 = @{ pid = 100; parent = 0; creation = $old; name = 'original-root' } }
$rowsA = @( (Row 100 1 $new 'unrelated-parent'), (Row 200 100 $new.AddSeconds(1) 'unrelated-child') )
$uA = @(); $rA = @()
Add-OwnedDescendants $ownedA $rowsA ([ref]$uA) ([ref]$rA)
$aliveA = @((Get-OwnedAliveStates $ownedA $rowsA $protected).alive)
$caseA = [ordered]@{
  scenario = 'historical pid reused by an unrelated parent'
  childAdopted = $ownedA.ContainsKey(200)
  rejected = @($rA | ForEach-Object { [ordered]@{ pid = $_.pid; why = $_.why } })
  unproven = @($uA | ForEach-Object { [ordered]@{ pid = $_.pid; why = $_.why } })
  aliveReported = @($aliveA | ForEach-Object { $_.pid })
  killListWouldIncludeChild = $ownedA.ContainsKey(200)
}
# B. same generation: a real child of the registered root generation
$ownedB = @{ 100 = @{ pid = 100; parent = 0; creation = $old; name = 'root' } }
$rowsB = @( (Row 100 1 $old 'root'), (Row 201 100 $old.AddSeconds(1) 'real-child') )
$uB = @(); $rB = @()
Add-OwnedDescendants $ownedB $rowsB ([ref]$uB) ([ref]$rB)
$caseB = [ordered]@{ scenario = 'same generation child'; adopted = $ownedB.ContainsKey(201); rejected = @($rB).Count; unproven = @($uB).Count }
# C. parent no longer observable (short-lived intermediate parent)
$ownedC = @{ 100 = @{ pid = 100; parent = 0; creation = $old; name = 'root' }; 250 = @{ pid = 250; parent = 100; creation = $old.AddSeconds(1); name = 'short-lived-intermediate' } }
$rowsC = @( (Row 100 1 $old 'root'), (Row 300 250 $new 'orphan-leaf') )
$uC = @(); $rC = @()
Add-OwnedDescendants $ownedC $rowsC ([ref]$uC) ([ref]$rC)
$caseC = [ordered]@{ scenario = 'parent not in current table'; adopted = $ownedC.ContainsKey(300); unproven = @($uC | ForEach-Object { [ordered]@{ pid = $_.pid; why = $_.why } }) }
# D. child older than the parent generation
$ownedD = @{ 100 = @{ pid = 100; parent = 0; creation = $old; name = 'root' } }
$rowsD = @( (Row 100 1 $old 'root'), (Row 400 100 $old.AddSeconds(-1) 'impossible-child') )
$uD = @(); $rD = @()
Add-OwnedDescendants $ownedD $rowsD ([ref]$uD) ([ref]$rD)
$caseD = [ordered]@{ scenario = 'child created before parent'; adopted = $ownedD.ContainsKey(400); rejected = @($rD | ForEach-Object { [ordered]@{ pid = $_.pid; why = $_.why } }) }
# E. empty view must not be read as "all gone" by itself
$ownedE = @{ 100 = @{ pid = 100; parent = 0; creation = $old; name = 'root' } }
$aliveE = @((Get-OwnedAliveStates $ownedE @() $protected).alive)
$caseE = [ordered]@{ scenario = 'empty observation view'; aliveReported = $aliveE.Count; note = 'Get-OwnedAliveStates cannot distinguish absence from a failed query; the entry wraps it in Get-ProcRowsOrFail and refuses (exit 8) on failure' }
$result = [ordered]@{
  source = $Source; functionCount = $functions.Count
  caseA_staleParentReuse = $caseA
  caseB_sameGeneration = $caseB
  caseC_parentMissing = $caseC
  caseD_childOlderThanParent = $caseD
  caseE_emptyView = $caseE
  verdict = [ordered]@{
    staleParentChildAdopted = $caseA.childAdopted
    staleParentChildKillable = $caseA.killListWouldIncludeChild
    parentGenerationCheckRequired = $true
  }
  scope = 'exact R3 helper functions with controlled process tables; no CIM call, process creation, kill or device run'
}
[IO.File]::WriteAllText($OutJson, ($result | ConvertTo-Json -Depth 8), [Text.UTF8Encoding]::new($false))
$result | ConvertTo-Json -Depth 8 -Compress