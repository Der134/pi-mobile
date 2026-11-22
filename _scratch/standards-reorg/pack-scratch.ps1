# pack-scratch.ps1 v2 — _scratch/ 物理分区打包（2026-10-06）
# 规则：按类别打进 _scratch/archives/<category>.zip，归档内保留原始相对路径。
#   - 目录型类别（evidence-packs / extracted-trees）用「目录参数」模式（v1 的 -T 列表在此类上会失败）
#   - 散落文件类别用 -T 列表模式
# 安全：每个包「先验证成员数 + 抽样哈希，再删除原件」；验证不过则不删。
# 例外（保持解包）：standards-reorg/（活动审计链）、_scratch/README.md、archives/
$ErrorActionPreference = 'Stop'
$root = 'F:\workspace\pi-mobile'
$sc   = Join-Path $root '_scratch'
$arcDir = Join-Path $sc 'archives'
$work = Join-Path $env:TEMP 'scratch-pack'
New-Item -ItemType Directory -Path $arcDir -Force | Out-Null
New-Item -ItemType Directory -Path $work -Force | Out-Null

$treeDirs = @('pi-apk','pi0851','pi0871-apk','data','x2','t','pkg','fm','doc','include','export','sdk-meta','apkchk','__pycache__')

# 1) 生成分区计划
$plan = @{}
$files = Get-ChildItem -LiteralPath $sc -Recurse -File -Force -ErrorAction SilentlyContinue
foreach ($f in $files) {
  $rel = $f.FullName.Substring($sc.Length + 1)
  if ($rel -like 'archives\*') { continue }
  $top = ($rel -split '\\')[0]
  $isTopFile = ($rel -notmatch '\\')
  if ($top -eq 'standards-reorg') { continue }
  if ($isTopFile -and $rel -eq 'README.md') { continue }
  if (-not $isTopFile) {
    if ($treeDirs -contains $top -or $top -like 'bin_*' -or $top -like 'b-*') { $cat = 'extracted-trees' } else { $cat = 'evidence-packs' }
  } else {
    $e = $f.Extension.ToLower()
    if     ($e -eq '.png') { $cat = 'loose-screenshots' }
    elseif ($e -eq '.xml') { $cat = 'loose-ui-dumps' }
    elseif ($e -in @('.txt','.log','.jsonl')) { $cat = 'loose-logs' }
    elseif ($e -in @('.tar','.tgz','.apk','.deb','.zip','.so','.xz','.gz','.3','.78','.dill')) { $cat = 'loose-binaries' }
    elseif ($e -in @('.py','.mjs','.cjs','.sh','.dart','.java')) { $cat = 'loose-probes' }
    elseif ($e -eq '.md') { $cat = 'loose-notes' }
    else { $cat = 'loose-misc' }
  }
  if (-not $plan.ContainsKey($cat)) { $plan[$cat] = New-Object System.Collections.Generic.List[string] }
  $plan[$cat].Add($rel)
}

# 2) 逐类别：打包 → 验证 → 删除
$summary = @()
foreach ($cat in ($plan.Keys | Sort-Object)) {
  $list = $plan[$cat]
  $zip = Join-Path $arcDir "$cat.zip"
  if (Test-Path -LiteralPath $zip) { Remove-Item -LiteralPath $zip -Force }

  $isDirCat = ($cat -eq 'evidence-packs' -or $cat -eq 'extracted-trees')
  if ($isDirCat) {
    $dirs = @($list | ForEach-Object { ($_ -split '\\')[0] } | Sort-Object -Unique)
    & tar.exe -a -cf $zip -C $sc @dirs
  } else {
    $listFile = Join-Path $work "$cat.list"
    $list | Set-Content -LiteralPath $listFile -Encoding utf8NoBOM
    & tar.exe -a -cf $zip -C $sc -T $listFile
  }
  if ($LASTEXITCODE -ne 0) { throw "tar failed for $cat (exit $LASTEXITCODE)" }

  # 成员数：只数「非目录项」（目录项以 / 结尾）
  $members = @(& tar.exe -tf $zip)
  $memFiles = @($members | Where-Object { $_ -and -not $_.EndsWith('/') }).Count
  $srcCount = $list.Count

  # 抽样哈希：目录型抽 3 个（首/中/尾），散落型抽 1 个
  $probes = if ($isDirCat) { @($list[0], $list[[int]($list.Count/2)], $list[$list.Count-1]) } else { @($list[0]) }
  $hashOK = $true
  foreach ($probe in $probes) {
    $tmp = Join-Path $work 'probe'
    if (Test-Path -LiteralPath $tmp) { Remove-Item -LiteralPath $tmp -Recurse -Force }
    New-Item -ItemType Directory -Path $tmp -Force | Out-Null
    & tar.exe -xf $zip -C $tmp -- $probe
    $h1 = (Get-FileHash -LiteralPath (Join-Path $sc $probe) -Algorithm SHA256).Hash
    $src = Join-Path $tmp $probe
    if (-not (Test-Path -LiteralPath $src)) { $hashOK = $false; break }
    $h2 = (Get-FileHash -LiteralPath $src -Algorithm SHA256).Hash
    if ($h1 -ne $h2) { $hashOK = $false; break }
  }

  $okCount = ($memFiles -eq $srcCount)
  $summary += [pscustomobject]@{
    Category = $cat; Mode = $(if ($isDirCat) { 'dirArgs' } else { 'listFile' })
    SrcFiles = $srcCount; ZipFileMembers = $memFiles
    CountOK = $okCount; HashOK = $hashOK
    ZipMB = [math]::Round((Get-Item -LiteralPath $zip).Length / 1MB, 1)
  }

  if ($okCount -and $hashOK) {
    foreach ($r in $list) { Remove-Item -LiteralPath (Join-Path $sc $r) -Force -ErrorAction SilentlyContinue }
    Write-Output "PACKED+VERIFIED+REMOVED: $cat ($srcCount files)"
  } else {
    Write-Output "!! KEPT (verification failed): $cat countOK=$okCount hashOK=$hashOK memFiles=$memFiles src=$srcCount"
  }
}
$summary | Format-Table -AutoSize | Out-String -Width 140

# 3) 清理空目录
Get-ChildItem -LiteralPath $sc -Directory -Recurse -Force |
  Sort-Object { $_.FullName.Length } -Descending |
  ForEach-Object {
    if (-not (Get-ChildItem -LiteralPath $_.FullName -Force -ErrorAction SilentlyContinue)) {
      Remove-Item -LiteralPath $_.FullName -Force -ErrorAction SilentlyContinue
    }
  }
'DONE'
