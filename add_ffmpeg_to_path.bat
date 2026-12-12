@echo off
REM Add FFmpeg to PATH using Registry (no truncation)

echo Adding C:\ffmpeg\bin to PATH...

REM Use PowerShell to modify registry properly
powershell -Command "$currentPath = [Environment]::GetEnvironmentVariable('Path', 'User'); if ($currentPath -notlike '*C:\ffmpeg\bin*') { [Environment]::SetEnvironmentVariable('Path', $currentPath + ';C:\ffmpeg\bin', 'User'); Write-Host 'SUCCESS: FFmpeg added to PATH!' } else { Write-Host 'INFO: FFmpeg already in PATH' }"

echo.
echo Please close this CMD and open a NEW one!
echo Then test: ffmpeg -version
echo.
pause
