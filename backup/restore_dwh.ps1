# restore_dwh.ps1
# Memulihkan Data Warehouse dari file backup pg_dump, lalu mencocokkan jumlah baris.
#   Uji pemulihan ke database terpisah (aman, database utama tidak disentuh):
#     powershell -ExecutionPolicy Bypass -File backup\restore_dwh.ps1
#   Pemulihan sungguhan ke database utama (setelah kerusakan):
#     powershell -ExecutionPolicy Bypass -File backup\restore_dwh.ps1 -TargetDb cyber_dwh -Force
#
# Tanpa -File, backup terbaru di folder backup/ yang dipakai.
# Integritas file dicek terhadap SHA-256 yang dibuat backup_dwh.ps1 sebelum restore.

param(
    [string]$File = '',
    [string]$TargetDb = 'cyber_dwh_restore',
    [switch]$Force
)
. "$PSScriptRoot\..\scripts\common.ps1"

$tables = 'dw.dim_date','dw.dim_vendor','dw.dim_product','dw.dim_lifecycle','dw.dim_attack_technique',
          'dw.dim_software','dw.dim_threat_group','dw.fact_vulnerability','dw.fact_product_lifecycle',
          'dw.fact_cve_attack_mapping','meta.etl_run','meta.data_lineage'

try {
    Test-DbContainer
    $cfg = Get-DbConfig
    $db = $cfg['DWH_DB']; $user = $cfg['DWH_ADMIN_USER']
    if (-not $File) {
        $latest = Get-ChildItem (Join-Path $Global:ProjectRoot 'backup') -Filter 'cyber_dwh_*.dump' | Sort-Object LastWriteTime -Descending | Select-Object -First 1
        if (-not $latest) { throw 'Belum ada file backup di folder backup/' }
        $File = $latest.FullName
    }
    $name = Split-Path $File -Leaf
    if ($TargetDb -eq $db -and -not $Force) { throw "Restore ke database utama ($db) butuh parameter -Force" }

    $sumFile = "$File.sha256"
    if (Test-Path $sumFile) {
        $expected = ((Get-Content $sumFile) -split '\s+')[0]
        $actual = (Get-FileHash $File -Algorithm SHA256).Hash
        if ($expected -ne $actual) { throw "SHA-256 tidak cocok, file backup rusak: $name" }
        Write-OpsLog restore INFO "SHA-256 cocok untuk $name"
    }

    $sw = [Diagnostics.Stopwatch]::StartNew()
    Write-OpsLog restore INFO "Restore dimulai: $name -> database $TargetDb"
    docker cp $File "$($Global:Container):/tmp/$name" | Out-Null
    if ($LASTEXITCODE -ne 0) { throw 'docker cp gagal' }

    if ($TargetDb -ne $db) {
        docker exec $Global:Container dropdb -U $user --if-exists $TargetDb
        docker exec $Global:Container createdb -U $user $TargetDb
        if ($LASTEXITCODE -ne 0) { throw "createdb $TargetDb gagal" }
        docker exec $Global:Container pg_restore -U $user -d $TargetDb --exit-on-error "/tmp/$name"
    } else {
        docker exec $Global:Container pg_restore -U $user -d $TargetDb --clean --if-exists --exit-on-error "/tmp/$name"
    }
    if ($LASTEXITCODE -ne 0) { throw 'pg_restore gagal' }
    docker exec $Global:Container rm -f "/tmp/$name" | Out-Null
    $sw.Stop()
    Write-OpsLog restore INFO ("pg_restore selesai dalam {0:N1} detik" -f $sw.Elapsed.TotalSeconds)

    # Rekonsiliasi jumlah baris: hasil restore dibandingkan dengan database utama
    $ok = $true
    foreach ($t in $tables) {
        $n1 = Invoke-Psql -Db $TargetDb -User $user -Sql "SELECT count(*) FROM $t"
        if ($TargetDb -ne $db) {
            $n0 = Invoke-Psql -Db $db -User $user -Sql "SELECT count(*) FROM $t"
            $st = if ($n0 -eq $n1) { 'COCOK' } else { $ok = $false; 'BEDA' }
            Write-OpsLog restore INFO ("{0,-28} utama={1,7}  restore={2,7}  {3}" -f $t, $n0, $n1, $st)
        } else {
            Write-OpsLog restore INFO ("{0,-28} restore={1,7}" -f $t, $n1)
        }
    }
    if (-not $ok) { throw 'Jumlah baris hasil restore tidak sama dengan database utama' }
    Write-OpsLog restore INFO ("Restore BERHASIL ({0:N1} detik)" -f $sw.Elapsed.TotalSeconds)
    exit 0
}
catch {
    Write-OpsLog restore ERROR "Restore GAGAL: $($_.Exception.Message)"
    exit 1
}
