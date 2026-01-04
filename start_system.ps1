# Cloud Log Anomaly Detection - System Startup Script
# This script starts all required services in the correct order

Write-Host "========================================" -ForegroundColor Cyan
Write-Host " Cloud Log Anomaly Detection System" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Set location to project directory
Set-Location $PSScriptRoot

# Function to open a new terminal and run a command
function Start-ServiceInNewTerminal {
    param(
        [string]$Title,
        [string]$Command
    )
    Write-Host "[STARTING] $Title..." -ForegroundColor Yellow
    Start-Process powershell -ArgumentList "-NoExit", "-Command", "& {Write-Host '$Title' -ForegroundColor Green; $Command}"
}

# Step 1: Start Zookeeper
Write-Host "[1/4] Starting Zookeeper..." -ForegroundColor Green
Start-ServiceInNewTerminal -Title "Zookeeper Server" -Command ".\kafka_2.13-3.8.1\bin\windows\zookeeper-server-start.bat .\kafka_2.13-3.8.1\config\zookeeper.properties"
Write-Host "      Waiting 15 seconds for Zookeeper to start..." -ForegroundColor Gray
Start-Sleep -Seconds 15

# Step 2: Start Kafka
Write-Host "[2/4] Starting Kafka Server..." -ForegroundColor Green
Start-ServiceInNewTerminal -Title "Kafka Server" -Command ".\kafka_2.13-3.8.1\bin\windows\kafka-server-start.bat .\kafka_2.13-3.8.1\config\server.properties"
Write-Host "      Waiting 20 seconds for Kafka to start..." -ForegroundColor Gray
Start-Sleep -Seconds 20

# Step 3: Start Dashboard Server
Write-Host "[3/4] Starting Dashboard Server..." -ForegroundColor Green
Start-ServiceInNewTerminal -Title "Dashboard Server" -Command "python dashboard_server.py"
Write-Host "      Waiting 5 seconds for Dashboard to start..." -ForegroundColor Gray
Start-Sleep -Seconds 5

# Step 4: Start Log Producer
Write-Host "[4/4] Starting Log Producer..." -ForegroundColor Green
Start-ServiceInNewTerminal -Title "Log Producer" -Command "python kafka_pipeline\producer.py"
Write-Host "      Waiting 3 seconds for Producer to connect..." -ForegroundColor Gray
Start-Sleep -Seconds 3

# Open Dashboard in Browser
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host " All Services Started!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Opening dashboard in browser..." -ForegroundColor Yellow
Start-Process "http://localhost:5000"

Write-Host ""
Write-Host "Dashboard URL: http://localhost:5000" -ForegroundColor Cyan
Write-Host ""
Write-Host "To stop all services:" -ForegroundColor Yellow
Write-Host "  1. Close all the terminal windows that opened" -ForegroundColor Gray
Write-Host "  2. Or press Ctrl+C in each window" -ForegroundColor Gray
Write-Host ""
Write-Host "Press any key to exit this window..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
