import argparse
import hashlib
import json
import math
import socket
import subprocess
import sys
import time
from collections.abc import Mapping, Set as AbstractSet
from datetime import datetime, timezone
from pathlib import Path

try:
    import cbor2
except ImportError:  # pragma: no cover - optional dependency
    cbor2 = None

MODULE_DIR = Path(__file__).resolve().parent
ROOT_DIR = MODULE_DIR.parents[1]
for path in (MODULE_DIR, ROOT_DIR):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

try:
    import zmeta_cbor
except ImportError:  # pragma: no cover - optional dependency
    zmeta_cbor = None

try:
    import zmeta_compact
except ImportError:  # pragma: no cover - optional dependency
    zmeta_compact = None

# The decode guard is required, not optional: without it the JSON lanes would
# keep the last of two duplicate keys silently (doctrine F7-01), so a missing
# module fails the gateway at import, never open.
from zmeta_decode_guard import DecodeAmbiguousError, cbor2_loads_naming_refusal, is_decode_ambiguous, pairs_refusing_duplicates

try:
    import zmeta_proto
except ImportError:  # pragma: no cover - optional dependency
    zmeta_proto = None

from validators import (
    DEFAULT_EVENT_INDEX_MAX_ENTRIES,
    ValidationState,
    _find_non_finite,
    _is_non_finite_number,
    _parse_utc_z,
    apply_command_evidence_policy_action,
    apply_external_promotion_policy_action,
    apply_timing_freshness_degradation,
    load_policy,
    load_schema,
    normalize_event_index_max_entries,
    validate_command_evidence,
    validate_lineage,
    validate_profile,
    validate_producer_authority,
    validate_role,
    validate_routing,
    validate_schema,
    validate_semantics,
    validate_timing_quality,
)

from adapters.egress.cot.zmeta_to_cot import validate_cot_config, zmeta_to_cot
from zmeta_uuid import uuid7

PROFILE_CHOICES = {"L", "M", "H"}
COT_BLOCK_KEYS = {"host", "port", "config"}
INPUT_ENCODING_CHOICES = {"json", "cbor", "compact", "proto", "auto"}
OUTPUT_ENCODING_CHOICES = {"json", "cbor", "compact", "proto"}
DEFAULT_STAMP_PROFILE_PROFILES = ["L", "M", "H"]
DEFAULT_STAMP_TIMING_PROFILES = ["L", "M", "H"]
DEFAULT_STRIP_OPTIONAL_FIELDS = [
    "source.sensor_id",
    "source.sw_version",
    "payload.data_ref",
    "payload.data_refs",
]
DEFAULT_STRIP_OPTIONAL_FIELDS_PROFILES = ["L", "M", "H"]
# Paths that strip_optional_fields must never remove, in whole or in part,
# each with the reason its refusal at config load gives. Silently deleting a
# risk label or promotion evidence launders degraded or externally promoted
# data, which docs/zmeta_change_governance.md forbids.
PROTECTED_STRIP_PATH_REASONS = {
    "payload.extensions.risk_adjudication": "carries accepted-risk labels "
        "(docs/zmeta_change_governance.md no-laundering rule)",
    "payload.extensions.external_promotion": "carries external-promotion "
        "evidence (docs/zmeta_change_governance.md no-laundering rule)",
    "payload.valid_from_ts": "starts a command's validity window, which moves "
        "when a same-event_id projection drops it (contract 7.8, 2026-11-02)",
}
PROTECTED_STRIP_PATH_PREFIXES = list(PROTECTED_STRIP_PATH_REASONS)
DEFAULT_METRICS_INTERVAL_SEC = 30
DEFAULT_RATE_LIMIT_PER_SEC = 0
DEFAULT_RATE_LIMIT_PRODUCER_PER_SEC = 0

# The identity the gateway stamps on the diagnostics it mints. The producer
# name and node role are settings (gateway_producer, gateway_node_role) so that
# a gateway deployed in another role, such as a DMZ admission boundary, can
# name itself on its own evidence. These defaults are the values the gateway
# has always used, and platform_id stays fixed.
DEFAULT_GATEWAY_PRODUCER = "zmeta-gateway"
DEFAULT_GATEWAY_NODE_ROLE = "GATEWAY"
GATEWAY_PLATFORM_ID = "zmeta-gateway"
DEFAULT_METRICS_LOG_MAX_BYTES = 5_000_000
DEFAULT_METRICS_LOG_BACKUPS = 3
# Minimum seconds between two ATTEMPTS to deliver a sink's one-shot
# degradation warning. Both sinks latch that warning on DELIVERY, so an
# undelivered attempt has to be retried or a correlated stderr outage costs the
# operator the only notice they get. Retrying on every failed write is the
# other extreme and was measured at 1000 warning lines / 473,000 bytes of
# stderr for 1000 failed writes on a stream that accepts writes and fails at
# flush - which is how ENOSPC and EPIPE usually surface, and is the same
# per-datagram warning storm the one-shot design exists to prevent (R1-11
# R2-15). Bounding the retry in TIME rather than in count keeps both
# properties: the warning still lands whenever stderr comes back, at O(1)
# lines per interval instead of O(1) per record. One metrics interval is the
# natural period - it is the cadence at which the counters this warning points
# the operator at are republished anyway.
SINK_WARNING_RETRY_SEC = DEFAULT_METRICS_INTERVAL_SEC
# Warn (metrics/log only) when an outgoing UDP datagram exceeds this many
# bytes. 0 disables the check. This is observability only: oversized
# datagrams are still sent unchanged (they may IP-fragment or be dropped by
# the network; UDP sends above ~65507 bytes fail at the socket layer).
DEFAULT_WARN_DATAGRAM_BYTES = 0
# Warn (metrics/log only) when incoming event.ts sits more than this many
# milliseconds before or after wall-clock now, on ANY zmeta_version. 0
# disables the check. This is the runtime half of doctrine X1-01: the
# 1.1.0 schema's utcDateTime pattern (schema/zmeta-event-1.1.0.schema.json)
# now rejects a corrupted CALENDAR shape (year 0001, month 88), but a
# structurally valid ts that is simply wrong by years is not a schema
# question at all -- no pattern can know what "now" is, and v1.0's locked
# utcDateTime def cannot gain this check either way. Contract 3.1 ("Actual time-source accuracy") assigns
# cross-event plausibility to policy/runtime, which is this check.
# 24 hours is generous enough to tolerate a real store-and-forward delay or
# an unsynced clock drifting hours off, while still catching the corruption
# class this exists for: a decode/scale error off by years lands far outside
# any horizon an operator would set. Warn-only, never a rejection -- a fast
# producer clock, a slow link, and a corrupted ts all land here the same
# way, and this check cannot tell which of the three it is looking at.
DEFAULT_TS_PLAUSIBILITY_HORIZON_MS = 24 * 60 * 60 * 1000


def utc_now():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


# Kept identical to tools/build_release_manifest.py::TEXT_SUFFIXES. The first
# cut of this listed eight and the docstring claimed it matched the manifest's
# thirteen; it did not. Same enumerate-without-checking mistake this hash fix
# exists to correct.
_HASH_TEXT_SUFFIXES = {
    ".cfg", ".csv", ".ini", ".json", ".jsonl", ".md", ".proto", ".ps1",
    ".py", ".toml", ".txt", ".yaml", ".yml",
}


def _canonical_bytes(path: Path) -> bytes:
    """File bytes with line endings normalized for text files.

    Without this the runtime contract hash is line-ending dependent. Git for
    Windows ships `core.autocrlf=true` system-wide and this repo has no
    `.gitattributes`, so a Windows clone and a Linux clone of the SAME commit
    produced four different hashes. `docs/zmeta_two_node_quickstart.md` makes
    hash equality the interoperability gate and instructs the operator to stop
    and reconcile versions when they differ -- so a Windows edge and a Linux
    GCS running identical code were told to halt on a false signal.

    Matches `tools/build_release_manifest.py::canonical_file_bytes`, including
    its suffix set, which is why manifest validation was unaffected while this
    path was not.

    A text-suffixed file that is not valid UTF-8 falls back to raw bytes rather
    than aborting. The first cut raised UnicodeDecodeError here and took gateway
    startup down on a tree the previous code had hashed fine -- a hash function
    is not the right place to enforce an encoding policy.
    """
    data = path.read_bytes()
    if path.suffix.lower() in _HASH_TEXT_SUFFIXES:
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            return data
        return text.replace("\r\n", "\n").replace("\r", "\n").encode("utf-8")
    return data


def _hash_file(path: Path) -> bytes:
    hasher = hashlib.sha256()
    rel = path.name
    hasher.update(rel.encode("utf-8"))
    hasher.update(b"\0")
    hasher.update(_canonical_bytes(path))
    return hasher.digest()


def _hash_dir(dir_path: Path) -> bytes:
    hasher = hashlib.sha256()
    # Sort by the POSIX-relative path, not by Path. `sorted(rglob("*"))`
    # compares platform-native Path objects, which order case-insensitively on
    # Windows and by byte value on POSIX -- so `policy/README.md` lands first on
    # Linux and sixth on Windows and the directory hash differs by platform.
    # Line-ending canonicalization alone did NOT fix the cross-platform hash;
    # this was the second, independent dependency four lines below it, and it is
    # why the earlier claim that Windows now equalled Linux was false.
    # tools/build_release_manifest.py::group_hash already sorts by as_posix().
    files = sorted(
        (path for path in dir_path.rglob("*") if path.is_file()),
        key=lambda item: item.relative_to(dir_path).as_posix(),
    )
    for path in files:
        rel = path.relative_to(dir_path).as_posix()
        hasher.update(rel.encode("utf-8"))
        hasher.update(b"\0")
        hasher.update(_canonical_bytes(path))
        hasher.update(b"\0")
    return hasher.digest()


def compute_contract_hash(schema_path: Path, policy_dir: Path, semantics_path: Path | None = None) -> dict:
    schema_digest = _hash_file(schema_path)
    policy_digest = _hash_dir(policy_dir)
    schema_hash = hashlib.sha256(schema_digest).hexdigest()
    policy_hash = hashlib.sha256(policy_digest).hexdigest()
    semantics_hash = None
    if semantics_path and semantics_path.is_file():
        semantics_hash = hashlib.sha256(_hash_file(semantics_path)).hexdigest()
    contract_hasher = hashlib.sha256()
    contract_hasher.update(schema_hash.encode("utf-8"))
    contract_hasher.update(policy_hash.encode("utf-8"))
    if semantics_hash:
        contract_hasher.update(semantics_hash.encode("utf-8"))
    contract_hash = contract_hasher.hexdigest()
    hashes = {
        "schema_hash": schema_hash,
        "policy_hash": policy_hash,
        "contract_hash": contract_hash,
    }
    if semantics_hash:
        hashes["semantics_hash"] = semantics_hash
    return hashes


# How many commands' task_ids the gateway holds at once. Sender-controlled
# cardinality must not grow this cache without bound, so it is capped by
# count. When it is full a NEW command is refused instead of an old id being
# forgotten: forgetting an id would let that command's duplicate through,
# which is the one thing contract 13.2 forbids outright.
DEFAULT_COMMAND_DEDUPE_MAX_ENTRIES = 4096
# The longest one command's task_id is held, counted from the moment the
# command is admitted. `valid_for_ms` has no upper bound in schema, and an
# id held without limit never gives its slot back, so enough long-lived
# commands would fill the cache until the gateway was restarted. A command
# the gateway would have to hold for longer than this is refused instead.
# Every held id therefore expires, and once new commands stop arriving a
# full cache clears within this long.
DEFAULT_COMMAND_MAX_HOLD_MS = 24 * 60 * 60 * 1000
# Ceilings on the two settings. They keep the deadline arithmetic finite and
# stop a config value from restoring a hold that in practice never ends.
MAX_COMMAND_DEDUPE_MAX_ENTRIES = 1024 * 1024
MAX_COMMAND_MAX_HOLD_MS = 31 * 24 * 60 * 60 * 1000
# Added to every hold. A command's validity is anchored on timestamps its
# producer wrote, and the gateway measures the time left on its own wall
# clock, so a gateway clock running ahead of the producer's would release
# the id early by the difference. The margin absorbs one minute of that.
COMMAND_HOLD_MARGIN_MS = 60 * 1000


def _positive_int_limit(value, label, maximum):
    """`value` when it is an int from 1 to `maximum`; ValueError otherwise.

    Stricter than _normalize_int on purpose: these limits decide whether a
    command is forwarded, so a config value that is null, a boolean, a
    fraction or a quoted number is refused at startup, not coerced.
    """
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise ValueError(f"{label} must be a positive integer")
    if value > maximum:
        raise ValueError(f"{label} must be at most {maximum}")
    return value


class TaskDedupeCache:
    """Holds each forwarded command's `task_id` until that command can no longer execute.

    Contract 13.2: "Duplicate COMMAND_EVENTs MUST NOT be forwarded for
    execution a second time." The cache used to hold an id for at most 300 s
    whatever the command's validity, so a duplicate of a command valid for
    600 s was forwarded again at 301 s. It now holds the id for the hold the
    caller computes from the command (see command_hold_ms).

    The hold belongs to the copy that was admitted, because that is the only
    copy anything can execute. A later copy of a held id is a DUPLICATE and
    changes nothing: it neither shortens nor lengthens the hold.

    Two limits bound the cache. `max_hold_ms` is the longest one id is held;
    a command that needs longer is refused (TOO_LONG). `max_entries` is how
    many ids are held at once; a new command that finds the cache full is
    refused (FULL). Neither refusal records anything, and the caller must
    not forward the command: a command forwarded without its id held cannot
    be protected from its own duplicate.

    What the cache does not do is stated in the gateway README. An id is
    released when its hold ends, and the same id is then admitted as a new
    command; contract 13.2 sets no time bound on "a second time", so the
    release is a reading, recorded as open in the doctrine log (E1-06). The
    cache is in memory, so a gateway restart forgets every held id.
    """

    NEW = "new"
    DUPLICATE = "duplicate"
    FULL = "full"
    TOO_LONG = "too_long"

    def __init__(
        self,
        max_entries=DEFAULT_COMMAND_DEDUPE_MAX_ENTRIES,
        max_hold_ms=DEFAULT_COMMAND_MAX_HOLD_MS,
    ):
        self.max_entries = _positive_int_limit(
            max_entries, "command_dedupe_max_entries", MAX_COMMAND_DEDUPE_MAX_ENTRIES
        )
        self.max_hold_ms = _positive_int_limit(
            max_hold_ms, "command_max_hold_ms", MAX_COMMAND_MAX_HOLD_MS
        )
        self._cache = {}

    def _purge(self, now):
        expired = [key for key, expiry in self._cache.items() if expiry <= now]
        for key in expired:
            del self._cache[key]

    def admit(self, task_id, hold_ms):
        """Return NEW (id recorded), DUPLICATE (id still held), TOO_LONG or FULL.

        Only NEW may be forwarded. There is no method that answers
        "duplicate or not": a caller written against one would forward a
        command this cache had refused to hold.
        """
        if (
            isinstance(hold_ms, bool)
            or not isinstance(hold_ms, (int, float))
            or not hold_ms > 0
        ):
            raise ValueError("hold_ms must be a positive number")
        now = time.monotonic()
        self._purge(now)
        if task_id in self._cache:
            # Still held (the purge above removed every hold that has ended).
            # The copy changes nothing: lengthening the hold on a later copy
            # would let anyone who repeats held ids keep them held, and the
            # cache full, for as long as the copies keep coming.
            return self.DUPLICATE
        if hold_ms > self.max_hold_ms:
            return self.TOO_LONG
        if len(self._cache) >= self.max_entries:
            return self.FULL
        self._cache[task_id] = now + (hold_ms / 1000.0)
        return self.NEW

    def release(self, task_id):
        """Forget a held id. For a command that was admitted and then did not leave the gateway.

        The receive loop calls this when the command it just admitted was
        replaced by a diagnostic, could not be encoded, or failed to send, or
        when an exception ended the datagram before the send. process_message
        calls it itself when it fails after admission. Nothing can execute
        that command, so a corrected copy under the same `task_id` is a first
        copy, not a duplicate.
        """
        self._cache.pop(task_id, None)


class EventDedupeCache:
    def __init__(self, ttl_ms=300000):
        self.ttl_ms = int(ttl_ms)
        self._cache = {}

    def _purge(self, now):
        expired = [key for key, expiry in self._cache.items() if expiry <= now]
        for key in expired:
            del self._cache[key]

    def check_and_set(self, event_id):
        if not event_id:
            return False
        now = time.monotonic()
        self._purge(now)
        expiry = self._cache.get(event_id)
        if expiry and expiry > now:
            return True
        self._cache[event_id] = now + (self.ttl_ms / 1000.0)
        return False


class TaskAckDedupeCache:
    def __init__(self, ttl_ms=300000):
        self.ttl_ms = int(ttl_ms)
        self._cache = {}

    def _purge(self, now):
        expired = [key for key, expiry in self._cache.items() if expiry <= now]
        for key in expired:
            del self._cache[key]

    def check_and_set(self, event):
        payload = event.get("payload", {}) if isinstance(event, dict) else {}
        if payload.get("system_type") != "TASK_ACK":
            return False
        metrics = payload.get("metrics", {})
        if not isinstance(metrics, dict):
            return False
        key = (metrics.get("task_id"), metrics.get("original_event_id"), payload.get("state"))
        if not all(key):
            return False
        now = time.monotonic()
        self._purge(now)
        expiry = self._cache.get(key)
        if expiry and expiry > now:
            return True
        self._cache[key] = now + (self.ttl_ms / 1000.0)
        return False


def _exc_detail(exc):
    """Describe an exception without trusting its __str__ to succeed.

    Every caller builds this string inside a degradation handler that is not
    itself inside a try. A raising __str__ there would escape by the same route
    the metrics sink used to: out of the handler and into the receive loop.
    The fallback still names the type, so the report degrades rather than
    disappearing.
    """
    try:
        return f"{type(exc).__name__}: {exc}"
    except Exception:  # noqa: BLE001 - describing a failure must not become one
        return type(exc).__name__


