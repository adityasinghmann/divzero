# Runs inside the execution sandbox: one container per submission, one program run per test.
#
# Protocol. The judge writes "<testIndex> <timeoutSeconds>" per test to stdin; for each one this
# answers on stdout with
#     RESULT <exitCode> <peakMemoryBytes or -1>
#     <stdout size>
#     <stderr size>
#     <stdout bytes><stderr bytes>
# End of stdin ends the container. The program runs as the same user as this script, so it can
# forge an answer about itself; that gains nothing, because the expected output never enters the
# container and the judge keeps its own clock.
#
# $1: largest file the program may write (its stdout included), in 512-byte blocks.
# $2...: the command that runs the program.
ulimit -c 0
ulimit -f "$1"
shift
# The dead still count against the PID limit until init has reaped them, and a shell that cannot
# fork exits. So wait, without forking, until only init and this shell are left. The judge's own
# clock bounds the wait. A function, so that its "set" leaves the command in "$@" alone.
await_exits() {
  while set -- /proc/[0-9]*; [ $# -gt 2 ]; do :; done
}
echo READY
while read -r index seconds; do
  {
    timeout "${seconds}s" "$@" < "/code/input_$index.txt" > /tmp/out
    rc=$?
  } 2> /tmp/err
  # A builtin, so it spares this shell; init (PID 1) is immune. Nothing a test started survives it.
  kill -9 -1 2> /dev/null
  await_exits
  peak=-1
  if [ -r /sys/fs/cgroup/memory.peak ]; then
    read -r peak < /sys/fs/cgroup/memory.peak
  elif [ -r /sys/fs/cgroup/memory/memory.max_usage_in_bytes ]; then
    read -r peak < /sys/fs/cgroup/memory/memory.max_usage_in_bytes
  fi
  echo "RESULT $rc $peak"
  stat -c %s /tmp/out /tmp/err
  cat /tmp/out /tmp/err
  # Each test starts with an empty /tmp, so no state can be carried from one test to the next.
  rm -rf /tmp/* /tmp/.[!.]*
done
