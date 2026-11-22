$ErrorActionPreference = 'Stop'
$base = [IO.Path]::GetFullPath('D:\PiAndroidTemp\workspaces')
$targets = @(
  'D:\PiAndroidTemp\workspaces\spawn-preload-host-001d6e60d06948f3950668e37265bfc0',
  'D:\PiAndroidTemp\workspaces\spawn-preload-host-ea1db330bd274c9c8c827d563ef8d550'
)
$results = @()
foreach ($target in $targets) {
  $full = [IO.Path]::GetFullPath($target)
  if ([IO.Path]::GetDirectoryName($full) -ne $base -or
      [IO.Path]::GetFileName($full) -notmatch '^spawn-preload-host-[a-f0-9]{32}$') {
    throw 'Target is outside the two owned host workspaces'
  }
  $item = Get-Item -LiteralPath $full -Force
  if (($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0) { throw 'Root is a reparse point' }
  $links = @(Get-ChildItem -LiteralPath $full -Force -Recurse | Where-Object {
    ($_.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0
  })
  if ($links.Count -ne 0) { throw 'Workspace contains a reparse point' }
  Remove-Item -LiteralPath $full -Recurse -Force -ErrorAction Stop
  $results += @{ target = $full; existsAfter = (Test-Path -LiteralPath $full) }
}
$results | ConvertTo-Json -Depth 4
