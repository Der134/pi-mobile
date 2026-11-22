@echo off
"F:\flutter-sdk\bin\flutter.bat" "test" "--no-pub" "--machine" "--concurrency=1" "test/host/r2_gate_missing_done_test.dart" "--name" "^gate\ probe\ missing\ terminal\ state$"
exit /b %errorlevel%
