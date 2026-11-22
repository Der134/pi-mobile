@echo off
rem Short-lived intermediate parent: this stub starts a detached leaf through an
rem intermediate cmd that exits immediately, then keeps running so the entry's hard
rem timeout fires while the leaf is still alive and reparented.
set "LEAFLOG=__LEAFLOG__"
start "r3-leaf" /min cmd /c pwsh -NoProfile -File "__PROBES__\leaf.ps1" -LogPath "%LEAFLOG%" -Seconds 300 -IntervalMs 100
ping -n 1 -w 50 127.0.0.1 >nul
ping -n 60 127.0.0.1 >nul
exit /b 0