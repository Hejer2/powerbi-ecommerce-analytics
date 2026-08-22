# Connect to latest Analysis Services workspace

$asmPath = "C:\Program Files\Microsoft Power BI Desktop\bin\Microsoft.PowerBI.AdomdClient.dll"
$bytes = [System.IO.File]::ReadAllBytes($asmPath)
[System.Reflection.Assembly]::Load($bytes) | Out-Null

$workspacesDir = "$env:LOCALAPPDATA\Microsoft\Power BI Desktop\AnalysisServicesWorkspaces"
$portFiles = Get-ChildItem -Path $workspacesDir -Recurse -Filter "msmdsrv.port.txt" | Sort-Object LastWriteTime -Descending

if (-not $portFiles) {
    Write-Host "No port file found."
    exit 1
}

$portFile = $portFiles[0].FullName
$portBytes = [System.IO.File]::ReadAllBytes($portFile)
$port = [System.Text.Encoding]::Unicode.GetString($portBytes).Trim().Replace("`0", "")
if (-not [int]::TryParse($port, [ref]$null)) {
    $port = [System.Text.Encoding]::UTF8.GetString($portBytes).Trim().Replace("`0", "")
}

Write-Host "Connecting to Port: $port (Workspace: $([System.IO.Path]::GetFileName([System.IO.Path]::GetDirectoryName($portFile))))"

$connStr = "Data Source=localhost:$port;"
$conn = New-Object Microsoft.AnalysisServices.AdomdClient.AdomdConnection($connStr)

try {
    $conn.Open()
    Write-Host "SUCCESS: Connected to Analysis Services in-memory database!"
    Write-Host "Database Name: $($conn.Database)"

    $cmd = $conn.CreateCommand()
    $cmd.CommandText = "SELECT [TABLE_NAME] FROM `$SYSTEM.DBSCHEMA_TABLES WHERE [TABLE_TYPE] = 'TABLE'"
    $adapter = New-Object Microsoft.AnalysisServices.AdomdClient.AdomdDataAdapter($cmd)
    $ds = New-Object System.Data.DataSet
    $adapter.Fill($ds) | Out-Null
    
    Write-Host "`nLoaded Tables in VertiPaq:"
    $ds.Tables[0] | Format-Table -AutoSize
    
    $conn.Close()
} catch {
    Write-Host "Connection error: $($_.Exception.Message)"
}
