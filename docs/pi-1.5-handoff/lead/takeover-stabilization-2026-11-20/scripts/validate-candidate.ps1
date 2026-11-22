$ErrorActionPreference = "Stop"
$PSNativeCommandUseErrorActionPreference = $false
$root = "D:\PiAndroidTemp\workspaces\leader-stabilization-20261120-device-01"
$logs = Join-Path $root "logs"
$candidate = Join-Path $root "candidate\app-debug.apk"
$wrapper = "F:\workspace\pi-mobile\docs\pi-1.5-handoff\lead\disk-cleanup-2026-11-06\Use-ProjectTemp.cmd"
$env:JAVA_HOME = "C:\Program Files\Java\jdk-22"
$env:ANDROID_HOME = "D:\Android\sdk"
$env:ANDROID_SDK_ROOT = "D:\Android\sdk"
$env:GRADLE_USER_HOME = "F:\workspace\.gradle-home-b"
$env:PATH = "$env:JAVA_HOME\bin;$env:PATH"

try {
    $toolDir = Get-ChildItem -LiteralPath "D:\Android\sdk\build-tools" -Directory |
        Where-Object {
            (Test-Path -LiteralPath (Join-Path $_.FullName "aapt.exe")) -and
            (Test-Path -LiteralPath (Join-Path $_.FullName "apksigner.bat"))
        } |
        Sort-Object { [version]($_.Name -replace "[^0-9.].*$", "") } -Descending |
        Select-Object -First 1
    if ($null -eq $toolDir) {
        throw "No build-tools directory with both aapt and apksigner"
    }
    $aapt = Join-Path $toolDir.FullName "aapt.exe"
    $apksigner = Join-Path $toolDir.FullName "apksigner.bat"

    $badgingOutput = @(& $wrapper $aapt dump badging $candidate 2>&1)
    $badgingExit = $LASTEXITCODE
    $badgingStrings = @($badgingOutput | ForEach-Object { $_.ToString() })
    $badgingStrings | Set-Content -LiteralPath (Join-Path $logs "11-aapt-badging.log") -Encoding utf8
    if ($badgingExit -ne 0) {
        throw "aapt dump badging failed: $badgingExit"
    }

    $manifestOutput = @(& $wrapper $aapt dump xmltree $candidate AndroidManifest.xml 2>&1)
    $manifestExit = $LASTEXITCODE
    $manifestStrings = @($manifestOutput | ForEach-Object { $_.ToString() })
    $manifestStrings | Set-Content -LiteralPath (Join-Path $logs "12-aapt-manifest-debuggable.log") -Encoding utf8
    if ($manifestExit -ne 0) {
        throw "aapt manifest dump failed: $manifestExit"
    }

    $certOutput = @(& $wrapper $apksigner verify --print-certs $candidate 2>&1)
    $certExit = $LASTEXITCODE
    $certStrings = @($certOutput | ForEach-Object { $_.ToString() })
    $certStrings | Set-Content -LiteralPath (Join-Path $logs "13-apksigner-verify-print-certs.log") -Encoding utf8
    if ($certExit -ne 0) {
        throw "apksigner verification failed: $certExit"
    }

    $python = (Get-Command python.exe -ErrorAction Stop).Source
    $pythonScript = "import json,sys,zipfile; p=sys.argv[1]; z=zipfile.ZipFile(p,'r'); bad=z.testzip(); names=z.namelist(); z.close(); abi_dirs=sorted(set(n.split('/')[1] for n in names if n.startswith('lib/') and len(n.split('/')) >= 3)); native_entries=sorted(n for n in names if n.startswith('lib/') and n.endswith('.so')); result={'apk':p,'testzip':bad,'zipOk':bad is None,'abiDirectories':abi_dirs,'nativeLibraryCount':len(native_entries),'nativeLibrariesByAbi':{abi:sum(1 for n in native_entries if n.startswith('lib/'+abi+'/')) for abi in abi_dirs},'arm64Only':abi_dirs == ['arm64-v8a']}; print(json.dumps(result,indent=2))"
    $zipOutput = @(& $python -I -c $pythonScript $candidate 2>&1)
    $zipExit = $LASTEXITCODE
    $zipStrings = @($zipOutput | ForEach-Object { $_.ToString() })
    $zipStrings | Set-Content -LiteralPath (Join-Path $logs "14-python-zip-and-abi.json") -Encoding utf8
    if ($zipExit -ne 0) {
        throw "Python ZIP validation failed: $zipExit"
    }
    $zipResult = ($zipStrings -join [Environment]::NewLine) | ConvertFrom-Json

    $packageLine = $badgingStrings | Where-Object { $_ -match "^package: name=" } | Select-Object -First 1
    $applicationId = [regex]::Match($packageLine, "name='([^']+)'").Groups[1].Value
    $versionCode = [regex]::Match($packageLine, "versionCode='([^']+)'").Groups[1].Value
    $versionName = [regex]::Match($packageLine, "versionName='([^']+)'").Groups[1].Value
    $nativeLine = $badgingStrings | Where-Object { $_ -match "^native-code:" } | Select-Object -First 1
    $badgingAbis = @([regex]::Matches($nativeLine, "'([^']+)'") | ForEach-Object { $_.Groups[1].Value })
    $debuggableLine = $manifestStrings | Where-Object { $_ -match "android:debuggable" } | Select-Object -First 1
    $debuggable = ($debuggableLine -match "0xffffffff|\(type 0x12\)0x1\b|=true\b")
    $certDnLine = $certStrings | Where-Object { $_ -match "Signer #1 certificate DN:" } | Select-Object -First 1
    $certSha256Line = $certStrings | Where-Object { $_ -match "Signer #1 certificate SHA-256 digest:" } | Select-Object -First 1
    $androidDebugCertificate = ($certDnLine -match "CN=Android Debug" -and $certDnLine -match "O=Android" -and $certDnLine -match "C=US")

    $checks = [ordered]@{
        applicationIdExpected = "com.pipocket.pipoc.debug"
        applicationIdActual = $applicationId
        applicationIdPass = ($applicationId -eq "com.pipocket.pipoc.debug")
        versionNameExpected = "1.4.4-debug"
        versionNameActual = $versionName
        versionNamePass = ($versionName -eq "1.4.4-debug")
        versionCodeExpected = "253"
        versionCodeActual = $versionCode
        versionCodePass = ($versionCode -eq "253")
        debuggableExpected = $true
        debuggableActual = $debuggable
        debuggablePass = $debuggable
        debuggableEvidenceLine = $debuggableLine
        badgingNativeLine = $nativeLine
        badgingAbis = $badgingAbis
        badgingArm64OnlyPass = (@($badgingAbis).Count -eq 1 -and $badgingAbis[0] -eq "arm64-v8a")
        zipAbiDirectories = @($zipResult.abiDirectories)
        zipArm64OnlyPass = [bool]$zipResult.arm64Only
        zipTestzipResult = $zipResult.testzip
        zipPass = [bool]$zipResult.zipOk
        nativeLibraryCount = $zipResult.nativeLibraryCount
        certificateDnLine = $certDnLine
        certificateSha256Line = $certSha256Line
        androidDebugCertificatePass = $androidDebugCertificate
        apksignerExitCode = $certExit
        aaptBadgingExitCode = $badgingExit
        aaptManifestExitCode = $manifestExit
        pythonExitCode = $zipExit
        buildToolsDirectory = $toolDir.FullName
    }
    $checks.allIdentityAndPackageChecksPass = (
        $checks.applicationIdPass -and
        $checks.versionNamePass -and
        $checks.versionCodePass -and
        $checks.debuggablePass -and
        $checks.badgingArm64OnlyPass -and
        $checks.zipArm64OnlyPass -and
        $checks.zipPass -and
        $checks.androidDebugCertificatePass
    )
    $checks | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath (Join-Path $logs "15-package-validation-result.json") -Encoding utf8

    "AAPT_BADGING_PACKAGE_LINE=$packageLine"
    "AAPT_BADGING_NATIVE_LINE=$nativeLine"
    "MANIFEST_DEBUGGABLE_LINE=$debuggableLine"
    "APKSIGNER_CERT_DN=$certDnLine"
    "APKSIGNER_CERT_SHA256=$certSha256Line"
    "ZIP_AND_ABI="
    $zipStrings
    $checks | ConvertTo-Json -Depth 6
    if (-not $checks.allIdentityAndPackageChecksPass) {
        throw "FAIL: APK identity or package validation failed; candidate will be removed"
    }
}
catch {
    $failure = [ordered]@{
        failedAt = (Get-Date).ToString("o")
        error = $_.Exception.Message
        candidatePath = $candidate
        candidateExistedBeforeCleanup = (Test-Path -LiteralPath $candidate -PathType Leaf)
    }
    if ($failure.candidateExistedBeforeCleanup) {
        Remove-Item -LiteralPath $candidate -Force
    }
    $failure.candidateExistsAfterCleanup = (Test-Path -LiteralPath $candidate -PathType Leaf)
    $failure | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $logs "15-package-validation-failure-cleanup.json") -Encoding utf8
    throw
}
