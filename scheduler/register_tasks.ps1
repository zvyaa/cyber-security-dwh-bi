# register_tasks.ps1
# Mendaftarkan jadwal otomatis ke Windows Task Scheduler (dijalankan sekali oleh pemilik laptop/server):
#   powershell -ExecutionPolicy Bypass -File scheduler\register_tasks.ps1            # daftarkan
#   powershell -ExecutionPolicy Bypass -File scheduler\register_tasks.ps1 -List      # lihat status
#   powershell -ExecutionPolicy Bypass -File scheduler\register_tasks.ps1 -Remove    # hapus jadwal
#
# Jadwal (WITA, sama dengan TZ container Asia/Makassar):
#   CyberDWH_Backup : setiap hari pukul 00:30          -> run_job.ps1 -Job backup
#   CyberDWH_ETL    : setiap Senin 02:00              -> run_job.ps1 -Job etl  (retry 2x, jeda 10 menit)

param([switch]$List, [switch]$Remove)
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$runner = Join-Path $PSScriptRoot 'run_job.ps1'
$folder = '\CyberDWH\'

if ($List) {
    Get-ScheduledTask -TaskPath $folder -ErrorAction SilentlyContinue |
        ForEach-Object { $i = $_ | Get-ScheduledTaskInfo; [pscustomobject]@{ Task = $_.TaskName; State = $_.State; LastRun = $i.LastRunTime; LastResult = $i.LastTaskResult; NextRun = $i.NextRunTime } } |
        Format-Table -AutoSize
    return
}
if ($Remove) {
    'CyberDWH_Backup', 'CyberDWH_ETL' | ForEach-Object { Unregister-ScheduledTask -TaskName $_ -TaskPath $folder -Confirm:$false -ErrorAction SilentlyContinue }
    'Jadwal CyberDWH dihapus.'
    return
}

function New-JobAction([string]$job) {
    New-ScheduledTaskAction -Execute 'powershell.exe' -WorkingDirectory $root `
        -Argument "-NoProfile -ExecutionPolicy Bypass -File `"$runner`" -Job $job"
}
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -ExecutionTimeLimit (New-TimeSpan -Hours 2) -MultipleInstances IgnoreNew

Register-ScheduledTask -TaskName 'CyberDWH_Backup' -TaskPath $folder -Force -Settings $settings `
    -Action (New-JobAction 'backup') -Trigger (New-ScheduledTaskTrigger -Daily -At '00:30') `
    -Description 'Backup harian pg_dump Data Warehouse keamanan siber (retensi 30 hari)' | Out-Null
Register-ScheduledTask -TaskName 'CyberDWH_ETL' -TaskPath $folder -Force -Settings $settings `
    -Action (New-JobAction 'etl') -Trigger (New-ScheduledTaskTrigger -Weekly -DaysOfWeek Monday -At '02:00') `
    -Description 'ETL Data Warehouse keamanan siber: extract, transform, load, validasi' | Out-Null
'Jadwal terdaftar:'
& $PSCommandPath -List
