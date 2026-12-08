# setup_rbac.ps1
# Menerapkan RBAC (sql/security/01_rbac.sql) lalu menjalankan uji least privilege
# (sql/security/02_rbac_test.sql). Hasil uji dicatat di logs/rbac_YYYYMMDD.log.
#   powershell -ExecutionPolicy Bypass -File scripts\setup_rbac.ps1

. "$PSScriptRoot\common.ps1"
try {
    Test-DbContainer
    $cfg = Get-DbConfig
    $db = $cfg['DWH_DB']; $user = $cfg['DWH_ADMIN_USER']
    $sqlDir = Join-Path $Global:ProjectRoot 'sql\security'

    docker cp (Join-Path $sqlDir '01_rbac.sql') "$($Global:Container):/tmp/01_rbac.sql" | Out-Null
    docker exec $Global:Container psql -U $user -d $db -v ON_ERROR_STOP=1 -q -f /tmp/01_rbac.sql
    if ($LASTEXITCODE -ne 0) { throw '01_rbac.sql gagal' }
    Write-OpsLog rbac INFO 'Role etl_writer, bi_reader, analyst, auditor dan hak aksesnya diterapkan'

    docker cp (Join-Path $sqlDir '02_rbac_test.sql') "$($Global:Container):/tmp/02_rbac_test.sql" | Out-Null
    $rows = docker exec $Global:Container psql -U $user -d $db -v ON_ERROR_STOP=1 -q -At -F '|' -f /tmp/02_rbac_test.sql
    if ($LASTEXITCODE -ne 0) { throw '02_rbac_test.sql gagal' }
    $fail = 0
    foreach ($r in ($rows | Where-Object { $_ -match '^\d+\|' })) {
        $c = $r -split '\|'
        if ($c[5] -ne 'LULUS') { $fail++ }
        Write-OpsLog rbac INFO ("Uji {0,2}: {1,-10} {2,-55} harap={3,-9} aktual={4,-9} {5}" -f $c[0], $c[1], $c[2], $c[3], $c[4], $c[5])
    }
    if ($fail -gt 0) { throw "$fail uji RBAC gagal" }
    Write-OpsLog rbac INFO 'Semua uji least privilege LULUS'
    exit 0
}
catch {
    Write-OpsLog rbac ERROR "RBAC GAGAL: $($_.Exception.Message)"
    exit 1
}