def _warn_stderr(message):
    """Emit one operator warning on stderr; return whether it was DELIVERED.

    Every caller is on the datagram path, where the whole point of the warning
    is that something already degraded. If stderr itself is gone there is
    nowhere left to say anything, and killing translation to report that a
    report could not be printed is the failure this guard exists to prevent.
    Callers therefore keep their own in-memory accounting, which is what stays
    honest when this returns having printed nothing.

    The return value is load-bearing: callers latch their one-shot warning on
    it, so it must be True only when the bytes actually reached stderr. Two
    ways it used to lie:

    - `print(..., file=sys.stderr)` falls back to sys.stdout when sys.stderr is
      None (an embedded/pythonw/detached process, or a caller that nulled it).
      stdout is the machine-readable metrics channel here; injecting a
      human warning into it corrupts the machine channel to report a failure on
      the human one, which is the wrong direction. No stderr means undelivered.
    - print() buffers, so a full disk or a closed pipe can surface at flush
      rather than at write. Flushing here is what turns "queued" into
      "delivered"; without it the caller latches on an ENOSPC that has not been
      raised yet.
    """
    stream = sys.stderr
    if stream is None:
        return False
    try:
        print(message, file=stream)
        flush = getattr(stream, "flush", None)
        if callable(flush):
            flush()
        return True
    except Exception:  # noqa: BLE001 - a broken stderr must not kill translation
        return False


# Bound on the optional `details` text a violation/warning/drop metrics
# record carries. Without it, every record of one code is identical apart
# from event_id/producer: 24 structurally different garbage inputs that all
# fail the same check collapse into one violation_codes count with no way to
# tell one from another in metrics.jsonl. `details` is short operator
# context (a jsonschema message, a decode exception's str()), not the full
# diagnostic, so a much smaller bound than MAX_DIAGNOSTIC_ERROR_CHARS is
# enough to keep records distinguishable without one record dominating the
# log.
MAX_METRICS_DETAIL_CHARS = 500


def _bounded_metrics_detail(details):
    """Coerce `details` to a short, bounded string for a metrics record.

    Falsy input (the common case: most calls pass nothing) means "no detail
    to add" and the caller omits the key entirely, the same convention
    event_id/producer already use. A non-string value is stringified rather
    than silently dropped, so a caller that passes a dict by mistake still
    surfaces something rather than nothing.
    """
    if not details:
        return None
    text = details if isinstance(details, str) else str(details)
    if len(text) <= MAX_METRICS_DETAIL_CHARS:
        return text
    return text[:MAX_METRICS_DETAIL_CHARS] + "...<truncated>"


class GatewayMetrics:
    def __init__(
        self,
        interval_sec=DEFAULT_METRICS_INTERVAL_SEC,
        emit=True,
        logger=None,
        contract_hash=None,
        cot_enabled=False,
    ):
        self.emit = bool(emit)
        try:
            interval = int(interval_sec)
        except (TypeError, ValueError):
            interval = DEFAULT_METRICS_INTERVAL_SEC
        if interval <= 0:
            self.emit = False
        self.interval_sec = interval if interval > 0 else DEFAULT_METRICS_INTERVAL_SEC
        self.last_log = time.monotonic()
        self.logger = logger
        self.contract_hash = contract_hash
        # Rides the periodic summary and the "metrics" log record so
        # emit_cot=false is distinguishable at a glance from "CoT is enabled
        # but nothing eligible has arrived yet" - both report cot=0 and were
        # otherwise bit-identical.
        self.cot_enabled = bool(cot_enabled)
        self.total = self._new_window()
        self.window = self._new_window()
        self.console_failures = 0
        self._console_warned = False
        # Earliest monotonic time at which the undelivered console warning may
        # be re-attempted. See SINK_WARNING_RETRY_SEC.
        self._console_warn_retry_at = 0.0
        # Last log-sink failure total already attributed to a window, so the
        # per-window delta is a real delta and not a running total restated.
        self._log_failures_seen = 0

    @staticmethod
    def _new_window():
        return {
            "received": 0,
            "bytes": 0,
            "forwarded": 0,
            "cot": 0,
            "cot_skipped": 0,
            "timing_quality_source": 0,
            "timing_quality_fallback": 0,
            "drops": 0,
            "duplicates": 0,
            "violations": 0,
            "warnings": 0,
            "oversize_datagrams": 0,
            "send_failures": 0,
            # Observability-sink losses for THIS window. Both sinks report the
            # other's failures, so whichever channel survives still carries the
            # count: a dead log file is named on the console summary, a dead
            # console is named in the log record.
            "console_failures": 0,
            "log_write_failures": 0,
            "drop_reasons": {},
            "cot_skip_reasons": {},
            "timing_quality_modes": {},
            "violation_codes": {},
            "warning_codes": {},
            "oversize_datagram_kinds": {},
            "send_failure_kinds": {},
        }

    def _bump(self, key, inc=1):
        self.window[key] += inc
        self.total[key] += inc

    def _bump_map(self, key, code, inc=1):
        window_map = self.window[key]
        total_map = self.total[key]
        window_map[code] = window_map.get(code, 0) + inc
        total_map[code] = total_map.get(code, 0) + inc

    def record_received(self, size):
        self._bump("received", 1)
        self._bump("bytes", size)

    def record_forwarded(self, count=1):
        self._bump("forwarded", count)

    def record_cot(self, count=1):
        self._bump("cot", count)

    def record_cot_skipped(self, reason, event_id=None, producer=None):
        self._bump("cot_skipped", 1)
        self._bump_map("cot_skip_reasons", reason)
        payload = {"reason": reason}
        if event_id:
            payload["event_id"] = event_id
        if producer:
            payload["producer"] = producer
        self._log_event("cot_skipped", payload)

    def record_timing_quality(self, time_source, sync_state, event_id=None, producer=None):
        mode = f"{time_source or 'UNKNOWN'}/{sync_state or 'UNKNOWN'}"
        fallback = time_source == "UNKNOWN" and sync_state == "UNSYNCED"
        self._bump("timing_quality_fallback" if fallback else "timing_quality_source", 1)
        self._bump_map("timing_quality_modes", mode)
        payload = {"time_source": time_source, "sync_state": sync_state, "fallback": fallback}
        if event_id:
            payload["event_id"] = event_id
        if producer:
            payload["producer"] = producer
        self._log_event("timing_quality", payload)

    def _print(self, line):
        """Print one metrics summary line; a broken stdout degrades, not raises.

        The periodic summary is the second I/O sink on the datagram path (the
        metrics log file is the first). stdout can fail the same way - a closed
        pipe when the gateway is piped into a consumer that exited, a full
        disk when it is redirected to a file - and an OSError from here reached
        the receive loop, including from the rate-limit drop path that sits
        OUTSIDE the backstop. Announced once, for the same reason the log sink
        is: a per-window warning storm is its own outage.

        The latch is set on DELIVERY, not on attempt (see MetricsLogger.write
        for the full argument): a closed pipe on stdout is frequently the same
        closed pipe on stderr, so latching on the attempt spent the one warning
        on a line nobody received. The re-attempt is rate limited in time
        (SINK_WARNING_RETRY_SEC) so recovering delivery cannot turn into the
        warning storm the latch exists to prevent - maybe_log calls this once
        per summary LINE, so an unbounded retry is already several attempts per
        interval here and one per failed record on the log sink.
        """
        try:
            print(line)
        except Exception as exc:  # noqa: BLE001 - observability must not kill translation
            self.console_failures += 1
            self._bump("console_failures", 1)
            now = time.monotonic()
            if not self._console_warned and now >= self._console_warn_retry_at:
                self._console_warn_retry_at = now + SINK_WARNING_RETRY_SEC
                self._console_warned = _warn_stderr(
                    f"WARNING: metrics console sink unavailable: "
                    f"{_exc_detail(exc)}; periodic metrics summaries are "
                    "degraded for the rest of this run and further console "
                    "failures are not repeated (see console_failures on the "
                    "periodic summary and in the metrics log record)"
                )

    def _log_event(self, kind, payload):
        if not self.logger:
            return
        record = {"type": kind, "ts": utc_now(), **payload}
        if self.contract_hash:
            record["contract_hash"] = self.contract_hash
        self.logger.write(record)

    def record_drop(self, reason, producer=None, event_id=None, details=None):
        self._bump("drops", 1)
        self._bump_map("drop_reasons", reason)
        payload = {"reason": reason}
        if event_id:
            payload["event_id"] = event_id
        if producer:
            payload["producer"] = producer
        bounded_details = _bounded_metrics_detail(details)
        if bounded_details:
            payload["details"] = bounded_details
        self._log_event("drop", payload)

    def record_violation(self, code, event_id=None, producer=None, details=None):
        self._bump("violations", 1)
        self._bump_map("violation_codes", code)
        payload = {"code": code}
        if event_id:
            payload["event_id"] = event_id
        if producer:
            payload["producer"] = producer
        bounded_details = _bounded_metrics_detail(details)
        if bounded_details:
            payload["details"] = bounded_details
        self._log_event("violation", payload)

    def record_warning(self, code, event_id=None, producer=None, details=None):
        self._bump("warnings", 1)
        self._bump_map("warning_codes", code)
        payload = {"code": code}
        if event_id:
            payload["event_id"] = event_id
        if producer:
            payload["producer"] = producer
        bounded_details = _bounded_metrics_detail(details)
        if bounded_details:
            payload["details"] = bounded_details
        self._log_event("warning", payload)

    def record_oversize_datagram(self, size, threshold, kind, event_id=None, producer=None):
        self._bump("oversize_datagrams", 1)
        self._bump_map("oversize_datagram_kinds", kind)
        payload = {"size_bytes": size, "threshold_bytes": threshold, "kind": kind}
        if event_id:
            payload["event_id"] = event_id
        if producer:
            payload["producer"] = producer
        self._log_event("oversize_datagram", payload)

    def record_send_failure(self, kind, error, size, event_id=None, producer=None):
        self._bump("send_failures", 1)
        self._bump_map("send_failure_kinds", kind)
        payload = {"kind": kind, "error": error, "size_bytes": size}
        if event_id:
            payload["event_id"] = event_id
        if producer:
            payload["producer"] = producer
        self._log_event("send_failure", payload)

    def record_duplicate(self, task_id=None):
        self._bump("duplicates", 1)
        payload = {}
        if task_id:
            payload["task_id"] = task_id
        self._log_event("duplicate", payload)

    def _log_sink_failures(self):
        """Read the log sink's failure total; report what is known as known.

        MetricsLogger counts cumulatively; the periodic summary is windowed.
        Returning `(window_delta, total, readable)` lets both stay honest
        without either one restating the other.

        `readable` is the load-bearing third value. The read can fail in three
        ways, all of them ordinary for an operator-supplied sink: the
        `write_failures` property raises, the attribute is absent entirely, or
        the value comes back BELOW the last reading (a counter that went
        backwards is not a counter). The first version of this guard degraded
        all three to `(0, 0)` - and zero losses is not "unknown", it is a
        positive claim that the sink is healthy, published on the one surface
        that exists to make sink degradation visible, at the moment the gateway
        knows least. Measured consequences of that shape: the cumulative total
        read 200 -> 0 -> 250, so a delta-based collector saw a counter reset;
        the `metrics sink_degraded` console line vanished for the whole
        interval while the sink was still dead; and the JSONL record asserted
        `write_failures_total: 0` outright (R1-11 R2-14).

        So an unreadable counter reports the LAST TOTAL ACTUALLY READ - a
        floor, never a fresh claim, and monotone by construction so no
        collector can see a reset - with `readable=False` carried alongside so
        both surfaces can say that the numbers are stale rather than current.
        The window delta is 0 in that case because nothing was attributed, not
        because nothing was lost; `readable=False` is what says so.

        A gateway with no logger at all is not a failed reading: there is no
        log sink, so there are no log-sink losses, and `(0, 0, True)` is the
        true answer rather than a guess.
        """
        if self.logger is None:
            return 0, 0, True
        try:
            raw = getattr(self.logger, "write_failures", None)
            total = None if raw is None else int(raw)
        except Exception:  # noqa: BLE001 - reading a counter must not kill translation
            # maybe_log sits on the datagram path (the backstop's own handler
            # calls it), and this whole subsystem exists because an
            # observability read must never become an outage.
            total = None
        if total is None or total < self._log_failures_seen:
            return 0, self._log_failures_seen, False
        delta = total - self._log_failures_seen
        self._log_failures_seen = total
        return delta, total, True

    def maybe_log(self):
        if not self.emit:
            return
        now = time.monotonic()
        if now - self.last_log < self.interval_sec:
            return
        window = self.window
        # Read once, before any I/O below, and used for both surfaces so they
        # cannot disagree. A failure of THIS summary's own log write therefore
        # lands in the next window rather than this one - a one-interval lag,
        # not a loss. When emit is off there is no periodic summary at all and
        # the in-band metrics_sink_gap record is the surface that still works.
        log_delta, log_total, log_readable = self._log_sink_failures()
        # Through _bump, not straight onto the window dict: _bump is what keeps
        # self.total in step with self.window, and this was the one counter in
        # the class that bypassed it, leaving total['log_write_failures']
        # permanently 0 for the life of the process (R1-11 R2-29).
        self._bump("log_write_failures", log_delta)
        self._print(
            "metrics "
            f"interval={self.interval_sec}s recv={window['received']} "
            f"bytes={window['bytes']} fwd={window['forwarded']} "
            # cot_enabled names the run's own configuration, not a window
            # count: without it, emit_cot=false and "CoT enabled but nothing
            # eligible has arrived yet" both print cot=0 cot_skipped=0 and
            # are bit-identical on this line.
            f"cot_enabled={'true' if self.cot_enabled else 'false'} "
            f"cot={window['cot']} "
            f"cot_skipped={window['cot_skipped']} "
            f"timing_source={window['timing_quality_source']} "
            f"timing_fallback={window['timing_quality_fallback']} "
            f"drops={window['drops']} violations={window['violations']} "
            f"warnings={window['warnings']} duplicates={window['duplicates']}"
        )
        if window["drop_reasons"]:
            reasons = ", ".join(f"{key}:{value}" for key, value in sorted(window["drop_reasons"].items()))
            self._print(f"metrics drop_reasons={reasons}")
        if window["cot_skip_reasons"]:
            reasons = ", ".join(
                f"{key}:{value}" for key, value in sorted(window["cot_skip_reasons"].items())
            )
            self._print(f"metrics cot_skip_reasons={reasons}")
        if window["timing_quality_modes"]:
            reasons = ", ".join(
                f"{key}:{value}" for key, value in sorted(window["timing_quality_modes"].items())
            )
            self._print(f"metrics timing_quality_modes={reasons}")
        if window["violation_codes"]:
            reasons = ", ".join(
                f"{key}:{value}" for key, value in sorted(window["violation_codes"].items())
            )
            self._print(f"metrics violation_codes={reasons}")
        if window["warning_codes"]:
            reasons = ", ".join(
                f"{key}:{value}" for key, value in sorted(window["warning_codes"].items())
            )
            self._print(f"metrics warning_codes={reasons}")
        if window["oversize_datagrams"]:
            kinds = ", ".join(
                f"{key}:{value}"
                for key, value in sorted(window["oversize_datagram_kinds"].items())
            )
            self._print(
                f"metrics oversize_datagrams={window['oversize_datagrams']} kinds={kinds}"
            )
        if window["send_failures"]:
            kinds = ", ".join(
                f"{key}:{value}"
                for key, value in sorted(window["send_failure_kinds"].items())
            )
            self._print(f"metrics send_failures={window['send_failures']} kinds={kinds}")
        # Printed LAST of the console lines so it accounts for failures of the
        # lines above it, and printed at all only when something was lost - the
        # one-shot stderr warning tells the operator to consult these counters,
        # so they have to appear somewhere an operator actually reads. Window
        # and cumulative are both stated because "3 lost this interval" and
        # "3 lost since startup" are different operational facts.
        console_delta = window["console_failures"]
        if console_delta or log_delta or self.console_failures or log_total:
            # write_failures_readable=false marks the pair above as the last
            # values actually read rather than a current reading. It is
            # appended only when the reading failed, so a healthy run and a
            # sink that simply does not expose the counter both stay silent
            # here instead of printing a degradation line every interval.
            self._print(
                "metrics sink_degraded "
                f"console_failures={console_delta} write_failures={log_delta} "
                f"console_failures_total={self.console_failures} "
                f"write_failures_total={log_total}"
                + ("" if log_readable else " write_failures_readable=false")
            )
        self._log_event(
            "metrics",
            {
                "interval_sec": self.interval_sec,
                "received": window["received"],
                "bytes": window["bytes"],
                "forwarded": window["forwarded"],
                # The run's own configuration, not a window count - see the
                # console line above for why this has to ride the record.
                "cot_enabled": self.cot_enabled,
                "cot": window["cot"],
                "cot_skipped": window["cot_skipped"],
                "timing_quality_source": window["timing_quality_source"],
                "timing_quality_fallback": window["timing_quality_fallback"],
                "drops": window["drops"],
                "violations": window["violations"],
                "warnings": window["warnings"],
                "duplicates": window["duplicates"],
                "oversize_datagrams": window["oversize_datagrams"],
                "send_failures": window["send_failures"],
                # Window-scoped like every other count in this record; the
                # cumulative pair is stated separately so neither reading is
                # inferred. console_failures is read at record-build time, so
                # it includes a failure of the summary line that reports it.
                "console_failures": window["console_failures"],
                "write_failures": window["log_write_failures"],
                "console_failures_total": self.console_failures,
                "write_failures_total": log_total,
                # Always present, so the machine channel never has to infer
                # whether the two write_failures numbers above are current or
                # the last ones that could be read. False means "floor, not
                # measurement" - see _log_sink_failures.
                "write_failures_readable": log_readable,
                "drop_reasons": window["drop_reasons"],
                "cot_skip_reasons": window["cot_skip_reasons"],
                "timing_quality_modes": window["timing_quality_modes"],
                "violation_codes": window["violation_codes"],
                "warning_codes": window["warning_codes"],
                "oversize_datagram_kinds": window["oversize_datagram_kinds"],
                "send_failure_kinds": window["send_failure_kinds"],
            },
        )
        self.window = self._new_window()
        self.last_log = now


