# run_job.ps1
# Pembungkus job terjadwal dengan retry. Dipanggil oleh Windows Task Scheduler
# (lihat register_tasks.ps1) atau manual:
#   powershell -ExecutionPolicy Bypass -File scheduler\run_job.ps1 -Job etl
#   powershell -ExecutionPolicy Bypass -File scheduler\run_job.ps1 -Job backup
#
# Job etl    : python etl/run_etl.py --triggered-by scheduler
# Job backup : backup/backup_dwh.ps1
# Bila kode keluar bukan 0, job diulang sampai -MaxRetry kali dengan jeda -RetryDelayMinutes.
# Setiap percobaan dicatat di logs/scheduler_YYYYMMDD.log; status ETL juga tercatat di meta.etl_run.

param(
    [Parameter(Mandatory = $true)][ValidateSet('etl', 'backup')][string]$Job,
    [int]$MaxRetry = 2,
    [double]$RetryDelayMinutes = 10
)
. "$PSScriptRoot\..\scripts\common.ps1"

$python = Join-Path $Global:ProjectRoot '.venv\Scripts\python.exe'
if (-not (Test-Path $python)) { $python = 'python' }

function Invoke-Job {
    switch ($Job) {
        'etl'    { & $python (Join-Path $Global:ProjectRoot 'etl\run_etl.py') --triggered-by scheduler | Out-Null }
        'backup' { & powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $Global:ProjectRoot 'backup\backup_dwh.ps1') | Out-Null }
    }
    return $LASTEXITCODE
}

$attempt = 0
do {
    $attempt++
    $sw = [Diagnostics.Stopwatch]::StartNew()
    Write-OpsLog scheduler INFO "Job $Job percobaan $attempt dari $($MaxRetry + 1) dimulai"
    $code = Invoke-Job
    $sw.Stop()
    if ($code -eq 0) {
        Write-OpsLog scheduler INFO ("Job {0} SUKSES pada percobaan {1} ({2:N1} detik)" -f $Job, $attempt, $sw.Elapsed.TotalSeconds)
        exit 0
    }
    Write-OpsLog scheduler WARNING ("Job {0} gagal (kode keluar {1}) pada percobaan {2}" -f $Job, $code, $attempt)
    if ($attempt -le $MaxRetry) {
        Write-OpsLog scheduler INFO "Menunggu $RetryDelayMinutes menit sebelum mencoba lagi"
        Start-Sleep -Seconds ([int]($RetryDelayMinutes * 60))
    }
} while ($attempt -le $MaxRetry)

Write-OpsLog scheduler ERROR "Job $Job GAGAL setelah $attempt percobaan. Periksa log ETL/backup dan meta.etl_run. Gagal saat load: DWH lama utuh (rollback). Gagal saat validasi: pulihkan dari backup 00:30 dengan backup\restore_dwh.ps1."
exit 1
