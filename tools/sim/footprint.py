"""Single-node footprint: the CPU time and memory one gateway uses on this machine.

throughput.py asks how much load a gateway sustains and where anything missing
went. This harness asks what that load costs the machine. It starts one
reference gateway, offers it a fixed number of events at a fixed rate, and reads
the gateway process's own CPU time and memory from the operating system before
and after:

  start-up       seconds from launch to "gateway listening"
  python floor   resident memory of a bare interpreter, for comparison
  gateway idle   resident memory after start-up, before any event
  gateway peak   peak resident memory over the run
  cpu per event  gateway CPU seconds over the run / events the gateway received
  per-core rate  1 / cpu per event: events per second one fully busy core sustains
  delivered      events that reached the downstream socket / events offered

A short run measures a gateway that has just started. The gateway keeps every
accepted event_id for 300 seconds and scans that table on each event, and its
lineage index grows to 65,536 entries (gateway/README.md), so the CPU per event
and the memory both rise until the run passes 300 seconds and the index fills.
The harness samples the gateway every --sample-sec seconds, and for a run longer
than --steady-after seconds it also reports the CPU per event over the samples
after that point: the steady state, at the offered rate. Because the dedupe
table holds 300 seconds of events, the steady-state cost rises with the rate.

Offer a rate below what the node sustains, or the kernel drops datagrams before
the gateway sees them (throughput.py is the harness for that question).
--stages adds the in-process cost of the stages an edge node can run without
the full gateway: one adapter, schema validation, and the compact encoding.

Process statistics come from /proc on Linux and from the Win32 process API on
Windows; other platforms report delivery only. Nothing governed may depend on
this harness (see README.md in this directory).
"""

import argparse
import importlib
import importlib.util
import json
import os
import re
import socket
import subprocess
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from zmeta_uuid import uuid7  # noqa: E402
from zmeta_decode_guard import DecodeAmbiguousError, pairs_refusing_duplicates  # noqa: E402

EXIT_PASS = 0
EXIT_INVALID = 2

METRIC_RE = re.compile(r"recv=(?P<recv>\d+) bytes=(?P<bytes>\d+) fwd=(?P<fwd>\d+)")
KRAKEN_ROW = "1767268800.250,212.4,78,-61.5,433920000"


def _linux_stats(pid):
    try:
        with open(f"/proc/{pid}/stat", "r", encoding="ascii") as fh:
            fields = fh.read().rsplit(")", 1)[1].split()
        cpu = (int(fields[11]) + int(fields[12])) / os.sysconf("SC_CLK_TCK")
        rss = peak = None
        with open(f"/proc/{pid}/status", "r", encoding="ascii") as fh:
            for line in fh:
                if line.startswith("VmRSS:"):
                    rss = int(line.split()[1]) * 1024
                elif line.startswith("VmHWM:"):
                    peak = int(line.split()[1]) * 1024
        return {"cpu_s": cpu, "rss": rss, "peak_rss": peak}
    except (OSError, ValueError, IndexError):
        return None


def _windows_stats(pid):
    import ctypes
    from ctypes import wintypes

    class FILETIME(ctypes.Structure):
        _fields_ = [("lo", wintypes.DWORD), ("hi", wintypes.DWORD)]

    class MEMORY_COUNTERS(ctypes.Structure):
        _fields_ = [
            ("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD),
            ("PeakWorkingSetSize", ctypes.c_size_t), ("WorkingSetSize", ctypes.c_size_t),
            ("QuotaPeakPagedPoolUsage", ctypes.c_size_t), ("QuotaPagedPoolUsage", ctypes.c_size_t),
            ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t), ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
            ("PagefileUsage", ctypes.c_size_t), ("PeakPagefileUsage", ctypes.c_size_t),
        ]

    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    psapi = ctypes.WinDLL("psapi", use_last_error=True)
    kernel32.OpenProcess.restype = wintypes.HANDLE
    # PROCESS_QUERY_LIMITED_INFORMATION | PROCESS_VM_READ
    handle = kernel32.OpenProcess(0x1000 | 0x0010, False, pid)
    if not handle:
        return None
    try:
        created, exited, kernel, user = FILETIME(), FILETIME(), FILETIME(), FILETIME()
        if not kernel32.GetProcessTimes(handle, ctypes.byref(created), ctypes.byref(exited),
                                        ctypes.byref(kernel), ctypes.byref(user)):
            return None
        cpu = (((kernel.hi << 32) | kernel.lo) + ((user.hi << 32) | user.lo)) / 1e7
        counters = MEMORY_COUNTERS()
        counters.cb = ctypes.sizeof(MEMORY_COUNTERS)
        if not psapi.GetProcessMemoryInfo(handle, ctypes.byref(counters), counters.cb):
            return {"cpu_s": cpu, "rss": None, "peak_rss": None}
        return {"cpu_s": cpu, "rss": counters.WorkingSetSize, "peak_rss": counters.PeakWorkingSetSize}
    finally:
        kernel32.CloseHandle(handle)


