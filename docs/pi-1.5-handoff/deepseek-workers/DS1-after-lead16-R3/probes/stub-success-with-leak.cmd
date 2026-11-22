@echo off
rem Emits a successful machine stream, then leaves a long-lived child behind so the
rem cleanup gate can be exercised with a real owned process.
echo {"protocolVersion":"0.1.1","type":"start","time":0}
echo {"suite":{"id":0,"platform":"vm","path":"stub"},"type":"suite","time":0}
echo {"test":{"id":3,"name":"stub single case","suiteID":0,"groupIDs":[],"metadata":{},"line":1,"column":1,"url":null},"type":"testStart","time":10}
echo {"testID":3,"result":"success","skipped":false,"hidden":false,"type":"testDone","time":20}
echo {"success":true,"type":"done","time":30}
start "" /b pwsh -NoProfile -Command "Start-Sleep -Seconds 180"
ping -n 1 -w 100 127.0.0.1 >nul
exit /b 0
