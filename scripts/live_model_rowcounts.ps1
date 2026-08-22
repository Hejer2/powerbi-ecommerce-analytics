# Query live Analysis Services instance for actual in-memory row counts and model state

$asmPath = "C:\Program Files\Microsoft Power BI Desktop\bin\Microsoft.PowerBI.AdomdClient.dll"
$bytes = [System.IO.File]::ReadAllBytes($asmPath)
[System.Reflection.Assembly]::Load($bytes) | Out-Null

$workspacesDir = "$env:LOCALAPPDATA\Microsoft\Power BI Desktop\AnalysisServicesWorkspaces"
$portFiles = Get-ChildItem -Path $workspacesDir -Recurse -Filter "msmdsrv.port.txt" | Sort-Object LastWriteTime -Descending

if (-not $portFiles) {
    Write-Host "No active msmdsrv.port.txt found."
    exit 1
}

$portFile = $portFiles[0].FullName
$portBytes = [System.IO.File]::ReadAllBytes($portFile)
$port = [System.Text.Encoding]::Unicode.GetString($portBytes).Trim().Replace("`0", "")
if (-not [int]::TryParse($port, [ref]$null)) {
    $port = [System.Text.Encoding]::UTF8.GetString($portBytes).Trim().Replace("`0", "")
}

Write-Host "================================================================================"
Write-Host "LIVE IN-MEMORY POWER BI MODEL QUERY & ROW COUNT VERIFICATION"
Write-Host "================================================================================"
Write-Host "Target Analysis Services Instance Port: $port"

$connStr = "Data Source=localhost:$port;"
$conn = New-Object Microsoft.AnalysisServices.AdomdClient.AdomdConnection($connStr)

try {
    $conn.Open()
    Write-Host "Status: Connected successfully to live VertiPaq Analysis Services Engine."
    Write-Host "Database / Catalog Name: $($conn.Database)"
    
    $tables = @("DimDate", "DimCustomer", "DimProduct", "DimLocation", "DimSalesChannel", "DimPaymentMethod", "FactSales", "FactReturns")
    
    Write-Host "`n--- 1. TABLE ROW COUNTS (LIVE IN-MEMORY VERTIPAQ EVALUATION) ---"
    $results = @()
    foreach ($t in $tables) {
        $count = 0
        $status = "FAIL"
        try {
            $cmd = $conn.CreateCommand()
            $cmd.CommandText = "EVALUATE { COUNTROWS('$t') }"
            $count = $cmd.ExecuteScalar()
            if ($count -gt 0) {
                $status = "PASS"
            } else {
                $status = "FAIL (Zero Rows)"
            }
        } catch {
            $count = "Error / Unprocessed"
            $status = "FAIL (Evaluation Error)"
        }
        
        $results += [PSCustomObject]@{
            "Table Name" = $t
            "Live Row Count" = $count
            "Status" = $status
        }
    }
    
    $results | Format-Table -AutoSize
    
    Write-Host "`n--- 2. LIVE DAX MEASURES VERIFICATION ---"
    try {
        $mCmd = $conn.CreateCommand()
        $mCmd.CommandText = "SELECT [MEASUREGROUP_NAME], [MEASURE_NAME], [EXPRESSION] FROM `$SYSTEM.MDSCHEMA_MEASURES WHERE [MEASUREGROUP_NAME] = '_Measures'"
        $mAdapter = New-Object Microsoft.AnalysisServices.AdomdClient.AdomdDataAdapter($mCmd)
        $mDs = New-Object System.Data.DataSet
        $mAdapter.Fill($mDs) | Out-Null
        $mCount = $mDs.Tables[0].Rows.Count
        Write-Host "Live Measures in _Measures Table: $mCount measures found."
    } catch {
        Write-Host "Measures query: $($_.Exception.Message)"
    }
    
    Write-Host "`n--- 3. LIVE RELATIONSHIPS VERIFICATION ---"
    try {
        $rCmd = $conn.CreateCommand()
        $rCmd.CommandText = "SELECT [Name], [FromTableID], [ToTableID], [IsActive] FROM `$SYSTEM.TMSCHEMA_RELATIONSHIPS"
        $rAdapter = New-Object Microsoft.AnalysisServices.AdomdClient.AdomdDataAdapter($rCmd)
        $rDs = New-Object System.Data.DataSet
        $rAdapter.Fill($rDs) | Out-Null
        $rCount = $rDs.Tables[0].Rows.Count
        Write-Host "Live Relationships in Model: $rCount active relationships found."
    } catch {
        Write-Host "Relationships query: $($_.Exception.Message)"
    }
    
    $conn.Close()
} catch {
    Write-Host "Could not connect to live instance: $($_.Exception.Message)"
}
