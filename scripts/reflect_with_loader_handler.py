import os
from pathlib import Path
"""
Inspect Types with LoaderException handling
"""

import subprocess

ps_script = """
$dllPath = "C:\\Program Files\\Microsoft Power BI Desktop\\bin\\Microsoft.PowerBI.Client.Windows.dll"
$bytes = [System.IO.File]::ReadAllBytes($dllPath)
$asm = [System.Reflection.Assembly]::Load($bytes)

try {
    $types = $asm.GetTypes()
} catch [System.Reflection.ReflectionTypeLoadException] {
    $types = $_.Exception.Types | Where-Object { $_ -ne $null }
}

$targetTypes = $types | Where-Object { $_.FullName -match "ModelingQuery|QueryLoadCalculator" }
foreach ($t in $targetTypes) {
    Write-Host "`nType: $($t.FullName)"
    $methods = $t.GetMethods([System.Reflection.BindingFlags]"Public,NonPublic,Static,Instance,DeclaredOnly")
    foreach ($m in $methods) {
        $params = $m.GetParameters() | ForEach-Object { "$($_.ParameterType.Name) $($_.Name)" }
        Write-Host "  Method: $($m.Name) ($($params -join ', '))"
    }
}
"""

res = subprocess.run(["powershell", "-Command", ps_script], capture_output=True, text=True)
print(res.stdout)
