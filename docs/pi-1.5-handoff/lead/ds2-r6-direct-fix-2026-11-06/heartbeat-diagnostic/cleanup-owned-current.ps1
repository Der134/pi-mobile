$ErrorActionPreference = 'Stop'
$roots = @(
 'D:\PiAndroidTemp\workspaces\attest-link-decb4a5040dc4ed5',
 'D:\PiAndroidTemp\workspaces\attest-link-a6077a4cf40849dd',
 'D:\PiAndroidTemp\workspaces\attest-link-7cf27a706d784314',
 'D:\PiAndroidTemp\workspaces\attest-v6-2821a9dd48d14854',
 'D:\PiAndroidTemp\workspaces\v3-cache-probe-3bf0caa60a97461d',
 'D:\PiAndroidTemp\workspaces\heartbeat-v2-12e5e9b988644c05'
)
$records = @()
foreach ($root in $roots) {
 if ([IO.Path]::GetFullPath($root) -cne $root -or -not $root.StartsWith('D:\PiAndroidTemp\workspaces\', [StringComparison]::Ordinal)) { throw "Bad root: $root" }
 $item = Get-Item -LiteralPath $root -Force
 if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw "Root is reparse point: $root" }
 $links = @(Get-ChildItem -LiteralPath $root -Recurse -Force | Where-Object { $_.Attributes -band [IO.FileAttributes]::ReparsePoint })
 if ($links.Count -ne 0) { throw "Nested reparse points: $root" }
 $records += [pscustomobject]@{path=$root;existsBefore=$true;reparsePoints=$links.Count}
}
foreach ($rec in $records) {
 Remove-Item -LiteralPath $rec.path -Recurse -Force
 $rec | Add-Member -NotePropertyName existsAfter -NotePropertyValue (Test-Path -LiteralPath $rec.path)
 if ($rec.existsAfter) { throw "Delete verification failed: $($rec.path)" }
}
$records | ConvertTo-Json | Set-Content -LiteralPath 'F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\ds2-r6-direct-fix-2026-11-06\heartbeat-diagnostic\CLEANUP-CURRENT.json' -Encoding UTF8
