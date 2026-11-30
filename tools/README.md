## Tools

### UDP receiver

```
python tools/udp_receiver.py
```

### UDP sender

```
python tools/udp_sender.py --file examples/zmeta-command-examples.jsonl
```

For JSONL files, `udp_sender.py` sends each non-empty line as a separate UDP
datagram.

### Run gateway

```
python tools/run_gateway.py --profile H
python tools/run_gateway.py --profile H --schema-path schema/zmeta-event-1.1.0.schema.json   # v1.1.0 lane; default is locked v1.0
```

The gateway's own diagnostics are stamped `zmeta_version: "1.0"` on every lane.
Schema lanes in `gateway/README.md` says how the gateway checks them and what a
consumer of a 1.1.0 lane does with them.

### Replay JSONL over UDP

```
python tools/replay.py --file examples/zmeta-command-examples.jsonl --delay-ms 200
```

`--loop` re-sends each event exactly as written, including its `event_id`. A
gateway deduplicates on `event_id`, so only the first pass forwards and every
later pass is counted under `duplicates` and dropped. That makes `--loop`
useful for exercising the dedupe path and unsuitable as a load generator:
measured 2026-07-30, cycling a six-event corpus at 200 events/s delivered 17%
of what was sent, and the shortfall was dedupe rather than capacity. A load
generator must mint a fresh `event_id` per event, as a real producer does.

### Convert Encodings

```
python tools/convert_encoding.py --from json --to proto --input event.json --output event.pb
python tools/convert_encoding.py --from proto --to json --input event.pb --output event.json
python tools/convert_encoding.py --from json --to compact --input event.json --output event.zmc
python tools/convert_encoding.py --from auto --to json --input event.zmc --output event.json
```

The conversion tool handles one ZMeta event per invocation. For JSONL input, use
`--allow-jsonl-first` to convert the first non-empty line.

Binary encoding variants:

```
python tools/udp_sender.py --file examples/zmeta-command-examples.jsonl --encoding cbor
python tools/udp_receiver.py --encoding auto
python tools/replay.py --file examples/zmeta-profile-L-examples.jsonl --encoding cbor
python tools/test_gateway_live.py --profile L --encoding cbor --input-encoding cbor
python tools/test_gateway_live.py --profile L --encoding compact --input-encoding compact
python tools/replay.py --file examples/zmeta-profile-L-examples.jsonl --encoding compact
python tools/udp_sender.py --file examples/zmeta-profile-L-examples.jsonl --encoding compact
python tools/udp_receiver.py --encoding compact
python tools/udp_sender.py --file examples/encoding-roundtrip.jsonl --encoding proto
python tools/udp_receiver.py --encoding proto
python tools/replay.py --file examples/encoding-roundtrip.jsonl --encoding proto
python tools/test_gateway_live.py --profile H --encoding proto --input-encoding proto --no-cot
```

CBOR/compact use the built-in deterministic `zmeta_cbor` decoder when
available, with default message, item, container, and nesting limits for
untrusted input. Protobuf uses the experimental pure-Python `zmeta_proto`
projection.

### Compatibility Normalize

```
python tools/compat_normalize.py --input legacy-event.json --output normalized-event.json --report normalize-report.json --allow-version-alias
python tools/compat_normalize.py --input legacy-status.json --output normalized-status.json --report normalize-report.json --convert-endurance-seconds
python tools/compat_normalize.py --input legacy-eo.json --output normalized-eo.json --report normalize-report.json --assume-eo-bbox-roi
```

The compatibility normalizer is non-normative and opt-in. It runs before schema
validation for adapter migration workflows, records every change in a sidecar
report, and leaves strict validation/conformance unchanged. It will not rewrite
immutable event identity, timestamps, event type/subtype, source, lineage, or
track identity. Ambiguous EO `bbox` input is rejected unless the caller
explicitly asserts it is ROI metadata with `--assume-eo-bbox-roi`.

### Validate JSON or JSONL

```
python tools/validate.py --file examples/zmeta-command-examples.jsonl --profile L
```

`validate.py`, `validate_examples.py`, and `validate_conformance.py` use the
canonical version-discriminated schema. Version aliases and legacy fields must
be normalized before validation with `compat_normalize.py` if compatibility mode
is intentionally enabled.

### Check Migration Compatibility

```
python tools/check_compat.py legacy-events.jsonl --target v1.1.27
python tools/check_compat.py legacy-events.jsonl --profile L --policy-dir policy
python tools/check_compat.py legacy-events.jsonl --json
```

