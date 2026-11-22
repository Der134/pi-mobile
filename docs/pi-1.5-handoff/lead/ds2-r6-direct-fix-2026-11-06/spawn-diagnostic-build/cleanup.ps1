$ErrorActionPreference = 'Stop'
$roots = @('D:\PiAndroidTemp\workspaces\spawn-diag-bdcd17e13a424d2eba987e318d3fce4f','D:\PiAndroidTemp\workspaces\spawn-diag-14f3b4c7fd0c4e069590c60a90138318')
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
$records | ConvertTo-Json | Set-Content -LiteralPath 'F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\ds2-r6-direct-fix-2026-11-06\spawn-diagnostic-build\CLEANUP.json' -Encoding UTF8
