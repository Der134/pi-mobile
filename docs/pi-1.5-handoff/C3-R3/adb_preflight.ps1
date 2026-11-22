$procs = Get-CimInstance Win32_Process -Filter "Name='adb.exe'" | Select-Object ProcessId,CommandLine
$procs | ConvertTo-Json -Depth 3 | Set-Content -Encoding utf8 'F:\workspace\pi-mobile\docs\pi-1.5-handoff\C3-R3\adb-processes.json'
& 'D:\Android\sdk\platform-tools\adb.exe' devices -l
& 'D:\Android\sdk\platform-tools\adb.exe' -s 3B1647011PA00000 shell pm list packages com.pipocket.pipoc.debug
& 'D:\Android\sdk\platform-tools\adb.exe' -s 3B1647011PA00000 reverse --list
