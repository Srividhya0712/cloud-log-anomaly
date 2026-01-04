# Cleanup Script - Stops all services
Write-Host "========================================"  -ForegroundColor Red
Write-Host " Stopping All Services" -ForegroundColor Red
Write-Host "========================================" -ForegroundColor Red
Write-Host ""

# Stop Python processes
Write-Host "[1/3] Stopping Python services..." -ForegroundColor Green
$pythonProcs = Get-Process -Name "python" -ErrorAction SilentlyContinue
if ($pythonProcs) {
    $pythonProcs | Stop-Process -Force
    Write-Host "  Stopped Python processes" -ForegroundColor Gray
} else {
    Write-Host "  No Python processes running" -ForegroundColor Gray
}
Start-Sleep -Seconds 2

# Stop Kafka
Write-Host "[2/3] Stopping Kafka server..." -ForegroundColor Green
$kafkaProcs = Get-WmiObject Win32_Process -Filter "name='java.exe'" | Where-Object { $_.CommandLine -like "*kafka.Kafka*" }
if ($kafkaProcs) {
    $kafkaProcs | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
    Write-Host "  Stopped Kafka processes" -ForegroundColor Gray
} else {
    Write-Host "  No Kafka processes running" -ForegroundColor Gray
}
Start-Sleep -Seconds 2

# Stop Zookeeper
Write-Host "[3/3] Stopping Zookeeper..." -ForegroundColor Green
$zkProcs = Get-WmiObject Win32_Process -Filter "name='java.exe'" | Where-Object { $_.CommandLine -like "*zookeeper*" }
if ($zkProcs) {
    $zkProcs | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
    Write-Host "  Stopped Zookeeper processes" -ForegroundColor Gray
} else {
    Write-Host "  No Zookeeper processes running" -ForegroundColor Gray
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host " All Services Stopped" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "Now run: start_system.ps1" -ForegroundColor Cyan
Write-Host ""
