# DS1-R4 debug: is the KILL_ON_JOB_CLOSE limit actually set? Compare nested vs top-level struct assignment.
$ErrorActionPreference = 'Stop'
$entry = 'D:\PiAndroidTemp\workspaces\DS-R-20261106135656-aa32\repro\ds1r4\root/entry/Run-IsolatedHostCase-R4.ps1'
$text = Get-Content -LiteralPath $entry -Raw
$m = [regex]::Match($text, "using System;[\s\S]*?\n'@")
if (-not $m.Success) { throw 'type definition block not found in entry' }
$typeDef = $m.Value -replace "\r?\n'@$", ''
Add-Type -TypeDefinition $typeDef
$out = [ordered]@{}
$ext = New-Object Ds1Job+EXTENDED_LIMIT
$ext.BasicLimitInformation.LimitFlags = 0x2000
$out.nestedAssignmentReadback = [int64]$ext.BasicLimitInformation.LimitFlags
$out.sizeOfExtendLimit = [Runtime.InteropServices.Marshal]::SizeOf($ext)
$basic = New-Object Ds1Job+BASIC_LIMIT
$basic.LimitFlags = 0x2000
$out.basicDirectReadback = [int64]$basic.LimitFlags
$ext2 = New-Object Ds1Job+EXTENDED_LIMIT
$ext2.BasicLimitInformation = $basic
$out.topLevelAssignmentReadback = [int64]$ext2.BasicLimitInformation.LimitFlags
# real job: set via top-level assignment, then query the limit flags back
$job = [Ds1Job]::CreateJobObject([IntPtr]::Zero, $null)
$p = [Runtime.InteropServices.Marshal]::AllocHGlobal([Runtime.InteropServices.Marshal]::SizeOf($ext2))
try {
  [Runtime.InteropServices.Marshal]::StructureToPtr($ext2, $p, $false)
  $set = [Ds1Job]::SetInformationJobObject($job, 9, $p, [uint32][Runtime.InteropServices.Marshal]::SizeOf($ext2))
  $out.setTopLevel = $set
  $out.setTopLevelWin32 = [Runtime.InteropServices.Marshal]::GetLastWin32Error()
} finally { [Runtime.InteropServices.Marshal]::FreeHGlobal($p) }
$q = New-Object Ds1Job+EXTENDED_LIMIT
$p2 = [Runtime.InteropServices.Marshal]::AllocHGlobal([Runtime.InteropServices.Marshal]::SizeOf($q))
try {
  [Runtime.InteropServices.Marshal]::StructureToPtr($q, $p2, $false)
  $ret = [uint32]0
  $qok = [Ds1Job]::QueryInformationJobObject($job, 9, $p2, [uint32][Runtime.InteropServices.Marshal]::SizeOf($q), [ref]$ret)
  $back = [Runtime.InteropServices.Marshal]::PtrToStructure($p2, [type]'Ds1Job+EXTENDED_LIMIT')
  $out.queryOk = $qok
  $out.queryFlags = [int64]$back.BasicLimitInformation.LimitFlags
  $out.queryRetLen = [int]$ret
} finally { [Runtime.InteropServices.Marshal]::FreeHGlobal($p2) }
[Ds1Job]::CloseHandle($job) | Out-Null
# also test the nested-assignment variant end to end
$job2 = [Ds1Job]::CreateJobObject([IntPtr]::Zero, $null)
$p3 = [Runtime.InteropServices.Marshal]::AllocHGlobal([Runtime.InteropServices.Marshal]::SizeOf($ext))
try {
  [Runtime.InteropServices.Marshal]::StructureToPtr($ext, $p3, $false)
  $set2 = [Ds1Job]::SetInformationJobObject($job2, 9, $p3, [uint32][Runtime.InteropServices.Marshal]::SizeOf($ext))
  $out.setNested = $set2
} finally { [Runtime.InteropServices.Marshal]::FreeHGlobal($p3) }
$q2 = New-Object Ds1Job+EXTENDED_LIMIT
$p4 = [Runtime.InteropServices.Marshal]::AllocHGlobal([Runtime.InteropServices.Marshal]::SizeOf($q2))
try {
  [Runtime.InteropServices.Marshal]::StructureToPtr($q2, $p4, $false)
  $ret2 = [uint32]0
  $qok2 = [Ds1Job]::QueryInformationJobObject($job2, 9, $p4, [uint32][Runtime.InteropServices.Marshal]::SizeOf($q2), [ref]$ret2)
  $back2 = [Runtime.InteropServices.Marshal]::PtrToStructure($p4, [type]'Ds1Job+EXTENDED_LIMIT')
  $out.queryOkNested = $qok2
  $out.queryFlagsNested = [int64]$back2.BasicLimitInformation.LimitFlags
} finally { [Runtime.InteropServices.Marshal]::FreeHGlobal($p4) }
[Ds1Job]::CloseHandle($job2) | Out-Null
$out | ConvertTo-Json -Depth 5
