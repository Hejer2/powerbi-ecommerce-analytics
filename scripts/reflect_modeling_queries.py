import os
from pathlib import Path
"""
Apex Retail Group - Deep IL / Reflection Analysis of ModelingQueryConversions & ModelingQueryAdapter
"""

import subprocess

ps_script = """
$dllPath = "C:\\Program Files\\Microsoft Power BI Desktop\\bin\\Microsoft.PowerBI.Client.Windows.dll"
$bytes = [System.IO.File]::ReadAllBytes($dllPath)
$asm = [System.Reflection.Assembly]::Load($bytes)

Write-Host "Assembly Loaded: $($asm.FullName)"

# Search for ModelingQueryConversions
$types = $asm.GetTypes() | Where-Object { $_.Name -match "ModelingQueryConversions|ModelingQueryAdapter|QueryLoadCalculator" }

foreach ($t in $types) {
    Write-Host "`nType: $($t.FullName)"
    $methods = $t.GetMethods([System.Reflection.BindingFlags]"Public,NonPublic,Static,Instance,DeclaredOnly")
    foreach ($m in $methods) {
        $params = $m.GetParameters() | ForEach-Object { "$($_.ParameterType.Name) $($_.Name)" }
        Write-Host "  Method: $($m.Name) ($($params -join ', '))"
    }
    $ctors = $t.GetConstructors([System.Reflection.BindingFlags]"Public,NonPublic,Instance")
    foreach ($c in $ctors) {
        $params = $c.GetParameters() | ForEach-Object { "$($_.ParameterType.Name) $($_.Name)" }
        Write-Host "  Constructor: $($t.Name) ($($params -join ', '))"
    }
}
"""

res = subprocess.run(["powershell", "-Command", ps_script], capture_output=True, text=True)
print(res.stdout)
if res.stderr:
    print("Stderr:", res.stderr)
