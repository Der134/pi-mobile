$ErrorActionPreference='Stop'
$source='F:\workspace\pi-mobile\docs\pi-1.5-handoff\deepseek-workers\DS1-after-lead16-R3\entry\Run-IsolatedHostCase.ps1'
$text=Get-Content -LiteralPath $source -Encoding utf8 -Raw
$start=$text.IndexOf('if ($jobHandle -ne [IntPtr]::Zero -and $summary.job.handshake)')
$end=$text.IndexOf('# ---------------- poll ----------------')
if ($start -lt 0 -or $end -le $start) {throw 'Handshake boundaries missing'}
$block=[scriptblock]::Create($text.Substring($start,$end-$start))
$jobHandle=[IntPtr]1
$summary=@{job=@{handshake=$false;assigned=$false;error=$null}}
$allowTreeOnly=$false
$goFlag='CONTROLLED_NO_FILE'
$script:wroteGo=$false
function Set-Content {param($LiteralPath,$Value,$Encoding) if ($LiteralPath -ne 'CONTROLLED_NO_FILE') {throw 'Unexpected path'}; $script:wroteGo=$true}
function Emit-And-Exit {param($code,$reason) throw ('Unexpected gate exit '+$code)}
& $block
if (-not $script:wroteGo) {throw 'Original fail-open shape not reproduced'}
$result=@{handshake=$false;assigned=$false;allowTreeOnly=$false;originalWritesGo=$script:wroteGo;scope='Exact original handshake block; Set-Content replaced by in-memory observation, no Job API/process/file-control signal execution'}
[IO.File]::WriteAllText((Join-Path $PSScriptRoot 'HANDSHAKE-CHECK.json'),($result|ConvertTo-Json),[Text.UTF8Encoding]::new($false))
$result|ConvertTo-Json -Compress
