$ErrorActionPreference = 'Stop'
$roots = @('D:\PiAndroidTemp\workspaces\spawn-preload-v2-734b5704eb5d49d1a3c67b12632cbf49','D:\PiAndroidTemp\workspaces\jiti-inspect-86adba8f322b4f33a36e251cf916029b')
$records = @()
foreach ($root in $roots) {
 if ([IO.Path]::GetFullPath($root) -cne $root -or -not $root.StartsWith('D:\PiAndroidTemp\workspaces\', [StringComparison]::Ordinal)) { throw "Bad root: $root" }
 $item = Get-Item -LiteralPath $root -Force
 if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw "Root reparse point: $root" }
 $links = @(Get-ChildItem -LiteralPath $root -Recurse -Force | Where-Object { $_.Attributes -band [IO.FileAttributes]::ReparsePoint })
 if ($links.Count) { throw "Nested reparse point: $root" }
 $records += [pscustomobject]@{path=$root;existsBefore=$true;reparsePoints=$links.Count}
}
foreach ($rec in $records) {
 Remove-Item -LiteralPath $rec.path -Recurse -Force
 $rec | Add-Member -NotePropertyName existsAfter -NotePropertyValue (Test-Path -LiteralPath $rec.path)
 if ($rec.existsAfter) { throw "Delete verification failed: $($rec.path)" }
}
$records | ConvertTo-Json | Set-Content -LiteralPath 'F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\ds2-r6-direct-fix-2026-11-06\heartbeat-diagnostic\spawn-preload-v2\CLEANUP.json' -Encoding UTF8
