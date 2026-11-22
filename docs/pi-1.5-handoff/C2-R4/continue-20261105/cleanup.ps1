$ErrorActionPreference = 'Stop'
$out = $PSScriptRoot
$recorded = (Get-Content -LiteralPath (Join-Path $out 'analysis-task-path.txt') -Raw -Encoding UTF8).Trim()
$expectedParent = [IO.Path]::GetFullPath('C:\Users\12648\AppData\Local\Temp').TrimEnd('\')
$resolved = (Resolve-Path -LiteralPath $recorded).Path
$parent = [IO.Path]::GetDirectoryName($resolved).TrimEnd('\')
$leaf = [IO.Path]::GetFileName($resolved)
if (-not [string]::Equals($parent, $expectedParent, [StringComparison]::OrdinalIgnoreCase) -or -not $leaf.StartsWith('pipocket-C2R4-analysis-', [StringComparison]::Ordinal)) { throw 'Unsafe cleanup target' }
$result = [ordered]@{ target=$resolved; removed=$false; error=$null }
try {
    Remove-Item -LiteralPath $resolved -Recurse -Force -ErrorAction Stop
    $result.removed = -not (Test-Path -LiteralPath $resolved)
} catch { $result.error = $_.Exception.Message }
[IO.File]::WriteAllText((Join-Path $out 'cleanup.json'), ($result | ConvertTo-Json), [Text.UTF8Encoding]::new($false))
$result | ConvertTo-Json
if (-not $result.removed) { exit 1 }
