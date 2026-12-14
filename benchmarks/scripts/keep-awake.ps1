# Keeps Windows from idle-sleeping (Modern Standby) while a benchmark runs. Uses
# SetThreadExecutionState(ES_CONTINUOUS | ES_SYSTEM_REQUIRED), which lasts only as long as this
# process lives; no power setting is changed. Stop it by killing the process.
param([int]$Hours = 12)
Add-Type -Namespace Bench -Name Power -MemberDefinition @'
[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint esFlags);
'@
$ES_CONTINUOUS = [uint32]2147483648
$ES_SYSTEM_REQUIRED = [uint32]1
[Bench.Power]::SetThreadExecutionState($ES_CONTINUOUS -bor $ES_SYSTEM_REQUIRED) | Out-Null
Start-Sleep -Seconds ($Hours * 3600)
