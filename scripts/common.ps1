# common.ps1
# Fungsi bersama untuk skrip operasional (backup, restore, RBAC, scheduler).
# Dipanggil dengan:  . "$PSScriptRoot\..\scripts\common.ps1"
# Credential tidak pernah ditulis di skrip: nama database dan user dibaca dari environment
# container, dan perintah database dijalankan di dalam container lewat koneksi lokal (tanpa password).

$ErrorActionPreference = 'Continue'   # error native dicek lewat $LASTEXITCODE
$Global:ProjectRoot = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$Global:Container   = 'cyber_dwh_db'

function Write-OpsLog {
    param([string]$Name, [string]$Level, [string]$Message)
    $logDir = Join-Path $Global:ProjectRoot 'logs'
    if (-not (Test-Path $logDir)) { New-Item -ItemType Directory $logDir | Out-Null }
    $line = '{0} | {1,-7} | {2}' -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $Level, $Message
    Add-Content -Path (Join-Path $logDir ("{0}_{1}.log" -f $Name, (Get-Date -Format 'yyyyMMdd'))) -Value $line -Encoding UTF8
    Write-Host $line
}

function Get-DbConfig {
    # Nama database dan user admin dibaca dari environment container (sumber yang pasti dipakai PostgreSQL).
    $db   = (docker exec $Global:Container printenv POSTGRES_DB).Trim()
    $user = (docker exec $Global:Container printenv POSTGRES_USER).Trim()
    if (-not $db -or -not $user) { throw 'POSTGRES_DB / POSTGRES_USER tidak terbaca dari container' }
    return @{ DWH_DB = $db; DWH_ADMIN_USER = $user }
}

function Test-DbContainer {
    $state = docker inspect -f '{{.State.Health.Status}}' $Global:Container 2>$null
    if ($LASTEXITCODE -ne 0 -or $state -ne 'healthy') {
        throw "Container $($Global:Container) belum healthy (status: $state). Jalankan 'docker compose up -d'."
    }
}

function Invoke-Psql {
    # Menjalankan SQL di dalam container; mengembalikan output teks.
    param([string]$Db, [string]$Sql, [string]$User)
    $out = docker exec $Global:Container psql -U $User -d $Db -v ON_ERROR_STOP=1 -At -F '|' -c $Sql 2>&1
    if ($LASTEXITCODE -ne 0) { throw "psql gagal: $out" }
    return $out
}
