#!/usr/bin/env bash
# Records hardware, software versions and the effective judge/Kafka/cache configuration.
# Output: results/environment.txt
. "$(dirname "$0")/lib.sh"
set +e +o pipefail   # informational: one failing probe must not stop the record
f="$RESULTS/environment.txt"
{
  echo "# recorded $(ts)"
  if command -v powershell.exe >/dev/null 2>&1; then
  echo; echo "## host (Windows)"
  powershell.exe -NoProfile -Command '
    $os = Get-CimInstance Win32_OperatingSystem; $cs = Get-CimInstance Win32_ComputerSystem
    $cpu = Get-CimInstance Win32_Processor; $b = Get-CimInstance Win32_Battery | Select-Object -First 1
    "OS: $($os.Caption) $($os.Version) (build $($os.BuildNumber))"
    "CPU: $($cpu.Name.Trim()) - $($cpu.NumberOfCores) cores / $($cpu.NumberOfLogicalProcessors) threads, base $($cpu.MaxClockSpeed) MHz"
    "RAM: {0:N1} GB physical" -f ($cs.TotalPhysicalMemory/1GB)
    "Power: battery $($b.EstimatedChargeRemaining)%, " + $(if ($b.BatteryStatus -eq 2) {"on AC"} else {"on battery"})
    "Power plan: " + (powercfg /getactivescheme)' | tr -d '\r'
  else
  echo; echo "## host (Linux)"
  echo "OS: $(. /etc/os-release 2>/dev/null; echo "$PRETTY_NAME") kernel $(uname -r)"
  echo "CPU: $(awk -F": " '/model name/{print $2; exit}' /proc/cpuinfo) - $(nproc) logical CPUs"
  echo "RAM: $(awk '/MemTotal/{printf "%.1f GB", $2/1048576}' /proc/meminfo) physical"
  [ -n "${GITHUB_ACTIONS:-}" ] && echo "Runner: GitHub Actions ${RUNNER_OS:-} ${ImageOS:-} ${ImageVersion:-} (run ${GITHUB_RUN_ID:-})"
  fi
  echo; echo "## Docker"
  docker version --format 'Client {{.Client.Version}} / Engine {{.Server.Version}} (API {{.Server.APIVersion}})'
  docker info --format 'Docker engine: {{.NCPU}} vCPUs, {{.MemTotal}} bytes RAM, kernel {{.KernelVersion}}, cgroup v{{.CgroupVersion}} ({{.CgroupDriver}}), storage {{.Driver}}'
  docker compose version
  echo; echo "## JDK / build"
  java -version 2>&1 | head -1 | sed 's/^/host JDK: /'
  env -u MSYS_NO_PATHCONV mvn -v 2>/dev/null | head -1 | sed 's/^/host /'
  docker exec "${PROJECT}-api-1" java -version 2>&1 | head -2 | tail -1 | sed 's/^/container JRE: /'
  docker exec "${PROJECT}-judge-1" docker --version | sed 's/^/judge docker CLI: /'
  echo; echo "## code under test"
  echo "git branch: $(git -C "$(winpath "$REPO_DIR")" rev-parse --abbrev-ref HEAD), HEAD $(git -C "$(winpath "$REPO_DIR")" rev-parse --short HEAD)"
  echo "working tree: $(git -C "$(winpath "$REPO_DIR")" status --porcelain -- api | wc -l) modified/untracked files under api/"
  echo "jar sha256: $(sha256sum "$REPO_DIR/api/target/divzero-api-1.0.0.jar" | cut -d' ' -f1)"
  echo "bench image: $(docker image inspect divzero-bench-api:latest --format '{{.Id}}')"
  echo; echo "## images"
  for i in postgres:16-alpine apache/kafka:3.7.0 redis:7-alpine frolvlad/alpine-gxx:latest "$K6_IMAGE" "$PY_IMAGE"; do
    echo "$i $(docker image inspect "$i" --format '{{index .RepoDigests 0}}' 2>/dev/null)"
  done
  echo; echo "## server versions"
  pgval "SELECT version();"
  docker exec "${PROJECT}-redis-1" redis-server --version
  kafka /opt/kafka/bin/kafka-topics.sh --version 2>/dev/null | sed 's/^/kafka /'
  echo; echo "## effective judge / app configuration (judge container env + application.yml defaults)"
  docker inspect "${PROJECT}-judge-1" --format '{{range .Config.Env}}{{println .}}{{end}}' \
    | grep -E '^(JUDGE_|KAFKA_|RATE_LIMIT|CACHE_|OUTBOX_|SSE_|SPRING_PROFILES|JAVA_OPTS|BENCH_)' | sort
  grep -nE 'ttl-seconds|retry-max-attempts|retry-backoff-ms|submissions-per-window|window-seconds|pids-limit|output-limit-bytes|tmpfs-size-bytes|topic-partitions|poll-interval-ms|heartbeat-interval-ms' \
    "$REPO_DIR/api/src/main/resources/application.yml" | sed 's/^/application.yml:/'
  echo; echo "## Kafka topics"
  kafka /opt/kafka/bin/kafka-topics.sh --bootstrap-server localhost:9092 --describe 2>/dev/null | grep -E '^Topic:' | cut -c1-120
  echo; echo "## judge listener threads (from judge log: consumers of divzero-judge-workers)"
  dc logs --no-color judge 2>&1 | grep 'divzero-judge-workers: partitions assigned' | sed -E 's/.*\[(ntainer#[0-9]+-[0-9]+)-C-1\].*assigned: (.*)/\1 -> \2/' | tail -4
} > "$f" 2>&1
cat "$f"