`check_compat.py` is migration-oriented. It reports timestamp format issues,
subtype vocabulary mismatches, v1.1-only vocabulary used without
`zmeta_version: "1.1.0"`, missing or degraded timing quality, producer-authority
misses, profile violations, and CoT projection blockers as separate categories.
Use it before strict validation when integrating older producers.

A JSON text in which one object repeats a member name is not a valid encoded
event (contract 3.5). `check_compat.py` reports such a text under the category
`decode` as `DECODE_AMBIGUOUS` and does not read it to its last value. A
`.json` document is one JSON text, so one repeated member anywhere in it
refuses the whole document, reported at line 1; a `.jsonl` file is refused
line by line.
`validate.py` and `validate_examples.py` fail the line the same way, and
`validate_bad_events.py` and `validate_conformance.py` refuse a fixture file
that carries such a line.

The other reference readers of events and fixtures refuse such a text too.
`compat_normalize.py` lists the line under `rejected` with the code
`DECODE_AMBIGUOUS` and writes no output, and it refuses a `.json` document
whole. `filter_risk.py` stops with the file and line and exits 1, as it does
for a line that is not JSON. `measure_packet_size.py` refuses the measurement
with the file and line. `check_adapter.py` reports the line in its fixture
lint. `validate_adapter_conformance.py`, `validate_encoding_negative.py` (its
fixture and context files), `validate_precision_policy.py` and
`validate_projection.py` print `FAIL DECODE_AMBIGUOUS` with the file and
line and fail the run. The gateway's self-test stops with
`self-test failed: DECODE_AMBIGUOUS` and the name of its shipped example
file if that file repeats a member; in a full checkout the example
validator, which the self-test runs first, refuses the file before that.
Among the development harnesses, `sim/two_node.py` checks every corpus line
and `sim/throughput.py` the lines it reads up to its template event; each
reports a line that repeats a member as `VERDICT: INVALID` with the file
and line and exits 2 before any node starts, and `sim/two_node.py`
counts a received datagram that repeats one as `ambiguous` and does not
read it; `test_workflow_end_to_end.py` stops on a forwarded datagram that
repeats one. Schema files, the gateway's config file and other repository
JSON that is not an event or a fixture are read as before.

### Filter Accepted-Risk Streams

```
python tools/filter_risk.py --input gateway-output.jsonl --preset display
python tools/filter_risk.py --input gateway-output.jsonl --preset fusion --dropped-output dropped.jsonl
python tools/filter_risk.py --input gateway-output.jsonl --preset command --fail-on-drop
python tools/filter_risk.py --list-presets
```

`filter_risk.py` reads JSONL ZMeta events, evaluates existing
`payload.extensions.risk_adjudication` labels and same-stream
`SYSTEM_EVENT/SCHEMA_VIOLATION` diagnostic metrics, then writes passing events
unchanged. It does not rewrite events, change policy decisions, or make risky
data clean.

Presets are convenience defaults:

- `display`: allows data explicitly usable for display/local awareness, including
  quarantined display paths.
- `fusion`: allows clean or warning-labeled data explicitly usable as
  `FUSION_INPUT`.
- `state`: allows clean or warning-labeled data explicitly usable as
  `STATE_UPDATE`.
- `command`: allows only clean data for `COMMAND_BASIS`.
- `autonomy`: allows only clean data for `AUTONOMY_TASKING`.
- `aar`: allows data usable for after-action review, including quarantine/AAR
  paths.
- `audit`: passes clean, accepted-risk, quarantine, and rejected diagnostic
  events for audit review.

Operators can tune behavior with flags such as `--max-risk`, `--require-use`,
`--allow-dimension`, `--deny-dimension`, `--allow-decision`, and
`--deny-decision`.

### Lint Policy Risk Modes

```
python tools/lint_policy_risk_modes.py
```

`lint_policy_risk_modes.py` flags policy settings that use `ignore` for
material timing, lineage, external-promotion, command, trust, or safety risk.
The reference policy only allows `ignore` for the Profile L unresolved-parent
case, where profile thinning may intentionally leave parent events unavailable
on the link.

It also runs the structural checks on the authorization policy: key names and
value types across `producer_authority` and the whole `routing` block, the
blocks themselves, the entries of every event-type list against the vocabulary
derived from `schema/*.schema.json`, and each document's top-level wrapper key
(which `load_policy` would otherwise unwrap into a permissive default). See
`policy/README.md` for what each check catches and what stays legal.

### Validate All Examples

```
python tools/validate_examples.py
python tools/validate_examples.py --strict
```

### Conformance Pack

