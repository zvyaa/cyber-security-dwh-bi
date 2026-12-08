# backup_dwh.ps1
# Backup harian Data Warehouse dengan pg_dump (format custom, terkompresi).
#   powershell -ExecutionPolicy Bypass -File backup\backup_dwh.ps1
#   powershell -ExecutionPolicy Bypass -File backup\backup_dwh.ps1 -RetentionDays 30
#
# Langkah: cek container -> pg_dump di dalam container -> salin ke folder backup/
#          -> verifikasi isi dump (pg_restore --list) -> simpan SHA-256 -> hapus backup > retensi.
# Kode keluar: 0 = berhasil, 1 = gagal (dipakai untuk pengecekan hasil).
# File *.dump tidak di-upload ke GitHub (lihat .gitignore).

param(
    [int]$RetentionDays = 30,
    [string]$OutDir = ''
)
. "$PSScriptRoot\..\scripts\common.ps1"
if (-not $OutDir) { $OutDir = Join-Path $Global:ProjectRoot 'backup' }

try {
    Test-DbContainer
    $cfg = Get-DbConfig
    $db = $cfg['DWH_DB']; $user = $cfg['DWH_ADMIN_USER']
    $stamp = Get-Date -Format 'yyyyMMdd_HHmm'
    $name = "cyber_dwh_$stamp.dump"
    $sw = [Diagnostics.Stopwatch]::StartNew()
    Write-OpsLog backup INFO "Backup dimulai: database $db -> $name"

    docker exec $Global:Container pg_dump -U $user -d $db -Fc -Z 6 -f "/tmp/$name"
    if ($LASTEXITCODE -ne 0) { throw 'pg_dump gagal' }
    docker cp "$($Global:Container):/tmp/$name" (Join-Path $OutDir $name) | Out-Null
    if ($LASTEXITCODE -ne 0) { throw 'docker cp gagal' }

    # Verifikasi: dump harus bisa dibaca dan memuat tabel fakta utama
    $toc = docker exec $Global:Container pg_restore --list "/tmp/$name"
    if ($LASTEXITCODE -ne 0 -or -not ($toc -match 'TABLE DATA dw fact_vulnerability')) { throw 'Verifikasi dump gagal' }
    docker exec $Global:Container rm -f "/tmp/$name" | Out-Null

    $file = Get-Item (Join-Path $OutDir $name)
    $hash = (Get-FileHash $file.FullName -Algorithm SHA256).Hash
    Set-Content -Path "$($file.FullName).sha256" -Value "$hash  $name" -Encoding ASCII
    $sw.Stop()
    Write-OpsLog backup INFO ("Backup selesai: {0} ({1:N1} MB, {2:N1} detik), SHA-256 {3}" -f $name, ($file.Length / 1MB), $sw.Elapsed.TotalSeconds, $hash.Substring(0, 16))

    # Retensi
    $old = Get-ChildItem $OutDir -Filter 'cyber_dwh_*.dump' | Where-Object { $_.LastWriteTime -lt (Get-Date).AddDays(-$RetentionDays) }
    foreach ($o in $old) {
        Remove-Item $o.FullName, "$($o.FullName).sha256" -ErrorAction SilentlyContinue
        Write-OpsLog backup INFO "Retensi: hapus $($o.Name) (lebih dari $RetentionDays hari)"
    }
    exit 0
}
catch {
    Write-OpsLog backup ERROR "Backup GAGAL: $($_.Exception.Message)"
    exit 1
}
