$ErrorActionPreference='Stop'
$directory='D:\PiAndroidDispatch\pi-1.5-r3-receipts-20261106'
$old='D:\PiAndroidDispatch\pi-1.zip'
$new='D:\PiAndroidDispatch\pi-1.5-r3-receipts-20261106.zip'
$expected='b25cc94abb5be0ce0823917a09b566e28601597d0cd1289865a9fa13457f819f'
if ((Get-Item -LiteralPath $old).Directory.FullName -cne 'D:\PiAndroidDispatch') {throw 'Unexpected source directory'}
if ([IO.Path]::GetFullPath($new) -cne $new -or [IO.Path]::GetDirectoryName($new) -cne 'D:\PiAndroidDispatch') {throw 'Unexpected destination'}
if (Test-Path -LiteralPath $new) {throw 'Destination already exists'}
if ((Get-FileHash -LiteralPath $old -Algorithm SHA256).Hash.ToLowerInvariant() -ne $expected) {throw 'Archive ownership/hash not proven'}
Move-Item -LiteralPath $old -Destination $new
if (Test-Path -LiteralPath $old) {throw 'Old name still exists'}
if ((Get-FileHash -LiteralPath $new -Algorithm SHA256).Hash.ToLowerInvariant() -ne $expected) {throw 'Moved archive mismatch'}
$recordPath=Join-Path $PSScriptRoot 'DELIVERY.json'
$record=Get-Content -LiteralPath $recordPath -Raw -Encoding utf8|ConvertFrom-Json
$record.archive=$new
$json=$record|ConvertTo-Json -Depth 15
[IO.File]::WriteAllText($recordPath,$json+"`n",[Text.UTF8Encoding]::new($false))
[IO.File]::WriteAllText(($directory+'-DELIVERY.json'),$json+"`n",[Text.UTF8Encoding]::new($false))
$correction=@{oldArchive=$old;newArchive=$new;sha256=$expected;reason='Path.with_suffix treated the dot in pi-1.5 as a suffix; renamed only this owned archive, bytes unchanged';oldNameAbsent=$true;scope='Metadata/path correction, package payload unchanged'}|ConvertTo-Json
[IO.File]::WriteAllText((Join-Path $PSScriptRoot 'ARCHIVE-NAME-CORRECTION.json'),$correction+"`n",[Text.UTF8Encoding]::new($false))
$correction
