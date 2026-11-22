@echo off
rem Controlled runner stand-in that emits a believable machine stream so the exit gates can
rem be exercised with a real root process. STUB_CASE / STUB_EXIT / STUB_LEAK / STUB_SLEEP
rem come from the environment and are set by the gate driver.
echo {"protocolVersion":"0.1.1","type":"start","time":0}
echo {"suite":{"id":0,"platform":"vm","path":"stub"},"type":"suite","time":0}
echo {"test":{"id":3,"name":"%STUB_CASE%","suiteID":0,"groupIDs":[],"metadata":{},"line":1,"column":1,"url":null},"type":"testStart","time":10}
echo {"testID":3,"result":"success","skipped":false,"hidden":false,"type":"testDone","time":20}
echo {"success":true,"type":"done","time":30}
if "%STUB_LEAK%"=="1" start "" /b pwsh -NoProfile -Command "Start-Sleep -Seconds 180"
if "%STUB_SLEEP%"=="" goto done
ping -n %STUB_SLEEP% 127.0.0.1 >nul
:done
exit /b %STUB_EXIT%
