# Query live Power BI Desktop Tabular Model via Microsoft.PowerBI.AdomdClient

$binDir = "C:\Program Files\Microsoft Power BI Desktop\bin"
[System.Reflection.Assembly]::LoadFrom("$binDir\Microsoft.PowerBI.AdomdClient.dll") | Out-Null

$workspacesDir = "$env:LOCALAPPDATA\Microsoft\Power BI Desktop\AnalysisServicesWorkspaces"
$portFiles = Get-ChildItem -Path $workspacesDir -Recurse -Filter "msmdsrv.port.txt" | Sort-Object LastWriteTime -Descending

if (-not $portFiles) {
    Write-Host "No active msmdsrv.port.txt found."
    exit 1
}

$portFile = $portFiles[0].FullName
# Read raw bytes and decode port properly
$portBytes = [System.IO.File]::ReadAllBytes($portFile)
$port = [System.Text.Encoding]::Unicode.GetString($portBytes).Trim().Replace("`0", "")
if (-not [int]::TryParse($port, [ref]$null)) {
    $port = [System.Text.Encoding]::UTF8.GetString($portBytes).Trim().Replace("`0", "")
}

Write-Host "Connecting to Analysis Services Tabular Model on port: $port"

$connStr = "Data Source=localhost:$port"
$adomdConn = New-Object Microsoft.PowerBI.AdomdClient.AdomdConnection($connStr)

try {
    $adomdConn.Open()
    Write-Host "Connected successfully! Database: $($adomdConn.Database)"
    
    $targetTables = @("DimDate", "DimCustomer", "DimProduct", "DimLocation", "DimSalesChannel", "DimPaymentMethod", "FactSales", "FactReturns")

    Write-Host "`n=== 1. LIVE MODEL TABLES & ROW COUNTS ==="
    $tableResults = @()
    foreach ($tName in $targetTables) {
        $rowCount = 0
        $status = "FAIL"
        
        try {
            $cmd = $adomdConn.CreateCommand()
            $cmd.CommandText = "EVALUATE { COUNTROWS('$tName') }"
            $rowCount = $cmd.ExecuteScalar()
            if ($rowCount -gt 0) {
                $status = "PASS"
            } else {
                $status = "ZERO_ROWS"
            }
        } catch {
            $rowCount = "Error: $($_.Exception.Message)"
            $status = "QUERY_ERROR"
        }
        
        $tableResults += [PSCustomObject]@{
            Table = $tName
            ActualRowCount = $rowCount
            Status = $status
        }
    }

    $tableResults | Format-Table -AutoSize

    Write-Host "`n=== 2. LIVE DAX MEASURES AUDIT ==="
    try {
        $mCmd = $adomdConn.CreateCommand()
        $mCmd.CommandText = "SELECT [MEASURE_NAME], [DESCRIPTION] FROM `$SYSTEM.MDSCHEMA_MEASURES WHERE [MEASUREGROUP_NAME] = '_Measures'"
        $mAdapter = New-Object Microsoft.PowerBI.AdomdClient.AdomdDataAdapter($mCmd)
        $mDs = New-Object System.Data.DataSet
        $mAdapter.Fill($mDs) | Out-Null
        $mCount = $mDs.Tables[0].Rows.Count
        Write-Host "Live DAX Measures in Model: $mCount"
    } catch {
        Write-Host "Measures check: $($_.Exception.Message)"
    }

    $adomdConn.Close()
} catch {
    Write-Host "Connection error: $($_.Exception.Message)"
}