class MetricsLogger:
    def __init__(self, path, max_bytes=DEFAULT_METRICS_LOG_MAX_BYTES, backups=DEFAULT_METRICS_LOG_BACKUPS):
        self.path = Path(path)
        self.max_bytes = max(0, int(max_bytes)) if max_bytes is not None else 0
        self.backups = max(0, int(backups)) if backups is not None else 0
        self.write_failures = 0
        self._warned = False
        # Earliest monotonic time at which the undelivered sink warning may be
        # re-attempted. See SINK_WARNING_RETRY_SEC.
        self._warn_retry_at = 0.0
        # Records lost since the last successful append, and the first error of
        # that run. Emitted as an in-band gap marker when the sink recovers so
        # a consumer READS the discontinuity instead of inferring it from a
        # hole it has no way to see.
        self._pending_gap = 0
        self._gap_error = None

    def _rotate_if_needed(self):
        if not self.path.exists():
            return
        if self.max_bytes <= 0:
            return
        if self.path.stat().st_size < self.max_bytes:
            return
        if self.backups <= 0:
            self.path.write_text("", encoding="utf-8")
            return
        for idx in range(self.backups - 1, 0, -1):
            src = self.path.with_suffix(self.path.suffix + f".{idx}")
            dst = self.path.with_suffix(self.path.suffix + f".{idx + 1}")
            if src.exists():
                src.replace(dst)
        first = self.path.with_suffix(self.path.suffix + ".1")
        self.path.replace(first)

    def _write(self, record, rotate=True):
        """Append one record. `rotate=False` pins it to the current file.

        Rotation normally runs before every append, which is right for records
        that stand alone and wrong for the two-line gap marker + record pair:
        the marker exists to be read immediately above the record that follows
        the gap, and a rotation between them separates the two into different
        files - or, with backups <= 0, TRUNCATES the file the marker was just
        written into and destroys it outright, leaving exactly the pair of
        contiguous-looking records the marker exists to prevent (R1-11 R2-16).
        Deferring rotation for the trailing record costs at most one record of
        overshoot past max_bytes, once per gap; the next ordinary write
        rotates.
        """
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if rotate:
            self._rotate_if_needed()
        with self.path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, ensure_ascii=True) + "\n")

    def write(self, record):
        """Append one record; a sink failure degrades, it never raises.

        Every metrics call sits on the datagram path, including the
        receive-loop backstop's own handler. An unguarded raise here re-entered
        that handler with the identical exception and nothing caught it, so a
        single datagram terminated the gateway for every producer behind it -
        the exact outcome the backstop exists to prevent - and it did so
        precisely when an edge node is already under stress (disk full,
        read-only remount, log directory removed, permissions changed).

        This sink is observability, not translation. When it fails, the
        datagram is still translated, the in-memory counters are still honest,
        and no event is altered or laundered: nothing about the data changes,
        only whether a copy of the diagnostic reaches the file.

        The failure is announced ONCE on stderr, because a per-datagram warning
        storm on a full disk is its own outage, and counted in write_failures
        so the degradation is visible rather than silent. Writes keep being
        attempted, so the sink recovers on its own when the disk frees up or
        the directory comes back.

        Two things make "announced once" honest rather than merely quiet:

        - The latch is set on DELIVERY. Setting it on the attempt spent the one
          warning on a line that was never printed, and the coincidence is the
          CORRELATED case, not an exotic one: full disk and closed pipe are the
          documented primary causes here and they take stderr down with the log
          file. The result was zero warnings for the entire run even after
          stderr recovered. The re-attempt is bounded in TIME, not in count:
          "retry until delivered" reads as free only if an undelivered attempt
          produces no bytes, and on the shape that actually dominates here - a
          stream that accepts the write and fails at flush - print() has
          already put the whole ~473-byte warning into the stream before
          _warn_stderr can report the failure. Measured unbounded: 1000 failed
          writes produced 1000 warning lines and 473,000 bytes, which is the
          per-datagram storm this design exists to prevent (R1-11 R2-15). A
          count cap would silently stop reporting recovery; a time bound does
          not - the warning still lands whenever stderr comes back, within
          SINK_WARNING_RETRY_SEC, at O(1) lines per interval.
        - The loss is marked IN BAND. When the sink recovers, the gap marker
          below is appended ahead of the next record, in the SAME file, so a
          consumer reading the file sees `metrics_sink_gap` with the count and
          cause instead of two records that look contiguous. The counters that
          the stderr warning names also appear on the periodic summary and in
          the metrics record (GatewayMetrics.maybe_log), so neither channel
          points at a number with no output surface.

        What is still lost: if the sink never recovers, the marker never lands -
        a file cannot report its own end. That case is covered by the other
        channel (stderr warning plus write_failures on the console summary),
        which is why both sinks report each other.
        """
        try:
            marked = False
            if self._pending_gap:
                # Ahead of the record it precedes, so the marker is impossible
                # to read as belonging to the data that follows it.
                self._write(
                    {
                        "type": "metrics_sink_gap",
                        "ts": utc_now(),
                        "path": str(self.path),
                        "lost_records": self._pending_gap,
                        "first_error": self._gap_error,
                    }
                )
                self._pending_gap = 0
                self._gap_error = None
                marked = True
            # rotate=False after a marker: the marker and the record it
            # annotates must land in one file, or rotation silently defeats the
            # loss marking. Rotation for the pair already happened on the
            # marker's own append.
            self._write(record, rotate=not marked)
        except Exception as exc:  # noqa: BLE001 - observability must not kill translation
            self.write_failures += 1
            self._pending_gap += 1
            if self._gap_error is None:
                self._gap_error = _exc_detail(exc)
            now = time.monotonic()
            if not self._warned and now >= self._warn_retry_at:
                self._warn_retry_at = now + SINK_WARNING_RETRY_SEC
                self._warned = _warn_stderr(
                    f"WARNING: metrics log sink unavailable ({self.path}): "
                    f"{_exc_detail(exc)}; metrics logging is degraded "
                    "for the rest of this run and further sink failures are not "
                    "repeated (see write_failures on the periodic metrics "
                    "summary, and the metrics_sink_gap record written to the "
                    "log when the sink recovers)"
                )


class ProducerRateLimiter:
    def __init__(self, limit_per_sec):
        try:
            limit = int(limit_per_sec)
        except (TypeError, ValueError):
            limit = 0
        self.limit = max(0, limit)
        self.counters = {}
        self._window = None

    def allow(self, producer):
        if self.limit <= 0:
            return True
        key = producer or "UNKNOWN"
        now_window = int(time.monotonic())
        if now_window != self._window:
            # Counts from previous one-second windows can never influence
            # another decision; drop them so the per-producer map stays
            # bounded by the number of producers seen in the current window.
            self._window = now_window
            self.counters.clear()
        count = self.counters.get(key, 0)
        if count >= self.limit:
            return False
        self.counters[key] = count + 1
        return True


def _check_datagram_size(metrics, payload_len, threshold, kind, event_id=None, producer=None):
    """Record an oversize-datagram warning; never alters send behavior.

    Returns True when a warning was recorded. Disabled when threshold is
    falsy/non-positive or when no metrics sink exists.
    """
    if not metrics or not threshold or threshold <= 0:
        return False
    if payload_len <= threshold:
        return False
    metrics.record_oversize_datagram(
        payload_len, threshold, kind, event_id=event_id, producer=producer
    )
    return True


def _check_ts_plausibility(metrics, event, horizon_ms, now=None, event_id=None, producer=None):
    """Record an EVENT_TS_IMPLAUSIBLE warning; never blocks forwarding.

    Returns True when a warning was recorded. Disabled when `horizon_ms` is
    falsy/non-positive, when no metrics sink exists, or when `ts` sits
    inside [now - horizon_ms, now + horizon_ms]. `now` defaults to wall-clock
    UTC; a caller (tests) may pass a fixed instant instead. Runs on ANY
    zmeta_version -- this is a runtime check, not a schema one (X1-01,
    contract 3.1, "Actual time-source accuracy"), so v1.0's locked schema and v1.1.0's stricter utcDateTime
    pattern are both covered the same way.

    A `ts` that _parse_utc_z cannot read as an aware UTC instant takes the
    same code, reported with `direction: "unparseable"` and no `delta_ms`,
    because there is no instant to measure a delta against. This arm is the
    one the locked v1.0 lane needs. v1.0's `utcDateTime` is gated by the
    pattern `Z$` with annotation-only `format`, so `ts: "garbageZ"` validates
    clean there, and returning silently here left that event with no runtime
    diagnostic on either layer. A timestamp that cannot be read is
    implausible on its face, so the existing warn-only code carries it rather
    than a new one; `direction` is what tells an operator "unreadable" from
    "outside the horizon".
    """
    if not metrics or not horizon_ms or horizon_ms <= 0:
        return False
    if now is None or not isinstance(now, datetime):
        now = datetime.now(timezone.utc)
    event_block = event.get("event", {}) if isinstance(event, dict) else {}
    ts_raw = event_block.get("ts") if isinstance(event_block, dict) else None
    ts = _parse_utc_z(ts_raw)
    if ts is None:
        # `direction` and `reason` lead the details dict on purpose: a v1.0
        # `ts` has no length bound in schema, and _bounded_metrics_detail
        # truncates the tail at MAX_METRICS_DETAIL_CHARS, so an oversized
        # offending value must not be able to push the distinguishing fields
        # out of the record.
        metrics.record_warning(
            "EVENT_TS_IMPLAUSIBLE",
            event_id=event_id,
            producer=producer,
            details={
                "direction": "unparseable",
                "reason": "ts is not a readable aware UTC instant with a trailing Z",
                "horizon_ms": horizon_ms,
                "ts": ts_raw,
            },
        )
        return True
    delta_ms = (now - ts).total_seconds() * 1000.0
    if delta_ms > horizon_ms:
        direction = "past"
    elif delta_ms < -horizon_ms:
        direction = "future"
    else:
        return False
    metrics.record_warning(
        "EVENT_TS_IMPLAUSIBLE",
        event_id=event_id,
        producer=producer,
        details={
            "ts": ts_raw,
            "direction": direction,
            "delta_ms": round(delta_ms),
            "horizon_ms": horizon_ms,
        },
    )
    return True


def _send_datagram(sock, payload, addr, *, metrics=None, kind="forward", event_id=None, producer=None):
    """Send one UDP datagram; drop with an explicit diagnostic instead of crashing.

    UDP sends raise OSError for payloads above the ~65507-byte datagram limit
    and for transient socket errors. The gateway main loop must survive both:
    the datagram is dropped, the failure is counted and logged as a
    send_failure diagnostic, and the caller's success accounting only runs
    when the send actually happened. Nothing is truncated or retried, so no
    event is ever silently altered.
    """
    try:
        sock.sendto(payload, addr)
        return True
    except OSError as exc:
        if metrics:
            metrics.record_send_failure(
                kind, str(exc), len(payload), event_id=event_id, producer=producer
            )
        else:
            _warn_stderr(
                f"send failure kind={kind} bytes={len(payload)} error={exc}"
            )
        return False


def _record_backstop_drop(metrics, exc):
    """Account and announce one backstop drop along a path that cannot raise.

    The receive-loop backstop's handler used to call straight back into the
    metrics sink. When the sink was what failed inside the try, the identical
    exception was raised from inside the except, nothing caught it (__main__
    catches only KeyboardInterrupt), and one datagram terminated the gateway
    for every producer behind it - the single guarantee the backstop exists to
    provide.

    Order is deliberate and each step is honest:
      1. record_drop bumps the in-memory INTERNAL_ERROR counters BEFORE any
         I/O, so the operator-facing drop bucket stays correct even when every
         sink is gone.
      2. MetricsLogger.write and GatewayMetrics._print degrade in place, so the
         shipped sinks cannot raise here at all. The except below is for a sink
         that does not degrade - an operator-supplied logger, a test double -
         and it is not a silent swallow: the stderr warning below still names
         the original datagram failure.
      3. The warning goes through _warn_stderr last, so a degraded metrics sink
         can never suppress the one line an operator reads.
    """
    if metrics:
        try:
            metrics.record_drop("INTERNAL_ERROR")
            metrics.maybe_log()
        except Exception as sink_exc:  # noqa: BLE001 - the handler itself must not raise
            _warn_stderr(
                "WARNING: metrics sink raised while recording a dropped "
                f"datagram: {_exc_detail(sink_exc)}"
            )
    _warn_stderr(f"WARNING: datagram dropped after unexpected {_exc_detail(exc)}")


def unreadable_command_anchor(payload, event_ts=None):
    """Name the validity anchor that is present and cannot be read, or None.

    Both schema lanes admit timestamps this gateway cannot turn into an
    instant: the 1.0 lane gates `utcDateTime` on a trailing `Z` alone, and
    the 1.1.0 lane admits impossible calendar dates such as September 31.
    Another consumer may read such a value its own way (a lenient parser
    rolls September 31 into October 1), so the gateway cannot know when
    that command stops being executable.
    """
    if event_ts is not None and _parse_utc_z(event_ts) is None:
        return "event.ts"
    valid_from_ts = payload.get("valid_from_ts") if isinstance(payload, dict) else None
    if valid_from_ts is not None and _parse_utc_z(valid_from_ts) is None:
        return "payload.valid_from_ts"
    return None


def command_hold_ms(payload, now=None, event_ts=None):
    """Milliseconds, from receipt, for which a command's task_id is held.

    Contract 7.8: "A command's validity window begins at
    `payload.valid_from_ts` when present, otherwise at `event.ts`, and ends
    `payload.valid_for_ms` after that start". The hold covers that window,
    measured on the gateway's clock, and is wider than it on purpose.
    Contract 13.2 sets no time bound on a duplicate, so the window's end is
    the least the hold may be. Two receivers can run a command past that
    end. One that is handed the duration with no anchor, as the reference
    MAVLink mission intent hands it, counts `valid_for_ms` from its own
    receipt. One built before the window rule was written may count it from
    `event.ts` beside a `valid_from_ts`. The hold therefore runs to
    `valid_for_ms` after the latest of receipt, `event_ts` and
    `valid_from_ts`, plus COMMAND_HOLD_MARGIN_MS: a command that starts
    being valid in ten minutes and stays valid for one can still execute
    eleven minutes after receipt.

    An anchor that is already past adds nothing. An anchor that is present
    and cannot be read makes the hold infinite (see
    unreadable_command_anchor), which TaskDedupeCache refuses like any hold
    longer than its maximum. The value is otherwise uncapped.

    `now` defaults to the wall clock in UTC. A naive `now` is read as UTC.

    A `valid_for_ms` that `int()` cannot read, or reads as zero or less,
    falls back to 60000, as before; the schema refuses such a command before
    this is reached, so the fallback only serves a caller that skipped
    validation.
    """
    if unreadable_command_anchor(payload, event_ts) is not None:
        return math.inf
    valid_for_ms = payload.get("valid_for_ms") if isinstance(payload, dict) else None
    try:
        valid_for_ms = int(valid_for_ms)
    except (TypeError, ValueError, OverflowError):
        valid_for_ms = 60000
    if valid_for_ms <= 0:
        valid_for_ms = 60000
    if not isinstance(now, datetime):
        now = datetime.now(timezone.utc)
    elif now.utcoffset() is None:
        now = now.replace(tzinfo=timezone.utc)
    lead_ms = 0
    valid_from_ts = payload.get("valid_from_ts") if isinstance(payload, dict) else None
    for raw in (event_ts, valid_from_ts):
        anchor = _parse_utc_z(raw)
        if anchor is None:
            continue
        delta_ms = math.ceil((anchor - now).total_seconds() * 1000)
        if delta_ms > lead_ms:
            lead_ms = delta_ms
    return valid_for_ms + lead_ms + COMMAND_HOLD_MARGIN_MS


_COMMAND_DEDUPE_LIMITS = (
    ("command_dedupe_max_entries", MAX_COMMAND_DEDUPE_MAX_ENTRIES),
    ("command_max_hold_ms", MAX_COMMAND_MAX_HOLD_MS),
)


def _command_task_id(event):
    """The `payload.task_id` of a COMMAND_EVENT.

    None for any other event type, whatever its payload carries, and for a
    command whose `task_id` is missing, empty or not a string.
    """
    if not isinstance(event, dict):
        return None
    event_block = event.get("event")
    payload = event.get("payload")
    if not isinstance(event_block, dict) or event_block.get("event_type") != "COMMAND_EVENT":
        return None
    task_id = payload.get("task_id") if isinstance(payload, dict) else None
    return task_id if isinstance(task_id, str) and task_id else None


def _resolve_relative_path(base_dir, value):
    path = Path(value)
    if not path.is_absolute():
        path = (base_dir / path).resolve()
    return path


