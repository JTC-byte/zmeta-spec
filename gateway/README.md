## ZMeta Reference Gateway (Minimal)

Validates ZMeta events against the v1.0 schema and enforces policy-as-config rules
before forwarding events over UDP.

### Run locally

```
python -m pip install -r gateway/requirements.txt
python gateway/src/gateway.py --profile=H
```

Listens on UDP `0.0.0.0:5555` and forwards to `127.0.0.1:5556`.

A profile is required, from `--profile` or the config file's `profile`;
without one the gateway stops with "profile is required and must be one of
L, M, H". The default lane is the locked v1.0 schema; a gateway for v1.1.0
producers adds `--schema-path schema/zmeta-event-1.1.0.schema.json`
(Schema lanes, below).

Optional helper:

```
python tools/run_gateway.py --profile H
```

The helper passes on `--config`, `--schema-path`, `--profile` (H when
neither `--profile` nor `--config` is given), `--emit-cot`,
`--strict-validation`, the metrics, rate-limit and hash flags, and
`--self-test`. For the listen, forward and CoT addresses, the policy
directory, the encodings, the identity flags and the stamping and
stripping switches, run `gateway/src/gateway.py` itself.

Self-test (schema + policy + examples + encoding):

```
python gateway/src/gateway.py --profile H --self-test
```

Self-test + hash gate (example):

```
python tools/compute_contract_hash.py
python gateway/src/gateway.py --profile H --self-test --require-contract-hash <HASH>
```

### Schema lanes

The gateway validates each incoming event against one schema, its lane, set
with `schema_path` or `--schema-path`. The default is the locked v1.0 schema,
`schema/zmeta-event-1.0.schema.json`. A gateway for v1.1.0 producers runs
`schema/zmeta-event-1.1.0.schema.json`, and a gateway for both runs the
dispatching `schema/zmeta-event.schema.json`, which selects the schema from
each event's `zmeta_version`.

Every diagnostic the gateway mints is stamped `zmeta_version: "1.0"`, on every
lane. The outgoing self-check runs on every event `process_message` returns. It
validates a diagnostic the gateway minted against the schema that diagnostic's
own `zmeta_version` selects, taken from this repository's `schema/` directory,
as contract section 2.4 requires of a consumer, and it validates a forwarded
producer event against the lane. Two diagnostics are not checked again: the
replacement the gateway builds when the self-check refuses an event, and the
`ENCODING_UNSUPPORTED` diagnostic it builds when the output encoding cannot
carry an event. The gateway exits at startup if that `schema/` directory has no
readable schema for the version its diagnostics declare. A gateway launched
with a copy of the v1.0 schema from another directory checks producer events
against that copy and its own diagnostics against this repository's v1.0
schema. The contract hash covers the lane file only. On the 1.1.0 lane, the
output therefore carries 1.1.0 producer events beside v1.0
diagnostics, and a consumer that validates it selects each event's schema by
`zmeta_version`, as the dispatching schema does, instead of applying the 1.1.0
schema to every event.

The lanes differ in how a refusal reads. On a per-version schema, a refused
event's diagnostic names the failing location in `metrics.path`. On the
dispatching schema, a refused event is reported as the whole event with an
empty `path`, because its `oneOf` cannot say which branch failed.

A deployment that imports `process_message` and `validate_outgoing_event`
instead of running the gateway gets the same behavior, as long as it passes the
events `process_message` returns to `validate_outgoing_event` without copying
them into new dicts. The builders return `GatewayDiagnostic`, a `dict`
subclass that encodes exactly like a plain dict, and that type is what the
self-check reads.

### Config file (recommended)

Generate a deterministic config with the wizard (ships in a repository
clone and the dist bundle, not in the deployment bundles; generate there
and copy the config over):

```
python tools/gateway_wizard.py --output gateway-config.json
```

Run with the config:

```
python gateway/src/gateway.py --config gateway-config.json
```

Example config: `gateway/config/gateway-config.example.json`.

The config file keys are:

- `profile` (L/M/H)
- `listen` host/port
- `forward` host/port
- `emit_cot` and `cot` host/port
- `input_encoding` (`json`, `cbor`, `compact`, `proto`, `auto`) and `output_encoding` (`json`, `cbor`, `compact`, `proto`)
- `stamp_profile` and `stamp_profile_profiles` (profile field stamping)
- `stamp_timing` and `stamp_timing_profiles` (t_receive/t_publish stamping; default L/M/H)
- `strip_optional_fields` and `strip_optional_fields_profiles` (bandwidth compaction)
- `failure_modes` (edge runtime degradation; only `timing_loss` is implemented,
  and any other mode or member is reported at startup as having no effect)
- `strict_validation` (treat warnings as failures)
- `emit_metrics` and `metrics_interval_sec` (periodic gateway metrics logs)
- `rate_limit_per_sec` (drop packets above receive rate)
- `rate_limit_producer_per_sec` (drop per-producer above receive rate)
- `event_index_max_entries` (how many recently accepted events stay resolvable as lineage parents; default 65536, maximum 1048576; see Event index below)
- `metrics_log_path`, `metrics_log_max_bytes`, `metrics_log_backups` (JSONL metrics logs)
- `warn_datagram_bytes` (warn when an outgoing datagram exceeds this size; 0 disables)
- `ts_plausibility_horizon_ms` (warn when `event.ts` sits outside a window around now; 0 disables; see Event timestamp plausibility below)
- `command_dedupe_max_entries` (how many commands' `task_id`s are held at once; default 4096, at most 1048576; see COMMAND_EVENT dedupe below)
- `command_max_hold_ms` (the longest one command's `task_id` is held, counted from admission; a command that needs a longer hold is refused; default 86400000, one day; greater than 60000 and at most 2678400000; see COMMAND_EVENT dedupe below)
- `stamp_contract_hash` (include schema, policy, semantic-contract, and combined hashes in gateway-generated system events)
- `gateway_producer`, `gateway_node_role` (the identity the gateway stamps on the diagnostics it mints; defaults `zmeta-gateway` and `GATEWAY`; see Gateway identity below)
- `require_schema_hash`, `require_policy_hash`, `require_contract_hash` (startup gate)
- `schema_path` and `policy_dir` (resolved relative to the config file)

CLI flags like `--profile` and `--listen-port` override the config when needed.
Additional flags include `--strict-validation`, `--rate-limit-per-sec`,
`--metrics-interval-sec`, `--no-metrics`, `--rate-limit-producer-per-sec`,
`--metrics-log-path`, `--metrics-log-max-bytes`, `--metrics-log-backups`,
`--warn-datagram-bytes`, `--ts-plausibility-horizon-ms`, and `--self-test`.

### Encoding

The gateway accepts `input_encoding` of `json`, `cbor`, `compact`, `proto`, or
`auto`, and emits `output_encoding` of `json`, `cbor`, `compact`, or `proto`.
CBOR/compact use the built-in deterministic `zmeta_cbor` decoder when
available, with default message, item, container, and nesting limits for
untrusted input. A common pattern is compact encoding on Profile L edge links
(edge `output_encoding=compact`) and JSON on gateway egress. Use `compact` for
the Profile L compact mapping (see `spec/compact-binary-mapping.md`). Use
`proto` for the experimental protobuf projection described in
`spec/protobuf-encoding.md`.

### Decode refusals

The gateway refuses a datagram that its decoder would have had to repair to
read, under the governed diagnostic code `DECODE_AMBIGUOUS` (severity fail;
doctrine F7-01, 2026-11-02). It forwards nothing for such a datagram and
emits a `SCHEMA_VIOLATION` diagnostic. Three cases are refused:

- a JSON text in which one object repeats a member name, at any depth
  (contract 3.5), on the `json` lane, on JSON the `auto` lane reads, and in
  the JSON a protobuf message carries as its payload;
- a protobuf message carrying a field number the schema does not define at
  that level, or a known field number with a wire type the schema does not
  use for it;
- a protobuf field that appears twice where the schema allows one;
  `lineage.based_on` is the one repeated field.

On the `json`, `cbor`, `compact` and `proto` lanes, any other datagram that
fails to decode is refused as `SCHEMA_INVALID`; the `auto` lane is described
below. Duplicate map keys on the `cbor` and `compact` lanes are not refused:
those lanes read the last value. Their refusal waits for a branch after
the next cut, on the maintainer's selection of 2026-11-11.

On the v1.0 wire the diagnostic's `metrics.reason_code` is `SCHEMA_INVALID`,
because every diagnostic the gateway mints is stamped `zmeta_version: "1.0"`
and the locked v1.0 reason-code enum cannot grow. `metrics.diagnostic_code`
carries `DECODE_AMBIGUOUS` (`policy/semantics.yaml`,
`schema_violation_v1_0_wire_fallback`). The gateway's metrics count the
refusal under `DECODE_AMBIGUOUS`, and the code is in the 1.1.0 schema's
reason-code enum. A consumer that counts refusals reads
`metrics.diagnostic_code` before `metrics.reason_code`.

The `auto` lane reads a datagram that opens with `{` or `[` as JSON. A
datagram that opens with `{` or `[` and does not parse as JSON is read as
CBOR and the compact mapping only, and reads `SCHEMA_INVALID` when that
decode fails. The lane tries any other datagram as CBOR and the compact
mapping, then protobuf, and last JSON. When the protobuf read refuses a
datagram as ambiguous, the `auto` lane reports `DECODE_AMBIGUOUS` only if the
datagram is one whole protobuf message whose top-level field numbers include
2, 3 and 4 (`event`, `source`, `payload`), whatever their wire types (the
maintainer's selection of 2026-11-16). Any other datagram no decoder reads is
refused as `SCHEMA_INVALID`: a compact or CBOR datagram cut short, a compact
datagram with one trailing byte, plain text such as `hello world`. A protobuf
message that the decoder refuses as ambiguous for a stray, mistyped or
repeated field, and that is also cut short or malformed after that field, or
lacks one of the three members, reads `SCHEMA_INVALID` on `auto` and
`DECODE_AMBIGUOUS` on `proto`. Cut short before that field, it reads
`SCHEMA_INVALID` on both lanes. A deployment that knows its producers'
encoding can set that lane instead of `auto`.

### COMMAND_EVENT dedupe

The gateway deduplicates `COMMAND_EVENT` by `payload.task_id` alone, whatever
the producer or platform, using an in-memory cache. Duplicates are not
forwarded; the gateway emits a `SYSTEM_EVENT` `TASK_ACK` with state
`DUPLICATE_IGNORED` and metrics including `task_id`, `original_event_id`, and
`reason_code=TASK_DUPLICATE`.

Earlier releases held a `task_id` for at most 300000 ms, so a duplicate of a
command valid for longer was forwarded again after five minutes, which
contract Section 13.2 forbids ("Duplicate COMMAND_EVENTs MUST NOT be forwarded
for execution a second time").

**How long a `task_id` is held.** From the moment the command is admitted
until `payload.valid_for_ms` after the latest of the moment of receipt,
`event.ts`, and `payload.valid_from_ts`, plus a margin of 60 seconds. Contract
Section 7.8 defines the validity window. The hold covers that window, measured
on the gateway's clock, and is wider than it on purpose. Contract 13.2 sets no
time bound on a duplicate, so the window's end is the least the hold may be.
Two receivers can run a command past that end. One that is handed the duration
with no anchor, as the reference MAVLink mission intent hands it, counts
`valid_for_ms` from its own receipt. One built before the window rule was
written may count it from `event.ts` beside a `valid_from_ts`. A window that
closed before the command was issued is still held for `valid_for_ms` plus the
margin from receipt. The hold belongs to the copy that was admitted, because
that is the only copy the gateway forwards and so the only copy anything can
execute. A later copy of a held command is answered as a duplicate and changes
nothing: it neither shortens nor lengthens the hold.

**Three refusals.** A command is refused with a `TASK_ACK` in state `REJECTED`
and `reason_code=TASK_REJECTED`, and is not forwarded, when the gateway cannot
hold its `task_id`:

- **The hold would be too long.** `command_max_hold_ms` (default 86400000, one
  day) is the longest one `task_id` is held, counted from admission. A command
  whose hold would be longer is refused with `reason` "command validity
  exceeds the dedupe hold limit". The hold is `valid_for_ms`, plus any lead
  time to a future `event.ts` or `valid_from_ts`, plus the 60 second margin,
  so with the default a command valid for more than 86340000 ms is refused.
  `valid_for_ms` has no upper bound in schema; without this limit, long-lived
  commands would hold their slots until the gateway was restarted. The setting
  must be greater than 60000 and at most 2678400000 (31 days).
- **A validity anchor cannot be read.** When `payload.valid_from_ts` or
  `event.ts` is present and is not a UTC instant the gateway can read, the
  command is refused with `reason` "command validity anchor is not a readable
  UTC instant" and `anchor` naming the field, unless an earlier check has
  already refused it. Both schema lanes admit an impossible calendar date
  such as September 31; the 1.0 lane also admits a leap second and any string
  ending in `Z`. Another consumer may read the value its own way, so the
  gateway cannot know when that command stops being executable. The reference
  MAVLink egress refuses the same cases when `payload.valid_from_ts` is
  present. The gateway also refuses an unreadable `event.ts` on a command with
  no `valid_from_ts`, because the window then begins there (Section 7.8).
- **The cache is full.** `command_dedupe_max_entries` (default 4096, at most
  1048576) is how many `task_id`s are held at once. When that many are held, a
  new command is refused with `reason` "command dedupe capacity reached". No
  held `task_id` is forgotten to make room, because forgetting one would let
  that command's duplicate through. Every hold is finite and no copy lengthens
  one, so each slot returns at most `command_max_hold_ms` after its command
  was admitted. A sender that keeps sending new long-lived commands can still
  keep the cache full. `rate_limit_per_sec` and `rate_limit_producer_per_sec`
  slow such a sender; they are off by default and do not prevent it.

A refused command is not held and takes no capacity. A command refused by an
earlier check (schema, role, producer authority, timing, command evidence,
strict validation) never reaches the dedupe and does not claim its `task_id`.
A command that was admitted and then did not leave the gateway gives its
`task_id` back, so a corrected copy is a first copy. That covers four cases:
the outgoing check replaced the command with a diagnostic, it could not be
encoded, the send failed, or an error ended the handling of that datagram
before the send. An error after the send releases nothing, because the
command was delivered. The receive loop does this; a program that calls
`process_message` directly calls `TaskDedupeCache.release(task_id)` itself
when it does not deliver an admitted command.

Both settings must be integers in range; a null, boolean, fractional or quoted
value is a startup error. The command-line flags are
`--command-dedupe-max-entries` and `--command-max-hold-ms`, and the startup
banner prints both values.

**What the dedupe does not do.** These are limits of the reference gateway,
stated so a deployment can decide whether they matter to it.

- A `task_id` is released when its hold ends, and the same `task_id` is then
  treated as a new command and forwarded. A producer that re-issues one task
  under one `task_id` after the first copy's hold has ended therefore has it
  forwarded again. Contract Section 13.2 sets no time bound on "a second
  time", so releasing the `task_id` is the gateway's reading where the
  contract is silent, and it is recorded as an open question for the
  maintainer (doctrine log E1-06). `tools/validate.py` applies the other
  reading to a recorded stream: a later COMMAND_EVENT with a new `event_id`
  and a `task_id` already seen is reported as `TASK_DUPLICATE`, with no
  expiry.
- The cache is in memory. A gateway restart forgets every held `task_id`, and
  a duplicate that arrives after a restart is forwarded.
- The time left to a future `event.ts` or `valid_from_ts` is measured on the
  gateway's wall clock. The margin absorbs a gateway clock up to 60 seconds
  ahead of the producer's; beyond that, a command whose validity starts in the
  future is released early by the amount over 60 seconds. The same margin has
  to cover any delay between the gateway and a consumer that counts
  `valid_for_ms` from its own receipt; a queue or store-and-forward delay
  longer than 60 seconds is not covered.
- The gateway does not refuse a command whose validity has already ended. The
  contract defines the acknowledgement for that case (`TASK_ACK` state
  `EXPIRED`, reason `TASK_EXPIRED`). Section 10.7 has edge nodes in Profile L
  or M, while the deconfliction node is offline, "emit TASK_ACK failure or
  expiry when applicable", and Section 15 gives "The Comms/Deconfliction Node
  or command-authorized producer" the duty of "Emitting TASK_ACK lifecycle
  events". No section says which node checks expiry otherwise, and the
  reference gateway does not check it.
- The two limits bound this cache only. They do not bound the gateway's other
  per-event state.

### Timing stamps

For AAR/latency analysis, the gateway stamps `event.t_receive` on forwarded events
when it is missing (default for profiles L/M/H). If `event.t_publish` is missing, it is
set to the same value as `t_receive`. Use `stamp_timing`/`stamp_timing_profiles` to
change this behavior.

### Telemetry and rate limiting

The gateway logs periodic metrics (received, forwarded, drops, violations, warnings) at
`metrics_interval_sec` when `emit_metrics` is true. Use `rate_limit_per_sec` to drop
packets above a configured receive rate. `rate_limit_producer_per_sec` applies per producer.

The periodic summary prints on schedule even when no datagrams arrive at all. The
receive loop wakes on `metrics_interval_sec` with nothing to receive and still logs
the summary from there, so an idle gateway reports `recv=0` on schedule instead of
going silent past the startup banner. This is what lets an operator tell an
idle-but-healthy gateway apart from a wedged one, which prints nothing at all.

When CoT emission is enabled, metrics include `cot_skipped` and
`cot_skip_reasons` for STATE_EVENTs that cannot be projected to CoT, such as
missing `payload.track_id` or missing `payload.geo`.
Timing visibility metrics include `timing_quality_source`,
`timing_quality_fallback`, and `timing_quality_modes`. `UNKNOWN/UNSYNCED`
per-event timing increments the fallback counter so operators can distinguish
adapter fallback timing from stronger source-provided GPS/NTP/PTP timing.
`timing_quality_fallback` is a degraded-mode signal, not evidence of a healthy
time source; deployments should drive that count down by providing real timing
metadata per event or periodic `SYSTEM_EVENT` / `TIME_STATUS` updates.

When policy soft-accepts risky data, gateway-generated warning diagnostics carry
filterable risk fields such as `risk_dimension`, `policy_mode`,
`policy_decision`, `allowed_uses`, `prohibited_uses`, and effect details. Runtime
failure-mode degradation also stamps accepted events under
`payload.extensions.risk_adjudication` so confidence or TTL changes are not
silent. The members a record carries for a capped or reduced value are under
Admission records, below.

Downstream consumers can filter accepted-risk streams without mutating events:

```
python tools/filter_risk.py --input gateway-output.jsonl --preset display
python tools/filter_risk.py --input gateway-output.jsonl --preset fusion
python tools/filter_risk.py --input gateway-output.jsonl --preset command --fail-on-drop
```

The filter reads event-side risk labels and same-stream warning diagnostics. It
passes or drops events based on explicit `allowed_uses`, `prohibited_uses`,
`risk_dimension`, and `policy_decision` labels; it does not change the event or
turn degraded data into clean data. Consumers that do not run this tool still
have the same responsibility: honor `allowed_uses`, `prohibited_uses`, and
`policy_decision` before using accepted-risk data for fusion, state update,
command basis, autonomy, or export.

If `metrics_log_path` is set, the gateway writes JSONL metrics/violation/drop records
and rotates logs based on `metrics_log_max_bytes` and `metrics_log_backups`.

The metrics sinks are observability, not translation. If the log file or the
console becomes unwritable (full disk, read-only remount, removed directory,
closed pipe), the gateway keeps translating: the failure is reported once on
stderr - once, because a per-datagram warning storm is its own outage - and
writes keep being attempted so the sink recovers on its own. Nothing about an
event changes, and the in-memory counters stay accurate, so the drop and
violation buckets an operator filters on remain honest while the file is gone.
A failing sink must never terminate the gateway for every producer behind it.

Degraded observability is quantified rather than merely announced, on three
surfaces, so a consumer can see loss instead of inferring it:

- The one stderr warning is emitted when it is DELIVERED, not when it is
  attempted. Full disk and closed pipe usually take stderr down together with
  the sink, so a latch spent on an undelivered line meant zero warnings for the
  whole run; the warning is retried until one lands, then never again.
- The periodic summary prints `metrics sink_degraded console_failures=...
  write_failures=... console_failures_total=... write_failures_total=...`
  whenever either sink has lost anything (per-window counts plus run totals),
  and the same four counts appear in the JSONL `metrics` record. The two sinks
  report each other, so whichever channel survives still carries the number.
- When the log sink recovers, a `metrics_sink_gap` record is appended ahead of
  the next record, carrying `lost_records`, `first_error`, and `path`. Records
  lost to a dead sink are not recoverable, but the discontinuity is in band: a
  consumer reads the gap instead of seeing two records that look contiguous.

If the sink never recovers, the marker never lands - a file cannot report its
own end - which is why the stderr warning and the console counters exist.

### Admission records

When the gateway caps or reduces an accepted event's `confidence` or
`payload.valid_for_ms` under a declared degrade or quarantine mode, the event
keeps its `event_id` because its record names the mode and carries the values
the step replaced (contract 4.5.1, 2026-11-02). The record is one entry of
`payload.extensions.risk_adjudication`, and the values sit under its
`effects`:

- `effects.confidence_claimed`: the event's `confidence` before the step,
  present when the step changed it.
- `effects.valid_for_ms_claimed`: the event's `payload.valid_for_ms` before
  the step, present when the step changed it.
- `effects.reduction_declined`: on the external-promotion degrade path, a
  mapping from the name of each reduction factor the gateway declined
  (`confidence_reduction_factor`, `valid_for_ms_reduction_factor`) to its
  value. A factor is a divisor of the value it reduces. A factor
  above 0 and below 1 would raise the value, and contract 4.2 makes an
  increase a new event, so the reducer leaves the value as it is and the
  record names the factor here instead of among the applied effects.

A value the step left as it was, such as a confidence already under a
quarantine cap, is not claimed. Four paths write a record with these members:
the external-promotion degrade and quarantine modes
(`policy/producer-authority.yaml`), the timing-freshness degradation at
admission (`policy/timing-freshness.yaml`) and the `timing_loss` failure
mode on an outgoing STATE. The two timing paths reduce `confidence` only, so
their records carry `confidence_claimed` alone, and they decline a factor
above 0 and below 1 with no record on the event. A
`confidence_reduction_factor` of 0 or less is read as the default 2.0 on the
promotion and timing-freshness paths and declined on the `timing_loss` path;
on the promotion path a `valid_for_ms_reduction_factor` of 0 or less is read
as the confidence factor.

The records chain: each record carries the value its own step replaced. The
producer's own figure for a member is therefore the claimed value in the
first record that carries that member, in the order of the
`risk_adjudication` list, and the event's current value when no record
carries it.

### Strict validation

When `strict_validation` is enabled, warnings are treated as failures and the original
event is not forwarded.

### Event index

The gateway remembers the `event_type` and `event_subtype` of the events it
accepted most recently, so that the lineage check can resolve a parent an
incoming event cites in `lineage.based_on`. An event is indexed when it passes
the inbound checks, before the outgoing checks, encoding and send, so an event
that is then refused or dropped on the way out is in the index too.
`event_index_max_entries` sets how many the index remembers: an integer from 1
to 1048576, default 65536, also settable as `--event-index-max-entries`. When
the index is full, the oldest entry is dropped. A value outside that range, or
one that is not an integer (a string, a float, a boolean, null), stops the
gateway at startup, and a bad value in the config file does so even when the
flag overrides it. The flag takes plain digits only. Nothing is coerced, and
no value removes the bound. The gateway prints the size it is running with at
startup.

A parent that has left the index is reported the same way as a parent this
gateway never saw: `LINEAGE_PARENT_UNRESOLVED`, under
`policy/lineage.yaml` `unresolved_parent_mode`. In the shipped policy that is
ignored at profile L and a warning at profiles M and H, and with
`strict_validation` enabled the warning refuses the citing event. The
diagnostic does not say which of the two causes applies. Size the index for
the oldest parent a producer cites: at 40 events a second the default covers
about 27 minutes of traffic.

The bound has a cost. While a parent is in the index, the lineage check also
refuses a citing event whose parent is of a type the policy does not allow
(`LINEAGE_PARENT_TYPE_INVALID`). Once that parent has left the index the check
cannot tell it from a parent it never saw, so the citing event is passed
without a diagnostic at profile L and with a warning at M and H (under
`strict_validation` that warning still refuses it). A producer can push a
parent out by sending as many events as the index holds, and ordinary traffic
does the same with no intent: at the default size and 40 events a second, in
about 27 minutes. The same was already true of any parent accepted before a
restart. A deployment that
needs the refusal to hold sets `unresolved_parent_mode` to `reject` for its
profile in its own policy pack, which refuses every event that cites a parent
the index does not hold. `policy/command-evidence.yaml` describes the same
trade for the command-evidence index.

The index holds no event, and the size of an entry does not depend on what a
producer wrote: an id longer than 64 characters is kept as a 16-byte digest.
The same number bounds two sets kept beside the index, the task ids of
commands and the keys of task acknowledgements. The gateway does not read
them (its own duplicate handling uses separate time-bounded caches);
`validate_deduplication` does, for a caller that runs it on a bounded state.

Measured with a 781-byte shipped example event, the validation state held
about 16 MB when the default index first filled and between 16 and 19 MB over
the next 330,000 events, with a peak of 23 MB. At the maximum size it held
230 MB when first full and between 230 and 278 MB afterwards. Its peak was
339 MB in one run of 3.4 million events and 295 MB in a shorter independent
run. The size moves within those ranges because the tables behind the index
are rebuilt from time to time. A gateway without the bound held about 4.9 KB
for each such event it had accepted, for as long as it ran.

Three stores are outside this bound, and each can hold text as long as a
producer writes it. The latest TIME_STATUS of each source is kept per source
and is not evicted: that store grows with the number of distinct sources, and
each entry is a copy of the metrics the source sent. A set of source keys
kept beside it grows the same way. The command-evidence check has its own
index; `policy/command-evidence.yaml` `evidence_index_max_entries` caps how
many entries it has and not how large an entry is. An entry holds the risk
labels a producer wrote, and it gains labels when its `event_id` is recorded
again.

The index is in memory. A restart empties it, and a parent accepted before the
restart is reported unresolved afterwards. A program that calls
`process_message` itself builds its own `ValidationState`, and that state is
unbounded unless the program passes `event_index_max_entries` to it.

### Event timestamp plausibility

The `zmeta-event-1.1.0.schema.json` `utcDateTime` pattern enforces structural
calendar shape (year 1970-2999, month 01-12, day 01-31, hour 00-23, minute/second
00-59), which rejects a corrupted value such as year 0001 or month 88 on the
1.1.0 branch. `zmeta-event-1.0.schema.json` is locked and does not gain this
pattern, and neither schema can know what "now" is. A structurally valid `ts`
that is simply wrong by years is a runtime plausibility question that no
schema pattern can answer (semantics-contract 3.1, "Actual time-source
accuracy").

The gateway closes that gap at runtime, on every `zmeta_version`. Set
`ts_plausibility_horizon_ms` (default 86400000, 24 hours; 0 disables) to warn
when an incoming `event.ts` sits more than the configured horizon before or
after wall-clock now, in either direction. The check never rejects an event
and never runs under `strict_validation` escalation: it is purely observability,
the same as `warn_datagram_bytes` above. A hit is counted in metrics under
`warning_codes` with reason code `EVENT_TS_IMPLAUSIBLE`, carrying the offending
`ts`, the direction (`past`/`future`/`unparseable`), the delta in milliseconds,
and the configured horizon.

A timestamp the gateway cannot parse at all records the same code with
direction `unparseable` and no delta, because there is no instant to measure
against. That case matters most on the locked v1.0 lane, where `utcDateTime`
gates `event.ts` with the pattern `Z$` alone and any string ending in `Z`
validates. Before this warning existed, such a value passed schema validation
clean and produced no runtime signal either, so the only component that
noticed was an egress adapter refusing to project it (doctrine C1-02,
`docs/release_notes_errata.md`).

### Gateway identity

Every diagnostic the gateway mints, a SCHEMA_VIOLATION, a warning event, or a
duplicate TASK_ACK, carries a `source` block naming the gateway. The producer
name and node role are settings, `gateway_producer` and `gateway_node_role`,
also available as `--gateway-producer` and `--gateway-node-role`, so that a
gateway deployed in another role, such as a DMZ admission boundary, can name
itself on its own evidence. The defaults are `zmeta-gateway` and `GATEWAY`, the
values the gateway has always used. `platform_id` stays `zmeta-gateway`.

The gateway's outgoing self-check runs role and producer authority over those
diagnostics, so an identity the loaded policy does not authorize would have
every one of them refused. When a non-default identity is configured, the
gateway checks it against the loaded policy at startup and exits if either
check refuses it. The fix is to authorize the producer for `SYSTEM_EVENT` in
`policy/producer-authority.yaml` and to use a role from `policy/roles.yaml`.
The check covers identity only; the schema half of the outgoing self-check
depends on the lane the gateway runs. The default identity is not checked, so a
gateway that configures none behaves as before.

A deployment that imports `process_message` instead of running the gateway
passes its identity as `gateway_identity={"producer": ..., "node_role": ...}`
and calls `check_gateway_identity(identity, policy)` at its own startup.

### Contract hash gate

On startup, the gateway prints schema, policy, semantic-contract, and combined
contract hashes. If `require_*_hash` is set and does not match, the gateway exits
to prevent drift. Use `stamp_contract_hash` to include hashes in
gateway-generated system events for AAR traceability.

### CoT emission (optional)

Enable CoT output for forwarded `STATE_EVENT` / `TRACK_STATE`:

```
python gateway/src/gateway.py --profile H --emit-cot
```

CoT XML is sent via UDP to `127.0.0.1:6969`.

The projection is the reference CoT egress adapter's, configured through the
`cot.config` block of the JSON config (see `adapters/egress/cot/README.md`).
`cot.config.profile` selects `standard` (the default) or `cds`, the shape one
partner's cross-domain guard passed on 2026-09-29; `cds` requires a `how`
token the deployment asserts. The gateway validates the block when it reads
it and exits with the adapter's message on a profile it cannot run, so a
`cds` config without `how` stops the gateway at startup instead of refusing
every track at egress. Under either profile, a `how` that does not have the
shape of a CoT how token stops it the same way. A `cot` block that is
mistyped fails the same way: a
`config` that is not an object, or a key under `cot` other than `host`,
`port` and `config`, is a configuration error, because ignoring it would run
the standard projection where the deployment meant another. A track the
profile refuses at egress is counted under `cot_skip_reasons`: one whose
type asserts an affiliation as `AFFILIATION_ASSERTED`, one whose own
validity has lapsed at projection as `VALIDITY_LAPSED`, and any other as
the shape classification gives it (`UNCONVERTIBLE` when nothing more
specific applies).

### Run with Docker

From `gateway/`:

```
docker compose up
```

The Compose command runs the gateway with unbuffered Python so startup lines and
periodic metrics are visible immediately in `docker compose logs -f`. This
Compose file passes no config and no forward host, so the container forwards
to `127.0.0.1:5556`, its own loopback: the receiver in the example below,
bound on the host, receives nothing from it. Run the gateway directly for that
example, or use `deploy/gateway/docker-compose.yml`, which forwards to
`host.docker.internal` (`deploy/README.md`, Container networking).

### Example (send + receive)

Start a UDP receiver:

```
python - <<'PY'
import socket
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
s.bind(("127.0.0.1", 5556))
print(s.recvfrom(65535)[0].decode())
PY
```

Send a COMMAND_EVENT (valid, forwarded):

```
python - <<'PY'
import json
import socket
msg = {
  "zmeta_version": "1.0",
  "event": {
    "event_id": "019c2b5d-7c82-7388-8c21-50e4f126d7a0",
    "event_type": "COMMAND_EVENT",
    "event_subtype": "GOTO",
    "ts": "2025-01-17T14:32:10Z"
  },
  "source": {
    "platform_id": "comms-node-1",
    "node_role": "GATEWAY",
    "producer": "sensorops"
  },
  "payload": {
    "task_id": "task-20250117-0001",
    "task_type": "GOTO",
    "target_geo": {"lat": 34.0522, "lon": -118.2437},
    "valid_for_ms": 600000,
    "requires_deconfliction": True,
    "timing_quality": {
      "time_source": "GPS_PPS",
      "sync_state": "LOCKED",
      "est_error_ms": 1.5,
      "last_sync_ts": "2025-01-17T14:32:09Z"
    }
  }
}
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
s.sendto(json.dumps(msg).encode("utf-8"), ("127.0.0.1", 5555))
PY
```

To see a violation, try an OBSERVATION_EVENT that includes `track_id` in its payload.
