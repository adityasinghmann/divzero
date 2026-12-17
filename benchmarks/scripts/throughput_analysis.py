"""Bottleneck evidence for one throughput run: where the judge's time went, and how busy the VM was.

  python scripts/throughput_analysis.py <results/throughput/cX-pY-runZ>   (path prefix, no extension)

Reads <prefix>.json (client), <prefix>-events.jsonl, <prefix>-cpu.txt, <prefix>-stats.txt and
prints one JSON object.
"""
import json
import re
import statistics
import sys

prefix = sys.argv[1]
client = json.load(open(prefix + ".json"))
t0 = client["t0"]
t_end = t0 + client["summary"]["last_verdict_s"]

# Container lifecycle from docker events.
containers = {}
for line in open(prefix + "-events.jsonl", errors="replace"):
    try:
        e = json.loads(line)
    except ValueError:
        continue
    name = e.get("Actor", {}).get("Attributes", {}).get("name", "")
    if name.startswith("divzero_"):
        containers.setdefault(name, {})[e["Action"]] = e["timeNano"] / 1e9
full = [c for c in containers.values() if {"create", "start", "die"} <= c.keys()]
compile_c = [c for n, c in containers.items() if n.startswith("divzero_compile_") and {"create", "start", "die"} <= c.keys()]
run_c = [c for n, c in containers.items() if n.startswith("divzero_run_") and {"create", "start", "die"} <= c.keys()]


def ms(values):
    values = sorted(values)
    if not values:
        return None
    return {"p50": round(values[len(values) // 2] * 1000, 1), "p95": round(values[int(len(values) * 0.95)] * 1000, 1),
            "n": len(values)}


# How many sandbox containers were alive (create..destroy) on average while the judge was busy.
edges = []
for c in containers.values():
    if "create" in c:
        edges.append((c["create"], 1))
        edges.append((c.get("destroy", c.get("die", c["create"])), -1))
edges.sort()
alive, last_t, area, peak = 0, None, 0.0, 0
for t, d in edges:
    if last_t is not None and t0 <= last_t <= t_end:
        area += alive * (min(t, t_end) - last_t)
    alive += d
    peak = max(peak, alive)
    last_t = t
# With one container per test every container is busy from start to die. A container that serves a
# whole submission also waits for the compiler, so the same ratio would not mean "useful" there.
legacy = any(n.startswith("divzero_compile_") and n.count("_") == 2 for n in containers)
in_container = sum(c["die"] - c["start"] for c in full)
lifecycle = sum(c.get("destroy", c["die"]) - c["create"] for c in full)

# VM-wide CPU utilisation from /proc/stat samples.
samples = []
for line in open(prefix + "-cpu.txt", errors="replace"):
    parts = line.split()
    if len(parts) > 6 and parts[1] == "cpu":
        vals = list(map(int, parts[2:]))
        samples.append((int(parts[0]), sum(vals), vals[3] + vals[4]))
busy = [1 - (b[2] - a[2]) / (b[1] - a[1]) for a, b in zip(samples, samples[1:])
        if t0 <= a[0] <= t_end and b[1] > a[1]]

# Mean CPU% of the long-lived containers from docker stats.
per = {}
for line in open(prefix + "-stats.txt", errors="replace"):
    m = re.match(r"(\d+),([^,]+),([\d.]+)%", line.strip())
    if m and t0 <= int(m.group(1)) <= t_end:
        per.setdefault(m.group(2), []).append(float(m.group(3)))

print(json.dumps({
    "run": prefix.rsplit("/", 1)[-1],
    "verdicts_per_min_overall": round(client["summary"]["verdicts_per_min_overall"], 1),
    "containers": len(full),
    "mean_sandbox_containers_alive": round(area / (t_end - t0), 2),
    "peak_sandbox_containers_alive": peak,
    "share_of_container_lifetime_running_user_code_or_gxx": round(in_container / lifecycle, 3) if lifecycle and legacy else None,
    "create_to_start_ms": ms([c["start"] - c["create"] for c in full]),
    "die_to_destroy_ms": ms([c["destroy"] - c["die"] for c in full if "destroy" in c]),
    "compile_in_container_ms": ms([c["die"] - c["start"] for c in compile_c]),
    "run_in_container_ms": ms([c["die"] - c["start"] for c in run_c]),
    "vm_cpu_busy_mean": round(statistics.fmean(busy), 3) if busy else None,
    "vm_cpu_busy_max": round(max(busy), 3) if busy else None,
    "container_cpu_pct_mean": {k: round(statistics.fmean(v), 1) for k, v in sorted(per.items()) if not k.startswith("divzero_")},
}, indent=1))
