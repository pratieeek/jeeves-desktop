# Run in PowerShell from repo folder:  .\scripts\install-windows.ps1
$dst="$env:LOCALAPPDATA\JeevesDesktop"; New-Item -ItemType Directory -Force $dst | Out-Null
Copy-Item jeeves.py,$dst -Force; Copy-Item jeeves_desktop $dst -Recurse -Force
Write-Host "Installed. Run: py $dst\jeeves.py  then open http://127.0.0.1:8770"
