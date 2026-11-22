@echo off
"F:\flutter-sdk\bin\flutter.bat" "test" "--no-pub" "--machine" "--concurrency=1" "test/host/leader_settings_closeout_test.dart" "--name" "^first\ save\ fails\ closed\ if\ bundled\ runtime\ cannot\ be\ prepared$"
exit /b %errorlevel%