def proc_stats(pid):
    if sys.platform.startswith("linux"):
        return _linux_stats(pid)
    if sys.platform == "win32":
        return _windows_stats(pid)
    return None


class Sink:
    """Counts what reaches the downstream socket, the same way throughput.py does."""

    def __init__(self, port):
        self.port = port
        self.count = 0
        self.bytes = 0
        self.last = time.time()
        self.bound = threading.Event()
        self.bind_error = None
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._run, daemon=True)

    def _run(self):
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 8 * 1024 * 1024)
            sock.bind(("127.0.0.1", self.port))
        except OSError as exc:
            self.bind_error = str(exc)
            self.bound.set()
            return
        sock.settimeout(0.2)
        self.bound.set()
        while not self._stop.is_set():
            try:
                data, _ = sock.recvfrom(65535)
            except socket.timeout:
                continue
            except OSError:
                break
            self.count += 1
            self.bytes += len(data)
            self.last = time.time()
        sock.close()

    def start(self):
        self._thread.start()
        self.bound.wait(5)

    def stop(self):
        self._stop.set()
        self._thread.join(3)


def pick_template(corpus_path):
    """A self-contained observation if the corpus has one, so the load carries no
    unresolved lineage; otherwise the corpus's first event."""
    first = None
    for line_no, line in enumerate(corpus_path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        try:
            obj = json.loads(line, object_pairs_hook=pairs_refusing_duplicates)
        except DecodeAmbiguousError as exc:
            raise DecodeAmbiguousError(f"{corpus_path} line {line_no}: {exc}") from exc
        if first is None:
            first = obj
        if (obj.get("event") or {}).get("event_type") == "OBSERVATION_EVENT" and not obj.get("lineage"):
            return obj
    return first


def stage_costs(min_seconds=1.0):
    """CPU microseconds per event for the stages an edge node can run in-process."""
    sys.path.insert(0, str(ROOT / "gateway" / "src"))
    import validators  # noqa: E402
    import zmeta_compact  # noqa: E402

    kraken = importlib.import_module("adapters.ingress.kraken.kraken_to_zmeta")
    schema = validators.load_schema(ROOT / "schema" / "zmeta-event-1.0.schema.json")
    event = pick_template(ROOT / "examples" / "zmeta-profile-H-examples.jsonl")
    packet = zmeta_compact.dumps(event)
    row = KRAKEN_ROW.split(",")
    stages = [
        ("adapter: KrakenSDR CSV row to event", lambda: kraken.translate_csv_row(
            row, platform_id="rf-node-01", sensor_geo={"lat": 34.0, "lon": -118.0, "alt_hae_m": 100.0},
            platform_heading_deg=90.0, heading_source="AHRS_TRUE")),
        ("schema validation, v1.0", lambda: validators.validate_schema(event, schema)),
        ("compact encode", lambda: zmeta_compact.dumps(event)),
        ("compact decode", lambda: zmeta_compact.loads(packet)),
    ]
    results = []
    for label, fn in stages:
        fn()
        count, start = 0, time.process_time()
        while True:
            for _ in range(25):
                fn()
            count += 25
            spent = time.process_time() - start
            if spent >= min_seconds:
                break
        results.append({"stage": label, "cpu_us_per_event": round(spent / count * 1e6, 1)})
    return results


def mb(value):
    return "n/a" if value is None else f"{value / (1024 * 1024):.1f} MiB"


def parse_args():
    p = argparse.ArgumentParser(description="Measure one gateway's CPU time per event and its memory.")
    p.add_argument("--corpus", default="examples/zmeta-profile-H-examples.jsonl")
    p.add_argument("--profile", default="H", choices=["L", "M", "H"])
    p.add_argument("--events", type=int, default=3000)
    p.add_argument("--rate", type=float, default=150.0, help="offered events/sec; keep it below saturation")
    p.add_argument("--output-encoding", default="compact", choices=["json", "cbor", "compact", "proto"])
    p.add_argument("--listen", type=int, default=15571)
    p.add_argument("--consumer", type=int, default=15572)
    p.add_argument("--sample-sec", type=float, default=30.0,
                   help="seconds between samples of the gateway's CPU time and memory")
    p.add_argument("--steady-after", type=float, default=330.0,
                   help="seconds after which samples count as steady state (past the 300 s dedupe window)")
    p.add_argument("--stages", action="store_true", help="also time adapter, schema and compact stages in-process")
    p.add_argument("--json", action="store_true", help="print the result as one JSON object")
    return p.parse_args()


def main():
    args = parse_args()
    if args.rate <= 0 or args.events <= 0:
        print("VERDICT: INVALID - --rate and --events must be positive")
        return EXIT_INVALID
    corpus = Path(args.corpus)
    if not corpus.is_absolute():
        corpus = ROOT / args.corpus
    if not corpus.is_file():
        print(f"VERDICT: INVALID - corpus not found: {corpus}")
        return EXIT_INVALID
    try:
        template = pick_template(corpus)
    except DecodeAmbiguousError as exc:
        print(f"VERDICT: INVALID - DECODE_AMBIGUOUS: {exc}")
        return EXIT_INVALID
    if template is None:
        print(f"VERDICT: INVALID - no usable event in {corpus}")
        return EXIT_INVALID

    floor = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(3)"])
    time.sleep(1.5)
    floor_stats = proc_stats(floor.pid)
    floor.wait()

    sink = Sink(args.consumer)
    sink.start()
    if sink.bind_error:
        print(f"VERDICT: INVALID - sink did not bind: {sink.bind_error}")
        return EXIT_INVALID
    lines = []
    launched = time.perf_counter()
    gw = subprocess.Popen(
        [sys.executable, "-u", str(ROOT / "gateway" / "src" / "gateway.py"),
         "--profile", args.profile,
         "--listen-host", "127.0.0.1", "--listen-port", str(args.listen),
         "--forward-host", "127.0.0.1", "--forward-port", str(args.consumer),
         "--input-encoding", "auto", "--output-encoding", args.output_encoding,
         "--no-emit-cot", "--metrics-interval-sec", "1"],
        cwd=str(ROOT), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1,
    )
    threading.Thread(target=lambda: [lines.append(ln.rstrip()) for ln in gw.stdout], daemon=True).start()
    try:
        deadline = time.time() + 60
        while time.time() < deadline and not any("gateway listening" in ln for ln in lines):
            if gw.poll() is not None:
                print("VERDICT: INVALID - gateway exited:\n" + "\n".join(lines[-10:]))
                return EXIT_INVALID
            time.sleep(0.05)
        startup_s = time.perf_counter() - launched
        time.sleep(1.0)
        idle = proc_stats(gw.pid)

        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        addr = ("127.0.0.1", args.listen)
        interval = 1.0 / args.rate
        wire = 0
        samples = []
        start = time.perf_counter()
        next_at = start
        next_sample = start + args.sample_sec
        for _ in range(args.events):
            # A fresh event_id per event, as a real producer mints; a repeated id
            # is deduplicated and would measure dedupe instead of the gateway.
            event = json.loads(json.dumps(template))
            event["event"]["event_id"] = str(uuid7())
            data = json.dumps(event, separators=(",", ":")).encode("utf-8")
            wire += len(data)
            sock.sendto(data, addr)
            now = time.perf_counter()
            if now >= next_sample:
                stats = proc_stats(gw.pid)
                if stats:
                    samples.append({"t": round(now - start, 1), "delivered": sink.count,
                                    "cpu_s": round(stats["cpu_s"], 3), "rss": stats["rss"]})
                next_sample += args.sample_sec
            next_at += interval
            slack = next_at - time.perf_counter()
            if slack > 0:
                time.sleep(slack)
        elapsed = time.perf_counter() - start
        sock.close()
        quiet_from = time.time()
        while time.time() - max(sink.last, quiet_from) < 1.5:
            time.sleep(0.1)
        time.sleep(1.2)
        done = proc_stats(gw.pid)
    finally:
        if gw.poll() is None:
            gw.terminate()
            try:
                gw.wait(5)
            except subprocess.TimeoutExpired:
                gw.kill()
        sink.stop()

    recv = sum(int(m.group("recv")) for m in (METRIC_RE.search(ln) for ln in lines) if m)
    # Metric windows are per interval, so they sum; the last one can still be
    # unprinted when the gateway stops, so the downstream count is a floor.
    received = max(recv, sink.count)
    result = {
        "platform": sys.platform, "python": sys.version.split()[0], "cpu_count": os.cpu_count(),
        "cbor2_installed": importlib.util.find_spec("cbor2") is not None,
        "profile": args.profile, "output_encoding": args.output_encoding,
        "template": f"{template['event']['event_type']}/{template['event'].get('event_subtype')}",
        "in_bytes_per_event": round(wire / args.events),
        "out_bytes_per_event": round(sink.bytes / sink.count) if sink.count else None,
        "offered": args.events, "offered_rate": round(args.events / elapsed, 1),
        "gateway_received": received, "delivered": sink.count,
        "startup_s": round(startup_s, 2),
        "python_floor_rss": floor_stats and floor_stats["rss"],
        "gateway_idle_rss": idle and idle["rss"],
        "gateway_peak_rss": done and done["peak_rss"],
    }
    if idle and done and received:
        cpu = done["cpu_s"] - idle["cpu_s"]
        result["gateway_cpu_s"] = round(cpu, 3)
        result["cpu_us_per_event"] = round(cpu / received * 1e6, 1)
        result["events_per_core_second"] = round(received / cpu) if cpu > 0 else None
        result["core_busy_pct"] = round(100.0 * cpu / elapsed, 1)
    steady = [s for s in samples if s["t"] >= args.steady_after]
    if len(steady) >= 2:
        d_cpu = steady[-1]["cpu_s"] - steady[0]["cpu_s"]
        d_events = steady[-1]["delivered"] - steady[0]["delivered"]
        if d_cpu > 0 and d_events > 0:
            result["steady_window_s"] = [steady[0]["t"], steady[-1]["t"]]
            result["steady_cpu_us_per_event"] = round(d_cpu / d_events * 1e6, 1)
            result["steady_events_per_core_second"] = round(d_events / d_cpu)
            result["steady_rss"] = steady[-1]["rss"]
    result["samples"] = samples
    if args.stages:
        result["stages"] = stage_costs()

    if args.json:
        print(json.dumps(result))
        return EXIT_PASS
    print(f"platform        {result['platform']}  python {result['python']}  logical cpus {result['cpu_count']}")
    print(f"load            {result['template']} at profile {args.profile}: {args.events} offered at "
          f"{result['offered_rate']}/s, {result['in_bytes_per_event']} B in, "
          f"{result['out_bytes_per_event']} B out ({args.output_encoding})")
    print(f"delivered       {result['delivered']} of {args.events} (gateway received {received})")
    print(f"start-up        {result['startup_s']} s to 'gateway listening'")
    print(f"python floor    {mb(result['python_floor_rss'])}")
    print(f"gateway idle    {mb(result['gateway_idle_rss'])}")
    print(f"gateway peak    {mb(result['gateway_peak_rss'])}")
    if "cpu_us_per_event" in result:
        print(f"cpu per event   {result['cpu_us_per_event']} us = {result['events_per_core_second']} events/s "
              f"on one busy core; {result['core_busy_pct']}% of one core at the offered rate")
    else:
        print("cpu per event   not available on this platform")
    if "steady_cpu_us_per_event" in result:
        lo, hi = result["steady_window_s"]
        print(f"steady state    {result['steady_cpu_us_per_event']} us per event = "
              f"{result['steady_events_per_core_second']} events/s on one busy core, over {lo} s to {hi} s; "
              f"gateway at {mb(result['steady_rss'])}")
    elif samples and samples[-1]["t"] < args.steady_after:
        print(f"steady state    not reached: the run ended before {args.steady_after:.0f} s "
              "(the gateway keeps 300 s of event ids)")
    for stage in result.get("stages", []):
        print(f"  stage         {stage['stage']:<40} {stage['cpu_us_per_event']:>9} us")
    return EXIT_PASS


if __name__ == "__main__":
    sys.exit(main())