def load_config(path):
    if not path:
        return {}
    config_path = Path(path)
    if not config_path.is_file():
        raise FileNotFoundError(f"config not found: {config_path}")
    data = json.loads(config_path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("config must be a JSON object")
    base_dir = config_path.resolve().parent
    if "schema_path" in data:
        data["schema_path"] = _resolve_relative_path(base_dir, data["schema_path"])
    if "policy_dir" in data:
        data["policy_dir"] = _resolve_relative_path(base_dir, data["policy_dir"])
    return data


def _apply_address(config_value, host_key, port_key, settings):
    if not isinstance(config_value, dict):
        return
    host = config_value.get("host")
    port = config_value.get("port")
    if host:
        settings[host_key] = host
    if port is not None:
        settings[port_key] = port


def _validate_port(port, label):
    try:
        value = int(port)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{label} must be an integer") from exc
    if not (1 <= value <= 65535):
        raise ValueError(f"{label} must be between 1 and 65535")
    return value


def _normalize_int(value, label, allow_zero=True):
    if value is None:
        return None
    try:
        number = int(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{label} must be an integer") from exc
    if number < 0 or (number == 0 and not allow_zero):
        raise ValueError(f"{label} must be positive")
    return number


def _plain_integer_flag(text):
    """argparse type for a flag whose value is not coerced.

    Plain ASCII digits with no sign, space, underscore or leading zero.
    `int` alone also accepts "1_000", " 7 ", "+7", "0007" and digits from
    other scripts, each of which is a number the operator did not write.
    """
    if len(text) > 18:
        # Longer than any setting's range, and past a point int() itself
        # refuses. The message does not repeat the value.
        raise argparse.ArgumentTypeError(f"a value of {len(text)} characters is out of range")
    if not (text.isascii() and text.isdigit()) or (len(text) > 1 and text[0] == "0"):
        raise argparse.ArgumentTypeError(f"{text!r} is not written as plain digits")
    return int(text)


def _load_jsonl(path: Path):
    lines = [raw.strip() for raw in path.read_text(encoding="utf-8").splitlines() if raw.strip()]
    for line in lines:
        try:  # contract 3.5: a repeated member name is refused, never read to its last value
            yield json.loads(line, object_pairs_hook=pairs_refusing_duplicates)
        except DecodeAmbiguousError as exc:
            raise SystemExit(f"self-test failed: DECODE_AMBIGUOUS in {path.name}: {exc}") from exc


def run_self_test(root: Path, settings: dict):
    print("self-test: schema + policy")
    _ = load_schema(settings["schema_path"])
    _ = load_policy(settings["policy_dir"])

    examples_path = root / "tools" / "validate_examples.py"
    if examples_path.exists():
        print("self-test: validate examples")
        result = subprocess.call([sys.executable, str(examples_path), "--require-all", "--strict"])
        if result != 0:
            raise SystemExit("self-test failed: examples validation failed")

    conformance_path = root / "tools" / "validate_conformance.py"
    if conformance_path.exists():
        print("self-test: conformance pack")
        result = subprocess.call([sys.executable, str(conformance_path), "--strict"])
        if result != 0:
            raise SystemExit("self-test failed: conformance validation failed")

    roundtrip_path = root / "examples" / "encoding-roundtrip.jsonl"
    if roundtrip_path.exists():
        print("self-test: encoding round-trip")
        for event in _load_jsonl(roundtrip_path):
            encoded = _encode_cbor(event)
            decoded = _decode_cbor(encoded)
            if decoded != event:
                raise SystemExit("self-test failed: CBOR round-trip mismatch")
            if zmeta_compact is None:
                raise SystemExit("self-test failed: compact support missing")
            compact = zmeta_compact.dumps(event)
            expanded = zmeta_compact.loads(compact)
            if expanded != event:
                raise SystemExit("self-test failed: compact round-trip mismatch")
            if zmeta_proto is None:
                raise SystemExit("self-test failed: protobuf support missing")
            proto = zmeta_proto.dumps(event)
            proto_expanded = zmeta_proto.loads(proto)
            if proto_expanded != event:
                raise SystemExit("self-test failed: protobuf round-trip mismatch")

    print("self-test: ok")


def _normalize_profiles(value, fallback):
    if value is None:
        return list(fallback)
    if isinstance(value, str):
        tokens = [token.strip().upper() for token in value.split(",") if token.strip()]
        return tokens or list(fallback)
    if isinstance(value, list):
        tokens = [str(token).strip().upper() for token in value if str(token).strip()]
        return tokens or list(fallback)
    return list(fallback)


def _normalize_field_list(value, fallback):
    if value is None:
        return list(fallback)
    if isinstance(value, str):
        tokens = [token.strip() for token in value.split(",") if token.strip()]
        return tokens or list(fallback)
    if isinstance(value, list):
        tokens = [str(token).strip() for token in value if str(token).strip()]
        return tokens or list(fallback)
    return list(fallback)


def _reject_protected_strip_paths(fields):
    # Fail fast at config load: stripping a protected path (or anything nested
    # under one) would launder degraded data or move a command's validity
    # window; PROTECTED_STRIP_PATH_REASONS gives each prefix its own reason.
    # Comparison is segment-wise so a protected prefix matches itself and its
    # children, but not lookalike sibling names.
    for path in fields:
        parts = [part for part in str(path).split(".") if part]
        for prefix in PROTECTED_STRIP_PATH_PREFIXES:
            prefix_parts = prefix.split(".")
            if parts[: len(prefix_parts)] == prefix_parts:
                raise ValueError(
                    f"strip_optional_fields entry '{path}' is protected and "
                    "must not be silently stripped: "
                    f"'{prefix}' "
                    f"{PROTECTED_STRIP_PATH_REASONS[prefix]}"
                )


def _should_apply(profile, enabled, profiles):
    if not enabled:
        return False
    if not profiles:
        return True
    return profile in profiles


def _require_cbor():
    if cbor2 is None and zmeta_cbor is None:
        raise SystemExit("CBOR support requires cbor2 or zmeta_cbor.")


def _require_compact():
    if zmeta_compact is None:
        raise SystemExit("Compact encoding requires zmeta_compact.")


# Exception tuple for except-clauses that must not reference zmeta_compact
# when the optional module is absent (an empty tuple matches nothing).
_COMPACT_UNREPRESENTABLE = (
    (zmeta_compact.CompactUnrepresentableError,) if zmeta_compact is not None else ()
)


def _require_proto():
    if zmeta_proto is None:
        raise SystemExit("Protobuf encoding requires zmeta_proto.")


def _cbor_self_test():
    _require_cbor()
    sample = {
        "a": 1,
        "b": -1,
        "c": 1.5,
        "d": "x",
        "e": [1, 2],
        "f": True,
        "g": None,
    }
    encoded = _encode_cbor(sample)
    decoded = _decode_cbor(encoded)
    if decoded != sample:
        raise SystemExit("CBOR self-test failed: round-trip mismatch")
    if _encode_cbor({"b": 1, "a": 2}) != _encode_cbor({"a": 2, "b": 1}):
        raise SystemExit("CBOR self-test failed: non-deterministic map encoding")


def _decode_cbor(message):
    _require_cbor()
    if zmeta_cbor is not None:
        return zmeta_cbor.loads(message)
    return cbor2_loads_naming_refusal(cbor2, message)


# H1-07 (docs/zmeta_doctrine_review_log.md, Cycle H1): the fail-closed value
# model of spec/compact-binary-mapping.md ("Value Model, Tags, and Expansion
# Bound") applies to ANY CBOR ingress, not only the compact envelope. The
# preferred backend (zmeta_cbor) refuses tags, over-deep nesting, and
# oversized messages at parse, but the cbor2 fallback interprets tags before
# the gateway can see them: value-sharing tags 28/29 arrive as containers
# reachable more than once (or as cycles), bignum tags 2/3 as integers
# outside the 64-bit range. Pre-fix, a tagged or 65..400-deep datagram on
# the plain-cbor envelope was accepted on a cbor2-only install and refused
# on a zmeta_cbor install -- one datagram, two meanings, decided by the
# local install, one envelope over from the seam the compact clause closed.
#
# The pre-decode depth bound below exists because cbor2.loads recurses on
# wire nesting BEFORE any post-decode scan can run, and on the C-extension
# builds that recursion past cbor2's own guard is a crash, not a catchable
# error. Whether the installed cbor2 exposes the max_depth knob is PROBED
# once, never guessed from version strings, because behavior must not
# depend on which cbor2 backend or release is installed. Where the knob is
# absent (cbor2 < 6), no pre-decode bound is possible on that path and the
# residual is cbor2's internal nesting guard; the post-decode scan still
# refuses everything it survives.
def _cbor2_loads_supports_max_depth():
    if cbor2 is None:
        return False
    try:
        cbor2.loads(b"\x01", max_depth=8)  # 0x01 is the CBOR integer 1
    except TypeError:
        return False
    except Exception:  # pragma: no cover - a cbor2 that cannot decode an int
        return False
    return True


_CBOR2_LOADS_MAX_DEPTH = _cbor2_loads_supports_max_depth()


def _decode_cbor_envelope(message):
    """Decode a plain-cbor ingress datagram under the canonical value model.

    _decode_cbor stays the raw codec shim; this is the ingress seam. The
    value-model scan (zmeta_compact._refuse_unexpandable, the same one the
    compact envelope runs in decode_event) runs on the DECODED object on
    BOTH backends -- zmeta_cbor refuses every tag at parse but carries NaN
    natively, so scanning only the fallback would leave the two envelopes
    divergent in the other direction. A refusal raises, which the caller
    (process_message) surfaces as a counted SCHEMA_INVALID diagnostic --
    loud, never a silent drop.
    """
    _require_cbor()
    if zmeta_cbor is not None:
        decoded = zmeta_cbor.loads(message)
    elif zmeta_compact is None:
        # Bare-cbor2 install with no scanner importable: fail closed. Bare
        # cbor2.loads would silently interpret tags the canonical event
        # model does not define, and nothing on this install can tell a
        # clean datagram from a tagged one after the fact.
        raise ValueError(
            "cbor ingress refused: neither zmeta_cbor nor zmeta_compact is "
            "importable, so the fail-closed value-model scan "
            "(spec/compact-binary-mapping.md, 'Value Model, Tags, and "
            "Expansion Bound') cannot run; refusing rather than "
            "interpreting CBOR tags the canonical event model does not "
            "define"
        )
    elif _CBOR2_LOADS_MAX_DEPTH:
        # Same limit the scan and zmeta_cbor declare (accept sets verified
        # identical at the 64/65 boundary), enforced at parse so hostile
        # wire depth is refused before a C-extension decoder can recurse
        # on it.
        decoded = cbor2_loads_naming_refusal(cbor2, message, max_depth=zmeta_compact.COMPACT_MAX_DEPTH)
    else:  # pragma: no cover - cbor2 without the max_depth knob
        decoded = cbor2_loads_naming_refusal(cbor2, message)
    if zmeta_compact is not None:
        zmeta_compact._refuse_unexpandable(
            decoded, zmeta_compact.DEFAULT_MAX_EXPANDED_NODES
        )
    return decoded


def _encode_cbor(obj):
    _require_cbor()
    if zmeta_cbor is not None:
        return zmeta_cbor.dumps(obj)
    return cbor2.dumps(obj, canonical=True)


def _looks_like_event(obj):
    return isinstance(obj, dict) and {"event", "source", "payload"}.issubset(obj)


def _json_loads(text):
    # Contract 3.5; doctrine F7-01: a JSON text that repeats a member name is not a
    # valid encoded event. Refused, never read last-wins (DECODE_AMBIGUOUS).
    return json.loads(text, object_pairs_hook=pairs_refusing_duplicates)


def _decode_message(message, input_encoding):
    if input_encoding == "json":
        text = message.decode("utf-8")
        return _json_loads(text)
    if input_encoding == "cbor":
        return _decode_cbor_envelope(message)
    if input_encoding == "compact":
        _require_compact()
        compact_obj = _decode_cbor(message)
        return zmeta_compact.decode_event(compact_obj)
    if input_encoding == "proto":
        _require_proto()
        return zmeta_proto.loads(message)
    if input_encoding == "auto":
        prefix = message.lstrip()[:1]
        if prefix in (b"{", b"["):
            try:
                text = message.decode("utf-8")
                return _json_loads(text)
            except (UnicodeDecodeError, json.JSONDecodeError):
                decoded = _decode_cbor(message)
                if zmeta_compact is not None and zmeta_compact.is_compact(decoded):
                    return zmeta_compact.decode_event(decoded)
                if _looks_like_event(decoded):
                    return decoded
        try:
            decoded = _decode_cbor(message)
            if zmeta_compact is not None and zmeta_compact.is_compact(decoded):
                return zmeta_compact.decode_event(decoded)
            if _looks_like_event(decoded):
                return decoded
        except Exception:
            pass
        if zmeta_proto is not None:
            try:
                return zmeta_proto.loads(message)
            except Exception as exc:
                if is_decode_ambiguous(exc) and zmeta_proto.carries_event_members(message):
                    # whole protobuf bytes carrying fields 2, 3 and 4 that the decoder
                    # refused as ambiguous are not JSON in disguise; report the refusal
                    raise
        text = message.decode("utf-8")
        return _json_loads(text)
    raise ValueError(f"unsupported input encoding: {input_encoding}")


def _encode_message(event, output_encoding):
    if output_encoding == "json":
        return json.dumps(event, separators=(",", ":"), ensure_ascii=True).encode("utf-8")
    if output_encoding == "cbor":
        return _encode_cbor(event)
    if output_encoding == "compact":
        _require_compact()
        zmeta_compact.verify_representable(event)
        compact_obj = zmeta_compact.encode_event(event)
        return _encode_cbor(compact_obj)
    if output_encoding == "proto":
        _require_proto()
        return zmeta_proto.dumps(event)
    raise ValueError(f"unsupported output encoding: {output_encoding}")


def _encode_outgoing_or_diagnostic(
    outgoing, settings, *, contract_hashes, should_stamp_profile, metrics
):
    """Encode an outgoing event, degrading to a diagnostic instead of raising.

    An encoding that cannot carry an event honestly (compact refuses lossy
    encodes) is replaced with an ENCODING_UNSUPPORTED diagnostic. The
    diagnostic can inherit the very value that was unrepresentable - it
    copies the original's event_id into metrics.original_event_id - so the
    fallback ladder ends with the documented UNKNOWN correlation sentinel,
    which carries no caller-controlled content. The receive loop must never
    terminate because one event is unrepresentable on the output encoding.

    Returns (payload, event); payload is None only when even the minimal
    diagnostic cannot be encoded, and the caller drops the datagram.
    """
    try:
        return _encode_message(outgoing, settings["output_encoding"]), outgoing
    except _COMPACT_UNREPRESENTABLE as exc:
        error = str(exc)

    if metrics:
        event_block = outgoing.get("event", {}) if isinstance(outgoing, dict) else {}
        source = outgoing.get("source", {}) if isinstance(outgoing, dict) else {}
        metrics.record_violation(
            "ENCODING_UNSUPPORTED",
            event_id=event_block.get("event_id"),
            producer=source.get("producer") if isinstance(source, dict) else None,
        )

    for original in (outgoing, None):
        diagnostic = build_violation_event(
            "ENCODING_UNSUPPORTED",
            original=original,
            details={"error": error},
            contract_hashes=contract_hashes,
            stamp_contract_hash=settings["stamp_contract_hash"],
            force_schema_violation=True,
            identity=_identity_from_settings(settings),
        )
        if should_stamp_profile:
            diagnostic["profile"] = settings["profile"]
        try:
            return _encode_message(diagnostic, settings["output_encoding"]), diagnostic
        except _COMPACT_UNREPRESENTABLE:
            continue
    return None, outgoing


def _strip_optional_fields(event, fields):
    if not fields:
        return
    for path in fields:
        parts = [part for part in str(path).split(".") if part]
        if not parts:
            continue
        target = event
        for key in parts[:-1]:
            if not isinstance(target, dict):
                target = None
                break
            target = target.get(key)
        if isinstance(target, dict):
            target.pop(parts[-1], None)


def _source_key(event):
    source = event.get("source", {}) if isinstance(event, dict) else {}
    return (
        str(source.get("platform_id") or "UNKNOWN"),
        str(source.get("producer") or "UNKNOWN"),
        str(source.get("node_role") or "UNKNOWN"),
    )


def _event_timing_quality(event):
    if not isinstance(event, dict):
        return None
    payload = event.get("payload", {})
    if not isinstance(payload, dict):
        return None
    candidates = [
        payload.get("timing_quality"),
        payload.get("quality", {}).get("timing_quality")
        if isinstance(payload.get("quality"), dict)
        else None,
        payload.get("quality"),
    ]
    for timing in candidates:
        if not isinstance(timing, dict):
            continue
        if {"time_source", "sync_state", "est_error_ms", "last_sync_ts"}.issubset(timing):
            return timing
    return None


def _config_list_values(value):
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]
    if isinstance(value, str) and value.strip():
        return [value.strip()]
    return []


def _timing_use_limits(timing_freshness_policy, mode):
    if not isinstance(timing_freshness_policy, dict):
        return {}
    limits = timing_freshness_policy.get("use_limits", {})
    if not isinstance(limits, dict):
        return {}
    mode_limits = limits.get(mode, {})
    return mode_limits if isinstance(mode_limits, dict) else {}


def _append_gateway_risk_adjudication(event, record):
    payload = event.get("payload") if isinstance(event, dict) else None
    if not isinstance(payload, dict) or not isinstance(record, dict):
        return False
    extensions = payload.get("extensions")
    if not isinstance(extensions, dict):
        extensions = {}
        payload["extensions"] = extensions
    records = extensions.get("risk_adjudication")
    if not isinstance(records, list):
        records = []
        extensions["risk_adjudication"] = records
    records.append(record)
    return True


def _apply_failure_mode_degradation(
    event, failure_modes, timing_state, timing_freshness_policy=None
):
    if not failure_modes or not isinstance(event, dict):
        return False
    if event.get("event", {}).get("event_type") != "STATE_EVENT":
        return False
    timing_loss = failure_modes.get("timing_loss", {})
    if not isinstance(timing_loss, dict) or not timing_loss.get("enabled", False):
        return False
    latest = getattr(timing_state, "latest_timing", {}).get(_source_key(event)) if timing_state else None
    if timing_state and hasattr(timing_state, "get_timing"):
        _key, latest = timing_state.get_timing(event)
    if not latest or latest.get("sync_state") != "UNSYNCED":
        return False
    try:
        factor = float(timing_loss.get("confidence_reduction_factor", 2.0))
    except (TypeError, ValueError):
        factor = 2.0
    if factor <= 0:
        return False
    confidence = event.get("confidence")
    if isinstance(confidence, bool) or not isinstance(confidence, (int, float)):
        return False
    if _is_non_finite_number(confidence):
        # Same clamp, same defect as validators.apply_timing_freshness_
        # degradation: `min(1.0, nan)` is 1.0, so degrading a NaN confidence
        # would publish MAXIMUM confidence. This runs on the outgoing event
        # ahead of validate_outgoing_event, so the value is left intact for
        # that gate to refuse rather than overwritten with a clean-looking
        # one (R1-11 residual against A-01).
        return False

    if factor < 1:
        # a reduction that would raise the value is declined (contract 4.2)
        return False
    before = confidence
    event["confidence"] = max(0.0, min(1.0, confidence / factor))
    limits = _timing_use_limits(timing_freshness_policy, "degrade")
    effects = {"confidence_reduction_factor": factor}
    if event["confidence"] != before:
        # contract 4.5.1: the record carries the value the reduction replaced
        effects["confidence_claimed"] = before
    record = {
        "risk_dimension": "timing",
        "reason_code": "TIMING_STATUS_UNSYNCED",
        "policy_mode": "degrade",
        "policy_decision": "DEGRADED_ACCEPT",
        "policy_ref": "gateway.failure_modes.timing_loss",
        "effects": effects,
    }
    allowed_uses = _config_list_values(limits.get("allowed_uses"))
    prohibited_uses = _config_list_values(limits.get("prohibited_uses"))
    if allowed_uses:
        record["allowed_uses"] = allowed_uses
    if prohibited_uses:
        record["prohibited_uses"] = prohibited_uses
    source = event.get("source", {})
    if isinstance(source, dict):
        record["producer"] = source.get("producer")
    if isinstance(latest, dict):
        record["timing_status_ts"] = latest.get("_event_ts")
        record["sync_state"] = latest.get("sync_state")
    return _append_gateway_risk_adjudication(event, record)


def _cot_skip_reason(event):
    if not isinstance(event, dict):
        return None
    event_block = event.get("event", {})
    if not isinstance(event_block, dict) or event_block.get("event_type") != "STATE_EVENT":
        return None
    payload = event.get("payload", {})
    if not isinstance(payload, dict):
        return "PAYLOAD_INVALID"
    if not payload.get("track_id"):
        return "MISSING_TRACK_ID"
    geo = payload.get("geo")
    if not isinstance(geo, dict) or geo.get("lat") is None or geo.get("lon") is None:
        return "MISSING_GEO"
    # R2-30: a value-honesty refusal must be filterable apart from the
    # generic bucket. cot_skipped reason tokens are gateway-internal
    # (outer-ring per the 2026-07-27 vocabulary-boundary adjudication), so
    # naming the condition mints nothing. Scope matches what the adapter
    # actually refuses on: zmeta_to_cot deliberately tolerates non-finite
    # values inside payload.extensions, so the probe excludes them - the
    # token must never attribute a refusal to a condition that did not
    # cause it.
    probe_payload = dict(payload)
    probe_payload.pop("extensions", None)
    probe = dict(event)
    probe["payload"] = probe_payload
    if _find_non_finite(probe) is not None:
        return "NON_FINITE_VALUE"
    return "UNCONVERTIBLE"


def _cot_refusal_reason(event, refusal):
    """The counted reason for a refused CoT projection.

    The adapter names two cds refusals itself, at the refusal that fired:
    AFFILIATION_ASSERTED (a CoT type off the unknown branch, doctrine F3-05)
    and VALIDITY_LAPSED (the event's own validity ran out before projection,
    doctrine F3-03). Every other refusal is classified from the event's shape
    by _cot_skip_reason. Like it, these are gateway-internal cot_skipped
    tokens and mint no vocabulary.
    """
    named = refusal.get("reason") if isinstance(refusal, dict) else None
    return named or _cot_skip_reason(event)


def validate_outgoing_event(event, validator, policy, profile):
    """Violations that should stop an outgoing event, warnings excluded.

    ``validator`` is the inbound lane's. A forwarded producer event is
    checked against it; a GatewayDiagnostic is checked against the schema
    its own declared zmeta_version selects (see _outgoing_schema_validator).
    Every other check is the same for both.
    """
    severity_map = policy.get("violation_severities", {})
    checks = []
    checks.extend(
        validate_schema(event, _outgoing_schema_validator(event, validator), severity_map)[1]
    )
    if checks:
        return checks
    checks.extend(
        validate_role(event, {"roles": policy["roles"], "deny": policy["deny"]}, severity_map)[1]
    )
    checks.extend(validate_profile(event, profile, policy["profiles"], severity_map)[1])
    checks.extend(validate_semantics(event, policy["semantics"], severity_map)[1])
    checks.extend(
        validate_lineage(
            event,
            policy.get("lineage", {}),
            state=None,
            profile=profile,
            severity_map=severity_map,
        )[1]
    )
    checks.extend(
        validate_producer_authority(
            event, policy.get("producer_authority", {}), severity_map
        )[1]
    )
    checks.extend(validate_routing(event, policy["routing"], severity_map)[1])
    return [violation for violation in checks if violation.get("severity") != "warn"]


# The failure modes, and their members, this gateway reads. The shipped edge
# configs once enabled observation_timeout, deconfliction_offline and
# fusion_instability, and timing_loss.gate_fusion_threshold, none of which the
# gateway ever read, so a deployment that copied them believed it had command
# queueing and instability holds it did not have (design gate 3). Any other
# key is reported at startup by unread_failure_mode_keys.
IMPLEMENTED_FAILURE_MODES = {
    "timing_loss": frozenset({"enabled", "confidence_reduction_factor"}),
}


def unread_failure_mode_keys(failure_modes):
    """Sorted paths under `failure_modes` that this gateway does not read."""
    unread = []
    if not isinstance(failure_modes, dict):
        return unread
    for key, value in failure_modes.items():
        members = IMPLEMENTED_FAILURE_MODES.get(key)
        if members is None:
            unread.append(f"failure_modes.{key}")
        elif isinstance(value, dict):
            unread.extend(f"failure_modes.{key}.{m}" for m in value if m not in members)
    return sorted(unread)


def build_settings(root, args, config):
    settings = {
        "profile": None,
        "listen_host": "0.0.0.0",
        "listen_port": 5555,
        "forward_host": "127.0.0.1",
        "forward_port": 5556,
        "emit_cot": False,
        "cot_host": "127.0.0.1",
        "cot_port": 6969,
        "cot_config": None,
        "schema_path": root / "schema" / "zmeta-event-1.0.schema.json",
        "policy_dir": root / "policy",
        "input_encoding": "json",
        "output_encoding": "json",
        "stamp_profile": True,
        "stamp_profile_profiles": list(DEFAULT_STAMP_PROFILE_PROFILES),
        "stamp_timing": True,
        "stamp_timing_profiles": list(DEFAULT_STAMP_TIMING_PROFILES),
        "strip_optional_fields": list(DEFAULT_STRIP_OPTIONAL_FIELDS),
        "strip_optional_fields_profiles": list(DEFAULT_STRIP_OPTIONAL_FIELDS_PROFILES),
        "strict_validation": False,
        "emit_metrics": True,
        "metrics_interval_sec": DEFAULT_METRICS_INTERVAL_SEC,
        "rate_limit_per_sec": DEFAULT_RATE_LIMIT_PER_SEC,
        "rate_limit_producer_per_sec": DEFAULT_RATE_LIMIT_PRODUCER_PER_SEC,
        "event_index_max_entries": DEFAULT_EVENT_INDEX_MAX_ENTRIES,
        "metrics_log_path": None,
        "metrics_log_max_bytes": DEFAULT_METRICS_LOG_MAX_BYTES,
        "metrics_log_backups": DEFAULT_METRICS_LOG_BACKUPS,
        "warn_datagram_bytes": DEFAULT_WARN_DATAGRAM_BYTES,
        "ts_plausibility_horizon_ms": DEFAULT_TS_PLAUSIBILITY_HORIZON_MS,
        "command_dedupe_max_entries": DEFAULT_COMMAND_DEDUPE_MAX_ENTRIES,
        "command_max_hold_ms": DEFAULT_COMMAND_MAX_HOLD_MS,
        "stamp_contract_hash": False,
        "gateway_producer": DEFAULT_GATEWAY_PRODUCER,
        "gateway_node_role": DEFAULT_GATEWAY_NODE_ROLE,
        "require_schema_hash": None,
        "require_policy_hash": None,
        "require_contract_hash": None,
        "failure_modes": {},
    }

    if config:
        settings["profile"] = config.get("profile", settings["profile"])
        _apply_address(config.get("listen"), "listen_host", "listen_port", settings)
        _apply_address(config.get("forward"), "forward_host", "forward_port", settings)
        _apply_address(config.get("cot"), "cot_host", "cot_port", settings)
        cot_block = config.get("cot")
        if isinstance(cot_block, dict):
            # A `cot` block that is mistyped fails loud, not open: a `config`
            # that is not an object, or a key the gateway does not read
            # (such as `cot_config`), would otherwise run the standard
            # profile in silence where the deployment meant another.
            unknown = sorted(set(cot_block) - COT_BLOCK_KEYS)
            if unknown:
                raise ValueError(
                    f"cot block has unknown key(s) {', '.join(unknown)}; "
                    f"accepted keys are {', '.join(sorted(COT_BLOCK_KEYS))}"
                )
            if cot_block.get("config") is not None and not isinstance(cot_block["config"], dict):
                raise ValueError("cot.config must be an object of adapter settings")
        if isinstance(cot_block, dict) and isinstance(cot_block.get("config"), dict):
            # Deployment-asserted CoT projection knobs (geopointsrc /
            # altsrc / how pedigrees, team names, default_ce/le, ...),
            # passed through verbatim to zmeta_to_cot. Unasserted pedigrees
            # stay OMITTED - the honest default - so a deployment that
            # wants <precisionlocation> ellipse detail or a `how` attribute
            # on TAK must assert its position source here, never have it
            # fabricated for them (CR-11 / H1-05).
            settings["cot_config"] = dict(cot_block["config"])
            # A profile the adapter cannot run is a configuration error, and
            # the deployment learns it here, not as a refusal of every track.
            validate_cot_config(settings["cot_config"])
        if "emit_cot" in config:
            settings["emit_cot"] = bool(config["emit_cot"])
        if "schema_path" in config:
            settings["schema_path"] = Path(config["schema_path"])
        if "policy_dir" in config:
            settings["policy_dir"] = Path(config["policy_dir"])
        if "input_encoding" in config:
            settings["input_encoding"] = str(config["input_encoding"]).strip().lower()
        if "output_encoding" in config:
            settings["output_encoding"] = str(config["output_encoding"]).strip().lower()
        if "stamp_profile" in config:
            settings["stamp_profile"] = bool(config["stamp_profile"])
        if "stamp_profile_profiles" in config:
            settings["stamp_profile_profiles"] = _normalize_profiles(
                config["stamp_profile_profiles"], settings["stamp_profile_profiles"]
            )
        if "stamp_timing" in config:
            settings["stamp_timing"] = bool(config["stamp_timing"])
        if "stamp_timing_profiles" in config:
            settings["stamp_timing_profiles"] = _normalize_profiles(
                config["stamp_timing_profiles"], settings["stamp_timing_profiles"]
            )
        if "strip_optional_fields" in config:
            if config["strip_optional_fields"] is False:
                settings["strip_optional_fields"] = []
            else:
                settings["strip_optional_fields"] = _normalize_field_list(
                    config["strip_optional_fields"], settings["strip_optional_fields"]
                )
        if "strip_optional_fields_profiles" in config:
            settings["strip_optional_fields_profiles"] = _normalize_profiles(
                config["strip_optional_fields_profiles"],
                settings["strip_optional_fields_profiles"],
            )
        if "strict_validation" in config:
            settings["strict_validation"] = bool(config["strict_validation"])
        if "emit_metrics" in config:
            settings["emit_metrics"] = bool(config["emit_metrics"])
        if "metrics_interval_sec" in config:
            settings["metrics_interval_sec"] = _normalize_int(
                config["metrics_interval_sec"], "metrics_interval_sec", allow_zero=True
            )
        if "rate_limit_per_sec" in config:
            settings["rate_limit_per_sec"] = _normalize_int(
                config["rate_limit_per_sec"], "rate_limit_per_sec", allow_zero=True
            )
        if "rate_limit_producer_per_sec" in config:
            settings["rate_limit_producer_per_sec"] = _normalize_int(
                config["rate_limit_producer_per_sec"], "rate_limit_producer_per_sec", allow_zero=True
            )
        if "event_index_max_entries" in config:
            # Strict, unlike the lenient integers above: nothing is coerced,
            # and null does not mean the default.
            settings["event_index_max_entries"] = normalize_event_index_max_entries(
                config["event_index_max_entries"]
            )
        if "metrics_log_path" in config:
            if config["metrics_log_path"] is None:
                settings["metrics_log_path"] = None
            else:
                value = str(config["metrics_log_path"]).strip()
                settings["metrics_log_path"] = value or None
        if "metrics_log_max_bytes" in config:
            settings["metrics_log_max_bytes"] = _normalize_int(
                config["metrics_log_max_bytes"], "metrics_log_max_bytes", allow_zero=True
            )
        if "metrics_log_backups" in config:
            settings["metrics_log_backups"] = _normalize_int(
                config["metrics_log_backups"], "metrics_log_backups", allow_zero=True
            )
        if "warn_datagram_bytes" in config:
            settings["warn_datagram_bytes"] = _normalize_int(
                config["warn_datagram_bytes"], "warn_datagram_bytes", allow_zero=True
            )
        if "ts_plausibility_horizon_ms" in config:
            settings["ts_plausibility_horizon_ms"] = _normalize_int(
                config["ts_plausibility_horizon_ms"],
                "ts_plausibility_horizon_ms",
                allow_zero=True,
            )
        for key, maximum in _COMMAND_DEDUPE_LIMITS:
            if key in config:
                settings[key] = _positive_int_limit(config[key], key, maximum)
        if "stamp_contract_hash" in config:
            settings["stamp_contract_hash"] = bool(config["stamp_contract_hash"])
        for key in ("gateway_producer", "gateway_node_role"):
            if key in config:
                value = "" if config[key] is None else str(config[key]).strip()
                if not value:
                    raise ValueError(f"{key} must be a non-empty string")
                settings[key] = value
        if "require_schema_hash" in config:
            value = config["require_schema_hash"]
            settings["require_schema_hash"] = str(value).strip() if value is not None else None
        if "require_policy_hash" in config:
            value = config["require_policy_hash"]
            settings["require_policy_hash"] = str(value).strip() if value is not None else None
        if "require_contract_hash" in config:
            value = config["require_contract_hash"]
            settings["require_contract_hash"] = str(value).strip() if value is not None else None
        if "failure_modes" in config and isinstance(config["failure_modes"], dict):
            settings["failure_modes"] = config["failure_modes"]
            for path in unread_failure_mode_keys(config["failure_modes"]):
                # A control that reads as enabled and does nothing is worse
                # than none, so say so at startup. Not a startup error: a
                # deployment that copied the old shipped config keeps running.
                _warn_stderr(
                    f"gateway config: {path} is not implemented by this gateway "
                    "and has no effect"
                )

    if args.profile:
        settings["profile"] = args.profile
    if args.listen_host:
        settings["listen_host"] = args.listen_host
    if args.listen_port is not None:
        settings["listen_port"] = args.listen_port
    if args.forward_host:
        settings["forward_host"] = args.forward_host
    if args.forward_port is not None:
        settings["forward_port"] = args.forward_port
    if args.cot_host:
        settings["cot_host"] = args.cot_host
    if args.cot_port is not None:
        settings["cot_port"] = args.cot_port
    if args.schema_path:
        settings["schema_path"] = Path(args.schema_path)
    if args.policy_dir:
        settings["policy_dir"] = Path(args.policy_dir)
    if args.input_encoding:
        settings["input_encoding"] = args.input_encoding
    if args.output_encoding:
        settings["output_encoding"] = args.output_encoding
    if args.emit_cot:
        settings["emit_cot"] = True
    if args.no_emit_cot:
        settings["emit_cot"] = False
    if args.no_stamp_profile:
        settings["stamp_profile"] = False
    if args.no_stamp_timing:
        settings["stamp_timing"] = False
    if args.no_strip_optional_fields:
        settings["strip_optional_fields"] = []
    if args.strict_validation:
        settings["strict_validation"] = True
    if args.metrics_interval_sec is not None:
        settings["metrics_interval_sec"] = _normalize_int(
            args.metrics_interval_sec, "metrics_interval_sec", allow_zero=True
        )
    if args.rate_limit_per_sec is not None:
        settings["rate_limit_per_sec"] = _normalize_int(
            args.rate_limit_per_sec, "rate_limit_per_sec", allow_zero=True
        )
    if args.rate_limit_producer_per_sec is not None:
        settings["rate_limit_producer_per_sec"] = _normalize_int(
            args.rate_limit_producer_per_sec, "rate_limit_producer_per_sec", allow_zero=True
        )
    if args.event_index_max_entries is not None:
        settings["event_index_max_entries"] = normalize_event_index_max_entries(
            args.event_index_max_entries
        )
    if args.no_metrics:
        settings["emit_metrics"] = False
    if args.metrics_log_path:
        settings["metrics_log_path"] = str(args.metrics_log_path).strip() or None
    if args.metrics_log_max_bytes is not None:
        settings["metrics_log_max_bytes"] = _normalize_int(
            args.metrics_log_max_bytes, "metrics_log_max_bytes", allow_zero=True
        )
    if args.metrics_log_backups is not None:
        settings["metrics_log_backups"] = _normalize_int(
            args.metrics_log_backups, "metrics_log_backups", allow_zero=True
        )
    if args.warn_datagram_bytes is not None:
        settings["warn_datagram_bytes"] = _normalize_int(
            args.warn_datagram_bytes, "warn_datagram_bytes", allow_zero=True
        )
    if args.ts_plausibility_horizon_ms is not None:
        settings["ts_plausibility_horizon_ms"] = _normalize_int(
            args.ts_plausibility_horizon_ms, "ts_plausibility_horizon_ms", allow_zero=True
        )
    for key, maximum in _COMMAND_DEDUPE_LIMITS:
        value = getattr(args, key, None)
        if value is not None:
            settings[key] = _positive_int_limit(value, key, maximum)
    if settings["command_max_hold_ms"] <= COMMAND_HOLD_MARGIN_MS:
        # Every hold includes the margin, so a maximum this small would
        # refuse every command.
        raise ValueError(
            f"command_max_hold_ms must be greater than {COMMAND_HOLD_MARGIN_MS}"
        )
    if args.stamp_contract_hash:
        settings["stamp_contract_hash"] = True
    for key in ("gateway_producer", "gateway_node_role"):
        value = getattr(args, key, None)
        if value is not None:
            value = str(value).strip()
            if not value:
                raise ValueError(f"{key} must be a non-empty string")
            settings[key] = value
    if args.require_schema_hash:
        settings["require_schema_hash"] = str(args.require_schema_hash).strip() or None
    if args.require_policy_hash:
        settings["require_policy_hash"] = str(args.require_policy_hash).strip() or None
    if args.require_contract_hash:
        settings["require_contract_hash"] = str(args.require_contract_hash).strip() or None

    if settings["profile"] not in PROFILE_CHOICES:
        raise ValueError("profile is required and must be one of L, M, H")
    if settings["input_encoding"] not in INPUT_ENCODING_CHOICES:
        raise ValueError("input_encoding must be one of json, cbor, compact, proto, auto")
    if settings["output_encoding"] not in OUTPUT_ENCODING_CHOICES:
        raise ValueError("output_encoding must be one of json, cbor, compact, proto")
    _reject_protected_strip_paths(settings["strip_optional_fields"])

    if settings["input_encoding"] in {"cbor", "compact"} or settings["output_encoding"] in {
        "cbor",
        "compact",
    }:
        _cbor_self_test()
    if settings["input_encoding"] == "compact" or settings["output_encoding"] == "compact":
        _require_compact()
    if settings["input_encoding"] == "proto" or settings["output_encoding"] == "proto":
        _require_proto()
    settings["listen_port"] = _validate_port(settings["listen_port"], "listen_port")
    settings["forward_port"] = _validate_port(settings["forward_port"], "forward_port")
    settings["cot_port"] = _validate_port(settings["cot_port"], "cot_port")

    if settings["metrics_interval_sec"] is None:
        settings["metrics_interval_sec"] = DEFAULT_METRICS_INTERVAL_SEC
    if settings["metrics_interval_sec"] <= 0:
        settings["emit_metrics"] = False
    if settings["rate_limit_per_sec"] is None or settings["rate_limit_per_sec"] <= 0:
        settings["rate_limit_per_sec"] = 0
    if settings["rate_limit_producer_per_sec"] is None or settings["rate_limit_producer_per_sec"] <= 0:
        settings["rate_limit_producer_per_sec"] = 0
    if settings["metrics_log_max_bytes"] is None:
        settings["metrics_log_max_bytes"] = DEFAULT_METRICS_LOG_MAX_BYTES
    if settings["metrics_log_backups"] is None or settings["metrics_log_backups"] < 0:
        settings["metrics_log_backups"] = DEFAULT_METRICS_LOG_BACKUPS
    if settings["warn_datagram_bytes"] is None or settings["warn_datagram_bytes"] <= 0:
        settings["warn_datagram_bytes"] = 0
    if settings["ts_plausibility_horizon_ms"] is None:
        # Unlike warn_datagram_bytes (default off), this check defaults ON
        # (X1-01). Only an explicit null restores the default; an explicit
        # 0 is the documented way to disable it and must stay 0.
        settings["ts_plausibility_horizon_ms"] = DEFAULT_TS_PLAUSIBILITY_HORIZON_MS
    elif settings["ts_plausibility_horizon_ms"] < 0:
        settings["ts_plausibility_horizon_ms"] = 0

    if not settings["schema_path"].is_file():
        raise FileNotFoundError(f"schema not found: {settings['schema_path']}")
    if not settings["policy_dir"].is_dir():
        raise FileNotFoundError(f"policy dir not found: {settings['policy_dir']}")

    return settings


def _attach_contract_hash(metrics, contract_hashes=None, stamp_contract_hash=False):
    if not stamp_contract_hash or not contract_hashes:
        return
    metrics["contract_hash"] = contract_hashes.get("contract_hash")
    metrics["schema_hash"] = contract_hashes.get("schema_hash")
    metrics["policy_hash"] = contract_hashes.get("policy_hash")
    if contract_hashes.get("semantics_hash"):
        metrics["semantics_hash"] = contract_hashes.get("semantics_hash")


_NON_FINITE_DETAIL_MARKERS = {
    "nan": "<non-finite:nan>",
    "inf": "<non-finite:+inf>",
    "-inf": "<non-finite:-inf>",
}


def _non_finite_marker(value):
    if isinstance(value, float):
        if math.isnan(value):
            return _NON_FINITE_DETAIL_MARKERS["nan"]
        return _NON_FINITE_DETAIL_MARKERS["inf" if value > 0 else "-inf"]
    # Decimal('NaN') / Decimal('Infinity') reach here from CBOR tag 5.
    text = str(value).lower()
    if "nan" in text:
        return _NON_FINITE_DETAIL_MARKERS["nan"]
    return _NON_FINITE_DETAIL_MARKERS["-inf" if text.startswith("-") else "inf"]


def _wire_safe_details(details):
    """Replace non-finite numbers in violation details with a marked token.

    Violation `details` are merged verbatim into `payload.metrics` of the
    gateway's own SYSTEM_EVENT, so any semantic check that echoes an
    event-derived number puts that number back on the wire inside the
    refusal. Several do. `validate_timing_quality` runs at the timing stage,
    ahead of the value-honesty gate in validate_semantics, and its
    HOLDOVER-monotonic check copies `float(metrics['est_error_ms'])` into
    `current_est_error_ms` - so the gateway's own refusal shipped a raw NaN
    and was itself not RFC 8259. A refusal that the consumer it is warning
    cannot parse is not a refusal (R1-11 residual against A-01).

    This is the boundary where details become wire content, so it is placed to
    cover every validator rather than the one check that was caught echoing.

    Coverage is by VALUE, in both positions and by abstract container type,
    for the same reason the kernel walk one file over is (validators
    `_child_entries`): a `dict`/`list`-only dispatch misses the shapes the
    supported cbor2 backend actually decodes, and converting values but not
    KEYS leaves the one laundering json.dumps performs silently - a NaN map
    key becomes the bare string "NaN", which reads as a number token and is
    indistinguishable from a key an operator named. The first version of this
    function reproduced both blindnesses (R1-11 R2-22).

    Two residues are deliberate. (1) Two distinct non-finite keys in one map
    collapse to one entry, because they render to the same marker; json.dumps
    already collapses them to duplicate "NaN" keys, so this loses no
    information the old shape kept, and a non-finite key is pathological to
    begin with. (2) A `.tag`/`.value` wrapper (cbor2.CBORTag) is left
    untouched: it has no honest JSON projection - dropping the tag number
    launders it and inventing `{"tag":…,"value":…}` mints a shape no consumer
    was promised - and it is not JSON-encodable at all, so a wrapper in
    details makes the encode fail loudly rather than shipping a laundered
    value. Loud failure is the acceptable end state; silent laundering is not.

    The substitution is deliberately a STRING, and one that names which
    non-finite it was. Dropping the key would delete the diagnostic; coercing
    to a number would invent one. `"<non-finite:nan>"` cannot be read as a
    measurement by any consumer, and NaN vs +inf vs -inf are different sensor
    faults, so the distinction is kept.

    The walk is iterative and memoised by the identity of the ORIGINAL
    container for the same reason the kernel traversals carry a seen-set:
    details nest (policy blobs, `effects`), and a recursive or unbounded walk
    here would trade a laundering defect for a crash or a hang. Memoising the
    copies instead of the originals is not equivalent - a self-referential
    blob then copies forever - and it is what the first draft of this
    function did, caught by its own cycle pin.

    It builds a copy rather than editing in place: the same violation dict is
    also handed to the metrics recorder, and quietly rewriting the caller's
    values would be a second, invisible mutation.
    """
    if not isinstance(details, Mapping):
        return details

    memo = {}
    pending = []
    originals = []

    def _shell(value):
        marker = id(value)
        existing = memo.get(marker)
        if existing is not None:
            return existing
        copied = {} if isinstance(value, Mapping) else []
        memo[marker] = copied
        originals.append(value)  # keep alive so id() cannot be recycled
        pending.append((value, copied))
        return copied

    def _convert(value):
        if _is_non_finite_number(value):
            return _non_finite_marker(value)
        if isinstance(value, (dict, list, tuple, set, frozenset)):
            # set/frozenset are here because the cbor2 backend decodes CBOR
            # tag 258 into one, so a detail copied from an event can be one.
            # They become lists: JSON has no set, and a diagnostic the
            # consumer cannot decode is not a diagnostic.
            return _shell(value)
        if isinstance(value, (Mapping, AbstractSet)):
            # cbor2 decodes a map used as a map key into a `frozendict` - a
            # Mapping that is NOT a dict - and CBOR tag 258 into a set-like
            # that need not be the builtin.
            #
            # Bare `Sequence` is deliberately NOT matched. list and tuple are
            # already covered above and no decoder on this path produces
            # another sequence type, so matching the abstract one would buy
            # nothing and would materialise anything else registered as a
            # Sequence (a range, a lazy view) into a full list. Anyone who
            # widens this to `Sequence` must add a str/bytes/bytearray leaf
            # arm AHEAD of it first - text is a Sequence, and without that
            # guard every string in every diagnostic is exploded into a list
            # of its own characters. That is what
            # test_text_is_a_leaf_not_a_sequence exists to catch.
            return _shell(value)
        return value

    def _convert_key(key):
        # Values and keys, because json.dumps coerces a float key to a string
        # and for NaN/Infinity that string is the bare token "NaN"/"Infinity".
        # Only non-finite keys are rewritten: every other key is left exactly
        # as it was, since renaming a key changes the diagnostic and only the
        # non-finite ones are dishonest. Containers used as keys are hashable
        # (tuple, frozenset) and are left alone - json.dumps refuses them
        # outright, so there is nothing to launder.
        if _is_non_finite_number(key):
            return _non_finite_marker(key)
        return key

    root = _shell(details)
    while pending:
        original, target = pending.pop()
        if isinstance(original, Mapping):
            for key, value in original.items():
                target[_convert_key(key)] = _convert(value)
        else:
            for value in original:
                target.append(_convert(value))
    return root


# Bound on the verbatim error text a SCHEMA_INVALID diagnostic embeds in
# details.error. jsonschema's own error message echoes the failing instance
# verbatim on a pattern/format/enum mismatch ("'<value>' does not match
# '<pattern>'"), and a decode exception's str() can do the same for a
# malformed wire value - audit measured 10,025 chars for one pathological
# event_id. That string lands in both the diagnostic event forwarded on the
# wire and the metrics.jsonl record it feeds, so an unbounded echo turns one
# garbage datagram into a datagram-sized diagnostic. Same pattern as
# validators._path_of: truncated and marked, so the diagnostic still says
# what happened without carrying the whole offending value.
MAX_DIAGNOSTIC_ERROR_CHARS = 1024


def _bounded_diagnostic_error(text):
    text = str(text)
    if len(text) <= MAX_DIAGNOSTIC_ERROR_CHARS:
        return text
    return text[:MAX_DIAGNOSTIC_ERROR_CHARS] + "...<truncated>"


def _v1_0_wire_reason(reason_code, policy):
    """Diagnostic-first posture for codes minted after the v1.0 lock
    (R1-11-01 Class B batch, maintainer-adjudicated 2026-08-09).

    The locked v1.0 reason_code enum cannot grow, and every wire diagnostic
    this gateway builds is stamped zmeta_version 1.0, so a minted code in
    reason_code would make the gateway's own diagnostic schema-invalid and
    the outgoing self-check would destroy it (the GEO_ZERO_FILL_SUSPECTED
    regression class). The wire event keeps the documented legacy code;
    the minted code travels in metrics.diagnostic_code, in the JSONL
    diagnostics natively, and in the 1.1.0 schema enum. The mapping is
    policy data, never hardcoded here (the TV-09 lesson).

    Returns (wire_reason_code, minted_code_or_None). A missing or broken
    policy block means no fallback is applied, which fails loudly at the
    outgoing self-check rather than silently renaming a code.
    """
    if not isinstance(policy, dict):
        return reason_code, None
    fallback = (
        policy.get("semantics", {})
        .get("system_event", {})
        .get("schema_violation_v1_0_wire_fallback", {})
    )
    if not isinstance(fallback, dict):
        return reason_code, None
    wire = fallback.get(reason_code)
    if not isinstance(wire, str) or not wire:
        return reason_code, None
    return wire, reason_code


def _gateway_source(identity=None):
    """The source block for a diagnostic the gateway mints."""
    identity = identity if isinstance(identity, dict) else {}
    return {
        "platform_id": GATEWAY_PLATFORM_ID,
        "node_role": identity.get("node_role") or DEFAULT_GATEWAY_NODE_ROLE,
        "producer": identity.get("producer") or DEFAULT_GATEWAY_PRODUCER,
    }


def _identity_from_settings(settings):
    """The identity a settings mapping configures; missing keys keep the defaults."""
    return {
        "producer": settings.get("gateway_producer") or DEFAULT_GATEWAY_PRODUCER,
        "node_role": settings.get("gateway_node_role") or DEFAULT_GATEWAY_NODE_ROLE,
    }


def check_gateway_identity(identity, policy):
    """Violations the loaded policy would raise against the gateway's own identity.

    Runs role and producer authority, the two checks of the outgoing self-check
    that depend on who the gateway says it is, over a SYSTEM_EVENT minted under
    ``identity``. An empty list means the gateway's diagnostics clear those two
    checks. The schema check is deliberately left out: it depends on the lane
    the gateway runs, which is not an identity question. A deployment that
    imports ``process_message`` instead of running ``main`` calls this at its
    own startup.
    """
    severity_map = policy.get("violation_severities", {})
    probe = {
        "event": {"event_type": "SYSTEM_EVENT", "event_subtype": "SCHEMA_VIOLATION"},
        "source": _gateway_source(identity),
        "payload": {"system_type": "SCHEMA_VIOLATION"},
    }
    checks = []
    checks.extend(
        validate_role(probe, {"roles": policy["roles"], "deny": policy["deny"]}, severity_map)[1]
    )
    checks.extend(
        validate_producer_authority(probe, policy.get("producer_authority", {}), severity_map)[1]
    )
    return [violation for violation in checks if violation.get("severity") != "warn"]


def _enforce_gateway_identity(settings, policy):
    """Refuse to start when a configured identity would be refused by its own policy.

    The default identity is never checked here, so a gateway that does not
    configure one behaves exactly as it did before identity became a setting.
    """
    identity = _identity_from_settings(settings)
    if identity == {"producer": DEFAULT_GATEWAY_PRODUCER, "node_role": DEFAULT_GATEWAY_NODE_ROLE}:
        return
    refused = check_gateway_identity(identity, policy)
    if refused:
        codes = ", ".join(sorted({str(violation.get("code")) for violation in refused}))
        raise SystemExit(
            f"gateway identity producer={identity['producer']!r} "
            f"node_role={identity['node_role']!r} is refused by the loaded policy "
            f"({codes}), so the gateway's own diagnostics would fail its outgoing "
            "self-check. Authorize the producer for SYSTEM_EVENT in "
            "policy/producer-authority.yaml and use a role from policy/roles.yaml."
        )


class GatewayDiagnostic(dict):
    """A diagnostic this gateway minted.

    The three diagnostic builders return this type instead of a plain dict.
    It adds no key to the event and encodes exactly like a plain dict on every
    output encoding; the type itself is the mark. The outgoing self-check
    reads it to validate a minted diagnostic against the schema its own
    declared zmeta_version selects (contract 2.4) instead of the lane the
    gateway was launched with. Every diagnostic is stamped zmeta_version
    "1.0" (R1-11-01), and on the 1.1.0 lane the lane schema refuses that
    stamp on its const, so the self-check used to replace every diagnostic
    on that lane with a content-free SCHEMA_INVALID. Nothing decoded from
    the wire is ever this type, so a producer cannot claim the mark by
    sending an event shaped like a gateway diagnostic.
    """


_VERSION_SCHEMA_VALIDATORS = {}


def _version_schema_validators(schema_dir):
    """Validators for the governed schemas in ``schema_dir``, keyed by the
    zmeta_version const each one declares. The dispatching schema declares
    no const and is not among them. Loaded once per directory."""
    key = str(schema_dir)
    if key not in _VERSION_SCHEMA_VALIDATORS:
        selected = {}
        for candidate in sorted(Path(schema_dir).glob("*.schema.json")):
            try:
                schema = json.loads(candidate.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            properties = schema.get("properties") if isinstance(schema, dict) else None
            version_rule = properties.get("zmeta_version") if isinstance(properties, dict) else None
            version = version_rule.get("const") if isinstance(version_rule, dict) else None
            if isinstance(version, str) and version not in selected:
                selected[version] = load_schema(candidate)
        _VERSION_SCHEMA_VALIDATORS[key] = selected
    return _VERSION_SCHEMA_VALIDATORS[key]


def _outgoing_schema_validator(event, lane_validator):
    """The validator the outgoing self-check runs an event's schema check on.

    A forwarded producer event is checked against the lane it was admitted
    on. A diagnostic this gateway minted is checked against the governed
    schema its own declared zmeta_version selects, drawn from this
    repository's schema directory whatever lane the gateway runs. A minted
    diagnostic whose declared version no governed schema carries falls back
    to the lane. On the 1.1.0 lane that fallback refuses every diagnostic,
    which is the defect this selection exists to prevent, so main() checks
    at startup that the schema its diagnostics declare is present
    (_enforce_diagnostic_schema).
    """
    if isinstance(event, GatewayDiagnostic):
        selected = _version_schema_validators(ROOT_DIR / "schema").get(event.get("zmeta_version"))
        if selected is not None:
            return selected
    return lane_validator


def _enforce_diagnostic_schema():
    """Refuse to start when the gateway's own diagnostics have no schema to meet.

    Mints a probe diagnostic, looks up the governed schema its declared
    zmeta_version selects, and validates the probe against it. A missing or
    unreadable schema directory would otherwise leave the outgoing self-check
    falling back to the lane without a word, and on the 1.1.0 lane every
    diagnostic would again reach the wire as a content-free SCHEMA_INVALID.
    """
    probe = build_violation_event("SCHEMA_INVALID", original=None, force_schema_violation=True)
    schema_dir = ROOT_DIR / "schema"
    version = probe.get("zmeta_version")
    selected = _version_schema_validators(schema_dir).get(version)
    if selected is None:
        raise SystemExit(
            f"no readable schema in {schema_dir} declares zmeta_version {version!r}, "
            "the version the gateway stamps on its own diagnostics; the outgoing "
            "self-check needs it to validate them"
        )
    refused = validate_schema(probe, selected)[1]
    if refused:
        raise SystemExit(
            f"the gateway's own diagnostic fails the zmeta_version {version!r} schema in "
            f"{schema_dir}: {refused[0].get('message')}"
        )


def build_violation_event(reason_code, original=None, details=None, contract_hashes=None, stamp_contract_hash=False, force_schema_violation=False, policy=None, identity=None):
    original_event = original.get("event", {}) if isinstance(original, dict) else {}
    original_source = original.get("source", {}) if isinstance(original, dict) else {}
    original_payload = original.get("payload", {}) if isinstance(original, dict) else {}
    reason_code, minted_code = _v1_0_wire_reason(reason_code, policy)

    # force_schema_violation keeps wire-level diagnostics (e.g.
    # ENCODING_UNSUPPORTED) out of the TASK_ACK shape, whose reason_code
    # vocabulary is deliberately task-limited. TV-09: that vocabulary is not
    # every reason_code the gateway can stamp (PROFILE_MISMATCH is one), so a
    # caller that only sets force_schema_violation for the codes it already
    # knows about leaves every other illegal code to be minted as a TASK_ACK,
    # rejected by this gateway's own outgoing self-check, and replaced with a
    # generic SCHEMA_INVALID whose original_event_id points at the
    # never-transmitted TASK_ACK instead of the real refused event. Passing
    # the loaded policy lets this function derive legality itself, from the
    # same task_ack_allowed_reason_codes list the schema mirrors, so every
    # call site is covered without hardcoding the vocabulary here too.
    reason_code_is_task_ack_legal = True
    if policy is not None:
        task_ack_allowed_reason_codes = (
            policy.get("semantics", {})
            .get("system_event", {})
            .get("task_ack_allowed_reason_codes", [])
        )
        reason_code_is_task_ack_legal = reason_code in task_ack_allowed_reason_codes
    is_command = (
        (not force_schema_violation)
        and reason_code_is_task_ack_legal
        and original_event.get("event_type") == "COMMAND_EVENT"
    )
    event_subtype = "TASK_ACK" if is_command else "SCHEMA_VIOLATION"
    system_type = "TASK_ACK" if is_command else "SCHEMA_VIOLATION"

    metrics = {"reason_code": reason_code}
    if minted_code:
        metrics["diagnostic_code"] = minted_code
    if is_command:
        metrics["task_id"] = (
            original_payload.get("task_id") if isinstance(original_payload, dict) else None
        ) or "UNKNOWN"
        metrics["original_event_id"] = original_event.get("event_id") or "UNKNOWN"
    else:
        metrics["original_event_id"] = original_event.get("event_id") or "UNKNOWN"
    if original_source.get("platform_id"):
        metrics["source_platform_id"] = original_source.get("platform_id")
    if original_source.get("producer"):
        metrics["source_producer"] = original_source.get("producer")
    if details:
        metrics.update(_wire_safe_details(details))
    _attach_contract_hash(metrics, contract_hashes, stamp_contract_hash)

    return GatewayDiagnostic({
        "zmeta_version": "1.0",
        "event": {
            "event_id": str(uuid7()),
            "event_type": "SYSTEM_EVENT",
            "event_subtype": event_subtype,
            "ts": utc_now(),
        },
        "source": _gateway_source(identity),
        "payload": {
            "system_type": system_type,
            "state": "REJECTED",
            "metrics": metrics,
        },
    })


def build_warning_event(reason_code, original=None, details=None, contract_hashes=None, stamp_contract_hash=False, policy=None, identity=None):
    original_event = original.get("event", {}) if isinstance(original, dict) else {}
    original_source = original.get("source", {}) if isinstance(original, dict) else {}

    # Same diagnostic-first fallback as build_violation_event: a warn-mode
    # minted code (COMMAND_EVIDENCE_UNRESOLVED) must not make the gateway's
    # own warning event schema-invalid on the v1.0 wire.
    reason_code, minted_code = _v1_0_wire_reason(reason_code, policy)
    metrics = {"reason_code": reason_code, "original_event_id": original_event.get("event_id") or "UNKNOWN"}
    if minted_code:
        metrics["diagnostic_code"] = minted_code
    if original_source.get("platform_id"):
        metrics["source_platform_id"] = original_source.get("platform_id")
    if original_source.get("producer"):
        metrics["source_producer"] = original_source.get("producer")
    if details:
        # Same boundary, same reason as build_violation_event: a warning event
        # that carries a raw NaN is a warning the consumer cannot parse.
        metrics.update(_wire_safe_details(details))
    _attach_contract_hash(metrics, contract_hashes, stamp_contract_hash)

    return GatewayDiagnostic({
        "zmeta_version": "1.0",
        "event": {
            "event_id": str(uuid7()),
            "event_type": "SYSTEM_EVENT",
            "event_subtype": "SCHEMA_VIOLATION",
            "ts": utc_now(),
        },
        "source": _gateway_source(identity),
        "payload": {
            "system_type": "SCHEMA_VIOLATION",
            "state": "WARNING",
            "metrics": metrics,
        },
    })


def build_duplicate_ack(original, contract_hashes=None, stamp_contract_hash=False, identity=None):
    original_event = original.get("event", {}) if isinstance(original, dict) else {}
    original_payload = original.get("payload", {}) if isinstance(original, dict) else {}

    metrics = {
        "reason_code": "TASK_DUPLICATE",
        "task_id": original_payload.get("task_id"),
        "original_event_id": original_event.get("event_id"),
    }
    _attach_contract_hash(metrics, contract_hashes, stamp_contract_hash)

    return GatewayDiagnostic({
        "zmeta_version": "1.0",
        "event": {
            "event_id": str(uuid7()),
            "event_type": "SYSTEM_EVENT",
            "event_subtype": "TASK_ACK",
            "ts": utc_now(),
        },
        "source": _gateway_source(identity),
        "payload": {
            "system_type": "TASK_ACK",
            "state": "DUPLICATE_IGNORED",
            "metrics": metrics,
        },
    })


def _split_violations(violations):
    fails = []
    warns = []
    for violation in violations:
        if violation.get("severity") == "warn":
            warns.append(violation)
        else:
            fails.append(violation)
    return fails, warns


def process_message(
    message,
    validator,
    policy,
    profile,
    dedupe_cache,
    input_encoding,
    event_dedupe_cache=None,
    task_ack_dedupe_cache=None,
    timing_state=None,
    strict_validation=False,
    metrics=None,
    rate_limiter=None,
    contract_hashes=None,
    stamp_contract_hash=False,
    ts_plausibility_horizon_ms=0,
    now=None,
    gateway_identity=None,
):
    if isinstance(now, datetime) and now.utcoffset() is None:
        # A caller's naive `now` is read as UTC, here once, for every check
        # that measures against it (timestamp plausibility, command hold).
        # An aware `now` in any zone is left alone: it is already an instant.
        now = now.replace(tzinfo=timezone.utc)
    try:
        instance = _decode_message(message, input_encoding)
    except Exception as exc:
        # The payload never decoded, so there is no event_id/producer to
        # expose - but str(exc) is still a short reason that distinguishes
        # this garbage input from another one that also fails to decode.
        # Bounded twice: MAX_METRICS_DETAIL_CHARS for the metrics record,
        # MAX_DIAGNOSTIC_ERROR_CHARS (the documented ~1 KB bound) for the
        # diagnostic event, since a decode exception's str() can itself echo
        # the offending wire value.
        decode_error = str(exc)
        # DECODE_AMBIGUOUS when the decoder refused what it would have had to
        # repair (doctrine F7-01), else SCHEMA_INVALID. On the auto lane the
        # protobuf refusal counts only for a whole protobuf message carrying
        # fields 2, 3 and 4 (_decode_message); other bytes read SCHEMA_INVALID.
        decode_code = "DECODE_AMBIGUOUS" if is_decode_ambiguous(exc) else "SCHEMA_INVALID"
        if metrics:
            metrics.record_violation(decode_code, details=decode_error)
        return [
            build_violation_event(
                decode_code,
                details={"error": _bounded_diagnostic_error(decode_error)},
                contract_hashes=contract_hashes,
                stamp_contract_hash=stamp_contract_hash,
                policy=policy,
                identity=gateway_identity,
            )
        ]

    severity_map = policy.get("violation_severities", {})
    warnings = []
    event_block = instance.get("event", {}) if isinstance(instance, dict) else {}
    source = instance.get("source", {}) if isinstance(instance, dict) else {}
    event_id = event_block.get("event_id")
    producer = source.get("producer") if isinstance(source, dict) else None

    if rate_limiter and not rate_limiter.allow(producer):
        if metrics:
            metrics.record_drop("RATE_LIMIT_PRODUCER", producer=producer, event_id=event_id)
        return []

    ok, violations = validate_schema(instance, validator, severity_map)
    if not ok:
        violation = violations[0]
        if metrics:
            metrics.record_violation(
                violation["code"], event_id=event_id, producer=producer, details=violation["message"]
            )
        return [
            build_violation_event(
                violation["code"],
                original=instance,
                # jsonschema's own message can echo the failing instance
                # verbatim (a pattern/format mismatch reports the whole
                # value), so it is bounded the same as a decode exception's
                # str() above before it enters the diagnostic.
                details={
                    "error": _bounded_diagnostic_error(violation["message"]),
                    **violation.get("details", {}),
                },
                contract_hashes=contract_hashes,
                stamp_contract_hash=stamp_contract_hash,
                policy=policy,
                identity=gateway_identity,
            )
        ]

    ok, violations = validate_role(
        instance, {"roles": policy["roles"], "deny": policy["deny"]}, severity_map
    )
    if violations:
        fails, warns = _split_violations(violations)
        if fails:
            violation = fails[0]
            if metrics:
                metrics.record_violation(
                    violation["code"], event_id=event_id, producer=producer, details=violation.get("message")
                )
            return [
                build_violation_event(
                    violation["code"],
                    original=instance,
                    details=violation.get("details"),
                    contract_hashes=contract_hashes,
                    stamp_contract_hash=stamp_contract_hash,
                    policy=policy,
                    identity=gateway_identity,
                )
            ]
        warnings.extend(warns)

    ok, violations = validate_profile(instance, profile, policy["profiles"], severity_map)
    if violations:
        fails, warns = _split_violations(violations)
        if fails:
            violation = fails[0]
            if metrics:
                metrics.record_violation(
                    violation["code"], event_id=event_id, producer=producer, details=violation.get("message")
                )
            return [
                build_violation_event(
                    violation["code"],
                    original=instance,
                    details=violation.get("details"),
                    contract_hashes=contract_hashes,
                    stamp_contract_hash=stamp_contract_hash,
                    policy=policy,
                    identity=gateway_identity,
                )
            ]
        warnings.extend(warns)

    if timing_state is not None:
        ok, violations = validate_timing_quality(
            instance,
            policy["semantics"],
            state=timing_state,
            severity_map=severity_map,
            timing_freshness_policy=policy.get("timing_freshness", {}),
            profile=profile,
        )
        apply_timing_freshness_degradation(
            instance, violations, policy.get("timing_freshness", {})
        )
        if violations:
            fails, warns = _split_violations(violations)
            if fails:
                violation = fails[0]
                if metrics:
                    metrics.record_violation(
                        violation["code"], event_id=event_id, producer=producer, details=violation.get("message")
                    )
                return [
                    build_violation_event(
                        violation["code"],
                        original=instance,
                        details=violation.get("details"),
                        contract_hashes=contract_hashes,
                        stamp_contract_hash=stamp_contract_hash,
                        policy=policy,
                        identity=gateway_identity,
                    )
                ]
            warnings.extend(warns)

    if metrics:
        timing_quality = _event_timing_quality(instance)
        if timing_quality:
            metrics.record_timing_quality(
                timing_quality.get("time_source"),
                timing_quality.get("sync_state"),
                event_id=event_id,
                producer=producer,
            )
        # X1-01 runtime half, on ANY zmeta_version: warn-only, never blocks
        # forwarding. See _check_ts_plausibility.
        _check_ts_plausibility(
            metrics,
            instance,
            ts_plausibility_horizon_ms,
            now=now,
            event_id=event_id,
            producer=producer,
        )

    ok, violations = validate_semantics(instance, policy["semantics"], severity_map)
    if violations:
        fails, warns = _split_violations(violations)
        if fails:
            violation = fails[0]
            if metrics:
                metrics.record_violation(
                    violation["code"], event_id=event_id, producer=producer, details=violation.get("message")
                )
            return [
                build_violation_event(
                    violation["code"],
                    original=instance,
                    details=violation.get("details"),
                    contract_hashes=contract_hashes,
                    stamp_contract_hash=stamp_contract_hash,
                    policy=policy,
                    identity=gateway_identity,
                )
            ]
        warnings.extend(warns)

    ok, violations = validate_lineage(
        instance,
        policy.get("lineage", {}),
        state=timing_state,
        profile=profile,
        severity_map=severity_map,
    )
    if violations:
        fails, warns = _split_violations(violations)
        if fails:
            violation = fails[0]
            if metrics:
                metrics.record_violation(
                    violation["code"], event_id=event_id, producer=producer, details=violation.get("message")
                )
            return [
                build_violation_event(
                    violation["code"],
                    original=instance,
                    details=violation.get("details"),
                    contract_hashes=contract_hashes,
                    stamp_contract_hash=stamp_contract_hash,
                    policy=policy,
                    identity=gateway_identity,
                )
            ]
        warnings.extend(warns)

    # Command-evidence lineage check: sits beside the other lineage-tier
    # checks, sharing the same ValidationState the task_id/dedupe machinery
    # below uses. When a COMMAND_EVENT cites motivating parents, the citations
    # are checked against what this gateway saw upstream (bounded index).
    ok, violations = validate_command_evidence(
        instance,
        policy.get("command_evidence", {}),
        state=timing_state,
        profile=profile,
        severity_map=severity_map,
    )
    if violations:
        apply_command_evidence_policy_action(
            instance, violations, policy.get("command_evidence", {})
        )
        fails, warns = _split_violations(violations)
        if fails:
            violation = fails[0]
            if metrics:
                metrics.record_violation(
                    violation["code"], event_id=event_id, producer=producer, details=violation.get("message")
                )
            # The evidence reason codes are not in the deliberately
            # task-limited TASK_ACK vocabulary, so this refusal rides the
            # SCHEMA_VIOLATION shape (the documented force_schema_violation
            # path); task correlation stays in details.task_id. policy is
            # passed so the minted codes (COMMAND_EVIDENCE_*) take their
            # v1.0 wire fallback rather than invalidating the diagnostic.
            return [
                build_violation_event(
                    violation["code"],
                    original=instance,
                    details=violation.get("details"),
                    contract_hashes=contract_hashes,
                    stamp_contract_hash=stamp_contract_hash,
                    force_schema_violation=True,
                    policy=policy,
                    identity=gateway_identity,
                )
            ]
        warnings.extend(warns)

    ok, violations = validate_producer_authority(
        instance, policy.get("producer_authority", {}), severity_map
    )
    if violations:
        apply_external_promotion_policy_action(
            instance, violations, policy.get("producer_authority", {})
        )
        fails, warns = _split_violations(violations)
        if fails:
            violation = fails[0]
            if metrics:
                metrics.record_violation(
                    violation["code"], event_id=event_id, producer=producer, details=violation.get("message")
                )
            return [
                build_violation_event(
                    violation["code"],
                    original=instance,
                    details=violation.get("details"),
                    contract_hashes=contract_hashes,
                    stamp_contract_hash=stamp_contract_hash,
                    policy=policy,
                    identity=gateway_identity,
                )
            ]
        warnings.extend(warns)

    ok, violations = validate_routing(instance, policy["routing"], severity_map)
    if violations:
        fails, warns = _split_violations(violations)
        if fails:
            violation = fails[0]
            if metrics:
                metrics.record_violation(
                    violation["code"], event_id=event_id, producer=producer, details=violation.get("message")
                )
            return [
                build_violation_event(
                    violation["code"],
                    original=instance,
                    details=violation.get("details"),
                    contract_hashes=contract_hashes,
                    stamp_contract_hash=stamp_contract_hash,
                    policy=policy,
                    identity=gateway_identity,
                )
            ]
        warnings.extend(warns)

    event_type = instance.get("event", {}).get("event_type")
    if event_type != "COMMAND_EVENT" and event_dedupe_cache:
        if event_dedupe_cache.check_and_set(event_id):
            if metrics:
                metrics.record_duplicate()
            return []

    if event_type == "SYSTEM_EVENT" and task_ack_dedupe_cache:
        if task_ack_dedupe_cache.check_and_set(instance):
            if metrics:
                metrics.record_duplicate()
            return []

    if strict_validation and warnings:
        violation = warnings[0]
        if metrics:
            metrics.record_violation(
                violation["code"], event_id=event_id, producer=producer, details=violation.get("message")
            )
        # A strict-mode refusal of a COMMAND_EVENT is emitted as a TASK_ACK,
        # whose reason_code vocabulary is deliberately task-limited. A warn
        # code outside that vocabulary (the command-evidence lineage codes
        # make this reachable) must ride the SCHEMA_VIOLATION shape instead,
        # otherwise the gateway's own diagnostic is schema-invalid on the
        # wire, a refusal the consumer cannot validate. build_violation_event
        # derives the legal-for-TASK_ACK check itself from this same policy.
        return [
            build_violation_event(
                violation["code"],
                original=instance,
                details=violation.get("details"),
                contract_hashes=contract_hashes,
                stamp_contract_hash=stamp_contract_hash,
                policy=policy,
                identity=gateway_identity,
            )
        ]

    admitted_task_id = None
    if event_type == "COMMAND_EVENT":
        payload = instance.get("payload", {})
        task_id = payload.get("task_id")
        if task_id and dedupe_cache:
            command_event = instance.get("event")
            command_ts = command_event.get("ts") if isinstance(command_event, dict) else None
            outcome = dedupe_cache.admit(
                task_id, command_hold_ms(payload, now=now, event_ts=command_ts)
            )
            if outcome in (TaskDedupeCache.TOO_LONG, TaskDedupeCache.FULL):
                # The id was not held, so this command could not be protected
                # from its own duplicate. Refuse it, loudly, and say why.
                unreadable = unreadable_command_anchor(payload, command_ts)
                if outcome == TaskDedupeCache.TOO_LONG and unreadable is not None:
                    refusal = {
                        "reason": "command validity anchor is not a readable UTC instant",
                        "anchor": unreadable,
                    }
                elif outcome == TaskDedupeCache.TOO_LONG:
                    refusal = {
                        "reason": "command validity exceeds the dedupe hold limit",
                        "command_max_hold_ms": dedupe_cache.max_hold_ms,
                    }
                else:
                    refusal = {
                        "reason": "command dedupe capacity reached",
                        "command_dedupe_max_entries": dedupe_cache.max_entries,
                    }
                if metrics:
                    metrics.record_violation(
                        "TASK_REJECTED", event_id=event_id, producer=producer, details=refusal
                    )
                return [
                    build_violation_event(
                        "TASK_REJECTED",
                        original=instance,
                        details=refusal,
                        contract_hashes=contract_hashes,
                        stamp_contract_hash=stamp_contract_hash,
                        policy=policy,
                        identity=gateway_identity,
                    )
                ]
            if outcome == TaskDedupeCache.DUPLICATE:
                if metrics:
                    metrics.record_duplicate(task_id=task_id)
                    metrics.record_violation(
                        "TASK_DUPLICATE", event_id=event_id, producer=producer, details=task_id
                    )
                return [
                    build_duplicate_ack(
                        instance,
                        contract_hashes=contract_hashes,
                        stamp_contract_hash=stamp_contract_hash,
                        identity=gateway_identity,
                    )
                ]
            admitted_task_id = task_id

    try:
        if timing_state is not None:
            timing_state.record(instance)

        outgoing = [instance]
        for warning in warnings:
            if metrics:
                metrics.record_warning(
                    warning["code"], event_id=event_id, producer=producer, details=warning.get("message")
                )
            outgoing.append(
                build_warning_event(
                    warning["code"],
                    original=instance,
                    details=warning.get("details"),
                    contract_hashes=contract_hashes,
                    stamp_contract_hash=stamp_contract_hash,
                    policy=policy,
                    identity=gateway_identity,
                )
            )
        return outgoing
    except BaseException:
        # The command was admitted and is not being returned, so nothing
        # will forward it. Give its task_id back before the failure
        # propagates.
        release = getattr(dedupe_cache, "release", None)
        if admitted_task_id is not None and callable(release):
            # A caller's own cache may have no release(); the failure being
            # propagated must not be replaced by an AttributeError here.
            release(admitted_task_id)
        raise


def parse_args():
    parser = argparse.ArgumentParser(description="ZMeta minimal reference gateway")
    parser.add_argument("--config", help="Path to gateway config JSON")
    parser.add_argument("--profile", choices=sorted(PROFILE_CHOICES))
    parser.add_argument("--listen-host")
    parser.add_argument("--listen-port", type=int)
    parser.add_argument("--forward-host")
    parser.add_argument("--forward-port", type=int)
    parser.add_argument("--cot-host")
    parser.add_argument("--cot-port", type=int)
    parser.add_argument("--schema-path")
    parser.add_argument("--policy-dir")
    parser.add_argument("--input-encoding", choices=sorted(INPUT_ENCODING_CHOICES))
    parser.add_argument("--output-encoding", choices=sorted(OUTPUT_ENCODING_CHOICES))
    emit_group = parser.add_mutually_exclusive_group()
    emit_group.add_argument("--emit-cot", action="store_true")
    emit_group.add_argument("--no-emit-cot", action="store_true")
    parser.add_argument("--no-stamp-profile", action="store_true")
    parser.add_argument("--no-stamp-timing", action="store_true")
    parser.add_argument("--no-strip-optional-fields", action="store_true")
    parser.add_argument("--strict-validation", action="store_true")
    parser.add_argument("--rate-limit-per-sec", type=int)
    parser.add_argument("--metrics-interval-sec", type=int)
    parser.add_argument("--no-metrics", action="store_true")
    parser.add_argument("--rate-limit-producer-per-sec", type=int)
    parser.add_argument("--event-index-max-entries", type=_plain_integer_flag)
    parser.add_argument("--metrics-log-path")
    parser.add_argument("--metrics-log-max-bytes", type=int)
    parser.add_argument("--metrics-log-backups", type=int)
    parser.add_argument("--warn-datagram-bytes", type=int)
    parser.add_argument("--ts-plausibility-horizon-ms", type=int)
    parser.add_argument("--command-dedupe-max-entries", type=int)
    parser.add_argument("--command-max-hold-ms", type=int)
    parser.add_argument("--stamp-contract-hash", action="store_true")
    parser.add_argument("--gateway-producer")
    parser.add_argument("--gateway-node-role")
    parser.add_argument("--require-schema-hash")
    parser.add_argument("--require-policy-hash")
    parser.add_argument("--require-contract-hash")
    parser.add_argument("--self-test", action="store_true")
    return parser.parse_args()


def main():
    args = parse_args()
    root = Path(__file__).resolve().parents[2]
    if args.self_test and not args.profile and not args.config:
        args.profile = "H"
    try:
        config = load_config(args.config)
        settings = build_settings(root, args, config)
    except (ValueError, FileNotFoundError) as exc:
        raise SystemExit(str(exc))

    semantics_path = root / "spec" / "semantics-contract.md"
    contract_hashes = compute_contract_hash(settings["schema_path"], settings["policy_dir"], semantics_path)
    if settings["require_schema_hash"] and settings["require_schema_hash"] != contract_hashes["schema_hash"]:
        raise SystemExit("schema hash mismatch: update config or schema")
    if settings["require_policy_hash"] and settings["require_policy_hash"] != contract_hashes["policy_hash"]:
        raise SystemExit("policy hash mismatch: update config or policy")
    if settings["require_contract_hash"] and settings["require_contract_hash"] != contract_hashes["contract_hash"]:
        raise SystemExit("contract hash mismatch: update config or schema/policy")

    _enforce_diagnostic_schema()

    if args.self_test:
        run_self_test(root, settings)
        return

    validator = load_schema(settings["schema_path"])
    policy = load_policy(settings["policy_dir"])
    _enforce_gateway_identity(settings, policy)

    listen_addr = (settings["listen_host"], settings["listen_port"])
    forward_addr = (settings["forward_host"], settings["forward_port"])

    sock_in = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock_in.bind(listen_addr)
    if settings["emit_metrics"]:
        # Wake the receive loop on the metrics interval even when nothing
        # arrives. GatewayMetrics.maybe_log() is otherwise reachable only
        # from inside the per-datagram body below and from the backstop
        # (_record_backstop_drop), both of which run only once a datagram
        # has shown up. Without this, recvfrom blocks indefinitely on an
        # idle listen socket, the periodic summary never fires, and an
        # idle-but-healthy gateway is indistinguishable from a wedged one:
        # both print nothing past the startup banner. When emit_metrics is
        # false there is no periodic summary to wake up for, so recvfrom
        # keeps blocking exactly as before.
        sock_in.settimeout(settings["metrics_interval_sec"])
    sock_out = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    print(
        "gateway listening on "
        f"{listen_addr[0]}:{listen_addr[1]} (profile {settings['profile']}, "
        f"in={settings['input_encoding']} out={settings['output_encoding']})"
    )
    if settings["output_encoding"] in {"cbor", "proto"} and not settings["emit_cot"]:
        print(
            f"WARNING: output_encoding={settings['output_encoding']}; TAK expects CoT XML. "
            "Enable emit_cot or ensure downstream decodes this binary encoding."
        )
    print(f"forwarding to {forward_addr[0]}:{forward_addr[1]}")
    if settings["emit_cot"]:
        # Named the same way as the JSON forward target above: an operator
        # reading this banner otherwise has no way to confirm where CoT is
        # actually going short of reading the config file back.
        print(f"forwarding CoT to {settings['cot_host']}:{settings['cot_port']}")
    print(f"schema_hash={contract_hashes['schema_hash']}")
    print(f"policy_hash={contract_hashes['policy_hash']}")
    if contract_hashes.get("semantics_hash"):
        print(f"semantics_hash={contract_hashes['semantics_hash']}")
    print(f"contract_hash={contract_hashes['contract_hash']}")
    if settings["rate_limit_per_sec"]:
        print(f"rate limit: {settings['rate_limit_per_sec']} msg/s")
    if settings["rate_limit_producer_per_sec"]:
        print(f"per-producer rate limit: {settings['rate_limit_producer_per_sec']} msg/s")
    if settings["emit_metrics"]:
        print(f"metrics interval: {settings['metrics_interval_sec']}s")
    if settings["metrics_log_path"]:
        print(f"metrics log: {settings['metrics_log_path']}")
    if settings["strict_validation"]:
        print("strict validation enabled (warnings treated as failures)")
    if settings["ts_plausibility_horizon_ms"]:
        print(f"event.ts plausibility horizon: {settings['ts_plausibility_horizon_ms']}ms")
    else:
        print("event.ts plausibility check: disabled")

    dedupe_cache = TaskDedupeCache(
        settings["command_dedupe_max_entries"], settings["command_max_hold_ms"]
    )
    print(
        f"command dedupe: up to {dedupe_cache.max_entries} task_ids held, "
        f"each for at most {dedupe_cache.max_hold_ms}ms"
    )
    event_dedupe_cache = EventDedupeCache()
    task_ack_dedupe_cache = TaskAckDedupeCache()
    command_evidence_cfg = policy.get("command_evidence", {})
    validation_state = ValidationState(
        command_evidence_max_entries=(
            command_evidence_cfg.get("evidence_index_max_entries")
            if isinstance(command_evidence_cfg, dict)
            else None
        ),
        event_index_max_entries=settings["event_index_max_entries"],
    )
    print(
        f"event index: the {validation_state.event_index_max_entries} most recent "
        "accepted events resolve as lineage parents"
    )
    logger = None
    if settings["metrics_log_path"]:
        logger = MetricsLogger(
            settings["metrics_log_path"],
            max_bytes=settings["metrics_log_max_bytes"],
            backups=settings["metrics_log_backups"],
        )
    metrics = GatewayMetrics(
        interval_sec=settings["metrics_interval_sec"],
        emit=settings["emit_metrics"],
        logger=logger,
        contract_hash=contract_hashes["contract_hash"],
        cot_enabled=settings["emit_cot"],
    )
    rate_limit = settings["rate_limit_per_sec"]
    producer_rate_limiter = (
        ProducerRateLimiter(settings["rate_limit_producer_per_sec"])
        if settings["rate_limit_producer_per_sec"]
        else None
    )
    rate_window = None
    rate_count = 0

    cot_addr = (settings["cot_host"], settings["cot_port"])

    while True:
        try:
            data, _addr = sock_in.recvfrom(65535)
        except socket.timeout:
            # Idle tick, not a datagram: recvfrom woke on the metrics
            # interval (see the settimeout call above) with nothing to
            # receive. Give the periodic summary a chance to fire here so an
            # idle gateway still checks in on schedule instead of reading as
            # indistinguishable from a wedged one. Narrowly scoped to
            # socket.timeout, never a bare OSError/Exception, so a genuine
            # recvfrom failure (dead listener socket, closed fd) still
            # propagates and terminates the process rather than hot-looping
            # -- the same invariant the backstop below preserves for
            # everything downstream of recvfrom.
            if metrics:
                metrics.maybe_log()
            continue
        if metrics:
            metrics.record_received(len(data))
        if rate_limit:
            now_window = int(time.monotonic())
            if rate_window != now_window:
                rate_window = now_window
                rate_count = 0
            if rate_count >= rate_limit:
                if metrics:
                    metrics.record_drop("RATE_LIMIT")
                    metrics.maybe_log()
                continue
            rate_count += 1
        # Receive-loop backstop: translation and egress recovery each fail
        # closed on the failures they can foresee, but no datagram -
        # however malformed or hostile - may terminate the gateway for
        # every producer behind it. Anything that escapes the inner guards
        # is recorded as an honest drop on metrics and stderr, never
        # silently swallowed and never allowed to kill the process.
        #
        # Deliberately scoped: recvfrom stays OUTSIDE this guard, so a dead
        # listener socket still terminates instead of hot-looping, and
        # `except Exception` does not catch BaseException - operator
        # interrupts (KeyboardInterrupt) and configuration failures that
        # raise SystemExit (_require_cbor/_require_compact/_require_proto)
        # still stop the process rather than becoming per-datagram drops.
        # The task_id of a command this datagram admitted and has not yet
        # delivered. Every path that ends without delivering it releases it.
        pending_task_id = None
        try:
            out_events = process_message(
                data,
                validator,
                policy,
                settings["profile"],
                dedupe_cache,
                settings["input_encoding"],
                event_dedupe_cache=event_dedupe_cache,
                task_ack_dedupe_cache=task_ack_dedupe_cache,
                timing_state=validation_state,
                strict_validation=settings["strict_validation"],
                metrics=metrics,
                rate_limiter=producer_rate_limiter,
                contract_hashes=contract_hashes,
                stamp_contract_hash=settings["stamp_contract_hash"],
                ts_plausibility_horizon_ms=settings["ts_plausibility_horizon_ms"],
                gateway_identity=_identity_from_settings(settings),
            )
            for outgoing in out_events:
                # A COMMAND_EVENT in out_events is one process_message just
                # admitted, so its task_id is now held. It is released if the
                # command is replaced by a diagnostic, cannot be encoded, is
                # not sent, or an exception ends this datagram first.
                pending_task_id = _command_task_id(outgoing)
                should_stamp_timing = _should_apply(
                    settings["profile"], settings["stamp_timing"], settings["stamp_timing_profiles"]
                )
                if should_stamp_timing:
                    event_block = outgoing.get("event")
                    if isinstance(event_block, dict):
                        receive_ts = event_block.get("t_receive")
                        if not receive_ts:
                            receive_ts = utc_now()
                            event_block["t_receive"] = receive_ts
                        if not event_block.get("t_publish"):
                            event_block["t_publish"] = receive_ts

                should_stamp_profile = _should_apply(
                    settings["profile"], settings["stamp_profile"], settings["stamp_profile_profiles"]
                )
                if should_stamp_profile:
                    outgoing["profile"] = settings["profile"]

                should_strip = _should_apply(
                    settings["profile"],
                    bool(settings["strip_optional_fields"]),
                    settings["strip_optional_fields_profiles"],
                )
                if should_strip:
                    _strip_optional_fields(outgoing, settings["strip_optional_fields"])
                _apply_failure_mode_degradation(
                    outgoing,
                    settings["failure_modes"],
                    validation_state,
                    policy.get("timing_freshness", {}),
                )
                violations = validate_outgoing_event(outgoing, validator, policy, settings["profile"])
                if violations:
                    violation = violations[0]
                    if metrics:
                        event_block = outgoing.get("event", {}) if isinstance(outgoing, dict) else {}
                        source = outgoing.get("source", {}) if isinstance(outgoing, dict) else {}
                        metrics.record_violation(
                            violation["code"],
                            event_id=event_block.get("event_id"),
                            producer=source.get("producer") if isinstance(source, dict) else None,
                            details=violation.get("message"),
                        )
                    outgoing = build_violation_event(
                        violation["code"],
                        original=outgoing,
                        details=violation.get("details"),
                        contract_hashes=contract_hashes,
                        stamp_contract_hash=settings["stamp_contract_hash"],
                        policy=policy,
                    )
                    if should_stamp_profile:
                        outgoing["profile"] = settings["profile"]
                payload, outgoing = _encode_outgoing_or_diagnostic(
                    outgoing,
                    settings,
                    contract_hashes=contract_hashes,
                    should_stamp_profile=should_stamp_profile,
                    metrics=metrics,
                )
                if payload is None:
                    if pending_task_id is not None:
                        dedupe_cache.release(pending_task_id)
                        pending_task_id = None
                    # Nothing honest can be said about this event on this wire.
                    # Drop the datagram rather than terminate the receive loop.
                    # Reason spelling matches the governed diagnostic code and
                    # the other drop reasons: drop_reasons keys are what an
                    # operator filters on, so one lowercase outlier hides that
                    # bucket from a SCREAMING_SNAKE filter.
                    if metrics:
                        drop_event_block = outgoing.get("event", {}) if isinstance(outgoing, dict) else {}
                        drop_source = outgoing.get("source", {}) if isinstance(outgoing, dict) else {}
                        metrics.record_drop(
                            "ENCODING_UNSUPPORTED",
                            event_id=drop_event_block.get("event_id") if isinstance(drop_event_block, dict) else None,
                            producer=drop_source.get("producer") if isinstance(drop_source, dict) else None,
                        )
                    continue
                event_block = outgoing.get("event", {}) if isinstance(outgoing, dict) else {}
                source_block = outgoing.get("source", {}) if isinstance(outgoing, dict) else {}
                _check_datagram_size(
                    metrics,
                    len(payload),
                    settings["warn_datagram_bytes"],
                    "forward",
                    event_id=event_block.get("event_id") if isinstance(event_block, dict) else None,
                    producer=source_block.get("producer") if isinstance(source_block, dict) else None,
                )
                sent = _send_datagram(
                    sock_out,
                    payload,
                    forward_addr,
                    metrics=metrics,
                    kind="forward",
                    event_id=event_block.get("event_id") if isinstance(event_block, dict) else None,
                    producer=source_block.get("producer") if isinstance(source_block, dict) else None,
                )
                if pending_task_id is not None and (
                    not sent or _command_task_id(outgoing) != pending_task_id
                ):
                    # The admitted command was replaced by a diagnostic or
                    # was not sent. Nothing can execute it, so a corrected
                    # copy under the same task_id is a first copy.
                    dedupe_cache.release(pending_task_id)
                # Delivered or released: either way nothing is pending now.
                pending_task_id = None
                if sent and metrics:
                    metrics.record_forwarded()
                if settings["emit_cot"]:
                    cot_refusal = {}
                    cot_xml = zmeta_to_cot(
                        outgoing, cot_config=settings.get("cot_config"), refusal=cot_refusal
                    )
                    if cot_xml:
                        cot_payload = cot_xml.encode("utf-8")
                        _check_datagram_size(
                            metrics,
                            len(cot_payload),
                            settings["warn_datagram_bytes"],
                            "cot",
                            event_id=event_block.get("event_id") if isinstance(event_block, dict) else None,
                            producer=source_block.get("producer") if isinstance(source_block, dict) else None,
                        )
                        cot_sent = _send_datagram(
                            sock_out,
                            cot_payload,
                            cot_addr,
                            metrics=metrics,
                            kind="cot",
                            event_id=event_block.get("event_id") if isinstance(event_block, dict) else None,
                            producer=source_block.get("producer") if isinstance(source_block, dict) else None,
                        )
                        if cot_sent and metrics:
                            metrics.record_cot()
                    elif metrics:
                        reason = _cot_refusal_reason(outgoing, cot_refusal)
                        if reason:
                            event_block = outgoing.get("event", {}) if isinstance(outgoing, dict) else {}
                            source = outgoing.get("source", {}) if isinstance(outgoing, dict) else {}
                            metrics.record_cot_skipped(
                                reason,
                                event_id=event_block.get("event_id"),
                                producer=source.get("producer") if isinstance(source, dict) else None,
                            )
            if metrics:
                metrics.maybe_log()
        except Exception as exc:  # noqa: BLE001 - last-resort per-datagram guard
            # An admitted command that was still pending when the failure
            # hit was never sent. Release its task_id (a dict pop, which
            # cannot raise) so a corrected copy is not called a duplicate.
            if pending_task_id is not None:
                dedupe_cache.release(pending_task_id)
            # The handler must not re-enter anything that can raise: when the
            # failure inside the try WAS the metrics sink, a bare call back
            # into it raised the identical exception from inside the except
            # and killed the gateway. See _record_backstop_drop.
            _record_backstop_drop(metrics, exc)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(0)
