$ErrorActionPreference='Continue'
$sdk='D:\Android\sdk'; $ws='D:\PiAndroidTemp\workspaces\DS2-20261106-113612-r37jd'
$env:ANDROID_HOME=$sdk; $env:ANDROID_SDK_ROOT=$sdk
$env:ANDROID_AVD_HOME="$ws\work\avd"; $env:ANDROID_USER_HOME="$ws\work\android-user"
New-Item -ItemType Directory -Force -Path $env:ANDROID_AVD_HOME,$env:ANDROID_USER_HOME | Out-Null
'no' | & "$sdk\cmdline-tools\latest\bin\avdmanager.bat" create avd -n ds2r3 -k 'system-images;android-36;google_apis;x86_64' -d pixel_5 -f 2>&1 | Out-String
& "$sdk\emulator\emulator.exe" -avd ds2r3 -port 5606 -memory 4096 -cores 4 -no-window -no-snapshot -no-boot-anim -gpu swiftshader_indirect -no-audio -no-metrics 2>&1