```
python tools/validate_conformance.py --strict
python tools/validate_conformance.py --kernel-gate
```

The optional flags validate governed support surfaces without changing default
strict validation. Use the full command above before publishing a release.

Every stage the command is asked for runs, in order: the must-pass and
must-fail fixtures, then each sub-check. A failing stage does not stop the
stages after it. When any stage fails, the last line begins
`conformance stages:` and names every stage that ran, each `ok` or
`FAIL (exit N)`, and the command exits with the first failing stage's code. A
stage that raises still ends the run, with its traceback and status 1, before
that line is printed. A passing run ends with `conformance ok pass=N fail=M`,
as before. Between cuts,
`--kernel-gate` on `develop` or on a branch reads `release_manifest` and
`release_package` as failing, for the stale manifest's pins
(`docs/zmeta_change_governance.md`, Branching), and every other stage reads
`ok`. `gateway/tests/test_kernel_gate_runs_every_stage.py` holds the red to
the pins: when the gate is red, it fails unless the failing stages are within
`release_manifest` and `release_package` and every line that begins `FAIL `
is a hash mismatch of a failing one of them. A branch that renames or removes
a manifest-listed file turns that test red until the cut, because the gate
reports the listed file missing. Until 2026-11-14 the command stopped at its
first failing stage, so on such a tree the stages after the manifest pins did
not run.

Additional focused conformance validators:

```
python tools/validate_bad_events.py --must-fail conformance/bad-events/must-fail.jsonl
python tools/validate_adapter_conformance.py --fixtures conformance/adapter-harness/must-pass.jsonl
python tools/validate_cot_golden.py
```

`validate_bad_events.py` proves dishonest or unsafe semantic examples are not
accepted as clean data. `validate_adapter_conformance.py` calls representative
adapter functions and checks their ZMeta outputs for schema/policy validity,
layer separation, UTC-Z timestamps, lineage, promotion evidence, and exact
output values pinned by per-fixture `expected_values` maps (numeric values
compare within a 1e-6 absolute tolerance; a boolean never matches a
non-boolean, so a `true` pin cannot be satisfied by `1`/`1.0` output).
`validate_cot_golden.py` projects every case of
`conformance/cot-golden/golden.jsonl` with the reference CoT projection and
compares the result byte for byte with the golden string or refusal.

### Check An Adapter (One Command)

```
python tools/check_adapter.py --events my-adapter-output.jsonl
python tools/check_adapter.py --fixtures my-fixtures.jsonl
python tools/check_adapter.py --events out.jsonl --fixtures f.jsonl --kernel-gate
```

`check_adapter.py` is an advisory wrapper that runs the tool-based steps of
the `adapters/AUTHORING.md` validation ladder in one command: fixture lint
against `conformance/adapter-harness/fixture.schema.json`, `validate.py
--strict`, `check_compat.py` (target defaulting to the release manifest's
release id), the adapter harness, and optionally the full kernel gate.
Colocated adapter pytest (ladder step 1) still runs separately. The governed
validators it delegates to remain the authority; the built-in fixture lint
and empty-input guard are strictly additive (they can add failures, never
mask one). Each underlying command is printed as it runs, and empty events
or fixture files fail rather than passing vacuously.

### Measure packet sizes

```
python tools/measure_packet_size.py --file examples/zmeta-profile-L-examples.jsonl
python tools/measure_packet_size.py --file examples/zmeta-profile-L-examples.jsonl --event-type STATE_EVENT --event-subtype TRACK_STATE
python tools/measure_packet_size.py --file examples/zmeta-profile-L-examples.jsonl --strip payload.data_ref --strip payload.source_summary --strip payload.heading_deg --strip payload.speed_mps
python tools/measure_packet_size.py --file examples/zmeta-profile-L-examples.jsonl --encodings compact --max-bytes 250 --summary-only
```

### Contract Hash

```
python tools/compute_contract_hash.py
```

The reported policy hash covers the active `policy/` directory. Policy examples
under `configs/policy-variants/` are deployment overlays until copied into the
active policy directory. After adopting a variant, recompute hashes and update
any `require_policy_hash` or `require_contract_hash` gate in the deployment
config. Because the current utility hashes the whole active policy directory,
keep deployment-local notes and draft overlays outside `policy/` unless changing
the deployment hash is intentional.

### Assemble A Deployment Policy Directory

```
python tools/assemble_policy_dir.py --out build/policy-strict-command \
    configs/policy-variants/command-evidence.strict.yaml \
    configs/policy-variants/routing.command-origin.yaml
```

