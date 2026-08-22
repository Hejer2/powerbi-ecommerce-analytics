import os
from pathlib import Path
"""
Search assemblies in PBIDesktop for ThrowIfNotV3Model and ModelingQueryAdapter
"""

import subprocess

ps_code = """
$dllPath = "C:\\Program Files\\Microsoft Power BI Desktop\\bin\\Microsoft.PowerBI.Modeling.Engine.dll"
$bytes = [System.IO.File]::ReadAllBytes($dllPath)
$asm = [System.Reflection.Assembly]::Load($bytes)

$type = $asm.GetType("Microsoft.PowerBI.Modeling.Engine.DataModel.Utilities.DataModelExtensions")
if ($type) {
    Write-Host "Found DataModelExtensions type!"
    $methods = $type.GetMethods([System.Reflection.BindingFlags]"Public,NonPublic,Static,Instance")
    foreach ($m in $methods) {
        if ($m.Name -match "V3|Version|Throw") {
            Write-Host "Method: $($m.Name) ($($m.GetParameters() | ForEach-Object { $_.ParameterType.Name + ' ' + $_.Name }))"
        }
    }
} else {
    Write-Host "DataModelExtensions not found in Engine.dll"
}

# Search all types in Modeling.Engine and Modeling.Common for Version3 or DataModelVersion
Write-Host "`nSearching for Model Version enums/types in loaded assemblies..."
foreach ($t in $asm.GetTypes()) {
    if ($t.Name -match "ModelVersion|DataSourceVersion|MetadataVersion") {
        Write-Host "Type: $($t.FullName)"
        if ($t.IsEnum) {
            Write-Host "  Enum Values: $([System.Enum]::GetNames($t) -join ', ')"
        }
    }
}
"""

res = subprocess.run(["powershell", "-Command", ps_code], capture_output=True, text=True)
print(res.stdout)
if res.stderr:
    print("Stderr:", res.stderr)
