@echo off
"F:\flutter-sdk\bin\flutter.bat" "test" "--no-pub" "--machine" "--concurrency=1" "test/host/leader_settings_closeout_test.dart" "--name" "^first\ save\ prepares\ bundled\ runtime\ then\ takes\ the\ common\ lock$"
exit /b %errorlevel%
