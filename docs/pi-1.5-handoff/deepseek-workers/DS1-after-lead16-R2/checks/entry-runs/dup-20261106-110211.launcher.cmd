@echo off
"F:\flutter-sdk\bin\flutter.bat" "test" "--no-pub" "--machine" "--concurrency=1" "test/host/r2_gate_duplicate_name_test.dart" "--name" "^gate\ probe\ duplicate\ name$"
exit /b %errorlevel%
