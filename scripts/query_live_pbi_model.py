from pathlib import Path
"""
Apex Retail Group - Live In-Memory Power BI Model Data Verifier
Connects directly to the running local Analysis Services instance of Power BI Desktop
via its local port and executes live DMV / DAX queries to retrieve actual in-memory row counts.
"""

import os
import glob
import subprocess

LOCAL_APPDATA = os.environ.get("LOCALAPPDATA", r"C:\Users\user\AppData\Local")
WORKSPACES_DIR = os.path.join(LOCAL_APPDATA, r"Microsoft\Power BI Desktop\AnalysisServicesWorkspaces")

port_files = glob.glob(os.path.join(WORKSPACES_DIR, "**", "msmdsrv.port.txt"), recursive=True)
port_files.sort(key=lambda f: os.path.getmtime(f), reverse=True)

if not port_files:
    print("No active msmdsrv.port.txt found in AnalysisServicesWorkspaces.")
    exit(1)

newest_port_file = port_files[0]
with open(newest_port_file, "r", encoding="utf-16le", errors="ignore") as f:
    port_text = f.read().strip().replace("\x00", "")

# In some cases encoding is utf-8 or ascii
if not port_text.isdigit():
    with open(newest_port_file, "r", encoding="utf-8", errors="ignore") as f:
        port_text = f.read().strip().replace("\x00", "")

print(f"Found active Analysis Services Port File: {newest_port_file}")
print(f"Active Analysis Services Port: {port_text}")

# Execute PowerShell to query Analysis Services via OleDb/ADOMD using standard connection string
ps_script = f"""
$port = "{port_text}"
$connStr = "Provider=MSOLAP;Data Source=localhost:$port;Initial Catalog="

try {{
    $conn = New-Object System.Data.OleDb.OleDbConnection($connStr)
    $conn.Open()
    Write-Host "Connected successfully to local Analysis Services on port $port."

    # Get Catalog / Database Name
    $dbName = $conn.Database
    Write-Host "Database/Catalog: $dbName"

    # Query DMV for tables and row counts
    $cmd = $conn.CreateCommand()
    $cmd.CommandText = "SELECT [Name], [Description] FROM $SYSTEM.TMSCHEMA_TABLES WHERE [Name] <> '_Measures'"
    $adapter = New-Object System.Data.OleDb.OleDbDataAdapter($cmd)
    $ds = New-Object System.Data.DataSet
    $adapter.Fill($ds) | Out-Null

    $tables = $ds.Tables[0]
    Write-Host "`n--- LIVE IN-MEMORY TABLES & ROW COUNTS ---"
    
    $results = @()
    foreach ($row in $tables.Rows) {{
        $tName = $row["Name"]
        
        # Run DAX COUNTROWS
        try {{
            $daxCmd = $conn.CreateCommand()
            $daxCmd.CommandText = "EVALUATE {{ COUNTROWS('$tName') }}"
            $val = $daxCmd.ExecuteScalar()
            $results += [PSCustomObject]@{{ Table = $tName; RowCount = $val; Status = "PASS" }}
        }} catch {{
            $results += [PSCustomObject]@{{ Table = $tName; RowCount = "Error/Unprocessed"; Status = "FAIL" }}
        }}
    }}
    
    # Query _Measures count
    try {{
        $daxMeasuresCmd = $conn.CreateCommand()
        $daxMeasuresCmd.CommandText = "SELECT [Name], [DisplayFolder], [Expression] FROM $SYSTEM.TMSCHEMA_MEASURES"
        $mAdapter = New-Object System.Data.OleDb.OleDbDataAdapter($daxMeasuresCmd)
        $mDs = New-Object System.Data.DataSet
        $mAdapter.Fill($mDs) | Out-Null
        $mCount = $mDs.Tables[0].Rows.Count
        Write-Host "`nLive DAX Measures Count: $mCount"
    }} catch {{
        Write-Host "Could not query measures DMV: $_"
    }}

    # Query Relationships count
    try {{
        $daxRelCmd = $conn.CreateCommand()
        $daxRelCmd.CommandText = "SELECT [Name], [FromTableID], [ToTableID], [IsActive] FROM $SYSTEM.TMSCHEMA_RELATIONSHIPS"
        $rAdapter = New-Object System.Data.OleDb.OleDbDataAdapter($daxRelCmd)
        $rDs = New-Object System.Data.DataSet
        $rAdapter.Fill($rDs) | Out-Null
        $rCount = $rDs.Tables[0].Rows.Count
        Write-Host "Live Relationships Count: $rCount"
    }} catch {{
        Write-Host "Could not query relationships DMV: $_"
    }}

    $conn.Close()
    
    $results | Format-Table -AutoSize
    
}} catch {{
    Write-Host "Direct OleDb Connection Failed: $_"
}}
"""

res = subprocess.run(["powershell", "-Command", ps_script], capture_output=True, text=True)
print(res.stdout)
if res.stderr:
    print("Stderr:", res.stderr)
