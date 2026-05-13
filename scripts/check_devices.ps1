param(
  [string]$LogicPath = 'E:\saleae lnc\Logic.exe'
)

Write-Host "== Saleae / CMSIS-DAP device check =="
Write-Host "Logic path: $LogicPath"
if (Test-Path -LiteralPath $LogicPath) {
  Get-Item -LiteralPath $LogicPath | Select-Object FullName, Length, LastWriteTime, @{Name='ProductVersion';Expression={$_.VersionInfo.ProductVersion}}
} else {
  Write-Warning "Logic.exe not found at $LogicPath"
}

Write-Host "`n== Connected devices =="
pnputil /enum-devices /connected | Select-String -Pattern 'VID_C251|PID_F001|VID_0925|PID_3881|Saleae Logic|CMSIS|DAP|COM[0-9]+' -Context 1,5

Write-Host "`n== Logic process =="
Get-Process -Name Logic -ErrorAction SilentlyContinue | Select-Object Id, Responding, MainWindowTitle, Path

Write-Host "`n== Socket port 10429 =="
netstat -ano | Select-String -Pattern '10429'