Copies the reference `policy/` directory into a new or empty directory, puts
each variant in place of the reference file whose name is the longest prefix
of the variant's name (or `SOURCE=TARGET.yaml`), runs the same lints as
`lint_policy_risk_modes.py`, and prints the schema, policy, semantics and
contract hashes for the deployment to pin. Pass `--schema` with the
`schema_path` the deployment's gateway loads. It refuses an output directory
that is or lies inside the reference `policy/` directory, a path that is not
a directory, an occupied directory, a variant that matches no reference
policy YAML file at a `.` or `-` boundary, a target that is not one of the
tunable files (command-evidence, lineage, producer-authority, routing,
timing-freshness), and two variants aimed at one file. The policy lints do not
check the variants README's "must not redefine" limits, which is why the
replaceable files are fixed.

### Release Manifest And Package

```
python tools/build_release_manifest.py --output release/zmeta-release-manifest.yaml
python tools/validate_release_manifest.py --manifest release/zmeta-release-manifest.yaml
python tools/build_release_package.py --manifest release/zmeta-release-manifest.yaml --output-dir release/package-v1.1.27 --release-id zmeta-v1.1.27 --release-state formal_release --no-signatures --release-notes release/RELEASE_NOTES_v1.1.27.md
python tools/validate_release_package.py --manifest release/zmeta-release-manifest.yaml --package-dir release/package-v1.1.27
python tools/validate_release_package.py --manifest release/zmeta-release-manifest.yaml --templates-only
```

Release package tooling is no-signature by default. It does not create git
tags, call signing tools, or store keys/secrets in the repository.

### Other Tools

These command-line tools have their own sections in the documents named
here; each entry gives the command and where the full description lives.

- `explain.py --file <events>.jsonl [--profile L|M|H] [--strict]` runs
  `validate.py` and adds the structural advisory hints of
  `tools/validation_guidance.yaml` (`structural_rules`) to whatever failed.
  The hints are advisory; the contract and the schema decide conformance.
- `export_policy_json.py [--check]` writes the governed policy YAML as its
  JSON projection; `--check` verifies the committed projection without
  writing. See `policy/README.md`.
- `gateway_wizard.py [--output gateway-config.json] [--force]` asks for the
  gateway settings interactively and writes a config file. See
  `gateway/README.md`.
- `install_mapping_pack.py --pack <dir-or-zip> [--dest <dir>]
  [--schema-id <id>] [--pack-slug <name>] [--force]` installs a mapping
  pack, by default into `adapters/mapping-packs/`. See
  `adapters/mapping-packs/README.md`.
- `lint_adapter_vocabularies.py [--quiet]` checks that every vocabulary an
  adapter declares as a mirror of a governed schema enum is a subset of that
  enum.
- `release_focus_facts.py [--write-baseline] [--from-manifest <path>]`
  computes the facts about what a release changed and renders the sentence
  the README carries verbatim. See `RELEASE_CHECKLIST.md`.
- `validate_conformance_classes.py --manifest
  conformance/conformance_classes.yaml --claims <claim.yaml>...
  [--verify-contract-hash --release-manifest <manifest>]` validates the
  conformance classes and claims; `--conformance-classes` on
  `validate_conformance.py` runs it as a stage. See `conformance/README.md`.
- `validate_extension_registry.py [--registry spec/extension-registry.yaml]`
  validates the extension registry against both event schemas;
  `--extension-registry` on `validate_conformance.py` runs it as a stage.
- `validate_future_roadmap.py [--roadmap <path>] [--registry <path>]
  [--quiet]` validates the future-branch roadmap and its cross-references
  to the registry. It is one of the kernel gates in `AGENTS.md`.

`compat_normalizer.py` is the library behind `compat_normalize.py`
(Compatibility Normalize, above) and has no command line of its own.

### Deployment simulation

`tools/sim/` holds harnesses that stand up real gateway nodes and push real
traffic through them: `two_node.py` for the wire path, `throughput.py` for
capacity, and `footprint.py` for the CPU time and memory a gateway costs the
node it runs on. They answer questions the validators here cannot, because a schema
check cannot tell you that a containerized node is delivering its output to a
loopback nothing can read. See `tools/sim/README.md` for how to run them and
for the rule that keeps them separable. The harnesses are repository
tooling and are not included in the release bundles; run them from a
repository clone.

Everything else on this page defines or enforces the standard. The simulation
harnesses do not, and nothing governed may depend on them. That separation is
asserted by `gateway/tests/test_sim_boundary.py`, so the harnesses stay
extractable into their own repository if they outgrow this one.
