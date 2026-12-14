# Samples host memory pressure once a minute into results/host-memory.csv: how much of the
# Docker Desktop VM (vmmemWSL) is actually resident in RAM versus paged out, plus the host's
# paging rate, available memory and commit charge. Stop it by killing the process.
param([string]$Out = "D:\divzero-main\benchmarks\results\host-memory.csv", [int]$Hours = 8)
if (-not (Test-Path $Out)) {
  "utc,vm_private_mb,vm_resident_mb,vm_resident_pct,host_pages_per_sec,host_avail_mb,host_commit_pct" | Out-File -Encoding ascii $Out
}
$end = (Get-Date).AddHours($Hours)
while ((Get-Date) -lt $end) {
  $p = Get-Process vmmemWSL -ErrorAction SilentlyContinue | Select-Object -First 1
  $c = (Get-Counter "\Memory\Pages/sec","\Memory\Available MBytes","\Memory\% Committed Bytes In Use" -ErrorAction SilentlyContinue).CounterSamples
  if ($p -and $c) {
    $priv = [math]::Round($p.PrivateMemorySize64 / 1MB); $ws = [math]::Round($p.WorkingSet64 / 1MB)
    "{0},{1},{2},{3:F1},{4:F0},{5:F0},{6:F1}" -f (Get-Date).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ"),
      $priv, $ws, (100.0 * $ws / [math]::Max(1, $priv)), $c[0].CookedValue, $c[1].CookedValue, $c[2].CookedValue |
      Out-File -Encoding ascii -Append $Out
  }
  Start-Sleep -Seconds 60
}
