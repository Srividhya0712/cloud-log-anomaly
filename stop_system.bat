@echo off
REM Cleanup Script - Stops all services
echo ========================================
echo  Stopping All Services
echo ========================================
echo.

echo [1/3] Stopping Python services...
taskkill /F /IM python.exe /T >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo   Stopped Python processes
) else (
    echo   No Python processes running
)

echo [2/3] Stopping Kafka server...
taskkill /F /FI "WINDOWTITLE eq Kafka Server*" >nul 2>&1
taskkill /F /FI "IMAGENAME eq java.exe" /FI "WINDOWTITLE eq *kafka*" >nul 2>&1
echo   Stopped Kafka processes

echo [3/3] Stopping Zookeeper...
taskkill /F /FI "WINDOWTITLE eq Zookeeper Server*" >nul 2>&1
taskkill /F /FI "IMAGENAME eq java.exe" /FI "WINDOWTITLE eq *zookeeper*" >nul 2>&1
echo   Stopped Zookeeper processes

echo.
echo ========================================
echo  All Services Stopped
echo ========================================
echo.
echo Now run: start_system.bat
echo.
pause
