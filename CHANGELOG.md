# Changelog

## [Unreleased]

- 2026-11-30 — **The professional overview draws the adapter authoring path
  as one compact figure** (Docs/advisory). `docs/img/g6-adapter-path.svg`
  replaces the overview's Mermaid flowchart of the `adapters/AUTHORING.md`
  path, which GitHub rendered as one narrow column about 1,570 pixels tall:
  four preparation steps, the build, and the five-rung validation ladder
  climbed from rung 1 to done, with `tools/check_adapter.py` across rungs 2
  to 4, `PRODUCER_NOT_ALLOWED`, and the loop from a failed rung back to the
  build. `docs/diagrams/generate_figures.py` checks the guide's headings,
  ladder lines, the statements the figure repeats, and the ladder tools each
  time it draws g6, and does not draw it if any of them has moved.
- 2026-11-30 — **The professional overview shows each event family next to
  the source it came from, every family at every profile, the adapter
  creation path, and how to run and size ZMeta at the edge, with five
  measured figures and a footprint harness** (Docs/advisory, plus a
  non-governed operational harness under `tools/sim/`).
  `docs/zmeta_professional_overview.md` gains a contents table, the v1.0
  and v1.1.0 subtype vocabulary, and new sections: raw versus ZMeta (a
  KrakenSDR CSV row, an AIS-catcher message, a detector's JSON, the track
  projector's fusion and state, a command and its MissionIntent, MAVLink
  link and clock status, each with its bytes per encoding); one track state
  at Profiles H, M and L; every family at every profile; what fits a link;
  building an adapter (the `adapters/AUTHORING.md` path and validation
  ladder, run against the worked example); running ZMeta at the edge
  (install, a gateway, a sensor bridge, a listener, the sizing tools,
  containers, and the dispatching schema a node needs for the v1.1.0 events
  of the AIS, ADS-B and projector adapters, which the default v1.0 lane
  refuses); the edge footprint (CPU and memory measured at steady state over
  480-second runs, past the gateway's 300-second dedupe window and its
  65,536-entry lineage index, with disk, storage and the minimum device);
  and transport, security and versioning at the edge. The envelope example
  no longer carries `confidence` on an observation (contract 7.1). The profile
  and encoding sections now precede the adapter sections, and the egress
  table adds the TAK Protocol Version 1 and ASTERIX CAT062 adapters, marked
  as on `develop` and not yet released. `docs/diagrams/generate_figures.py`
  adds figures g1 to g5: g1 runs the reference adapters on made-up inputs
  (`docs/diagrams/raw_inputs.json`) and schema-checks every event before
  measuring it; g2's three profile pairs pass
  `tools/validate_projection.py` and `tools/validate_precision_policy.py`
  each time it is drawn, or it is not drawn; g5 reads the measured runs
  recorded in `docs/diagrams/edge_footprint.json`. The pinned egress labels
  gain `asterix` and `tak_protocol`, so `e1-adapt-once.svg` and
  `f1-thin-waist.svg` regenerate again (13 ingress adapters, 7 egress), and
  `e4-proof-surface.svg` is regenerated to the current fixture counts.
  `tools/sim/footprint.py` measures one gateway's CPU per event and memory
  on the node it runs on, on Linux and Windows, sampling through the run and
  reporting the steady state of a run longer than 330 seconds. Every identifier, position
  and time in the examples is made up. No schema, policy, contract,
  conformance or manifest-listed file changes.

- 2026-11-26 — **The Kraken CSV path and the moth adapter refuse an
  unusable time instead of dating the event near 1970 or at the adapter's
  clock** (Runtime/reference adapter behaviour; the documentation audit's
  booked fail-closed items, kept by an Opus refutation and decided by
  `adapters/AUTHORING.md` "Fail closed" and its epoch floor, and contract
  5.1). Kraken ingress 1.4.1: `translate_csv_row` refuses an `epoch_sec`
  before 2000-01-01, and one the platform cannot convert, which raised
  before and ended `translate_http_body` for the whole body. Moth ingress
  1.4.0: `translate_json_replay` refuses a missing, null, boolean,
  non-numeric, non-finite, pre-2000 or unconvertible `timestamp_ms`, as the
  Kraken JSON path does, where it stamped the adapter's clock for a missing
  one; the serial, TUNNEL and custom MAVLink paths refuse such a value when
  the caller supplies it (a supplied `0` was read as absent). A live reading
  with no supplied time keeps the adapter's clock under the degraded
  `UNKNOWN`/`UNSYNCED` fallback, pending the maintainer's ruling. The
  SAPIENT ingress README's refusal row for a non-finite claim says the raw
  entry stays in the observation's `native_classification` when an
  observation is emitted. The SignalHunter adapter, whose input carries no
  time, is unchanged: refusing would stop it emitting, which needs his
  ruling.

- 2026-11-26 — **The Kraken JSON path refuses an unusable `timestamp_ms`,
  and the bladeRF `validate()` checks an event against its own schema
  branch** (Runtime/reference adapter behaviour; the week's documentation
  audit, questions Q-N-e and Q-N-d, each kept by an Opus refutation and
  decided by the documents). Kraken ingress 1.4.0: `translate_json`
  returns `None` when `timestamp_ms` is missing, null, a boolean, not a
  number (a numeric string included), non-finite, or below 2000-01-01.
  Before, a missing value was stamped with the adapter's clock, so a
  record's own timing claim rode on a time it never described, a null or
  non-finite value raised, and a boolean, zero, negative or
  seconds-scale value dated the event near 1970. `event.ts` is the
  observation time (contract 5.1); `adapters/AUTHORING.md` requires failing
  closed and an epoch floor on every time channel. bladeRF ingress:
  `validate()` loaded only the v1.0 schema and failed the adapter's own
  1.1.0 output on the declared 2-D geo branch; it now chooses the schema by
  `zmeta_version` and fails an unsupported version, as the SAPIENT
  adapter's does. No emitted bladeRF event changes.

- 2026-11-26 — **The handoff's current state names develop at 56847a8 and
  the merges of 2026-11-24 to 2026-11-26** (`docs/zmeta_refinement_handoff.md`;
  Docs/advisory). The CURRENT STATE heading read "2026-10-27: v1.1.27 CUT
  FROM DEVELOP" while 60 first-parent merges stood on `develop`. It now
  names 2026-11-26 and the 60 merges, and a new opening paragraph gives
  develop's tip, its distance from `origin/develop`, the gate's red, and
  that the v1.1.28 cut and every push are the maintainer's. Paragraphs are
  added for the merges that had none: the cbor2 decoder naming, the
  guidance citations moved for five entries, doctrine cycle F12, the AIS
  fixtures' made-up values, the compact mapping's STATE size tips, the four
  documentation-audit merges of 2026-11-25, the AIS adapter's drop of an
  undated name, call sign and ship type, and the audit's SAPIENT and
  leftovers units of 2026-11-26. Lines now false are brought up to date:
  items M5 and M2 of the AIS static ruling, the `pr/8-review` branch, and
  the closing paragraph's next steps, which keep the cut after the two
  remaining field legs and say what the records hold of the three legs of
  2026-11-10. The paragraph that
  records the v1.1.27 cut stands as written; its count of sixteen
  first-parent merges since v1.1.26 is right
  (`git rev-list --first-parent --merges --count v1.1.26..v1.1.27`). No
  validator, schema, policy, runtime or manifest-listed file changes.

- 2026-11-26 — **The ingress template's pack loader finds a pack through
  its `pack.json`, and three small documentation corrections** (Runtime
  in a teaching template, with a new test; Docs/advisory otherwise; the
  week's documentation audit, items B4-05, B4-06, N-f and question
  Q-B4-05 option (a)). `load_mapping_pack(schema_id)` in
  `adapters/ingress/template/adapter_template.py` built
  `mapping-packs/<schema_id>.yaml`, a path that never exists, and returned
  `None` for every shipped pack; it now finds the pack whose `pack.json`
  declares the `schema_id` and returns its `mapping.yaml`, or `None`. The
  template's `validate()` docstring says it returns `pass` or `fail`, as
  it does, and the template README names `emit_schema_violation()` and the
  loader. The bladeRF mapping pack's "How to use" steps run 1 to 4 without
  a paragraph between steps 3 and 4. The MAVLink mission-intent egress
  README says an altitude field inside a `risk_adjudication` record copied
  under `allow_flagged=True` also raises `ValueError`.

- 2026-11-26 — **The SAPIENT ingress and mapping-pack documents
  corrected against the adapter, and the pack's expected events
  regenerated** (Docs/advisory with test data and one new test; the
  week's documentation audit, findings kept by two Opus refutations; no
  behaviour changes). Ingress README: the vendor block is on every event
  except a `SCHEMA_VIOLATION` with no echoed `packet`, and a table gives
  each event's keys, adding `location_errors`, `colour`, the status, alert
  and task-ack keys and `packet`; a detection report's raw blocks ride on
  the observation only, so with no observation they reach no event; a
  promotion is also refused without a non-empty `object_id`. Pack README:
  a detection from an unregistered node is refused whole; native lists are
  renamed with a `native_` prefix and carried only on an emitted
  observation; inference without an observation needs caller `based_on`;
  the geo matrix adds `COORDS_MISSING` and `RANGE_INVALID`. `enums.yaml`:
  `SYSTEM_UNSPECIFIED` maps to `UNKNOWN`, `NODE_TYPE_PASSIVE_RF` gives no
  observation without a resolvable signal block. `mapping.yaml`: node
  role, timing quality and lineage per event family, the bandwidth
  sentinel, the inference parent fallback, the inference, platform, status
  and alert vendor keys. `tests/expected.json` is the adapter's output on
  `tests/input.json` (`native_confidence`, `GATEWAY` on the inference,
  `timing_quality` pinned), and a colocated test compares the two and runs
  the pinned events through the gateway's checks.
- 2026-11-25 — **The AIS ingress adapter drops a merged name, call sign or
  ship type that comes with no receipt time** (`adapters/ingress/ais/`;
  Class C, adapter runtime behaviour; adapter version 1.3.0). **For the
  cut: a shipped behaviour and a pinned test change.** Until now a
  position report with no `static_rxtime` carried a name, call sign and
  ship type as they came, with nothing on the event dating them. On types
  1, 2, 3, 18 and 27, and on a record with no message type, none of the
  three is the report's own, so each was a merged claim of unknown age.
  The adapter now drops them there. A message 19 carries its name and
  ship type of its own, so those two still ride on it with no receipt
  time, and a call sign does not. With a usable `static_rxtime` all three
  ride as before, with `ais_static_rx_ts`; with an unusable one nothing
  static rides, as before. On the output, a name, call sign or ship type
  without `ais_static_rx_ts` is therefore a message 19's own field. The
  fail-safe direction: the adapter drops a claim it cannot date and never
  invents an age. Item M5 of the AIS static ruling of 2026-11-18 as
  adopted on 2026-11-24, built on the maintainer's answer of 2026-11-25.
  The tests that pinned the old behaviour (the full payload of a
  positionless type 1 message, the padding and ship type cases, the
  absent receipt time) now pin the new one, with a control beside each
  drop; the conformance vectors are unchanged, since the AIS harness
  vector carries a usable `static_rxtime`.

- 2026-11-25 — **Six more adapter READMEs corrected against their code**
  (Docs/advisory; the week's documentation audit, step 6, batch B4,
  findings kept by an Opus refutation at efe9b34; no behaviour changes).
  bladeRF ingress: the geo section states the rule the code applies
  (`sensor_alt_hae_m` gives 3-D geo, `sensor_alt_m` alone the declared 2-D
  form at 1.1.0 with `features.native_sensor_alt_m`, neither or null
  island no geo), and names the `sensor_hw`, `source` and `source_topic`
  features and `quality.calibration_state`. EO-CV ingress: the usage
  example imports the module by its hyphenated path, which the old import
  could not, and passes a UUIDv7 parent, without which `translate`
  returns `None`; the README now says so. KLV ingress: the template
  signature shows its keyword-only arguments and `based_on`. Example
  vendor: the status line reads "worked exercise", as the adapter index
  does. MAVLink egress: the guards table names a `target_geo` without
  `lat` or `lon`. MAVLink ingress: the sentence that ended "with the
  following fields:" points to the function's docstring list. Kraken
  ingress: a missing `bearing_deg` is refused, and JSON
  `bearing_confidence` lands in `quality.bearing_confidence`.

- 2026-11-25 — **Five adapter READMEs and two code comments corrected
  against their code** (Docs/advisory; the week's documentation audit,
  step 6, findings kept by an Opus refutation at efe9b34; no behaviour
  changes). CoT egress: under `cds` the `how` token must match the
  stricter `[a-z]-[a-z](?:-[a-z]+)*`, so `M-G`, `m`, `m-1` and `m-gps` are
  refused there, which the README now says; the source summary is joined
  with `; `. TAK Protocol egress: the README says the markup scan reads raw
  text, so a CDATA section holding `<!--`, `<!DOCTYPE` or `<?` is refused,
  and that a second `point` or `detail` is refused; the module's comment
  no longer says CDATA passes, and its docstring names one `point` and one
  `detail`. MAVLink ingress: the contract 6.2 sentence is quoted as the
  contract writes it ("are not permitted"); `payload.quality` lists the
  velocity, battery and mode values `translate_platform_state()` copies
  into it; only the decoded-dict path passes a carried TIME_STATUS
  verdict; a doubled word goes. AIS ingress: the course bound reads
  "up to but not including 360 degrees", as the check `0.0 <= cog < 360.0`
  does, in the README and the module comment, and the track-projection
  consequence names its pytest command. ADS-B ingress: the power-reference
  gap is stated for v1.0, since the 1.1.0 branch carries
  `features.power_reference`.

- 2026-11-25 — **The quickstart's Docker steps say where the container
  forwards and repeat the service's install** (Docs/advisory; the week's
  documentation audit, findings A-02, A-03, N-1 and N-2 after their
  refutation). `gateway/docker-compose.yml` installs the requirements only
  inside its service `command`, so the quickstart's
  `docker compose run --rm gateway python /app/gateway/src/gateway.py
  --profile L` replaced the install and ran on an image without `jsonschema`
  or `pyyaml`, published no port, and named no directory. The profile block
  now sits under "Switch profiles", where it was before v1.0.2, and gives
  one command from `gateway/` that repeats the install and publishes UDP
  5555 with `--service-ports`. The quickstart and `gateway/README.md` now
  say that this Compose file forwards to `127.0.0.1:5556` inside the
  container, its own loopback, so a receiver on the host receives nothing,
  and point to the direct run or to `deploy/gateway/docker-compose.yml`,
  which forwards to `host.docker.internal`. The quickstart's policy list
  points to `policy/README.md` for every policy file. The Compose file
  itself is unchanged; no container was run for this change.

- 2026-11-25 — **Three entry documents corrected against the tools and
  the tags** (Docs/advisory; the week's documentation audit, findings
  A-01, A-04 and A-05 after their refutation). `RELEASE_CHECKLIST.md`
  counts the checksums-only releases v1.1.5 through v1.1.22 as eighteen,
  which is what `git tag` and the eighteen release-notes files give for
  that inclusive range; it said sixteen. `CONTRIBUTING.md` no longer says
  `tools/check_adapter.py` runs the whole ladder and the kernel gate: the
  tool needs `--events` or `--fixtures`, runs the kernel gate only with
  `--kernel-gate`, and leaves the colocated pytest to the author, as the
  tool's docstring and `tools/README.md` say. `tools/README.md` gains an
  "Other Tools" section naming the nine command-line tools it did not
  mention (`explain.py`, `export_policy_json.py`, `gateway_wizard.py`,
  `install_mapping_pack.py`, `lint_adapter_vocabularies.py`,
  `release_focus_facts.py`, `validate_conformance_classes.py`,
  `validate_extension_registry.py`, `validate_future_roadmap.py`), with
  their flags as their argparse declares them and where each is described,
  and says `compat_normalizer.py` is a library. `CONTRIBUTING.md` is
  manifest-listed (process_governance), so its pin, already stale on
  `develop`, stays stale until the next cut. No validator, schema, policy
  or runtime behaviour changes.

- 2026-11-25 — **The compact mapping's Profile L size tips no longer list
  `payload.data_ref` or `payload.data_refs` as STATE_EVENT fields to drop**
  (`spec/compact-binary-mapping.md`; Docs/advisory, no validation
  change). The "Size Optimization Tips (Profile L)" list and the
  STATE_EVENT/TRACK_STATE row of the payload budget table named both
  fields among optional STATE payload fields a producer can omit. Contract
  7.7 prohibits them in a STATE payload, and both schemas and the catalog
  refuse them there, so the text described a field a conforming STATE
  never carries. Both places drop the fields, and a sentence after the list
  says why: section 7.7 prohibits raw artifact references in state
  payloads, and a STATE reaches its evidence through `lineage.based_on`.
  Item M5 of the lane's rc.30 STATE image-hash ruling of 2026-11-24, built
  on the maintainer's answer of 2026-11-25. The file is under `spec/`, so
  the next cut names it.
- 2026-11-25 — **The ASTERIX CAT062 egress leaves I062/500 out for an
  ellipse large against its distance from the Earth's axis**
  (`adapters/egress/asterix/`; Class C, adapter runtime behaviour). The
  near-pole rule booked on 2026-11-18, as ruled on 2026-11-24 and adopted
  after its refutation on 2026-11-25. With A the larger semi-axis, B the
  smaller, φ the latitude and N the prime vertical radius,
  `_accuracy_counts` returns no item when A > 0 and
  `8.0 * A * abs(sin φ) >= (B / A) * N * cos φ`, that is when
  A² · tan|φ| ≥ N · B / 8, whatever the orientation, after the checks it
  already made (the pole test included). There the converted north and
  east deviations and the spread of the positions' latitude and longitude
  can part by more than 1 percent under the adapter's reading of a
  `1_SIGMA` ellipse as a normal error in the tangent plane, which the
  README now names as the adapter's reading and not a rule of the
  contract. Outside the region the record is unchanged. Records of some
  events change by one item fewer: an ellipse that reaches toward a pole
  (a 30 m by 10 m ellipse within 720 m of it), an ellipse long against
  the distance to the axis (5 km by 50 m from 57.97 degrees north or
  south, at any orientation), an ellipse with one zero semi-axis
  at any latitude, and a very large ellipse at middle latitudes (a
  1,000 km circle at 45 degrees); such a record is the record of the same
  event with no ellipse. The zero ellipse off a pole still writes (0, 0).
  The README's Accuracy paragraph, its items table, its loss register row
  and its libasterix sentence, and the module's loss note and docstrings,
  say so; the README's statement that neither component is below the
  source's converted deviation now carries a tolerance of 1 percent under
  that reading, measured on 2026-11-25. No refusal reason, schema, policy,
  contract, conformance or manifest-listed file changes, and
  `ADAPTER_VERSION` stays 1.0.0.
- 2026-11-24 — **The AIS ingress adapter carries merged static and voyage
  data with its receipt time** (`adapters/ingress/ais/`, adapter 1.2.0;
  `conformance/adapter-harness/must-pass.jsonl`). Item M1 of the AIS
  static ruling of 2026-11-18, as adopted with corrections on 2026-11-24.
  A merging step that places message 5 or message 24 fields into a later
  position report of the same MMSI now gets them carried as `ais_imo`
  (seven digits only), `ais_to_bow_m`, `ais_to_stern_m`, `ais_to_port_m`
  and `ais_to_starboard_m` (all four or none: none when all four are 0,
  when bow and port are both 0, or when bow plus stern or port plus
  starboard is 0), `ais_draught_m` (metres, above 0 and at most 25.5),
  `ais_destination`, and the ETA as two pairs, `ais_eta_utc_month` with
  `ais_eta_utc_day` and `ais_eta_utc_hour` with `ais_eta_utc_minute`. The
  input keys are AIS-catcher's JSON names, and one adapter-defined key,
  `static_rxtime`, carries the static message's own `rxtime`; the event
  carries it as `ais_static_rx_ts` in UTC with a trailing `Z` whenever a
  static field rides with it. These fields ride only with a usable
  `static_rxtime`: AIS-catcher's `rxtime` shape, a calendar moment, no
  later than the report's own `rxtime`, on a report dated by its own
  `rxtime`. A `static_rxtime` that is present and unusable drops every
  merged field, the name, call sign and ship type included, and the report
  is still translated. With no `static_rxtime`, the name, call sign and
  ship type ride as before; that behaviour is the maintainer's to change.
  The ship type is now bounded to its eight-bit field, 1 to 255, on every
  report. The README lists the input keys, each field's rule, the merging
  step's own rules, and the four top values a consumer reads as lower
  bounds (511, 63, 25.5 and the speed field's 102.2). A new colocated test
  file holds one refusing input per omission rule, with made-up values.
  The AIS harness pair pins the keys and `payload.features.ais_static_rx_ts`
  under `utc_z_paths`, and its absence on a report with no merge. The
  harness file is listed in the release manifest, so its pin, the
  `adapter_conformance` group's and the package aggregate's read stale
  until the next cut. No schema, policy, contract, registry or conformance
  vector change.
- 2026-11-24 — **AIS fixtures carry a made-up vessel name and call sign**
  (`adapters/ingress/ais/test_ais_ingress.py`,
  `adapters/egress/sapient/test_sapient_egress.py`,
  `conformance/must-pass.jsonl`, `conformance/must-fail.jsonl`, Governed
  baseline fixtures and Runtime/reference tests). The AIS ingress fixture,
  the SAPIENT egress test that reuses it, and four AIS conformance vectors
  carried a vessel name and call sign that appear to belong to a real
  vessel, against the rule that tests use made-up values. They now read
  `ZMETA SHIP` and `Q0XX` (no country is allocated a Q prefix), with the
  same lengths and padding, in 16 places. Each test and vector checks
  exactly what it checked before. The conformance vectors are listed in
  the release manifest, so their pins, the `core_conformance` group's and
  the package aggregate's read stale until the next cut, as on any
  unreleased change to a listed file. Found by the refutation of
  2026-11-24 of the AIS static ruling (N5).
- 2026-11-24 — **Doctrine cycle F12, and two validation commands that
  checked L-authored events at H** (`docs/zmeta_doctrine_review_log.md`,
  `README.md`, `tools/README.md`, Docs/advisory). Cycle F12 records three
  OPEN tensions from two rulings of 2026-11-18 and their refutations of
  2026-11-24: no text says which profile a receiving consumer validates
  against (F12-01, also an occurrence of R1-11-14); the `profile` stamp
  selects a more tolerant rule set at L and nothing authenticates it
  (F12-02); and a static claim heard earlier rides on an observation
  (F12-03, beside F4-02). The cycle sits before the log's Archive, so no
  line cited elsewhere moves. `tools/README.md` validated the L-authored
  command examples at `--profile H`, the TV-10 defect of the v1.1.20
  pre-cut panel that `README.md`'s command list already fixed; it now
  reads `--profile L`. `README.md`'s quickstart says to validate one's
  own events at the profile they declare. No code, rule, schema, policy,
  contract, conformance or manifest-listed file changes.
- 2026-11-24 — **Five more guidance entries cite the gateway code they
  describe** (`tools/validation_guidance.yaml`,
  `gateway/tests/test_validation_guidance.py`, Docs/advisory). The
  `EVENT_TYPE_NOT_ALLOWED_FOR_PROFILE`, `INVALID_GEO_FIELD`,
  `SCHEMA_INVALID`, `SCHEMA_VIOLATION_INVALID_REASON_CODE` and
  `TIMING_STATUS_UNSYNCED` entries cited `gateway/src/gateway.py` lines
  that held other code, the drift the handoff recorded on 2026-11-18. Their
  15 gateway references now name the text the guidance file's first
  version (b1dcb26) cited: 11 by a match of the whole cited block, which
  stands once in the file, and 4 by a reading where the block has grown
  (the decode refusal, the schema refusal, the timing-loss degradation and
  its record). The two named rows that pinned the drifted text of
  `SCHEMA_INVALID` read the moved lines, and ten rows are added, one for
  each moved reference whose first line stands once in the file. With
  develop's citations the twelve rows fail; with the moved ones the file's
  43 tests pass. No code, rule, schema, policy, contract, conformance or
  manifest-listed file changes.
- 2026-11-24 — **The gateway names the decoder when cbor2 refuses a
  datagram itself, and the cbor2 bound is raised to below 7**
  (`zmeta_decode_guard.py`, `gateway/src/gateway.py`,
  `gateway/tests/test_non_finite_value_scoped.py`,
  `gateway/requirements.txt`, Reference implementation). The cbor2
  backend interprets several CBOR tags itself (datetimes, bignums,
  rationals, and from 6.2.0 decimal fractions and bigfloats) and raises
  its own message when the tagged content is malformed, before the
  gateway's wire value-model scan can name a place. The refusal stood,
  but its text named neither place nor cause. The three `cbor2.loads`
  calls on the gateway's decode paths now go through
  `cbor2_loads_naming_refusal`, which turns cbor2's own decode error into
  a ValueError naming the cbor2 backend, the governing clause of
  `spec/compact-binary-mapping.md` and cbor2's message, with the original
  error chained. The datagram is still refused as `SCHEMA_INVALID`; it is
  not `DECODE_AMBIGUOUS`. The gap predates 6.2.0: under 6.1.2 a malformed
  datetime or bignum tag already raised cbor2's bare message. A new
  subtest set refuses tags 0, 2, 4 and 5 malformed and requires the place
  or the decoder to be named; three unit tests pin the wrapper. Measured
  on 2026-11-24 in throwaway environments: the touched test files pass
  under cbor2 6.1.2, 6.2.0 and 6.3.0; with the wrapper's catch disabled
  they fail 4 tests under 6.1.2 and 7 under 6.3.0. The requirement reads
  `cbor2>=6.1.2,<7`. `gateway/src/gateway.py` stays at 3723 lines (the
  calls and the import changed in place), so no guidance citation moves.
  No rule, refusal condition, schema, policy, contract or conformance
  file changes, and no changed file is listed in the release manifest:
  the kernel gate's 114 FAIL lines are identical to develop's.

- 2026-11-18 — **The ASTERIX CAT062 egress's README gives the reason no
  accuracy is written at a pole, and qualifies its accuracy statement near
  a pole** (`adapters/egress/asterix/README.md`,
  `adapters/egress/asterix/zmeta_to_asterix_cat062.py`, Class C, text
  only). The pole question booked from the review of 2026-11-14 is settled
  by keeping omission: at a latitude of exactly 90 degrees north or south
  I062/500 is still not written. The README now says why: at a pole every
  displacement lowers the latitude, so the latitude spread of an ellipse's
  positions does not depend on its orientation and is not the north
  marginal, and the positions of an ellipse with extent lie on many
  meridians. The README's sentence that neither axis's deviation is stated
  smaller than the source's, and the same clause of
  `ASTERIX_EGRESS_LOSS_NOTES["geo_uncertainty"]`, now hold away from the
  poles: within a few times the ellipse's semi-major axis of a pole the
  linear conversion can state the latitude deviation smaller than the
  ellipse's spread, and the longitude deviation as zero for an ellipse
  along the meridian through the pole. The loss register row names both.
  A rule for positions near a pole is booked as its own change. No code,
  behaviour, record, refusal reason, schema, policy, contract, conformance
  or manifest-listed file changes, and `ADAPTER_VERSION` stays 1.0.0.

- 2026-11-18 — **The ASTERIX CAT062 egress refuses a `timing_quality`
  without one of its four fields, or with a poisoned error bound**
  (`adapters/egress/asterix/zmeta_to_asterix_cat062.py`,
  `adapters/egress/asterix/README.md`,
  `adapters/egress/asterix/test_asterix_cat062_egress.py`, Class C). A
  `payload.timing_quality` mapping that lacks any of `time_source`,
  `sync_state`, `est_error_ms` and `last_sync_ts` is now refused as
  `CAT062_TIMING_MALFORMED`, whatever is declared and whatever the allowance
  says. The four names are the reference policy's `required_fields` and
  each event schema's `timing_quality.required`; the reference gateway takes
  a per-event path as timing quality only when its dict holds all four as
  keys. A block whose `est_error_ms` is not a finite number of zero or more
  is refused the same way, by the test of `adapters/ingress/time_utils.py`,
  since the reference ingress passes such a bound through untouched for an
  adapter's refusal gate to reject (`adapters/AUTHORING.md`, rule 5). Before
  this change such a block exported on its `sync_state`: a block stating
  `LOCKED` without its other fields exported with the allowance false, and
  an incomplete block stating `HOLDOVER` or `UNSYNCED` exported under the
  allowance. The rows of the timing gate that read "a mapping" with a
  `sync_state` now mean a mapping that holds the four fields with a bound
  that is not poisoned. No value of `time_source` or `last_sync_ts` is read,
  and no threshold applies to `est_error_ms`. No refusal reason is added,
  and `ADAPTER_VERSION` stays 1.0.0, since the adapter is in no release.
  The README's scratch-run counts are measured again on the changed module
  and do not change. No schema, policy, contract, conformance or
  manifest-listed file changes.

- 2026-11-18 — **The gateway's requirements bound cbor2 to the releases
  its tests pass on** (`gateway/requirements.txt`, Reference
  implementation dependency). The file named `cbor2` with no version, so
  each install took the newest release. cbor2 6.2.0 and later decode a
  tag-5 bigfloat whose mantissa is not an integer themselves and raise
  their own message ("error decoding bigfloat: mantissa must be an
  integer"), before the gateway's value-model scan runs. The datagram is
  still refused as `SCHEMA_INVALID`, but the refusal no longer names the
  place or the cause, which the subtest `tag5_decimal_nan` of
  `gateway/tests/test_non_finite_value_scoped.py` requires. The develop CI
  run of 2026-11-18 installed cbor2 6.3.0 and failed that subtest; the
  workstation's 6.1.2 passed it. The line now reads `cbor2>=6.1.2,<6.2`.
  Measured on 2026-11-18: the test file passes under 6.1.2 and 6.1.5 and
  fails that one subtest under 6.2.0, 6.2.1 and 6.3.0. The bound is
  raised after a separate change makes the refusal name the place under
  the newer releases. Installs that bundle `zmeta_cbor` are unaffected,
  since the gateway prefers it. No code, rule, schema, policy, contract,
  conformance or manifest-listed file changes.

- 2026-11-18 — **Three guidance entries cite the gateway code they
  describe** (`tools/validation_guidance.yaml`,
  `gateway/tests/test_validation_guidance.py`, Docs/advisory). The
  `PROFILE_MISMATCH`, `ENCODING_UNSUPPORTED` and
  `COMMAND_EVIDENCE_UNRESOLVED` entries cited `gateway/src/gateway.py`
  lines that held other code: the command-line flags, the end of
  `process_message`, a metrics setting, a comment. Their references had
  drifted before v1.1.26, and later re-anchorings kept them on that text.
  Each of their 15 references now names the text the guidance file's first
  version cited: the two `validate_profile` calls, the egress profile stamp
  and the egress check, the `--no-stamp-profile` switch, the receive loop's
  profile argument, `_encode_message`, `_encode_outgoing_or_diagnostic`,
  the wire-safe details, the receive loop's `ENCODING_UNSUPPORTED` drop,
  and the call that records an event in the timing state. Two named test
  rows that pinned the drifted text now read the moved lines. The same
  drift stands in ten more references of five entries, recorded in the
  handoff. No code, rule, schema, policy, contract, conformance or
  manifest-listed file changes.

- 2026-11-18 — **The MAVLink ingress's older heading passages and the JREAP
  template's MAVLink citation match the code**
  (`adapters/ingress/mavlink/mavlink_to_zmeta_template.py`,
  `adapters/ingress/mavlink/README.md`,
  `adapters/ingress/jreap/jreap_track_to_zmeta_template.py`, Docs/advisory).
  Three passages written before MAVLink ingress 1.3.0 said an out-of-range
  heading is dropped from "both destinations", the canonical
  `payload.heading_deg` and a quality key. Since 1.3.0 a known `hdg` never
  reaches `payload.heading_deg`, so the README's sentinel paragraph, the
  `heading_deg` docstring entry and the comment above the heading guard now
  say that `hdg` can reach only the two unbounded quality keys, which is why
  the guard is needed. The JREAP template's comment cited the MAVLink
  template's altitude-datum passage at lines 438-446; that text now stands at
  lines 492-500, and the comment cites those. Comments and README text only:
  no code, behaviour, test, schema, policy, contract, conformance or
  manifest-listed file changes, and `ADAPTER_VERSION` stays 1.3.1.

- 2026-11-17 — **The ASTERIX CAT062 egress's timing allowance is split into
  two declarations in its configuration**
  (`adapters/egress/asterix/zmeta_to_asterix_cat062.py`,
  `adapters/egress/asterix/README.md`,
  `adapters/egress/asterix/test_asterix_cat062_egress.py`, Class C). On the
  maintainer's selection of 2026-11-16, which keeps the allowance and splits
  it as ZMeta booked it from the seeded review of 2026-11-14. The keyword
  argument `allow_degraded_timing` is removed, and a call that passes it
  raises `TypeError`. The configuration gains two declarations beside SAC
  and SIC: `sync_state_when_absent`, optional and exactly `LOCKED`,
  `HOLDOVER` or `UNSYNCED`, the sync state the deployment states for events
  that carry no timing quality; and `allow_holdover_or_unsynced`, a required
  boolean, the allowance renamed and narrowed to a stated `HOLDOVER` or
  `UNSYNCED`, whether the event or the declaration states it. An event with
  no timing quality and nothing declared is now refused as
  `CAT062_TIMING_ABSENT` whatever the allowance says; under the keyword the
  allowance exported it. The statement never applies to an event that states
  its own timing quality. The adapter reads only `payload.timing_quality`, so
  an event with no `payload.timing_quality` whose timing quality sits at
  `payload.quality.timing_quality` or in `payload.quality`, the other
  per-event paths the reference policy reads, is refused as absent whatever
  is declared. A malformed `timing_quality`
  stays refused whatever is declared, and neither declaration opens the risk
  gate. A configuration without `allow_holdover_or_unsynced`, the README's
  earlier example among them, is now refused at startup. No refusal reason is
  added, and `ADAPTER_VERSION` stays 1.0.0, since the adapter is in no
  release. The README's scratch-run counts are measured again through the
  declarations. No schema, policy, contract, conformance or manifest-listed
  file changes.

- 2026-11-17 — **The MAVLink ingress keeps a heading under an asserted
  frame in a key that names the frame**
  (`adapters/ingress/mavlink/mavlink_to_zmeta_template.py`,
  `adapters/ingress/mavlink/README.md`,
  `adapters/ingress/mavlink/test_mavlink_ingress.py`,
  `tools/validation_guidance.yaml`, Class C). On the maintainer's
  selection of 2026-11-16 (pre-cut finding N6). When the caller asserts
  `heading_frame="TRUE_NORTH"`, `translate_platform_state()` writes the
  retained `hdg` as `payload.quality.mavlink_hdg_true_north_deg`, with
  `quality.mavlink_hdg_frame: "TRUE_NORTH"` and, when given,
  `quality.mavlink_hdg_source` beside it.
  `quality.mavlink_hdg_frame_unknown_deg` is written only when no frame is
  asserted; until this change it was also written under an asserted frame,
  where its name contradicted the frame key beside it. The value is the
  same body angle under either key, and neither key becomes
  `payload.heading_deg`. No release carried the old pairing: adapter
  version 1.3.0, which wrote it on develop from 2026-11-02, was never
  released. `ADAPTER_VERSION` moves to 1.3.1, and from 1.3.1 an asserted
  frame writes the new key, so the lineage transform tells events
  develop's 1.3.0 made with an asserted frame from later ones. The README
  example now sets the `loop_status` the template requires and returns the
  event its comment describes; as printed before, it returned `None`. A
  new test runs the example as printed. Two line citations in
  `tools/validation_guidance.yaml` move with the lines added above them.
  The adapter harness fixture, which asserts no frame, is unchanged. No
  schema, policy, contract or manifest-listed file changes.

- 2026-11-17 — **Records after the messages-only rewrite of the unpushed
  history** (`docs/zmeta_refinement_handoff.md`,
  `docs/zmeta_refinement_worklog.md`,
  `gateway/tests/test_auto_lane_ambiguity.py`, `CHANGELOG.md`). The
  rewrite kept every tree and renamed 43 commits. The six tracked
  citations of a renamed commit keep the old id and gain the new one. The
  handoff says that pre-cut findings N5, N6 and N8 were decided on
  2026-11-16 and that N8 is done. No code, rule, schema, policy or
  manifest-listed file changes.

- 2026-11-17 — **The `ZMETA-COT-PROJECTION` conformance class's version
  scope names both branches** (`conformance/conformance_classes.yaml`,
  `gateway/tests/test_cot_projection_class_scope.py`, Class B). On the
  maintainer's selection of 2026-11-16: no CoT projection claimant
  implements ZMeta 1.0 only. The class's `version_scope` changes from
  `["1.0"]` to `["1.0", "1.1.0-experimental"]`, so it states what its
  required evidence covers: two cases of `conformance/cot-golden/golden.jsonl`
  and three of `conformance/adapter-harness/must-pass.jsonl` are 1.1.0
  events. The class validator's existing check now applies to the class: a
  claim of it must list `1.1.0-experimental` in `zmeta_versions_supported`.
  The reference gateway's example claim already lists both. A new test holds
  the class's scope to the versions its two required fixtures state, and
  shows that a claim of the class supporting 1.0 alone is refused with
  `CONFORMANCE_CLAIM_VERSION_SCOPE_INVALID`. `ZMETA-ADAPTER`, which requires
  the same harness file under a scope of `["1.0"]`, is unchanged, and no
  class dependency is added; both stay open for the maintainer. The release
  manifest's pin of `conformance/conformance_classes.yaml` is stale until
  the next cut regenerates the manifest. No schema, policy, contract or
  runtime code changes.

- 2026-11-17 — **Records: six lines name a read by its date or subject,
  the policy README says the policy hash covers it, and the relation
  check's timing** (`CHANGELOG.md`, `docs/zmeta_refinement_handoff.md`,
  `docs/zmeta_refinement_worklog.md`, `policy/README.md`). On the
  maintainer's selections of 2026-11-16. Six lines written on 2026-11-12
  and 2026-11-14 named the account a read was made on; each now names the
  read by its date or its subject. `policy/README.md` gains one sentence:
  the gateway's runtime policy hash covers every file under `policy/`,
  this README included, so an edit to it changes the policy hash and every
  contract hash with no rule changed. This commit is such an edit. The
  handoff's item on the `last_seen_ts` relation check says that its branch
  opens after the v1.1.28 cut. No schema, policy rule, contract, code or
  manifest-listed file changes.

- 2026-11-17 — **Records: the bounded event index's seeded-review
  follow-up** (`docs/zmeta_refinement_handoff.md`,
  `docs/zmeta_refinement_worklog.md`, `CHANGELOG.md`). A seeded review of
  the merge of `exp/gateway-state-bound` with develop found its sealed
  plant, two should-fix findings and five nits. The handoff's current-state
  item 7 no longer says that items 5 to 10 of the 2026-10-12 state carry
  unchanged: item 8's fix, the bounded event index, is merged, and item 7's
  fix, the command dedupe, is still held. One sentence frames item 8's
  first paragraph as the defect as it stood on 2026-10-12. The dedupe
  branch's conflicts are dated to their measurement of 2026-10-28. The open
  list gains the `TASK_DUPLICATE` note on guidance line 1679, which calls
  `command_task_ids` an unbounded set, true only for a state built without
  the cap, and the citation repair's list of references off their text
  before its range gains a sixth, the `COMMAND_EVIDENCE_UNRESOLVED` entry's
  gateway citation. No code, rule, guidance text or pin changes.

- 2026-11-16 — **The `auto` input lane reports a protobuf refusal as
  `DECODE_AMBIGUOUS` only for a whole protobuf message carrying fields 2, 3
  and 4** (`gateway/src/gateway.py`,
  `zmeta_proto.py`, `spec/protobuf-encoding.md`, `gateway/README.md`,
  `tools/validation_guidance.yaml`,
  `conformance/encoding-negative/gateway-must-fail.jsonl`,
  `docs/zmeta_doctrine_review_log.md`,
  `gateway/tests/test_auto_lane_ambiguity.py`,
  `gateway/tests/test_gateway_behaviour_docs.py`). Finding S2 of the pre-cut
  range review of 2026-11-14, on the maintainer's selection of 2026-11-16.
  The `auto` lane tries CBOR and the compact mapping, then protobuf, then
  JSON. Since 2026-11-02 it re-raised every ambiguous protobuf refusal under
  `DECODE_AMBIGUOUS`, a code that means a decode the gateway would have had
  to repair. The protobuf decoder refuses at the first field it cannot
  place, so a compact or CBOR datagram cut short in transit, a compact
  datagram with one trailing byte and plain text read `DECODE_AMBIGUOUS`
  with a diagnostic naming a protobuf field: 4,244 compact and 15,111 CBOR
  cut points of the shipped examples, and 1,934 of 5,000 seeded random
  datagrams. A count of the code then mixed link loss and stray input with
  ambiguous producer output. Now, after the strict decode refuses a
  datagram as ambiguous, the lane re-raises the refusal only when the new
  `zmeta_proto.carries_event_members` finds the datagram to be one whole
  protobuf message, every key valid and every field complete to its last
  byte, whose top-level field numbers include 2, 3 and 4 (`event`,
  `source`, `payload`), whatever their wire types. The test decodes
  nothing and runs only after a strict refusal, so clean traffic pays
  nothing and the gateway still never asks for the forensic skip mode. Any
  other datagram falls through to the UTF-8/JSON attempt as at v1.1.27 and
  reads `SCHEMA_INVALID`. A complete event with a stray, mistyped or
  repeated field, and a duplicate key inside `payload_json`, stay
  `DECODE_AMBIGUOUS` on both lanes. A message the strict decoder refuses as
  ambiguous that is also cut short or malformed at its top level after the
  refused field, or lacks field 2, 3 or 4, reads `SCHEMA_INVALID` on the
  `auto` lane while the `proto` lane, which is unchanged, reads
  `DECODE_AMBIGUOUS`; tests hold that difference on both lanes for seven such
  messages, among them the three edge cases the maintainer accepted: a
  stray field with no `payload`, a stray field alone, and a stray field
  followed by a one-byte cut.
  `spec/protobuf-encoding.md` gains a paragraph after its decoder bounds
  that states the `auto` lane's rule; its lines 114 to 131 are unchanged.
  Change class C (a gateway decode behaviour and a codec function), with a
  class B conformance fixture: `gateway-must-fail.jsonl` gains
  `gateway-auto-truncated-compact-schema-invalid` (a cut five-member compact
  datagram on `auto`, gateway code `SCHEMA_INVALID`). Compatibility: a
  consumer that counts `metrics.diagnostic_code` on an `auto` lane sees
  fewer `DECODE_AMBIGUOUS`, and the gateway's own violation counts move the
  same way; no `reason_code` on the v1.0 wire changes; a refused datagram's
  error text becomes the UTF-8/JSON attempt's, as at v1.1.27, so a cut
  compact datagram reads a UTF-8 error on `auto` and "unexpected end of
  data" on `compact` (carrying the CBOR attempt's text instead, option
  (c3), is booked open). No runtime hash moves (contract, policy,
  semantics, schema). The release manifest's `encoding_negative_suite_hash`
  and `encoding_projection_specs_hash` move at the next cut. Both rewrites
  in `gateway/src/gateway.py` keep their line counts, so the file stays at
  the 3389 lines its pin test asserts and no citation into it moves; the
  new function follows the last line of `zmeta_proto.py`. This entry
  supersedes the statements in the entry of 2026-11-14 that a damaged
  compact or CBOR datagram, or plain text, can read `DECODE_AMBIGUOUS` on the
  `auto` lane, and that the decode-failure comment says so.

- 2026-11-16 — **The MAVLink egress refuses a command whose validity window
  opens after its issue time**
  (`adapters/egress/mavlink/zmeta_command_to_mission_intent.py`,
  `adapters/egress/mavlink/README.md`,
  `adapters/egress/mavlink/test_mavlink_intent.py`, and a comment in
  `adapters/egress/sapient/zmeta_command_to_sapient_task.py`). Class C, on
  the maintainer's selection of 2026-11-16 (finding S1 of the pre-cut range
  review of 2026-11-14, its option (A)). Contract 7.8 starts a command's
  validity window at `payload.valid_from_ts` when present, otherwise at
  `event.ts`. The MissionIntent carries `valid_for_ms` and no anchor, so a
  receiver can only start the duration at receipt; for a GOTO whose window
  opens ten minutes after issue, a receiver that gets the intent at issue
  starts about ten minutes before the window opens. The egress now returns
  None for a command whose `valid_from_ts` is later than its `event.ts`,
  with the strict comparison of the SAPIENT egress, so a start 1 ms after
  issue is refused and a start equal to it goes out. It also returns None
  for a `valid_from_ts` it cannot read (not a time, a number or another
  value that is not a string, out of range, or with no UTC offset) and for
  a `valid_from_ts` beside an `event.ts` that is absent or cannot be read.
  It reads both times with a copy of the SAPIENT egress's reader, since the
  adapters do not import each other, and reads no clock. A null
  `valid_from_ts` is read as absent, as the SAPIENT egress reads it; the
  v1.0 and v1.1.0 schemas refuse a null, so only a caller wired past the
  gateway sends one. The check runs after every other guard, so a command
  that raised before still raises. A command without `valid_from_ts` goes
  out as before, and a window that has opened by `event.ts` still goes out
  with `valid_for_ms` and no anchor. On a command without `valid_from_ts`
  whose `event.ts` is absent or cannot be read, the two egresses differ by
  design: the SAPIENT egress refuses it, and the MAVLink egress sends it as
  before. Compatibility: a consumer of the MissionIntent no longer receives
  a command whose window opens after its issue time, nor one that carries a
  `valid_from_ts` whose start or issue time cannot be read. The two shipped
  valid fixtures with a future start (`examples/encoding-roundtrip.jsonl:2`,
  `conformance/must-pass.jsonl:10`) have no reference egress path, since the
  SAPIENT egress refuses them too. A deployer who wants delayed tasking
  holds the command and sends it at its start, issued then: the egress
  compares `valid_from_ts` with `event.ts` and reads no clock, so a command
  issued earlier and relayed unchanged at its start is still refused.
  Tests: thirty-one named cases on the rule; a parity test that holds the
  MAVLink and SAPIENT egresses to the same refusals on cases A to H that
  carry an `event.ts`; a test that holds the two readers to the same code,
  comments aside, so a change to one copy fails until the other follows;
  and a test that a later start beside an altitude still raises. The
  nineteen refusal cases, the parity test and the reader test failed on the
  unchanged tree; the twelve cases that go out as before and the altitude
  test passed there by construction. The SAPIENT egress's reader gains a
  comment that names its copy; its code is unchanged. A seeded review of
  the branch gave two should-fix findings and nine nits in the branch's own
  text, all applied. The two tests that import the SAPIENT egress make the
  `ZMETA-COMMAND-GOVERNANCE` test command need it, though the class does not
  list it; listing it moves a manifest pin, so it is booked for the cut.
  Unchanged: a window that closed before issue, which both egresses still
  send; the gateway's task dedupe horizon; the SAPIENT egress's behaviour;
  the MissionIntent's keys. Whether a change in a reference adapter's
  output makes the next cut a patch or a minor (handoff gap (g)) is a
  question for the cut. No schema, policy, contract, registry, conformance
  or release-manifest file changes, so no hash or pin moves.

- 2026-11-14 — **Most of the guidance file's line citations that the range
  since v1.1.27 displaced name their text again; 12 displaced references
  wait for a reading by hand** (`tools/validation_guidance.yaml`,
  `gateway/tests/test_validation_guidance.py`). The repair of finding S3 of
  the pre-cut range review of 2026-11-14, merged on the maintainer's
  selection of 2026-11-16. Commits after v1.1.27 added lines to twelve
  files the guidance file
  cites by line and moved none of the citations below them: a validator
  citation landed 64 lines above its code, and the `INVALID_TIME_FORMAT`
  entry cited the registry lines of `DECODE_AMBIGUOUS`. 271 line references
  are moved, 249 written as citations and 22 as numbers in the prose after a
  citation: 164 into `gateway/src/validators.py`, 33 into
  `policy/violation-codes.yaml`, 33 into `gateway/src/gateway.py`, 23 into
  `schema/zmeta-event-1.1.0.schema.json`, 7 into
  `gateway/tests/test_reason_codes.py`, 4 into `spec/field-dictionary.md`, 2
  into the MAVLink ingress template, and one each into the MAVLink ingress
  README, `conformance/README.md`, `schema/README.md`,
  `gateway/tests/test_timing_freshness.py` and `tools/validate.py`. Each moved
  reference names, line for line, the same non-blank text it named at
  v1.1.27. 251 of them moved where that text stands at exactly one place in
  the file now. The other 20 name text that stands at more than one place;
  from the seeded review of 2026-11-14, each moved only where git's own line
  mapping from v1.1.27 lands on one of those places and the text there is
  the same. 15 references are left as they are. The range displaced 12 of
  them: 5 now begin off their text, 5 begin on it and end short of a block
  that gained lines inside the cited range (the 1.1.0 schema's `reason_code`
  enum among them), and 2 name text the range changed in place. Each needs a
  judgment about what the citation meant, which a mechanical rewrite cannot
  make. The other 3 named blank lines already at v1.1.27. The registry test
  now requires every citation into `policy/violation-codes.yaml` to name the
  whole block of a code its entry is about, and an entry that cites the
  registry to cite its own code's block; an entry that makes no line
  reference into the registry is outside the rule. Four references that
  stand as part of a block or begin on a comment are listed by name, each
  pinned to the text of the registry line it begins on, and the test
  reports one whose line no longer holds that text. On the unrepaired file
  the test's first form reported 31 of the 56 registry references, and its
  present form reports all 33 that the range displaced. Twelve named
  citations are read at their first line. No test reads the other citations
  into the validator, the gateway, the schemas or the tools. No rule,
  validator or verdict changes; the file is advisory and is not listed in
  the release manifest.

- 2026-11-14 — **An ASTERIX CAT062 egress adapter encodes a track state as a
  system track record** (`adapters/egress/asterix/`, adapter 1.0.0,
  Reference). Built on the maintainer's selection of 2026-11-14. One
  `STATE_EVENT`/`TRACK_STATE` becomes one CAT062 edition 1.21 record, and
  `cat062_data_block` wraps records in a data block; the adapter opens no
  connection and adds no dependency. The record carries the sender's
  SAC/SIC, the state's time floored to 1/128 s, the WGS-84 position, the
  track number from a caller-owned map and the first octet of the track
  status; the velocity when the state carries both course and speed; the
  geometric altitude when the geo is 3-D; and the WGS-84 accuracy (APW) when
  the ellipse is `1_SIGMA`. The deployment declares SAC/SIC, monosensor,
  tentative and simulated, with no default, and `simulated` true is refused
  until a later branch writes the track status's first extent. An event that
  carries any risk record other than an `IGNORED` decision without a use
  restriction on the export use is refused, since no CAT062 item can carry a
  self-label. An event whose timing is in holdover, unsynchronized or
  absent is refused unless the caller passes `allow_degraded_timing=True`;
  with it, the record carries the time with no notice of the clock's state.
  A malformed `timing_quality` is refused whatever the allowance says. Every refusal has a reason a
  caller can count, and the README's loss register names what the record
  does not carry. No schema, policy, contract, registry or conformance
  change.

- 2026-11-14 — **The gateway documents name the protected strip paths, the
  admission record's members and the decode refusal, and the strip guard
  gives each protected path its own reason** (`configs/README.md`,
  `gateway/README.md`, `policy/README.md`, `gateway/src/gateway.py`,
  `gateway/tests/test_strip_protected_paths.py`,
  `gateway/tests/test_gateway_behaviour_docs.py`). Corrections from the
  pre-cut range review of 2026-11-14 (its S5 and N1), under the
  maintainer's decisions of 2026-11-02 that the changed text documents
  (doctrine F4-04, doctrine F7-01 and the validity-window rule of contract
  7.8). S5: three behaviors of 2026-11-02 were missing from the documents
  a deployer or consumer reads, though `spec/protobuf-encoding.md` and the
  tools' documents already stated the decode refusal. `configs/README.md`
  said that two path
  prefixes are protected from `strip_optional_fields`; it now names the
  three and gives `payload.valid_from_ts` its reason, the start of a
  command's validity window, and says that a config a v1.1.27 gateway
  accepted now stops the gateway at startup. `gateway/README.md` gains an
  Admission records section: under contract 4.5.1 a capped or reduced value
  keeps the `event_id` because the record carries the values it replaced,
  as `effects.confidence_claimed`, `effects.valid_for_ms_claimed` or both,
  and the external-promotion degrade path maps each declined factor to its
  value under `effects.reduction_declined`; the producer's own figure for a member is
  the claimed value in the first record that carries it. It also gains a
  Decode refusals section: what `DECODE_AMBIGUOUS` refuses, that on the
  v1.0 wire the diagnostic's `reason_code` is `SCHEMA_INVALID` with
  `metrics.diagnostic_code` carrying the code, that duplicate map keys on
  the CBOR and compact lanes are not refused, and how the `auto` lane
  behaves as it is: a damaged compact or CBOR datagram, or plain text, can
  read `DECODE_AMBIGUOUS` with a diagnostic naming a protobuf field, which
  is open as finding S2 of the review. `policy/README.md` names the three
  members
  where it describes the soft-acceptance record. N1: the strip guard told a
  config that strips `payload.valid_from_ts` that the path carries
  accepted-risk labels or promotion evidence. `PROTECTED_STRIP_PATH_REASONS`
  now gives each prefix its own reason, and the refusal states it;
  `PROTECTED_STRIP_PATH_PREFIXES` is read from it, so the list and the
  reasons cannot differ. The comment on the decode-failure branch of
  `process_message` said that every decode failure other than an ambiguous
  one stays `SCHEMA_INVALID`; it now says that the `auto` lane can report a
  damaged datagram as `DECODE_AMBIGUOUS`. Every edit to `gateway.py` keeps
  its block at its line count, so the file stays at the 3389 lines its pin
  test asserts and no citation into it in `tools/validation_guidance.yaml`
  moves. New tests read the protected prefixes, the member names and the
  v1.0 wire fallback from the code and the policy and fail when a document
  stops naming them; three of them check that the auto lane's behavior the
  README states holds for the code as it is. Thirteen of the seventeen new
  tests failed on the unchanged tree; the four that passed there read the
  member names from the code and the auto lane's present behavior. A
  seeded review of the branch, from the pre-cut range review of
  2026-11-14, gave five should-fix findings and nine nits in the branch's
  own text, all applied. The decode refusal's `SCHEMA_INVALID` sentence
  names the four dedicated lanes. Duplicate map keys on the CBOR and
  compact lanes are given as selected on 2026-11-11 for a branch after the
  next cut. The two timing paths decline a factor above 0 and below 1, and
  a `confidence_reduction_factor` of 0 or less is read as the default 2.0
  on the promotion and timing-freshness paths and declined on the
  `timing_loss` path. `reduction_declined` is given as a mapping from each
  declined factor's name to its value. The `auto` lane's order says that a
  datagram that opens with `{` or `[` and is not JSON is read as CBOR and
  the compact mapping only. The open `auto`-lane decision is named as
  finding S2. The strip guard's refusal states the rule before the prefix
  and its reason, within the same four lines of `gateway.py`. Fourteen
  tests are added and three strengthened: they read the admission members
  from the records the code writes, and hold the declined-factor range,
  each `auto`-lane case the README names and the refusal's composed text
  to the code. No rule changes. No changed file is listed in the release
  manifest, so no pin moves. The gateway's runtime policy hash covers every
  file under `policy/`, so the edit to `policy/README.md` changes that hash
  and each contract hash built from it, though no policy rule differs; a
  gateway started with a required policy or contract hash from the tree
  before this change exits at startup on this one. S5 also names
  `spec/field-dictionary.md`; this branch leaves it unchanged, so that part
  of S5 stays open.

- 2026-11-14 — **Records: the next cut's condition for the `observed_at`
  refusal, the handoff's current state and the declined-factor sentence**
  (`docs/zmeta_refinement_handoff.md`, `docs/zmeta_refinement_worklog.md`,
  `CHANGELOG.md`). Three corrections from the pre-cut range review of
  2026-11-14 (its M2, S6 and N2). M2, under the maintainer's selection of
  2026-11-10 that opened the `observed_at` refusal: the cut that carries
  the refusal follows the consumer's dating fix and then the producer's
  removal of the field, and no tracked record said that either had
  happened. Both were made on 2026-11-11, in that order, each merged into
  its own lane's integration branch; neither is yet on its lane's deployed
  line, and the fielded producer's image predates the removal, measured by
  that lane on 2026-11-14. The handoff's Open list gains the condition as
  its own item with the re-pin order: no validating consumer re-pins to
  that cut until the fielded producer runs an image without the field,
  since a gateway on the cut's policy refuses every STATE from the present
  image as `STATE_HAS_RAW_FEATURES`. The records state the cut's condition
  as the two acts in their order, so the condition is met, and deployment
  governs only the re-pin order. The cut stays the maintainer's word.
  S6: the handoff's current-state block ended by giving the v1.1.27
  publication as the next session's work; it now says the publication was
  completed on 2026-10-27. N2: the 2026-11-02 entry on admission caps said
  a factor below 1 is recorded as declined on each of three paths; only the
  promotion path writes `reduction_declined`, and the timing-freshness
  degradation and the timing-loss failure mode return with no record, so
  the sentence now says which path records it; it also scopes the decline
  to a factor above 0, since a factor of 0 or less is replaced by a
  default on the promotion and timing-freshness paths. The handoff also
  gains a paragraph on the review: its verdict, the findings three
  branches of 2026-11-14 close, the fourth branch that is to follow for S5
  and N1, and the seven findings that wait for the maintainer's word. Item
  6 of the handoff names the unmerged local branch `pr/8-review`, and the
  review paragraph records that the two detached worktrees the review
  found were throwaway trees and are removed (N7). Two worklog entries and
  one handoff paragraph of 2026-11-14 are reworded to the form the other
  records use; the rewording removes clock times and names that the other
  records do not carry, and alters no fact of the changes they record. No
  code, rule or pin changes.

- 2026-11-14 — **Two tests hold the gate's red to the release pins and the
  typeless AIS event to the reference validator**
  (`gateway/tests/test_kernel_gate_runs_every_stage.py`,
  `adapters/ingress/ais/test_ais_ingress.py`, `tools/README.md`). Both
  corrections are from the pre-cut range review of 2026-11-14. The first is
  under the maintainer's selection of 2026-11-14 that opened Option E of the
  gate change. The gate test passed when any stage was red, so a third
  failing stage, or a line inside the two release stages that is not a hash
  mismatch, left it green while the gate stayed red as it is by design
  between cuts. When the gate is red, the test now fails unless the failing
  stages are within `release_manifest` and `release_package` and every line
  that begins `FAIL ` is a hash mismatch of a failing one of them, in the
  codes and line shapes of `tools/validate_release_manifest.py` and of
  `tools/validate_release_package.py`, which reports the manifest's issues
  as `RELEASE_PACKAGE_MANIFEST_INVALID`. A mismatch of the manifest's own
  hash is not accepted, since a stale pin does not move it. The judgement is
  a small classifier with unit controls: a line that is not a hash mismatch,
  a mismatch of the manifest's own hash, a mismatch body with text before or
  after it or a short hash, a listed artifact reported missing and a third
  failing stage are each rejected, and the stale-pin shapes measured on
  `develop` are accepted. As a consequence of the test, a branch that
  renames or removes a manifest-listed file turns it red until the cut,
  because the gate reports the file missing; the governance Branching
  section is unchanged. `tools/README.md` now states that the test holds the
  red to the pins. The second is under the
  maintainer's selection of 2026-11-14 that opened the AIS records with no
  message type. The adapter's tests checked the typeless event against the
  1.1.0 schema only. A new test class runs it through the reference
  schema-and-policy validation, in the order `tools/validate.py` runs it,
  and the event passes at profiles H and M with no warning. Two controls
  show that the same validation refuses the class key renamed `class_name`
  (`SCHEMA_INVALID`) and renamed `Entity_Class` (`OBSERVATION_HAS_IDENTITY`).
  Further controls show that it refuses the event at profile L and the same
  event a second time with one validation state, that the test's eight
  policy checks are the calls of `tools/validate.py`, and that its schema is
  the one the stamp's lane names.
  No rule changes. No changed file is listed in the release manifest, so no
  pin moves.

- 2026-11-14 — **The release facts classify the golden CoT corpus as
  governed** (`tools/release_focus_facts.py`,
  `gateway/tests/test_release_currency.py`). The correction is from the
  pre-cut range review of 2026-11-14, under the maintainer's selection of
  2026-11-10 that opened the golden CoT outputs. The manifest group
  `cot_projection_golden`, which the manifest builder has defined since
  2026-11-11, was in neither `GOVERNED_GROUPS` nor `UNGOVERNED_GROUPS`. Until
  this change, every check that classified the groups read the committed
  manifest, which does not carry the group, so nothing was red; once the next
  cut rebuilt the manifest, the
  release-facts step would have raised, the README's release-focus sentence
  could not have been generated, and five release-currency tests would have
  failed. The group is now governed: its corpus is a required fixture of
  `ZMETA-COT-PROJECTION`, beside the adapter harness corpus, which is
  governed, and none of the stated reasons for an ungoverned group fits it.
  A new test builds the manifest's groups from the tree in memory, fails
  when the builder defines a group that is in neither set or in both, and
  checks that the golden corpus is a governed path. Two controls show that
  the check reports an added group and a group placed in both sets, and that
  each of the test's classification assertions fails on its own defect. No
  rule changes. Neither changed file is listed in the release
  manifest, so no pin moves. Two items belong to the cut commit and are not
  made here: an entry for the group in `REQUIRED_GROUPS` of
  `tools/validate_release_manifest.py`, with a decision on a top-level hash
  field, and the five groups that `spec/release-hash-policy.md` does not
  list.

- 2026-11-14 — **The conformance gate runs every stage it is asked for and
  names them all when one fails** (`tools/validate_conformance.py`,
  `gateway/tests/test_release_package.py`, `.github/workflows/ci.yml`). The
  maintainer selected the change on 2026-11-14. The gate exited at its first
  failing stage, so between cuts `--kernel-gate` stopped at the stale release
  manifest's pins and the sub-checks after them never ran. Each stage now
  records its result; when any failed, a final `conformance stages:` line
  names every stage with `ok` or `FAIL (exit N)`, and the exit status is the
  first failing stage's, as before; a stage that raises still ends the run.
  A passing run's output is unchanged. The
  release-package tests build their packages from a manifest of the tree, so
  their negative controls run between cuts instead of failing in the builder
  before their assertions; the tests about the committed manifest itself stay
  red until the cut; their manifest carries the committed manifest's release
  identity, so at a cut it equals the committed one. Every CI validation step
  after the install, the kernel gate among them, runs even when an earlier one
  failed, unless the run was cancelled or the install failed; the run stays
  red. No rule changes. The gate tool is listed in the release
  manifest; its pin has been stale on `develop` since 2026-11-10 and stays so
  until the next cut.

- 2026-11-14 — **The AIS ingress adapter reads a position record that
  carries no message type** (`adapters/ingress/ais/`, adapter 1.1.0). The
  maintainer selected the change on 2026-11-14. A record source that keeps a
  decoded position report's content and the transmitting transceiver's class
  but drops the AIS message type could not pass: the adapter refused a
  message without an integer `type`, and the only way through was to infer a
  type from the class, which makes an inference look read. A record whose
  `type` is absent now becomes an event when it declares `transceiver_class`
  `"A"` or `"B"` (folded for whitespace and case) and carries a usable
  position. Its event omits `ais_message_type` and carries
  `ais_transceiver_class`; no type is inferred. Message 27's not-available
  encodings apply to such a record as well as every other type's, so a speed
  of exactly 63 kt is dropped. The adapter relies on the record source's word
  that its records are position reports, and the README says that such a
  record's position has an unknown resolution, since it may be message 27's
  coarser grid. A message that carries a type is translated as
  before, and a type that is present but not an integer, or an integer
  outside the position reports, still refuses the message. No schema,
  policy, contract, registry or conformance change.

- 2026-11-12 — **The guidance for `EVENT_DUPLICATE` states the 4.5.1
  condition whole** (`tools/validation_guidance.yaml`). Its remediation
  sanctioned keeping the `event_id` for a reduction under a declared mode
  "whose policy-scoped record names the mode", which dropped "on the accepted
  event" and tied the record to the mode. It now reads "when the
  policy-scoped record on the accepted event names the mode and carries the
  values it replaced", as contract 4.5.1 does. A finding of a read of
  Clause 1's final text; no rule, contract or code change.

- 2026-11-12 — **Three more process passages say the release manifest waits
  for the cut** (`docs/zmeta_change_governance.md`, `AGENTS.md`, agent and
  process guidance). The maintainer selected the four texts on 2026-11-12,
  after a read found passages that still told an author
  to regenerate the manifest with the change. The Class B list and step 6 of
  the implementation steps in the governance document, and the AGENTS.md
  list of files to consider, now say that the manifest and claim hashes are
  regenerated at the next cut and that the commit body says the pins are
  stale until then; the stale-manifest paragraph names wave branches beside
  experimental ones. No code, gate or test changes.

- 2026-11-12 — **The governance Branching section says that `develop` reads
  the release manifest's pins red between cuts**
  (`docs/zmeta_change_governance.md`, agent and process guidance). The
  maintainer selected the wording on 2026-11-12. The section said both that
  "`develop` is expected to be green" and that a branch changing a
  manifest-listed artifact leaves the manifest stale on purpose, so after
  such a merge `develop` read red on the pins until the next cut. `develop`
  is now expected to be green apart from those pins, and the paragraph on
  stale manifests says that `develop` reads the same pins red after the
  merge. CLAUDE.md's "GitHub usage" bullet already read it that way. No code,
  gate or test changes.

- 2026-11-12 — **The gateway README names the three traps of the producers'
  field leg** (`gateway/README.md`). The maintainer selected the two notes on
  2026-11-12. "Run locally" now says that a profile is required, from
  `--profile` or the config file's `profile`, and quotes the gateway's
  refusal; that the default lane is the locked v1.0 schema, and how a
  gateway for v1.1.0 producers selects the 1.1.0 schema; and which flags
  `tools/run_gateway.py` passes on (`--profile H` when neither `--profile`
  nor `--config` is given) and which need `gateway/src/gateway.py` itself.
  The producers lost three short runs to these on 2026-11-11. Documentation
  only; no code change.

- 2026-11-12 — **Contract 7.8: a same-event projection of a command keeps
  `payload.valid_from_ts`** (`spec/semantics-contract.md`, Class B, a
  contract 2.1 patch). The maintainer selected the classification on
  2026-11-12 after seeing the bullet and the texts it rests on. Section 7.8
  gains one bullet after its last command rule: a same-event projection of a
  command MUST NOT omit or alter a `payload.valid_from_ts` the source wrote;
  the permissions of Sections 4.2, 4.7, 8.4, 10.4 and 18.2 to remove
  optional fields or reduce precision do not reach this member, since
  without it the window would begin at `event.ts`; a conversion into a
  native command channel (Section 15) is not such a projection. The
  projection catalog has held the member `never_mutable` since 2026-11-02;
  at v1.1.27 it was `optional_removable`, and that release's must-pass
  vector `command-event-l-projection-pass` dropped it, so a projection that
  drops or alters it, which the v1.1.27 suite accepted, fails the suite from
  the next release. The MAVLink egress drops it; the SAPIENT egress carries
  no such field but computes `task_end_time` from it and refuses a task whose
  start is later than `event.ts`. Both feed native command channels (Section
  15), which the bullet places outside same-event projection. Two must-fail
  projection vectors pin the rule: `command-valid-from-ts-omission-fail`
  (`PROJECTION_UNDECLARED_OPTIONAL_OMISSION`) and
  `command-valid-from-ts-change-fail` (`PROJECTION_FIELD_CHANGED`);
  projection conformance reads 39. The contract gains six lines, so the
  guidance file's contract citations below them move by six. The contract
  hash moves, and with it the gateway's startup `contract_hash`; the v1.0
  lock anchor moves with its record. No schema, policy or code changes.

- 2026-11-12 — **The 4.3 clause of 2026-11-02 is a contract 2.1 patch.** The
  maintainer selected it on 2026-11-12: his 2.1 concurrence of 2026-11-02,
  given for the 4.5.1 bullet on admission caps and the last command rule of
  7.8, also covers the clause 4.3 gained that day, "or, for a command with
  `valid_from_ts`, its issue time". The case put to him: once 7.8 starts a
  command's validity window at `valid_from_ts`, the "validity time" of 4.3
  contradicts 7.8 whenever the two times differ, and the clause fixes that
  contradiction by taking "issue time", one of the two readings 5.1 gives
  ("the command issue time or validity anchor"). The 2026-11-02 entry below
  stays as written. Records only: no contract, schema, policy or code
  change, and the contract anchor stays. The clause sets no minor version
  for the next cut.

- 2026-11-11 — **Contract 4.2 points to the 4.5.1 bullet on admission caps**
  (`spec/semantics-contract.md`, Class B, a clarification under contract
  2.1). The maintainer selected it on 2026-11-11 after seeing the lines before
  and after. Taken alone, 4.2 could be read as making a reduction of
  `confidence` or `valid_for_ms` applied at admission a replacement that needs
  a new event, while 4.5.1 calls such a reduction under a declared degrade or
  quarantine mode "a projection of the same event under Section 4.2", provided
  the policy-scoped record names the mode and carries the values it replaced
  (doctrine F4-04). Three lines after "Such projections preserve the original
  `event_id`." now say so in 4.2; no rule changes. The guidance entry for
  `EVENT_DUPLICATE` names the admission case beside the profile export. The
  contract gains three lines, so the guidance file's contract citations below
  them move by three. The contract hash moves, and with it the gateway's
  startup `contract_hash`; the v1.0 lock anchor moves with its record. No
  schema, policy or code changes.

- 2026-11-11 — **The protobuf encoding document states that `payload_json`
  falls under contract 3.5** (`spec/protobuf-encoding.md`). The maintainer
  selected it on 2026-11-11 after seeing the bullet before and after. The
  bullet that carries the payload as canonical UTF-8 JSON bytes in
  `payload_json` adds that those bytes are a JSON text under contract section
  3.5, and that one which repeats a member name in one object, at any depth,
  is not a valid encoded event. The reference decoder has refused such bytes
  since 2026-11-02 (`zmeta_proto.py`, tested in
  `gateway/tests/test_decode_ambiguous.py`), and doctrine F7-01's note of
  2026-11-10 reads the contract sentence as reaching them; the document now
  says so where a protobuf implementer reads. No contract, schema, policy or
  code changes. The document gains two lines, so the guidance file's one
  citation into it below that bullet moves by two.

- 2026-11-11 — **CLAUDE.md states the GitHub usage habits** (`CLAUDE.md`,
  Docs/advisory). The maintainer approved the bullet as drafted on
  2026-11-11. It sits under "How we work here", after the release-limits
  bullet. Work is saved by a local commit. While his hold of 2026-11-11
  stands, nothing is pushed, and a push needs his word on a written case, a
  major release or a major bug fix, that names the workflow, its last run's
  duration and the runs it starts. Checks run on the workstation first. Once
  pushing resumes, records-only commits go out in at most one push a day. A
  failed run is re-run once for an infrastructure fault; a run that a newer
  push replaced is cancelled at once on his standing word, and any other
  cancel takes his word per run. The repository's CI is one job of about two
  minutes, and on `develop` between cuts it reads red by design on the
  release manifest's pins. No governed file changes.

- 2026-11-11 — **Contract 7.7 names `last_seen_ts` among the prohibited STATE
  payload fields, and the policy refuses it at any depth**
  (`spec/semantics-contract.md` and `policy/semantics.yaml`, Class B, a
  clarification under contract 2.1). The maintainer selected it on 2026-11-11
  after seeing the bullet before and after and the counts below. Contract 7.6
  defines `last_seen_ts` as "the `event.ts` of the latest contributing
  observation the fused estimate rests on", so it is an observation timestamp,
  which section 7.7 already forbids in a STATE_EVENT payload. The list of
  names did not hold it, so the reference check passed a STATE that carried
  it; the entry of 2026-11-10 below booked it as a candidate. The contract's
  list and `policy/semantics.yaml` `state_event.payload_must_not_contain` each
  gain the name, after `observed_at`. The existing check searches the whole
  payload, `extensions` included, and reports `STATE_HAS_RAW_FEATURES` (fail)
  with the path. Refused: `last_seen_ts` as a text key on a STATE at the top
  level, under `provenance`, nested under `extensions`, in another letter case
  and with surrounding spaces. Not refused, as before: other spellings such as
  `lastSeenTs`. The member stays required on a FUSION_EVENT, where 7.6 defines
  it, and no policy list names it there. A STATE that carries it was already
  outside 7.7, so no payload that complied with the contract becomes invalid
  (`spec/versioning.md`, Backward Compatibility Expectations). No STATE in the
  fielded samples read carries it (none of 5,295 in a downstream consumer's
  window, none of 809 in a producer's recorded run), and no STATE in the
  shipped examples or the other conformance vectors does, so no existing
  verdict changes and the change sets no order for the cut. No code is minted,
  no schema changes, and no vocabulary grows; the schemas keep their nine
  schema-false names. One fixture is added,
  `state-last-seen-ts-fusion-member-collapse` (the bad-event corpus reads 38).
  The pin test's list holds eleven names, and a test names this one in both
  lists. The policy file gains one line, so the guidance file's citations into
  it move with it (50 references moved and two ranges grown to hold the new
  line), and the `STATE_HAS_RAW_FEATURES` entry names the field and says it
  belongs on the fusion parent. The contract hash and the policy hash move,
  and with them the gateway's startup `contract_hash`; the v1.0 lock anchor
  moves with its record. The two code copies of the nine names that read the
  payload's top level only stay booked, as on 2026-11-10.

- 2026-11-11 — **Golden CoT outputs for every example STATE event, as a
  conformance artifact** (`conformance/cot-golden/`, Class B). The maintainer
  selected it on 2026-11-10 ("Add the fixtures").
  `conformance/cot-golden/golden.jsonl` holds sixteen cases: each of the eight
  STATE_EVENT lines in `examples/` under the `standard` and the `cds` profile
  of the reference CoT projection, at a fixed projection instant, with the CoT
  XML it writes or the reason it refuses. One case is a refusal: the
  round-trip example asserts an affiliation, which the `cds` profile refuses
  as `AFFILIATION_ASSERTED`. `tools/validate_cot_golden.py` projects each case
  again and compares the result byte for byte, and reads the corpus through
  the refusing reader of contract 3.5. The `ZMETA-COT-PROJECTION` class names
  the corpus among its required fixtures and the tool among its required
  commands, and the example claim of the reference gateway lists the command.
  The TAK Protocol bytes are not part of the artifact. The release-manifest
  builder pins the corpus and the tool from the next cut. The corpus is not a
  kernel-gate sub-check; the class's required command and the test battery run
  it. The new test file `gateway/tests/test_cot_golden.py` was written first;
  it holds the corpus to the examples, number types included, so a changed
  example fails it until the corpus is rebuilt. Eleven mutants each fail it.
  An independent reviewer read the change against its sources, found the error
  planted for it, and made eight other findings; seven are applied, and one, a
  kernel-gate sub-check for the corpus, is left out on purpose. A separate
  factual pass over these records found the error planted for it and nothing
  else wrong. The class manifest, the example claim and the release-manifest
  builder are manifest-listed, so the kernel gate reads two more release-pin
  lines and six of its lines read new values until the next cut.
- 2026-11-11 — **The remaining reference readers of event and fixture JSON
  refuse a repeated member name** (reference tools and the gateway's self-test
  reader, Class C; the contract is unchanged). The maintainer selected this on
  2026-11-10 ("Yes, before the cut"). Contract 3.5 says a JSON text in which
  one object repeats a member name is not a valid encoded event. The gateway
  and four tools refused such a text from 2026-11-10, and twelve other readers
  still kept the last value. They now read through
  `zmeta_decode_guard.pairs_refusing_duplicates`. Three tools read events:
  `tools/compat_normalize.py` lists a refused line under `rejected` with the
  code `DECODE_AMBIGUOUS`, writes no output, and refuses a `.json` document
  whole; `tools/filter_risk.py` stops with the file and line and exits 1, as
  it does for a line that is not JSON; `tools/measure_packet_size.py` refuses
  the measurement with the file and line. Five read fixtures:
  `tools/check_adapter.py` reports the line in its fixture lint, and
  `tools/validate_adapter_conformance.py`,
  `tools/validate_encoding_negative.py` (its fixture and context files),
  `tools/validate_precision_policy.py` and `tools/validate_projection.py`
  print `FAIL DECODE_AMBIGUOUS` with the file and line and fail the run, also
  when the conformance tool runs them in process. The gateway's self-test
  stops with a named failure on a repeat in its shipped example file
  (`_load_jsonl` in `gateway/src/gateway.py`, which keeps its line count; the
  decoder of the traffic the gateway receives is not touched). Three
  development harnesses refuse it too: `tools/sim/two_node.py` checks every
  corpus line, and `tools/sim/throughput.py` the lines it reads up to its
  template event; each reports a line that repeats a member as `VERDICT:
  INVALID` and exits 2 before any node starts, `two_node.py` counts a received
  datagram that repeats one as `ambiguous`, and
  `tools/test_workflow_end_to_end.py` stops on a forwarded one. Of the 21
  `json.loads` calls without the refusing hook in these twelve readers' files,
  fifteen read events or fixtures and change. Six stay as they were, none of
  them a read of an event or a fixture: four reads of schema files, the
  gateway's read of its config file, and one deep copy of an object a harness
  built itself. A clean input reads and exits as before. The new test file
  `gateway/tests/test_decode_ambiguous_readers.py` tries each reader with a
  repeat at the top level, with one below it, and with the same text without
  the repeat; its refusal tests were written first and failed on the unchanged
  tree. Twenty-one mutants each fail it. An independent reviewer read the
  change against its sources, found the error planted for it, and made six
  other findings; all six are applied. A separate factual pass over these
  records found the error planted for it and two real points, applied: the
  mutant count's list, and how much of a corpus `sim/throughput.py` reads.
  Five of the tools are manifest-listed, so the kernel gate reads four more
  release-pin lines and three of its lines read new values until the next cut.
- 2026-11-11 — **Records: doctrine cycle F10, the maintainer's confirmation
  under SIM1-01, and one evidence item for the acoustic level carriers**
  (`docs/zmeta_doctrine_review_log.md` and `spec/future-branch-roadmap.yaml`;
  records only, each on a selection the maintainer made on 2026-11-10). The
  doctrine log gains cycle F10, four tensions met on 2026-11-10. Three are
  OPEN for the adjudication pass. F10-01: a downstream camera processor places
  a track at its sensor's own site when it has no position for the object, and
  only a private payload key says so. F10-02: `payload.quality` on a STATE is
  an open key, so a `geo_status` token outside the vocabulary passes there.
  F10-03: the purpose sentence of the 2D geo form describes an exact
  horizontal fix, while fielded producers use the form, lawfully, for an
  estimate with an ellipse. F10-04 is CHANGED: the TAK Protocol egress adapter
  follows the protocol's published fallback rule and keeps an element whole in
  `xmlDetail` where it used to refuse the event, as merged on 2026-11-10.
  SIM1-01 gains a dated note: the maintainer confirmed on 2026-11-10 that
  HELD-FIRM stands on the corrected facts. The roadmap candidate
  `acoustic-level-carriers` gains a second evidence item: the ACOUSTIC
  observations of one outside producer, a sensor simulator, declare a level
  reference under a token the 1.1.0 vocabulary does not hold (`DB_RE_1UPA`,
  where the registered token is `SPL_RE_1UPA`), so a validator at v1.1.26 or
  later refuses them. The item is evidence only. Whether it counts toward the
  candidate's first tripwire is the maintainer's adjudication, which has not
  been made; nothing is promoted and the vocabulary does not widen. No schema,
  policy, contract, validator or adapter byte changes. The roadmap file is
  manifest-listed and had already changed since the last cut, so the kernel
  gate reads the same 46 release-pin lines, three of them with new values. An
  independent reviewer read the change against its sources, found the error
  planted for it, and made fifteen other findings; fourteen are applied, and
  one, a stale line on the remaining JSON readers in the handoff, is left to
  the branch that moves those readers. A separate factual pass over these
  records found the error planted for it and nothing else wrong.
- 2026-11-10 — **Contract 7.7 names `observed_at` among the prohibited STATE
  payload fields, and the policy refuses it at any depth**
  (`spec/semantics-contract.md` and `policy/semantics.yaml`, Class B, a
  clarification under contract 2.1). The maintainer selected it on 2026-11-10
  after seeing the bullet before and after. Section 7.7 already says a
  STATE_EVENT payload "MUST NOT contain raw sensor features, raw measurements,
  observation modalities, observation timestamps, or raw artifact references".
  Its list of field names says "include" and did not hold `observed_at`, a
  name a fielded producer's STATE carries under `payload.provenance`, so the
  reference check, which enforces the list, passed it. The contract's list and
  `policy/semantics.yaml` `state_event.payload_must_not_contain` each gain the
  name, after `t_end`. The existing check searches the whole payload,
  `extensions` included, and reports `STATE_HAS_RAW_FEATURES` (fail) with the
  path. No code is minted, no schema changes, and no vocabulary grows. A STATE
  that carries an observation timestamp was already outside 7.7, so no payload
  that complied with the contract becomes invalid (`spec/versioning.md`,
  Backward Compatibility Expectations). Refused: `observed_at` as a text key
  on a STATE at any depth, in any letter case, with surrounding spaces. A map
  key that is a byte string passes the check for all ten names, as it did
  before this change; a check for it is booked. Not refused: another spelling
  of an observation timestamp, `last_seen_ts` among them, which contract 7.6
  defines as the `event.ts` of an observation. The category sentence still
  forbids those and nothing checks them; `last_seen_ts` is booked as a
  candidate for the list, for the maintainer. `observed_at` on an OBSERVATION,
  INFERENCE or FUSION event is not refused, as before, and no shipped example
  or vector changes verdict. A gateway on this policy refuses that producer's
  STATE for as long as it carries the field, so the cut that carries this
  follows the consumer's dating fix and the producer's removal of the field,
  in that order. The schemas keep their nine schema-false names. The v1.0
  schema is byte-locked (`V1_0_SCHEMA_SHA256`), a schema refuses a name only
  at the paths it lists, and naming the member in the 1.1.0 schema alone would
  split the two version schemas, so the policy's any-depth check enforces the
  rule for both versions. Two code copies of the nine names that read the
  payload's top level only (`tools/validate_projection.py`,
  `adapters/egress/cot/zmeta_to_cot.py`) are unchanged and booked. Called
  directly, the CoT adapter projects a STATE that carries `observed_at` and
  refuses one that carries a top-level `t_end`; the gateway runs the policy
  check before egress. One fixture is added,
  `state-observed-at-nested-collapse` (the bad-event corpus reads 37), and a
  new test file, `gateway/tests/test_state_prohibited_fields_pin.py`, fails
  when the contract names a field the policy does not enforce; the policy may
  hold more. Both were written first: on the unchanged tree the fixture was
  not refused and the file's test for the name failed. The contract anchor
  moves with a dated comment; the contract's line count does not change. The
  policy file gains one line, so 50 of the guidance file's 61 line references
  into it move by one and two grow by it, each checked against the old file.
  The branch's first commit had put those references back on their text, on
  the maintainer's selection of the same day: two commits of 2026-11-02 added
  five lines to the policy file and moved none of them, so 32 of 60 named
  other text. Four tests in `gateway/tests/test_validation_guidance.py` now
  read them. The guidance entry for `STATE_HAS_RAW_FEATURES`, the adapter
  authoring guide's rule 8, the ontology reference and the vocabulary
  crosswalk name the tenth field, and `schema/README.md` says the policy
  refuses it where the schemas do not list it. The policy JSON export is
  regenerated. An independent reviewer read the change against its sources,
  found the error planted for it, and made thirteen other findings: the
  branch's first commit answers three, nine are applied, and one, the prefix
  of the branch's name, needs no change. A separate factual pass over these
  records found the error planted for it and nothing else wrong. The gateway's
  startup `contract_hash` moves again. The contract, the policy file, its
  export and the fixture file are manifest-listed, so the kernel gate reads
  three more release-pin lines and ten of its lines read new values until the
  next cut regenerates the manifest.
- 2026-11-10 — **Contract 3.5 states the JSON duplicate-key rule; four more
  reference tools refuse such a text; the guidance file's contract citations
  are re-anchored** (`spec/semantics-contract.md` is Class B, a clarification
  under contract 2.1 and 2.6; the tools follow it). On the maintainer's
  selection of 2026-11-10, who was shown the paragraph before choosing it.
  Section 3.5 gains one paragraph: "A JSON text in which one object repeats a
  member name, at any depth, does not decode to one canonical event and is not
  a valid encoded event. A decoder that keeps one of the repeated values
  chooses a reading the text does not state." The reference decoders have
  refused such a text since 2026-11-02 (doctrine F7-01, `DECODE_AMBIGUOUS`).
  The sentence widens the rule's reach. It binds every implementation, so a
  consumer whose own JSON parser keeps the last value is non-conforming on
  such a text from this change on, and that includes a member repeated
  inside a protobuf message's `payload_json`, which is a JSON text. Under
  `spec/versioning.md` a patch must not invalidate an existing valid payload.
  The sentence does not: a text that repeats a member name never decoded to
  one canonical event, which the validity paragraph of 3.5 already required.
  It tightens conformance around that paragraph, which contract 2.1 permits a
  patch to do, and it rides the next v1.1.x cut. It names no diagnostic code
  and says nothing about CBOR; duplicate map keys on the CBOR and compact
  lanes stay booked. Four reference tools that read JSON to its last value
  now refuse a repeated member. `tools/check_compat.py` reports it as
  `DECODE_AMBIGUOUS` under a new category, `decode`; a `.jsonl` file is
  refused line by line, and a `.json` document, being one JSON text, is
  refused whole for one repeat. `tools/validate_examples.py` fails the line.
  `tools/validate_bad_events.py` and `tools/validate_conformance.py` refuse a
  fixture file that carries such a line. Before this change
  `check_compat.py`, the tool producers are told to run on their own events,
  reported such a text as compatible. Other readers still keep the last
  value and are booked: eight tools under `tools/` (three of them read
  events: `compat_normalize.py`, `filter_risk.py`, `measure_packet_size.py`),
  the gateway's self-test reader of its shipped example file, and three
  development harnesses. One conformance fixture is added,
  `gateway-json-duplicate-key-at-depth-refused`, for a member repeated inside
  `payload.geo` (the encoding-negative suite reads 55). The contract anchor in
  `gateway/tests/test_v1_lock_baseline.py` moves with a dated comment, and
  the gateway's startup `contract_hash` moves with the contract. The guidance
  entry for `DECODE_AMBIGUOUS`, the tools README, and comments in the
  gateway, its decode guard and the four tools name 3.5. Separately, in its
  own commit: 196 of the 219 contract line references
  that `tools/validation_guidance.yaml` writes in citation form had named
  lines 1, 7 or 10 above their text since three contract sentences were
  added on 2026-11-02 without moving them. Each is re-anchored by the diff of
  the contract it was written against, and a new test reads the edges of
  every such reference; it failed on the file as it stood, with 70
  references off their text. Eight more contract line numbers stood in prose
  ("and 1047-1051", "at line 939"), where neither the tool nor that test
  could see them; an independent review found them. They are corrected and
  rewritten in citation form, and a second test fails if a contract line
  number is written as prose again. The new paragraph then moves 206
  references by four lines, each checked to name the same text. Both tests
  are tripwires for a contract edit that does not move the citations; they
  read where a reference begins and ends, not what it says. Tests: ten
  added to `gateway/tests/test_decode_ambiguous.py` and four to
  `gateway/tests/test_validation_guidance.py`. Six refusal tests and a
  control were written first and the six failed on the unchanged tree; the
  rest were added after the change, and nineteen mutants were each run
  against the four test files that hold it and each failed them. The
  independent reviewer read the change against its sources, found the error
  planted for it, and made eleven other findings; ten are applied and one,
  a row in a dated crosswalk document, is booked. A separate factual pass
  over these records found the error planted for it and one imprecise count
  of comments, corrected.
  The contract, two of the tools and the fixture file are manifest-listed,
  so the kernel gate reads two more release-pin lines and eight of its lines
  read new values until the next cut regenerates the manifest.
- 2026-11-10 — **Registry: `OSINT` rejected and `COLLECT_EXTERNAL_RECORDS`
  reserved; an advisory note for results looked up in outside sources; three
  doctrine entries reach a terminal status** (`spec/extension-registry.yaml`
  is Class B; the documents are Class A). On the maintainer's selections of
  2026-11-10, after rulings of 2026-11-08 on one deployment's design for
  looking up an observed identifier in outside sources. The registry holds
  70 entries. `OSINT` is rejected as an observation modality or event kind:
  what a lookup yields is a claim, which the contract already places as an
  INFERENCE_EVENT with a receipt observation behind it.
  `COLLECT_EXTERNAL_RECORDS` is reserved as a possible COMMAND_EVENT task
  type and marked risk-relevant. It is not valid task vocabulary, and a
  lookup requested from an operator interface is not this task. Neither name
  validates in either schema. `docs/zmeta_enrichment_results_note.md`
  (advisory) gives the pattern with existing vocabulary only: a receipt, an
  OBSERVATION_EVENT of modality NETWORK that records the retrieval and
  points to the stored record, and a claim, an INFERENCE_EVENT with
  `inference_type` ASSOCIATION whose lineage names the receipt. Two governed
  reason codes for such results stay booked until a real result can serve as
  each one's fixture. Doctrine log: F9-01 is recorded OPEN (a summary over
  several results is fusion-shaped without a track). F8-01 and F8-02 are
  HELD-FIRM: the typed-field rule and the millisecond floor of the TAK
  Protocol adapter stand, and the SAPIENT egress's rounded report-identifier
  time is recorded as the second occurrence of F8-02, unchanged. SIM1-01 is
  HELD-FIRM: confidence reaches CoT as `<remarks>` text and a machine
  consumer reads the ZMeta event, after the TAK plane answered that no CoT
  consumer there reads confidence by machine. The SIM1-01 note corrects a
  statement from a session record of 2026-11-03 before it reached a tracked
  file: the CoT projection does write `confidence=` into `<remarks>` for the
  run that record described. The release checklist's container step names
  its command and what verified means. Tests: five added to
  `gateway/tests/test_extension_registry.py`. The two entry tests were
  written first and failed until the entries existed. The test that holds
  the ontology reference's count sentence to the registry failed once the
  entries existed and until the sentence read 70. A second test holds the
  same paragraph's count of the names the leak probe runs on, now 20 of the
  47 reserved and proposed entries; an independent review found that count
  stale, and the test failed on it until the sentence was corrected. The
  fifth tests the two sentence readers. The validator refused the new
  entries under the old `last_updated` stamp, and the release-context list
  test failed until the note was listed. The independent reviewer read the
  change against its sources, found the error planted for it, and made ten
  other findings; nine are applied and one, an Archive sweep, is left for
  the next sweep. A separate factual pass over these records found the
  error planted for it and no other wrong statement.
  The registry is manifest-listed, so the kernel gate reads three more
  release-pin lines, on the registry, until the next cut regenerates the
  manifest. No schema, policy or contract file changes.
- 2026-11-10 — **TAK Protocol Version 1 egress adapter, before its first
  contact with a server or client: `how` required, the published sender rule
  for typed children, the mesh announcement, and a sender's steps**
  (`adapters/egress/tak_protocol/`, Class C, Reference; the adapter has not
  been released). An independent review read the adapter against the `.proto`
  files and the protocol text published in the ATAK-CIV repository. The bytes
  of a track from the CoT projection matched the published schema. Four
  things change. (1) `how` is required, as the published `CotEvent` requires
  it: an event whose projection has no `how` is refused, and a caller's
  `refusal` dict reads `TAK_PROTOCOL_HOW_REQUIRED` when the missing `how` is
  the one thing refused. The CoT projection writes `how` only when
  `cot_config` sets it, so a deployment sets it. (2) A typed
  detail child goes to its typed field only when every item of the published
  message is present, except the contact's `endpoint`, the one item the
  published messages note as optional. Before, a string item could be left
  out. (3) Two elements of one typed kind both travel in `xmlDetail` with
  neither typed, and a typed element whose numeric attribute is not a number
  travels in `xmlDetail` as it was written; the event is sent. Both cases
  refused the event before, and where only one of two elements qualified the
  adapter typed that one, which a receiver that follows the published rule
  ignores. This replaces the last two refusals listed in the entry of
  2026-11-09 below. (4) `tak_control_message` writes the standalone
  `TakControl` announcement that the published mesh rules ask a sender to
  broadcast, always with a minimum version of 1, and the reader refuses a
  stream length beyond 2^63 - 1, the published range. The README gains "What a sender does": on mesh, one frame
  per datagram, the announcement at least once every 60 seconds, and the
  version that all known contacts support; on a stream, XML first and a
  negotiation of three XML events before any frame. It no longer calls
  `takControl` a stream's negotiation. Neither (2) nor (3) can occur with the
  CoT projection's own output; they apply to CoT XML from another source.
  Tests were written first, in two rounds: seven new or changed tests failed
  against the module as it stood, and after an independent reviewer's
  findings two more failed against the first change. Fifty-eight pass now,
  and sixty when `takproto` is present, its byte comparison for the known
  events unchanged. Fifteen mutants were each run against the suite and each
  failed it: thirteen of the change, and two of the required-attribute
  checks beside it. The reviewer read the change against the published text,
  found the error planted for it, and its seven other findings are applied.
  A separate factual pass over these records found the error planted for it
  and one statement that no test pinned (a missing or empty `type` or `uid`
  is refused), which now has a test.
  No manifest-listed artifact changes. Built on the maintainer's selection of
  2026-11-10. No TAK Server or client was driven.
- 2026-11-09 — **TAK Protocol Version 1 egress adapter**
  (`adapters/egress/tak_protocol/`, Class C, Reference). A wire step over the
  CoT egress projection: `zmeta_to_tak_protocol` runs `zmeta_to_cot` under
  either profile and encodes the XML as a protobuf `TakMessage`, framed for
  mesh (`bf 01 bf`) or stream (`bf` plus a varint length), with no protobuf
  dependency; `cot_xml_to_tak_message` encodes CoT 2.0 XML from any source;
  `read_tak_message` reads the bytes back and refuses an unknown field, a
  wrong wire type, a repeated field or a bad frame by the decoders' rule of
  2026-11-02. The typed detail children (`contact`, `__group`,
  `precisionlocation`, `status`, `takv`, `track`) go to their typed fields
  only when the typed message carries the element whole; otherwise the
  element travels whole in `xmlDetail`, so the CoT projection's
  `precisionlocation` keeps its ellipse attributes, which the typed message
  has no field for; a numeric field left out of a typed element (`track`
  without `speed`) also sends the element to `xmlDetail`, since an absent
  number would read back as 0. Times are floored to the millisecond, so
  `stale` is never later than the event's claim. The adapter refuses, rather
  than drops, an attribute or child the schema cannot carry, a comment, a
  document type declaration or a processing instruction anywhere in the
  document, text inside `detail`, an empty optional attribute, a version
  other than 2.0, a time before 1970, a typed numeric attribute that is not a
  number, and two elements of one typed kind that both qualify for the typed
  field. Tests (fifty-two, plus two that cross-check against the `takproto`
  package when `TAK_PROTO_SITE` names it) were written first and failed at
  collection; two known-answer tests hold hand-computed bytes, one setting
  every typed field; three encoder mutants each failed the suite and a
  fourth, which moved the typed messages' field numbers and passed the first
  known answer, is caught by the second; the mesh bytes for the known events
  and the stream bytes for the first are identical to `takproto`'s. No manifest-listed artifact
  changes; the conformance class manifest is unchanged (the adapter is not a
  required surface of `ZMETA-COT-PROJECTION`); `adapters/README.md`, a
  required surface of `ZMETA-ADAPTER`, gains one line, and the governed-doc
  tests that read it pass. Built on the maintainer's selection of 2026-11-09,
  taking the egress recce's first recommendation of 2026-11-03; a seeded
  refuter's twenty findings applied in the branch's second commit; no TAK
  Server or client was driven.
- 2026-11-02 — **The reference decoders refuse what they would have had to
  repair: `DECODE_AMBIGUOUS`.** A JSON object carrying one key twice decoded
  to the last value, and a protobuf message carrying a field number the schema
  does not define at that level, or a known field with a wire type the
  schema does not use for it, decoded to a message missing the member;
  either forwarded the gateway's choice as the producer's content (contract
  3.4; the compact mapping's value model; the rebuild ruling's hazards 1 and
  3, decided by the maintainer on 2026-11-02, doctrine F7-01). The gateway's
  JSON lanes refuse a duplicate key (`object_pairs_hook`), `zmeta_proto.loads`
  refuses an unknown, mistyped or repeated non-repeatable field at every
  message level (`lineage.based_on` stays repeatable; a forensic caller may
  pass `unknown_fields="skip"` by name and then reads last-wins throughout;
  the gateway never does), the protobuf payload's JSON is held to the same
  rule, and `convert_encoding`, `tools/validate.py` and `tools/explain.py`
  read JSON the same way (`validate.py` reports the refusal as a FAIL line
  under the code); malformed bytes are still reported as malformed, field by
  field. The refusal is the new governed diagnostic code `DECODE_AMBIGUOUS`
  (fail) on the post-lock route of 2026-08-09: registered in
  `policy/violation-codes.yaml` and `policy/semantics.yaml` (the allowlist
  and the v1.0 wire fallback to SCHEMA_INVALID, the minted code riding
  `metrics.diagnostic_code`), in the 1.1.0 schema's reason-code enum only
  (the locked v1.0 enum does not grow; its anchors returned to 1d2d8416 in
  the branch's second commit), with its
  guidance entry, a decoder-bounds paragraph in `spec/protobuf-encoding.md`
  (the rule and its chosen cost to forward compatibility) and the policy JSON
  export regenerated; the shared guard `zmeta_decode_guard.py` is required at
  import and ships in the release and conformance lists. The rule binds the
  reference decoders; a consumer that parses the bytes itself is its own
  decoder. Booked for the maintainer's word: a contract sentence for the JSON
  rule; duplicate map keys on the CBOR and compact lanes (last-wins in this
  repository's `zmeta_cbor` and in the cbor2 fallback); trailing CBOR bytes
  on the cbor2 fallback (`zmeta_cbor` already refuses them). Eleven tests
  were written first and nine failed on the unchanged code; three
  encoding-negative fixtures (an unknown protobuf field, a mistyped known
  field, a duplicate JSON key on the gateway) failed with the decoders
  stashed and pass with them; a second pass added the repeated-field,
  auto-lane, skip-mode and malformed-JSON cases and the gateway fixture now
  names the gateway's own code. `validate_encoding_negative.py` gains a
  `json` lane, an `expect_gateway_code` check, and stops counting a forwarded
  event as a rejection when the fixture never decoded (a vacuous pass the new
  gateway fixture exposed). The governed code count moves to 62 (9 warn, 53
  fail); the SYSTEM_EVENT payload vocabulary of the 1.1.0 schema widens by
  one diagnostic code; no event type changed; the protobuf encoding's decoder
  bounds gain the refusal rule. A second seeded refutation of the whole
  branch (sixteen findings, applied in a third commit on 2026-11-03) ordered
  the decoder to read a repeated field's bytes before refusing the repeat, so
  malformed bytes and a wrong wire type report first as the specification
  says, and to name the wire type; made `tools/explain.py` report a duplicate
  key instead of raising; made `tools/replay.py` and `tools/udp_sender.py`
  refuse to re-encode a duplicate-key line into a binary lane (the JSON lane
  sends the bytes verbatim; the gateway is the decoder there); added a
  repeated-field fixture (54 encoding-negative fixtures); and made the fixture
  tool report a gateway exception against `expect_gateway_code`. Native
  vendor input read by `adapters/ingress/` is outside the rule; corpus readers
  are not datagram paths.

- 2026-11-02 — **Two contract sentences on the maintainer's decisions:
  admission caps are projections that carry the replaced values; a command's
  validity window starts at `valid_from_ts`, else `event.ts`.** Section 4.5.1
  gains a bullet (doctrine F4-04 DECIDED): a reduction of `confidence` or
  `valid_for_ms` at admission under a declared degrade or quarantine mode
  is a projection of the same event under 4.2 and keeps its `event_id`,
  provided the policy-scoped record names the mode and carries the values
  it replaced; a reduction whose record lacks either is a replacement.
  Section 7.8 gains a last command rule: the validity window begins at
  `payload.valid_from_ts` when present, otherwise at `event.ts`, and ends
  `payload.valid_for_ms` after that start, the "validity anchor" of 5.1;
  the field dictionary says the same (handoff gap (x) closed; whether
  `valid_from_ts` may precede `event.ts` stays open). Section 4.3 names a
  command's `event.ts` its issue time when `valid_from_ts` is present. Both
  sentences are contract 2.1 patches, the maintainer concurring on
  2026-11-02. The v1.0 lock-baseline contract anchor moves with a dated
  note; no schema or policy byte changes. The reference gateway's
  `risk_adjudication` record carries the values a cap or reduction changed
  (promotion and both timing paths; a factor above 0 and below 1 is
  declined on each; the promotion path records the declined factor under
  `reduction_declined`, and the two timing paths, the timing-freshness
  degradation at admission and the timing-loss failure mode on an outgoing
  STATE, decline it with no record on the event; a factor of 0 or less is
  replaced by a default on the promotion and timing-freshness paths and
  declined on the timing-loss path; corrected from the pre-cut range
  review of 2026-11-14); the gateway's strip guard protects
  `payload.valid_from_ts`; the SAPIENT
  command egress computes `task_end_time` from the window's start and
  refuses a window that opens after `event.ts`, which its end-only bound
  cannot carry; the profile projection catalog preserves `valid_from_ts`
  (its vector corrected, seen failing first). A validator check for a record
  lacking the mode or the replaced values is booked (registry route).

- 2026-11-02 — **Records pass on the maintainer's carried-list decisions.**
  Four delegated decisions of 2026-10-01 are ratified (doctrine U1-02, F3-03,
  F3-04, F3-05 move to DECIDED; the handoff's stale "OPEN" for U1-02 is
  corrected; the one deployment whose `cds` keeps its window is recorded
  as the maintainer's held choice). C1-07 is decided: binary64, float64 on
  the wire, the determinism clause a MUST at adoption, digits beyond
  binary64 not content, a labelled received-bytes digest fires no tripwire;
  the text change rides the `canonical-byte-form` branch. The signing
  tripwire is recorded as not yet, with what would make it arguable. The KLV
  row names the evidence that moves it. Records and advisory text only; no
  schema, policy or validator byte changes.

- 2026-11-02 — **`heading_deg` defined as the course over ground; the MAVLink
  template fills it from the ground velocity.** Contract 7.6 lists
  `estimated_state.heading_deg` and 7.7 `payload.heading_deg`, 6.4 gave
  headings their frame and range, and no text said which angle, motion or
  body, the member is; the reference projector and the CoT and SAPIENT
  egress adapters carried a course (JREAP drops the member) while the
  MAVLink template emitted the autopilot's yaw under an asserted frame, so
  two compliant implementations could read one event differently. Section
  6.4 gains one paragraph: `heading_deg` on a `TrackStatePayload` and in a
  `FusionPayload.estimated_state` is the course over ground, not the
  direction the body points, and a producer with only a body heading omits
  it and MAY carry the body value in a named payload-scoped field such as
  `quality.yaw_deg`; the field dictionary's STATE line says the same. A
  contract 2.1 patch on the maintainer's reading, accepted on the record on
  2026-11-02: the member's frame and range were already defined and the
  sentence narrows which true-north angle it is, as the `last_seen_ts`
  definition of 2026-10-27 tightened a listed member. The v1.0 lock-baseline
  contract anchor moves with a dated note; no schema, policy or validator byte
  changes. The MAVLink ingress template (adapter version 1.3.0) derives the
  course from `GLOBAL_POSITION_INT` `vx`/`vy` (north-positive, east-positive;
  `atan2(vy, vx)` from true north clockwise) at or above a minimum ground
  speed (`MIN_COURSE_SPEED_MPS`, 1.0 m/s, a deployment keyword), with
  `quality.heading_source` `MAVLINK_GLOBAL_POSITION_INT_GROUND_COURSE`; `hdg`
  is a body angle and stays in `quality.mavlink_hdg_frame_unknown_deg`, with
  an asserted frame recorded beside it and promoting nothing; a non-finite
  velocity component asserts no course. Ten MAVLink tests failed on the
  unchanged template first (four axis cases pin the convention), then 81
  passed; the README is rewritten for the rule. The version applies to
  every transform the template writes, the SYSTEM_EVENT `translate:` strings
  included, whose behaviour did not change. The 150 contract citations in
  `tools/validation_guidance.yaml` past the 6.4 insertion, and eleven
  continuation references, were re-anchored by the seven inserted lines
  (every one verified to name the same text as before).

- 2026-11-02 — **Records pass after the 7.6 `last_seen_ts` definition.** Two
  inline test fixtures that carried the old relation
  (`gateway/tests/test_lineage_semantics.py`, `tools/test_workflow_end_to_end.py`)
  now give the member observation's `event.ts`, as the sentence requires. The
  92 contract citations in `tools/validation_guidance.yaml` that pointed past
  the 7.6 insertion, and seven continuation line references on six of its
  lines, were re-anchored by the two inserted lines (every one verified to
  name the same text as before). The 2026-10-27 entry's booking
  sentence names where the relation check goes. One evidence bullet added to
  the roadmap candidate `raw-data-absent-evidence-status` for the
  demonstration's photograph path (same organization; no promotion asked). No
  schema, policy or validator byte changes.

- 2026-10-02 — **The reference gateway keeps a bounded index of recent
  events in place of every event it accepts.** The gateway's validation
  state kept each accepted event whole, with its id, for as long as the
  process ran: about 4.9 KB for each 781-byte example event as measured,
  with no limit. The lineage check reads that store for one thing, a
  parent's `event_type`. The gateway now keeps the `event_type` and
  `event_subtype` of the most recently accepted events, oldest dropped
  first, sized by a new setting, `event_index_max_entries` (default 65536,
  maximum 1048576, flag `--event-index-max-entries`). **Behavior change:**
  a lineage parent older than the index is reported
  `LINEAGE_PARENT_UNRESOLVED` under the existing policy mode, the same
  answer as a parent the gateway never saw. In the shipped policy that is
  ignored at profile L and a warning at profiles M and H, and under
  `strict_validation` the warning refuses the citing event. **A refusal
  that no longer holds past the index:** a parent of a type the policy does
  not allow is refused while it is in the index and reported unresolved
  once it has left, and a producer can push it out by sending as many
  events as the index holds. A value that is not an integer from 1 to the
  maximum stops the gateway at startup, the flag takes plain digits only,
  and no value removes the bound. An id longer than 64 characters is kept
  as a 16-byte digest, so an entry's size does not depend on what a
  producer wrote. The offline tools are unchanged: a `ValidationState`
  built without the cap keeps the whole of the file it validates, and so
  does any other program that builds one without passing the cap. The
  per-source timing stores and the size of a command-evidence entry are
  not bounded by this change. 62 tests in
  `gateway/tests/test_event_index_bound.py`; eight send events through the
  real `main()` receive loop. The change was held on its branch from
  2026-10-02 and is merged on the maintainer's selection of 2026-11-16. The
  merge moves the line
  citations into `gateway/src/gateway.py` and `gateway/src/validators.py`
  in `tools/validation_guidance.yaml` and the handoff to where the text
  each named now stands, and the gateway's line-count pin from 3389 to 3424
  lines. Six guidance references name `ValidationState` code this change
  rewrote and are left as they were, for a reading by hand.

- 2026-10-01 — **The gateway holds a command's `task_id` for the command's
  whole validity.** Contract Section 13.2 says a duplicate COMMAND_EVENT
  "MUST NOT be forwarded for execution a second time". The gateway held a
  `task_id` for at most 300 s, so the shipped example command, valid for
  600 s, was forwarded again when its duplicate arrived at 301 s. The hold
  now runs to `valid_for_ms` after the latest of receipt, `event.ts` and
  `valid_from_ts`, plus a 60 s margin for clock disagreement. It belongs to
  the copy that was forwarded; a later copy is a duplicate and changes
  nothing. A command is refused with `TASK_ACK` state `REJECTED`, reason
  `TASK_REJECTED`, instead of being forwarded unheld, in three cases: its
  hold would exceed `command_max_hold_ms` (default one day, so every held id
  expires); a validity anchor is present and is not a UTC instant the
  gateway can read; or `command_dedupe_max_entries` ids (default 4096) are
  already held, and no held id is forgotten to make room. A deployment whose
  commands need a hold longer than a day (`valid_for_ms` plus any lead to a
  future anchor plus the 60 s margin) must raise `command_max_hold_ms`, or
  those commands are refused. A command that was admitted and then did not
  leave the gateway (replaced by a diagnostic at the outgoing check, not
  encodable, not sent, or lost to an error before the send) gives its
  `task_id` back. Both settings are strict integers with ceilings and
  command-line flags. `ttl_ms_from_payload` is
  replaced by `command_hold_ms`; `TaskDedupeCache.check_and_set` is replaced
  by `admit()` and removed, because it could not report a refusal;
  `TaskDedupeCache.release()` is new. The gateway README states what the
  dedupe does not do: a `task_id` is released when its hold ends (the
  contract sets no time bound, and the release is an open question), a
  restart forgets held ids, and an expired command is not refused at the
  gateway. This change went through five rounds of independent review
  before any merge was asked for, and was revised after each; the fifth
  found no defect in the code. At the fifth review the file
  `gateway/tests/test_command_dedupe_validity.py` held seventy-one tests,
  fifteen of them through the real `main()` receive loop, and 104 mutants
  were killed, among them every survivor the reviews found. The change was
  held on its branch from 2026-10-01 and is merged on the maintainer's
  selection of 2026-11-16. The merge adds five tests that call
  `process_message` alone and fail against the gateway before the change (76
  tests in the file); states the hold against contract 7.8 in the code, the
  gateway README, the ontology reference and the tests (the hold covers the
  window, measured on the gateway's clock, and is wider than it on purpose);
  and names both settings in `configs/README.md`. It moves the line
  citations into `gateway/src/gateway.py` in
  `tools/validation_guidance.yaml` and the handoff to where the text each
  named now stands, gives the four `gateway.py` citations of the
  `TASK_DUPLICATE` guidance entry the ranges their text stands on, and moves
  the gateway's line-count pin from 3424 to 3723 lines. Four guidance
  references name code the change re-indented or changed in place and are
  left as they were, for a reading by hand. Doctrine E1-06 stays open:
  questions 1, 2 and 6 stay the maintainer's, the selection does not answer
  3 and 5, and contract 7.8 answered 4 on 2026-11-02.

## [1.1.27] - 2026-10-27

- 2026-10-27 — **Contract 7.6 defines `last_seen_ts`.** The Fusion rules
  gain one bullet: "`last_seen_ts`: the `event.ts` of the latest contributing
  observation the fused estimate rests on; it is never later than the fusion's
  own `event.ts`." The field was listed in 7.6 and defined nowhere; the
  sentence writes down what the reference track projector emits for
  observations arriving in `event.ts` order; with a late-arriving observation
  the projector stamps the just-processed observation's time, a behaviour the
  planned relation check must rule on. The addition is a contract 2.1 patch (a
  first definition that tightens conformance, accepted by the maintainer on
  the record, 2026-10-27). Four shipped FUSION examples disagreed with the
  sentence and are corrected to their member observation's `event.ts`
  (profile-M, examples-1.0, profile-H, eo-chain), and one must-pass
  conformance vector carried the same shape (its `last_seen_ts` equalled its
  INFERENCE member's time) and is corrected the same way; the correlation
  example and the v1.1 example already agreed. The v1.0 lock-baseline contract
  anchor moves with a dated note; no schema, policy or validator byte changes.
  No check reads the relation yet; that check, with its own failing control,
  is its own branch (handoff item 2 (a)); the two inline test fixtures that
  carried the old relation, the guidance file's contract citations past the
  insertion point and this sentence were corrected in the records pass of
  2026-11-02.

- 2026-10-23 — **The CoT projection refuses an impossible position and an
  unbounded name.** A caller that translates a dialect itself and feeds the
  result straight to `zmeta_to_cot` never meets the validator; at v1.1.25 and
  v1.1.26 a position outside the schema's bounds (a maritime "position not
  available" sentinel of 91/181 among them) left as well-formed CoT at an
  impossible place, and a callsign or uid of any length left as given. A
  `lat` beyond ±90 or a `lon` beyond ±180 now refuses the event, and a
  callsign or uid longer than the new `max_name_chars` setting (default 256,
  a deployment default, not a limit any CoT document states) refuses it
  rather than cuts it; the bound applies to what is written, in code points,
  the derived callsign included, and the position comparison is exact, so a
  Decimal or numeric text a hair past the bound is refused too. The third
  gap the same read found, a character XML 1.0 forbids in an identity
  attribute, was already closed on `develop` by the 2026-10-01 hardening,
  and refused under `cds` since
  v1.1.26; it stays open at v1.1.25 and on the standard path at v1.1.26 until
  the next cut. Fourteen new tests: twelve fail on `develop` d1a503d, where
  the guards do not exist, with only the name constant defined there, and
  the two boundary cases pass as the positive control;
  every example `STATE_EVENT` projects byte for byte as before under both
  profiles. Adapter code only; no semantics change. On the maintainer's go
  of 2026-10-19.
- 2026-10-12 — **Records: four tensions booked, guidance gap (af), two
  documentation corrections.** Doctrine entries F4-01 to F4-04 record, for
  the maintainer, a deterministic detection's class between measured fact
  and inference, cooperative broadcasts received by relay against the
  routing table, the crosswalk and contract 24.4 (guidance gap (z)), a
  shipped adapter stamping send time against contract 5.1, and in-place
  promotion caps against sections 4.2 and 3.4; the handoff books guidance
  gap (af), carries the merge of 2026-10-11 in its state lines and adds a
  dated correction to its `translate:` sentence. The
  track projector README and `adapters/AUTHORING.md` now say that
  `identity_paths` takes `(label, tuple-of-keys)` entries and replaces the
  stock ADS-B and AIS pair, as the code does. No semantics change.
- 2026-10-07 — **Semantic contract: the section 22 class table names the
  conformance manifest's class.** The row that read `ZMETA-GATEWAY` now
  reads `ZMETA-GATEWAY-REFERENCE`, the class id `conformance/conformance_classes.yaml`
  defines and `tools/validate_conformance_classes.py` accepts; a claim
  written from the old table name was refused as
  CONFORMANCE_CLAIM_CLASS_UNKNOWN (booked 2026-08-23, ontology reference
  section 14, tension 1). No semantics change. On the maintainer's go of
  2026-10-07. This is the first edit to `spec/semantics-contract.md` since
  v1.1.20, so the release manifest's `semantic_contract_hash` (the
  semantic_contract group hash) changes at the next cut; until then the
  kernel gate's release-manifest mismatch lines on `develop` grow from six
  to nine (the contract file, the group and the top-level hash), and every
  consumer's pinned `contract_hash` stays that of its pinned tag. The
  reference gateway's startup `contract_hash` moves with this edit too. The lock-baseline anchor
  on the contract text moved with the edit under the same go, with a
  dated note beside it.
- 2026-10-07 — **Records: one more guidance gap booked and one crosswalk row
  corrected.** No behavior change. The handoff books gap (ae): FUSION_EVENT
  has no governed validity window, `valid_for_ms` being defined on
  TRACK_STATE and on commands only, so a producer's window on a FUSION_EVENT
  validates with no definition and, on the reading given to the consumer,
  goes under a namespaced vendor key until a second independent
  implementation needs a governed one. The advisory crosswalk's
  `geofence_alert` row no longer says an inference derives from track state,
  which the lineage policy does not admit as a parent of an inference.
- 2026-10-02 — **Records: a reference-gateway behavior is brought forward
  for the maintainer.** No behavior change. The running gateway drops a
  repeated non-command `event_id` for 300 s and keeps commands out of that
  cache, as it has since v1.0.4. An event of another type that reuses a
  forwarded command's `event_id` is therefore forwarded, and a lineage
  citation of that id that was refused for its parent's type is afterwards
  forwarded with no diagnostic. A command sent again under one `event_id`
  with a new `task_id` each time is forwarded each time, and the
  command-evidence entry for that id gains every label a copy carries that
  it does not already hold, with no limit on the entry. Both were
  reproduced through the real receive loop and are recorded in the handoff
  (current gaps, item 10) with the questions they raise.
- 2026-10-02 — **Records: five guidance gaps booked and record defects
  corrected in five places.** No behavior change. The handoff books five
  places the documents do not answer: how a promoted external track with no
  ZMeta parent is emitted, when both schema lanes require a parent id and
  the authoring rules forbid inventing one; a source clock known to be far
  from UTC, which the 60000 ms unknown-clock convention understates; a
  sensor that runs its own tracker; a carrier for how a position was
  derived; and TIME_STATUS having no declared place for the basis of its
  bound. Corrected: the doctrine log's C1 table showed C1-04 open after it
  was decided; doctrine A1-02 and the ADS-B adapter README classed every
  ground radar as 2-D; the adapter index named the wire format as the input
  of the CoT and KLV templates, which both take an already-decoded dict.
  Doctrine H1-05 gains a reader's report of what a TAK client does with
  `how`.
- 2026-10-01 — **A configured CoT `how` must have the shape of a CoT how
  token.** The standard profile wrote whatever `cot_config.how` held: an
  empty string went out as `how=""`, which the CoT base-event schema
  refuses, and a number or a list went out as its Python text. A value that
  is not one ASCII letter or digit followed by dash-separated groups of
  ASCII letters or digits is now a configuration error under every profile,
  so the gateway refuses to start and the adapter projects nothing. A
  deployment whose config holds such a value must correct it or remove the
  key. The CoT schema's own pattern is wider (it admits non-ASCII letters
  and a few symbols); a token that uses those is refused too. An absent or
  null `how` is still omitted, and the `cds` profile's stricter requirement
  is unchanged. The check is of the shape only. Four tests in
  `adapters/egress/cot/test_zmeta_to_cot.py` and one in
  `gateway/tests/test_gateway_cot_profile.py`.
- 2026-10-01 — **The CoT adapter's README states that the standard profile's
  default output is not schema-valid CoT.** With no `how` token in the
  config the adapter omits the attribute, and the CoT base-event schema
  declares `how` required. The README now says so, names what was read and
  what was not tested, and points a deployment that faces a schema-enforcing
  consumer at the config assertion. The adapter's behavior is unchanged; the
  default is an open question for the maintainer (doctrine H1-05, with the
  evidence recorded). The handoff also brings forward, with measurements, a
  candidate open since 2026-07-27: the gateway's validation state keeps
  every forwarded event in memory with no eviction.
- 2026-10-01 — **A claim about the `translate:` lineage transform is
  corrected.** The proposed `DIALECT_LABEL` entry, its roadmap candidate and
  doctrine U1-02 said every shipped ingress adapter stamps
  `translate:<schema_id>@<adapter_version>`. The ADS-B and AIS adapters stamp
  no transform, because a translated observation with no ZMeta parent cannot
  carry lineage; the CoT and JREAP templates stamp `promote:`; nine of the
  thirteen shipped ingress adapters stamp `translate:` on events that have
  parents, and two of those, MAVLink and SAPIENT, also stamp `promote:`. The
  spelling is the convention in `adapters/AUTHORING.md`; the contract
  requires a transform for translation steps and defines no spelling. The
  records now say so, and the dialect-label promotion question weighs the
  parentless case. Roadmap candidate `model-assurance` notes one producer's need for a
  model-weights digest against contract Section 11.4, with no status change.
- 2026-10-01 — **The shipped edge configs stop enabling failure modes the
  gateway never read.** `configs/edge-config.json` and
  `configs/edge-config-profile-L-lean.json` enabled `observation_timeout`,
  `deconfliction_offline` (with a command queue) and `fusion_instability`,
  and `timing_loss.gate_fusion_threshold`; the reference gateway reads only
  `timing_loss.enabled` and `timing_loss.confidence_reduction_factor`, so a
  deployment that copied either config believed it had command queueing and
  instability holds it did not have. The configs now carry only what the
  gateway reads, the gateway warns at startup for any other failure mode or
  member, and `gateway/tests/test_failure_modes_honesty.py` pins the shipped
  configs to the implemented set. The READMEs say so. Doctrine E1-05.
- 2026-10-01 — **A scope check of the five unreleased waves finds all of
  them inside ZMeta's defined scope, with fixes.** Three independent
  reviews against the North Star, the design gates, the change governance,
  the contract and the registry rules found no change that widens the
  kernel or the governed vocabulary; nothing under `schema/`, `policy/` or
  `spec/semantics-contract.md` changed since v1.1.26. Fixes:
  `tools/assemble_policy_dir.py` replaces only the tunable policy files
  (command-evidence, lineage, producer-authority, routing,
  timing-freshness) and refuses the files a variant must not redefine;
  `SEARCH_PATTERN` is risk-relevant with its carrier left to promotion;
  the `cds` documentation says the stale cap is new and unseen by the
  guard; the `send_stale` citation is corrected; decisions taken on the
  maintainer's delegated go carry the new doctrine status DECIDED
  (delegated), pending the maintainer's review.
- 2026-10-01 — **Two registry records from one deployment's needs; no
  vocabulary becomes valid.** On the maintainer's go of 2026-09-30,
  `RAW_DATA_ABSENT_STATUS` (proposed) records destroyed-with-receipt as a
  candidate ninth evidence state beside the eight of contract Section 9.4,
  and roadmap candidate `raw-data-absent-evidence-status` records the
  deployment's crypto-shred model as its first evidence, short of the bar.
  New entry `SEARCH_PATTERN` is proposed: an optional search-pattern
  object on a SEARCH_BOX command naming a search pattern inside the
  commanded area (an expanding square, a ladder, a sector), with its
  carrier left to promotion; it is risk-relevant, because a pattern steers
  the flown path, and a deployment carries it today under its own
  namespace.
  The registry now holds 68 entries, 11 of them proposed. Doctrine E1-03
  and E1-04. A design note, `docs/zmeta_event_signing_design_note.md`,
  scopes the event-signing branch: the closed root leaves a new root member,
  an envelope or a sidecar event as the carriers with normative force, every carrier
  first needs a canonical byte form and a defined signed view that excludes
  what a gateway legitimately stamps, and the note recommends that order,
  following the split the handoff records, without deciding whether the
  tripwire has fired.
- 2026-10-01 — **The CoT standard profile refuses values XML cannot carry
  honestly.** A control character or lone surrogate in the callsign or the uid
  produced a document no parser reads, a string `payload.geo` value reached a
  point attribute as given, and a non-numeric `default_ce` or `default_le` was
  written into every track. A point value must now be a finite number, a
  Decimal or wholly numeric text; an ellipse member must be a number; a
  forbidden character is replaced in `remarks` and refuses the event in an
  identity attribute; an output that does not parse to a point and a detail is
  refused; and a non-numeric or negative accuracy default is a configuration
  error under every profile, which stops the gateway at startup. A numeric
  callsign renders as its text instead of raising. Output for well-formed
  input is unchanged, and the frozen standard bytes still match.
- 2026-10-01 — **The CoT `cds` profile's `stale` never exceeds the event's
  own validity claim.** On the maintainer's go of 2026-09-30 (doctrine
  F3-03), `stale` is the earlier of the event's `ts` + `valid_for_ms` and
  the projection time plus the window, so the window caps a claim and
  never extends it, as contract Sections 14 and 4.2 require. An event whose
  claim has lapsed at projection is refused, or sent with that past stale
  when the deployment sets `lapsed_validity` to `send_stale`. The gateway
  counts the profile's two named refusals as `VALIDITY_LAPSED` and
  `AFFILIATION_ASSERTED` instead of `UNCONVERTIBLE`; `zmeta_to_cot` reports
  them through an optional `refusal` argument. No deployment option passes
  an asserted affiliation (doctrine F3-05). Roadmap candidate
  `coalition-release-export` records the 2026-09-29 guard validation as
  evidence, n=1 (doctrine F3-04). The standard profile's output is
  unchanged; its frozen-bytes fixture now claims 300 s of validity and was
  regenerated from the adapter as it stood before this change. This changes
  the `cds` output relative to v1.1.26 for any track whose claim is shorter
  than the window.
- 2026-10-01 — **A strict command posture ships as two policy variants and a
  tool that assembles them.** On the maintainer's go of 2026-09-30,
  `configs/policy-variants/command-evidence.strict.yaml` requires every
  COMMAND_EVENT to cite its evidence and refuses an unresolvable citation,
  and `configs/policy-variants/routing.command-origin.yaml` lets the
  automation producers (`retasking-engine`, `comms-deconfliction-*`)
  originate only SCAN_RF and CHANGE_SENSOR_MODE, while the human-origin
  producer keeps every task type. The reference `policy/` directory and its
  hash are unchanged. `tools/assemble_policy_dir.py` builds a deployment
  policy directory from the reference plus selected variants, lints it and
  prints the hashes to pin. `gateway/tests/test_command_policy_variants.py`
  pins each variant to the file it replaces and the closed set to the schema
  lanes, and runs the pair through the gateway pipeline with the reference
  policy as the control. Doctrine E1-01 and E1-02 record the costs: an
  operator's direct command must cite the event it acts on, and origin
  rests on the producer name the event declares.
- 2026-10-01 — **The questions the five upstream asks raised are decided as
  the routing proposed, and the registry wave merges into `develop`.** Doctrine U1-02
  moves from OPEN to DECIDED on the maintainer's go of 2026-09-30.
  `DIALECT_LABEL` stays `proposed` with its carrier open. Implementations
  from one organization count as one instance under the promotion bar.
  Live streams in `data_ref` remain a question for a `data_ref` branch.
  Roadmap candidate `event-signing-anti-replay` now lists
  `canonical-byte-form` in `depends_on`, because a signature over an
  undefined byte form proves nothing. Whether the signing tripwire has
  fired is not decided here. No entry changes status and no vocabulary
  becomes valid.
- 2026-09-28 — **Five upstream asks are taken through the registry and the
  roadmap, two open as new candidates, and none becomes valid vocabulary.**
  `DIALECT_LABEL` is proposed in `spec/extension-registry.yaml`, with roadmap
  candidate `dialect-label`: a future label naming the source dialect an
  admitted, schema-valid event was translated from, with its carrier left to
  promotion, which weighs first the `translate:` lineage transform that
  shipped ingress adapters stamp on events with real parents (corrected
  2026-10-01, see below). Roadmap candidate
  `canonical-byte-form` opens the float-width and determinism decision
  recorded as doctrine C1-07. The event-signing ask was already open under
  `EVENT_SIGNATURE`, `KEY_IDENTITY` and `event-signing-anti-replay`. The
  SENSOR_STATUS record notes the booked governed `payload.geo` member
  (doctrine F2-04), and the DATA_REF_MEDIA_METADATA record notes the open
  question of live-stream references against contract Section 9.3. The
  ontology reference's present-tense counts are brought up to date, and its
  section 13 registry row is corrected to the v1.1.25 value its heading
  names. Doctrine U1-01 and U1-02 record the go and the routing, with the
  questions left open (decided 2026-10-01, above).

## [1.1.26] - 2026-09-29

- 2026-09-29 — **The CoT egress adapter gains a `cds` profile, the shape one
  partner's cross-domain guard passed.** `cot_config["profile"]` selects
  `standard` (the default, unchanged, with a test that freezes its bytes) or
  `cds`: the standard projection reduced to the four detail children
  `contact`, `track`, `remarks` and `precisionlocation`, with `how` required
  as a deployment claim, `remarks` replaced by one fixed-template line of at
  most 200 characters whose honesty markers (`affiliation not asserted`, the
  confidence when it is a finite number in range, `2-D fix, altitude not
  asserted`) always survive the cut, no http(s) link anywhere in the event,
  point attributes in plain decimal notation, and `stale` set to the
  projection time plus a fixed window of 120 s unless the deployment sets
  `stale_window_s`. The profile refuses rather than sends: an event dated
  more than `max_age_s` (default: the window, which it may not exceed)
  before or after the projection time, one whose type asserts an
  affiliation, one whose standard string is not well-formed XML or does not
  parse to one point and one detail, one with a point attribute that is not
  a number, and one with an http(s) link outside `remarks`; the
  uncertainty-circle wrapper refuses under the profile. `validate_cot_config`
  refuses a config the adapter cannot run, including replay-display mode,
  a key the adapter does not read, and an attribution with a link of any
  scheme; the reference gateway calls it when it reads `cot.config`, so
  such a config stops the gateway at startup, and a mistyped `cot` block is
  now a configuration error rather than ignored. `zmeta_to_cot` and the
  circle wrapper accept a `now` argument for the projection instant, taken
  as UTC. The evidence is one deployment, one partner's guard, one day; the
  adapter README says what is and is not claimed, and the doctrine pressure
  log records the five tensions (cycle F3), three of them open in part, one
  against contract section 14. Fifty-six adapter
  tests and six gateway tests cover the profile,
  including validation against MITRE's public CoT event schema when a copy
  is available, and a mutation check of fifty-four behavior-changing
  mutants kills every one.

- 2026-09-28 — **The CoT egress uses a track's class as its CoT type only when
  the class parses as one.** `payload.class` is a free string in both schema
  versions, and a producer may carry an entity label there, such as a
  detector's `car`. `adapters/egress/cot/zmeta_to_cot.py` had used any class
  verbatim as the CoT `type`, so a label reached TAK as an invalid type, and a
  non-string class raised an error. A class that parses as a CoT atom type is
  still used unchanged. Any other class now goes out as `a-u-G`, which claims
  no affiliation, with the label prepended to `remarks` as one quoted token,
  so a label cannot pass for a remarks fragment of its own. A configured
  `default_type` that does not parse as a CoT atom type now falls back to
  `a-u-G` rather than being emitted verbatim or raising. The adapter README
  documents the rule, and ten focused tests cover it.
- 2026-09-28 — **The reference gateway's own identity on its diagnostics is
  configurable.** The producer name and node role that
  `gateway/src/gateway.py` stamps on every diagnostic it mints were hardcoded
  as `zmeta-gateway` and `GATEWAY`. They are now the settings
  `gateway_producer` and `gateway_node_role`, with matching command-line
  flags, and the defaults are the old values; `platform_id` stays fixed.
  `process_message` accepts a `gateway_identity` argument for a deployment
  that imports it. A configured identity is checked at startup against the
  loaded policy's roles and producer authority, and the gateway exits if its
  own diagnostics would fail its outgoing self-check. The default identity is
  never checked, so existing deployments behave as before. The gateway README
  documents the settings, and fourteen focused tests cover them.
- 2026-09-28 — **The reference gateway's own diagnostics survive its outgoing
  self-check on the 1.1.0 lane.** `gateway/src/gateway.py` stamps every
  diagnostic it mints `zmeta_version: "1.0"`, and its outgoing self-check
  validated that diagnostic against the schema the gateway was launched with.
  With `--schema-path schema/zmeta-event-1.1.0.schema.json`, the lane schema
  refused the "1.0" stamp, so every refusal reached the wire as a
  content-free `SCHEMA_INVALID`, and every warning on an accepted event
  reached it as a REJECTED diagnostic. Both named the id of a diagnostic that
  was never sent. The self-check now validates a diagnostic the gateway
  minted against the schema its own declared version selects, as contract
  section 2.4 requires, and still checks a forwarded producer event against
  the lane. The three diagnostic builders mark what they mint by returning
  `GatewayDiagnostic`, a `dict` subclass that encodes exactly like a plain
  dict; nothing decoded from the wire carries the mark. The v1.0 stamp is
  unchanged. The gateway now exits at startup if its `schema/` directory has
  no readable schema for the version its diagnostics declare, since the
  self-check would otherwise fall back to the lane without a word. Two
  further effects follow. On the 1.1.0 lane, metrics and the JSONL log no
  longer count a `SCHEMA_INVALID` violation, attributed to the gateway, for
  each diagnostic the self-check used to refuse, so violation counts there
  drop. A gateway launched with a copy of the v1.0 schema from another
  directory now checks its own diagnostics against this repository's v1.0
  schema instead of that copy. The TV-09 pins in
  `gateway/tests/test_violation_event_self_validity.py` now run on the v1.0
  lane, the 1.1.0 lane and the dispatching union schema. Six new tests cover
  every builder, the rule that the mark and not an event's content selects
  the schema, a diagnostic forged on the wire, byte identity on every output
  encoding, the receive loop end to end, and the startup check. The gateway
  README gains a Schema lanes section, and the lane notes in `README.md` and
  `tools/README.md` point to it.

- 2026-09-21 — **The repository states its open-specification terms where
  every visitor and every fork will see them.** A root `NOTICE` file, carried by
  every redistribution under Apache License 2.0 Section 4(d), records that the
  work has been public at this repository since 2026-01-17 with dated, signed
  releases since 2026-01-18, that the licenses granted are perpetual and
  irrevocable, that no party can obtain exclusive rights over the published
  material or withdraw it, that contributions are accepted only under Apache
  License 2.0 with its patent license, and that any portion which is a work of
  the United States Government carries no copyright in the United States.
  `CITATION.cff` gives GitHub a citable record of the current release, its date,
  and the license, credited to "ZMeta contributors". The README opens with a
  short open-specification paragraph that points at `NOTICE`, `IP_POLICY.md`,
  `TRADEMARK.md`, and the defensive publication. No governed artifact moves.

- 2026-09-12 — **The 1.1.0 ACOUSTIC arm accepts a linear-pressure level.**
  The arm requires `center_freq_hz` and a level in at least one of two
  forms,
  `spl_db` or `pressure_pa` with `pressure_statistic` (RMS, PEAK,
  PEAK_TO_PEAK), the pair present together or not at all and the pressure
  greater than zero, so a domain that publishes calibrated pressure rather
  than a decibel can emit on the 1.1.0 lane without manufacturing a
  number, while the guarantee that a level is present survives and a
  missing level names the pressure pair on the wire. This relaxes a required
  list on the experimental branch: every shipped 1.1.0 event stays valid,
  the locked v1.0 schema is untouched, and the one shipped acoustic
  example with a duration and no window now reads as a level at
  `event.ts` by the description rather than undefined. The `spl_db`
  description states that the level applies over `payload.t_start` to
  `t_end` when present and otherwise at `event.ts`, that it declares no
  amplitude statistic, and that `duration_ms` is event extent rather than
  a window; the `center_freq_hz` description states it asserts a dominant
  frequency, not a band. Registry: ACOUSTIC_PRESSURE_LEVEL, experimental,
  with the promotion bar stated as not met; the ACOUSTIC_FEATURE_CONTRACT
  definition names both carriers; the reserved-leak check gains an
  observation_feature_contract arm with a fixture; a roadmap candidate
  carries the tripwires for both acoustic entries and the held statistic
  marker. Guidance: the required-features rule now asks only for a
  frequency, and new `acoustic-missing-level`,
  `acoustic-pressure-without-statistic` and
  `acoustic-statistic-without-pressure` rules name the level forms and
  the pair binding; four fixtures pin the three new rules and the relaxed
  required-features rule, and nine schema fixtures pin the arm on 1.1.0
  and its absence on v1.0. An existing fixture that removed `spl_db`
  before adding a generic `power_db` was refused for the missing level
  after the relaxation rather than for `power_db`; it now keeps `spl_db`
  so the refusal reason is the one it pins.
  Doctrine entry F2-08 records the ruling and the corrections to the
  downstream evidence note it answered. The per-code remediation text for
  `INVALID_MODALITY_FEATURES` names both level forms; it had kept saying
  `spl_db` is required after the relaxation (merge review, 2026-09-12).
  The `level_reference` description and `schema/README.md` say the marker
  qualifies `spl_db` only and is inert on an event with no `spl_db`, a
  consequence of the relaxation recorded in F2-08 and held as live-test
  checklist question F2-Q1 under playbook discipline 10; doctrine entry
  F2-09 records the attribution-trailer disposition.

- 2026-09-10 — **Two experimental 1.1.0 markers from a live hydrophone,
  and the launcher can select its lane.** `features.level_reference`
  (SPL_RE_20UPA, SPL_RE_1UPA, DBFS, DB_RELATIVE) joins the ACOUSTIC feature
  contract on the 1.1.0 branch, absent meaning the existing dB SPL re
  20 uPa status quo, and the `spl_db` description now says the reference
  is declared; registry ACOUSTIC_LEVEL_REFERENCE, experimental, the same
  mechanism as RF `power_reference`, minted from an Orcasound hydrophone
  capture whose honest 1.1.0 form validated only by laundering dBFS into
  `spl_db`. `timing_quality.est_error_basis` (MEASURED, DECLARED_BOUND,
  CONVENTION_DEFAULT, UNRESOLVED) joins the 1.1.0 timing quality object,
  absent meaning no basis stated; registry TIMING_ERROR_BASIS, experimental,
  the live instance of R1-11-04. The locked v1.0 schema is byte-identical
  and rejects the timing key by its own closure; six discrimination
  fixtures pin both lanes. `tools/run_gateway.py` gains `--schema-path`,
  which the gateway already accepted, so the documented launcher can run
  the 1.1.0 lane or select by version (execution review 2026-09-08, finding
  D1-01); a red/green
  test proves the passthrough. Guidance: the acoustic structural rule is
  gated off the locked v1.0 lane after firing on a v1.0 event, and three
  rules are added from the live failure, with the first fixture for the
  structural rules and two new registry validator checks (list items must
  be strings; the top-level stamp cannot lag the newest entry). Doctrine cycle F2 records the rulings; the
  contract sentences are deferred to the post-lock contract pass because
  the contract file is byte-anchored.

- 2026-08-26 — **Validation guidance lands, and the field-evidence
  adjudications are recorded.** `tools/validation_guidance.yaml` is a new
  advisory file carrying remediation text for all 61 violation codes, each
  entry drafted against the primary sources it cites, adversarially refuted
  by an independent verifier, and re-verified in a second independent pass
  before graduation; `tools/validate.py` now prints the matching guidance
  line under each violation (once per code per run, suppressible with
  `--no-guidance`, degrading to silence when the file is absent), and
  `tools/explain.py` graduates the field-proven structural rules that
  diagnose event shape, wrong event class included, even on dialect input.
  Guidance is advisory by construction and by test:
  `gateway/tests/test_validation_guidance.py` proves verdict output is
  identical with guidance on and off, requires every registry code to carry
  a hint so a newly minted code must arrive with one, and pins the
  once-per-run behavior. The motivating evidence and rulings are recorded
  as doctrine log cycle F1: the `replay-synthetic-labels` tripwire is
  adjudicated fired on a second independent fielded deployment (recorded
  with its dialect caveat in `spec/future-branch-roadmap.yaml`, with a
  promotion blocker for the reserved replay records' droppable-label
  flags), chat is ruled in scope and evidence-gated, the `rssi`/`snr`
  zero-fill pair is booked as second-instance evidence for the
  `RF_ZERO_FILL_SUSPECTED` predicate question, and C1-04 closes with a
  recorded rationale and no mint. The guidance verification also surfaced
  three governed codes with no emitter anywhere in the stack
  (`OBSERVATION_HAS_CLASSIFICATION`, `INVALID_MODALITY_FEATURES`,
  `RF_WINDOW_MIDPOINT_INVALID`); their hints state that standing honestly
  and the finding is booked in the refinement handoff. No kernel vocabulary
  changed; the locked v1.0 schema and the semantic contract are untouched.

- 2026-08-23 — **The ontology reference lands, with the generated figure
  system behind it.** `docs/zmeta_ontology_reference.md` is a new advisory
  reference: what ZMeta is, then a status-marked map of every concept in
  the standard (NORMATIVE, ENFORCED, ADVISORY, FUTURE, DIVERGENT), a
  sixteen-item tension register of confirmed divergences between surfaces,
  and a what-is-true-today ledger. Every claim was verified against the
  primary source it names, and every enumeration was recounted from the
  machine-readable artifact rather than copied from a prose table.
  `docs/diagrams/generate_figures.py` grows nine data-driven figures
  (authority stack, promotion chain, true-today ledger, adapt-once
  arithmetic, translation pipeline, measured wire matrix, conformance
  proof surface, thin waist, and one display icon decomposed into its real
  event chain), each reading its numbers from the manifests, examples, and
  adapter estate at generation time, with parsers that raise on drift
  rather than rendering stale counts. The professional overview gains the
  category framing, complete adapter tables, a
  conformance-as-adoption-surface passage, and six figure embeds; the
  README gains the thin-waist figure, the complete runnable-examples list,
  and honest scoping of the Production-adapter provenance narrative.
  Evidence-backed corrections land on advisory surfaces: schema/README.md
  calls the v1.1.0 branch experimental rather than proposed, the field
  dictionary's `ts` and `t_publish` glosses now match the contract, the
  track-lifecycle guide states the stale-timing default correctly (the
  reference pack rejects), and the extension-registry prose ladder
  acknowledges its two adopted entries. Divergences that touch governed
  surfaces are recorded in the reference's tension register and booked
  rather than fixed; no governed artifact changed.

## [1.1.25] - 2026-08-13

- 2026-08-13 — **RF_ZERO_FILL_SUSPECTED is minted.** The RF analogue of
  the geo zero-fill check, from field evidence with credit to Barrett
  Downs (Torch): a line-of-bearing mapping zero-filled `bandwidth_hz` and
  `power_dbm` its source records never carried, and nothing RF-shaped
  objected. The trigger is the pair both exactly 0.0, and only the pair,
  re-adjudicated after the pre-cut verification pass measured that
  bandwidth-alone triggering would have failed the documented
  receiver-class sentinel (`bandwidth_hz` 0.0 beside a measured power,
  sanctioned in AUTHORING.md and emitted by five adapter families:
  kraken, moth, signalhunter, sapient, and the experimental adsb power
  path) under strict mode. The pair collides with nothing
  sanctioned, is inherently RF-family (no other feature family carries
  `power_dbm`), and is checked in payload, claim, and estimated_state
  feature blocks alike. Warn severity is the ceiling by construction,
  because the locked contract states the zero-fill prohibition for geo
  only (doctrine pressure log X2-04 records all three adjudications and
  the generalized-6.8 versioned-branch note). Ships across the registry,
  the semantics allowlist, the 1.1.0 schema reason-code enum, the
  validator, two bad-event corpus warn vectors, and unit tests. The
  locked v1.0 schema does not move: on the v1.0 wire the code rides the
  documented post-lock fallback (`GEO_ZERO_FILL_SUSPECTED`, the same
  zero-fill class at the same warn severity, the overload recorded
  deliberately in X2-04) with the minted code traveling natively in
  `metrics.diagnostic_code`, the byte-anchor guard having enforced
  exactly this path during the mint.
- 2026-08-13 — **Lockdown completion: the battery is single-sourced and
  the container path is verified.** The six documents defining the
  governed battery state the same four commands, with
  `tools/validate_future_roadmap.py` restored to every copy and the
  examples validator added where omitted; a new guard holds the canon and
  fails on omission, the direction the old check could not see. The
  containerized gateway wire path is verified at v1.1.24 and recorded in
  the live-test checklist. The worklog retention pass archives the
  pre-2026-08-10 resume-note entries verbatim. The release manifest is
  regenerated under the published v1.1.24 identity for the three hashed
  governance documents, per the post-release rule; published checksums
  are untouched.
- 2026-08-13 — **The apparatus audit's retire-or-keep decisions land.**
  Deployment bundles curate out the simulation harnesses and the demo
  wizard (the wizard stays in the dist bundle as onboarding), pinned at
  the builders' ignore seam; the one-test packaging module folds into the
  release-package suite; the r1_11 closure probe archives out of docs/;
  the two live runtime harnesses re-wire as a named checklist step for
  runtime-code cuts; the `s1_*`/`r1_*` process records are declared
  frozen with their evidence-pointer guarantee; and the records-currency
  guard documents its coupling to the r1_11 figures. Three keeps are
  recorded with reasons: the governed baseline (now load-bearing), the
  worklog archive (public history stays public), and the sim import
  boundary, whose drafted retirement condition inverted on inspection.
  The compat module pair closes as no-twin: the CLI wraps the library and
  both are referenced.
- 2026-08-13 — **First-contact guidance in the authoring guide.** A new
  section names the two classes that dominated the first external replay's
  rejections: product terms supplied as `event_subtype`, and offset-form
  timestamps. The slot-token guard now checks `event_subtype` and
  `event_type` vocabulary on lines that name those slots, so the new
  guidance (and any future prose like it) is verified against the schema
  enums rather than trusted.

## [1.1.24] - 2026-08-13

- 2026-08-13 — **The health-and-hygiene fix wave: the queued guards land
  and the stack relocks for field feedback.** The validate CLI now selects
  the schema lane from the event's declared zmeta_version and prints every
  violation, with its path whenever the defect is below the document root,
  so a nested defect names itself instead of printing the whole event
  dict; the union message survives only for events declaring no known
  lane, with a hint. `coerce_timing_quality()`
  degrades a supplied-but-invalid enum value (unknown time_source to
  UNKNOWN, unknown sync_state to UNSYNCED, error bound widened, with a
  whitespace-and-case fold first) instead of passing it through to fail
  schema validation far from its cause, closing the PR #8 timing-helper
  finding; a claim whose error bound is poisoned is never partially
  cleaned and passes through whole for downstream refusal; the authoring
  guide and adapter README now name the legal tokens exactly. New guards: the example conformance
  claims' `release_hashes` are asserted against the manifest beside them
  (the reader the v1.1.22 claims drift never had, doctrine X2-01 CHANGED);
  the changelog guard derives its worked-on date from the newest dated
  worklog entry and fails loudly on a stale sentinel instead of skipping
  (doctrine X2-03 CHANGED); the release-completeness gate requires the
  tracked signature set from v1.1.23 on, with checksums-only possible only
  through an attributed in-code exemption; author-facing prose naming enum
  tokens beside a vocabulary slot is checked against the schema (the check
  caught two more live instances of the GPS prose defect on landing); and
  both repo-wide markdown walkers share one snapshot-tree exclusion list.
  Publish-path hardening: `.gitattributes` pins release artifacts against
  line-ending smudge, and the checklist gains the no-branch-switch and
  verify-as-published steps that the v1.1.23 upload incident proved
  necessary. An RF zero-fill policy check is booked as a governed proposal
  (handoff item 19), not minted here.

## [1.1.23] - 2026-08-13

- 2026-08-13 — **PR #8 merged: the first fully external fix wave lands.**
  The force-pushed branch was re-reviewed end to end before merge: the three
  accepted commits are byte-identical to the first review, the withdrawn
  fourth proposal left zero residue across policy, claims, manifest, and
  export surfaces, and the full battery reproduced the contributor's
  reported tallies exactly. The held proposal's disposition is recorded in
  the doctrine pressure log (cycle X2): the need it identified, registry
  discoverability of the metrics-only timestamp-plausibility diagnostic, is
  acknowledged and queued for an in-house solution on a non-governed
  surface, with credit to Barrett Downs.

- 2026-08-12 — **Claims and signing errata recorded; release checklist
  hardened.** `docs/release_claims_errata.md` records the stale
  `release_hashes` shipped in every published v1.1.22 bundle, with corrected
  values and reproduction. Doctrine pressure log cycle X2 opens with three
  entries covering the hash-pin-as-currency refutation, the signing decision
  that was never made, and the changelog guard's contributor-boundary skip.
  Dated corrections land on the R1-11 audit's refuted claims finding and on
  the refinement handoff's two false signing passages.
  `RELEASE_CHECKLIST.md` gains the `--update-claims` step, requires the
  signing decision to name the release authority and date, and requires key
  existence to be re-derived at each cut. This wave landed 2026-08-12
  without its changelog entry; it is recorded here at the merge wave
  (doctrine log X2-03, second instance).

- 2026-08-11 — **Three documentation and scan-consistency fixes from
  external verification (Barrett Downs, Torch).** The governed-document
  profile scan now excludes stale copies under
  `.claude/worktrees/`, the profile-projection README lists the two implemented
  risk and external-promotion failure codes it omitted, and the SAPIENT README
  uses the `COORDINATE_SYSTEM_UNSPECIFIED` omission reason emitted by the
  adapter. The two README corrections include set-equality tests that detect
  missing, extra, or misspelled entries. The PR #8 review originally referred
  to four fixes; maintainer review held the fourth proposal because its runtime
  diagnostic is intentionally outside policy severity machinery, so this
  branch records the three accepted fixes.

## [1.1.22] - 2026-08-10

- 2026-08-10 — **The apparatus audit's fix wave: the kernel gate becomes
  one named flag, the corpus gains the A1-02 vectors it lacked, and the
  release tooling closes the traps the audit caught.** An apparatus-wide
  audit (114 items, four retirement questions each, with a catch-record
  evidence pass) found the growth mechanics broken rather than the check
  inventory bloated, and this wave lands its no-decision-needed fixes.
  `validate_conformance.py --kernel-gate` is now the single named form of
  the full kernel protection gate (`KERNEL_GATE_CHECKS` is the one
  authoritative list, pinned by an equivalence test), and the eleven
  current-facing copies of the ten-flag command string now carry the
  alias, so adding a sub-check stops requiring synchronized edits across
  every document that quotes the command. The conformance corpus gains
  the declared-2D coverage an adopter could not previously verify: one
  must-pass vector generated through the real AIS adapter and three
  must-fail vectors pinning the A1-02 coherence arms (2D beside alt_m,
  2D beside geo_status AVAILABLE, VERTICAL_UNAVAILABLE beside a 3-D
  geo), all expecting SCHEMA_INVALID. The command-evidence half of that
  coverage gap is recorded as backlog item 16: the corpus runner does
  not wire the command_evidence policy today, so those vectors need a
  governed-tool change first. The release tooling closes both traps from
  the audit's live catch: the package build step documents
  `--release-state formal_release`, a new test refuses a built package
  whose self-described state disagrees with the manifest, and
  `sign_release_artifacts.py` refuses to checksum a package zip staler
  than its package directory instead of silently keeping it. Also: the
  Makefile packet-size target matches CI's stronger flag form, the docs
  index gains the seven files it was missing (the machine-parsed
  process-records section is the repo's one working retirement
  mechanism, so the index it depends on has to be current), the
  records-currency guard excludes the gitignored `local/` folder, and
  the audit playbook's one-third introduction cap is reclassified from
  active machinery to a written backstop per its own 2026-07-30 watch
  item. The audit report itself is a private maintainer record; its
  decision items are backlog item 17.

- 2026-08-10 — **The altitude-datum class is swept across every remaining
  adapter surface, and every confirmed instance is fixed.** A fix proves
  its instance, and this class had already needed three appearances, so
  the twelve surfaces beyond MAVLink (ingress, egress, command, and
  projector) were audited against the C1-01 standard, with each finding
  adversarially verified through three independent lenses: 21 findings,
  20 confirmed, 1 refuted. The confirmed set: the KLV ingress mapped a
  generic decoded `alt_m` to canonical while MISB ST 0601's dominant
  altitude tags are MSL (the boundary now names the datum, with the
  tag-to-key table and sensor-position referent in the README); the JREAP
  ingress still carried the legacy `alt_m` fallback the MAVLink fix
  names as the laundering class; the CoT ingress promoted the 9999999.0
  unknown-altitude convention as a real altitude claim and now degrades
  it to the declared 2-D form, reads the egress sibling's
  `<geo_dimensionality>` marker for the round trip, and refuses the
  marker-beside-real-altitude contradiction; bladerf, eo-cv, moth and
  kraken accepted datum-unverified caller or telemetry altitudes and now
  degrade them with the vertical preserved under datum-named
  non-canonical keys, with `alt_hae_m`-style qualified keys as the only
  canonical paths; the MAVLink command egress ran no altitude walk over
  `risk_adjudication` records under `allow_flagged=True` and now walks
  the whole built mission; the SAPIENT ingress emitted an undocumented
  `omitted_reason` spelling and now emits the documented
  `COORDINATE_SYSTEM_UNSPECIFIED`; and the teaching surfaces
  (example-vendor exemplar, AUTHORING.md, template README) taught the
  unqualified mapping and now teach the boundary rule, including a new
  "datum-unlabeled plausible values" residue class. The adapter-harness
  fixtures moved to the qualified keys, a governed-corpus change.
  signalhunter and the SAPIENT location path came back clean with
  evidence. Doctrine C1-12 records the sweep and the standing lesson:
  the apparatus verified each fix was done, and nothing verified a fix
  was done everywhere it applied. Behavior-changing for deployments
  feeding datum-unqualified altitudes to the swept adapters, which move
  from a false 3-D position to an honest 2-D one.

- 2026-08-10 — **The doctrine log opens with a reading rule, and the
  crosswalk speaks PROV.** Two external reviews in ten days read the
  published pressure log as a defect inventory. The log now opens with
  "How to read this log" (entries are point-in-time, the heading's
  status marker is authoritative, terminal bodies describe resolved
  past states), the C1-09 remedy, with the entry left open until the
  next survey tests whether the header changes the reading. The
  vocabulary crosswalk gained the W3C PROV section both reviews asked
  for: `lineage.based_on[]` to `prov:wasDerivedFrom`,
  `lineage.transform` to a `prov:Activity` label, non-goals stated.

- 2026-08-10 — **The MAVLink ingress stops publishing a mean-sea-level
  altitude as canonical HAE.** Contract 6.2 is a `SHALL`: canonical
  altitude is Height Above Ellipsoid, and an adapter ingesting MSL "must
  convert them or omit canonical `geo`". The template did neither. Its
  own docstring described its `alt_m` input as "metres AMSL", it wrote
  that value unconverted into `payload.geo.alt_m`, and the decoder took
  it from `GLOBAL_POSITION_INT.alt`, which MAVLink defines as height
  above mean sea level. No geoid model ships here, so the value could not
  be converted and should not have been published. The two datums are now
  separated at the decode boundary: `GLOBAL_POSITION_INT.alt` decodes to
  `alt_msl_m` and can never reach canonical geo, while
  `GPS_RAW_INT.alt_ellipsoid` decodes to `alt_hae_m` and is the only
  value admitted to `payload.geo.alt_m`. When only MSL is available the
  horizontal fix is still real, so the position is emitted as the
  declared 2-D form (`dimensionality: "2D"`, `geo_status:
  VERTICAL_UNAVAILABLE`, `zmeta_version: "1.1.0"`) with the reported
  value preserved as non-canonical `quality.mavlink_alt_msl_m`. The
  legacy `alt_m` input key is read as MSL, so an existing caller degrades
  to the honest form rather than continuing to publish a wrong-datum
  claim. This is the third appearance of the altitude-datum class: the
  July 2026 audit found it in a fielded stack, the ADS-B ingress was
  hardened to refuse it at the source and says so on its face, and this
  template was the same class left unfixed in the same repository.
  Doctrine C1-01. Behavior-changing for MSL-only MAVLink deployments,
  which move from a false 3-D position to an honest 2-D one.

- 2026-08-10 — **An unparseable `event.ts` now produces a diagnostic
  instead of silence.** The v1.1.20 release notes stated that the X1-01
  closure landed "at both lawful layers", the schema pattern and a
  gateway plausibility window counting an implausible `ts` on every
  `zmeta_version`. The window returned before comparing anything when the
  timestamp could not be parsed, which is exactly the malformed class the
  locked v1.0 lane still admits, so a v1.0 event carrying `ts="garbageZ"`
  passed schema validation clean and produced no runtime signal at all.
  The gateway now records its existing `EVENT_TS_IMPLAUSIBLE` warning for
  that case with `direction: "unparseable"` and no delta. No new
  violation code was minted: the occurrence rule reserves governed
  vocabulary for a third instance, and an unparseable timestamp is
  honestly implausible. The published notes are not rewritten; the
  correction is recorded in `docs/release_notes_errata.md`. Doctrine
  C1-02.

- 2026-08-10 — **The governed conformance corpora gain the
  malformed-timestamp class they never carried.** Every record in the
  two must-fail corpora was parsed against the v1.1.0 structural pattern
  and exactly one had a non-conforming `event.ts`, the UTC-offset form
  that even the weak `Z$` pattern rejects, while the contract-to-stack
  crosswalk marked the requirement "Enforced" and cited that corpus as
  its evidence. Twelve v1.1.0-stamped vectors were added covering a
  garbage string, a bare `Z`, an out-of-range year, an impossible month,
  an impossible hour and related shapes, each expecting `SCHEMA_INVALID`.
  No v1.0-stamped equivalents were added, because the locked schema
  deliberately accepts them and a fixture asserting otherwise would
  misstate the lane; `conformance/README.md` records that asymmetry. The
  crosswalk row now describes enforcement by layer instead of citing a
  corpus that did not carry it. Doctrine C1-03.

- 2026-08-10 — **A format checker that validated nothing is removed from
  a dozen call sites.** `format_checker=FormatChecker()` was passed at
  the gateway's central validator factory, the adapter template that new
  adapters are copied from, and ten test harnesses. It validated nothing
  for `date-time`, because `jsonschema` registers no checker for that
  format unless the separate `rfc3339-validator` package is installed and
  no requirements file declares it. `date-time` is the only format
  assertion in the ZMeta schemas, so removal is behavior-neutral and the
  `pattern` on `$defs/utcDateTime` remains the real gate. Declaring the
  dependency was considered and deferred: it would make the format
  genuinely enforce and close the v1.0 residual at the validator layer
  without moving locked bytes, but it would also begin rejecting v1.0
  producers whose timestamps are currently tolerated, which is a fielded
  behavior change. Doctrine C1-08.

- 2026-08-10 — **The ADS-B adapter stops silently minting UUIDv4 event
  ids.** An `ImportError` fallback aliased `uuid4` to the name `uuid7`,
  so a copy of the adapter without `zmeta_uuid` minted v4 identifiers.
  The schema pattern pins the version nibble, so these failed closed,
  but at the schema boundary with an opaque pattern error rather than at
  the adapter with a legible message, and a `# pragma: no cover` marker
  meant no test exercised the path. The fallback now raises with a
  message naming the RFC 9562 requirement and the ways to supply a
  generator, and three tests cover it.

- 2026-08-10 — **Cooperative-mesh gap detection gets a roadmap home.**
  Sequence counters were booked only as a security concern, under future
  mesh trust and the `event-signing-anti-replay` candidate, whose
  tripwire fires on "deployments requiring an adversarial trust boundary".
  The need is not adversarial: a cooperating node losing events on a
  degraded link leaves the consumer unable to tell, and that tripwire will
  never fire on it. The repository already measures the consequence, in
  the two-node quickstart's record of `drops=0` alongside a consumer
  clearly missing events. A distinct `cooperative-stream-gap-detection`
  candidate now carries the need with its own tripwire. Doctrine C1-05.

- 2026-08-10 — **`tools/validate_future_roadmap.py` returns to the gate
  battery.** It existed from v1.1.13 and was dropped from the per-release
  command set at v1.1.16, so the governed artifact that records what
  ZMeta has deliberately not built was the one surface no gate read. It
  is now wired into the `validate-kernel` target, its own
  `validate-roadmap` target, and CI.

- 2026-08-10 — **Four current-facing documents stopped under-disclosing.**
  `schema/README.md` stated one timestamp rule for both branches and named
  only the two forms that actually fail on v1.0; it now splits the
  branches and states that the locked lane accepts any string ending in
  `Z`, with the lock-doctrine reason. `README.md` and the professional
  overview said the four encodings "decode back to the identical
  canonical JSON" without the qualifier the two normative documents
  attach, that equality is field and value equality and ordering is not
  semantic. `spec/field-dictionary.md` still described `error_ellipse_m`
  as the only canonical geo extension nine days after `dimensionality`
  shipped. The CoT egress README told readers that installing a
  `FormatChecker` would close a gap it cannot close. Each of these
  invited a specific misreading in an external technical review, which is
  the evidence they were unclear rather than merely terse. Doctrine C1-09.

- 2026-08-10 — **Doctrine cycle C1 opens with ten entries.** Seeded by an
  independent technical review comparing ZMeta against CoT, MISB ST 0601,
  STANAG 4676, OGC/ISO OMS, W3C PROV, Sparkplug B, MAVLink, ASTERIX, C2PA
  and CloudEvents. Three entries are decided or minted above. The
  remaining open ones: fusion and state uncertainty cannot express a
  correlated distribution and the gap was unbooked anywhere (C1-04,
  decision-due); per-event signing provably cannot be met in the outer
  rings because the event root is a closed object, which Design Gate 6
  does not acknowledge (C1-06); float width is unspecified, so both
  shipped CBOR backends satisfy the determinism rules and emit different
  bytes for the same event (C1-07, decision-due); an outside reader
  treats a published pressure log as the defect list, which made the
  review systematically stale on recently fixed items (C1-09); the
  MAVLink fix leaves an asymmetry where an absent altitude refuses while
  an unusable one degrades to 2-D (C1-10); and lineage cycle prevention
  covers self-reference on the promotion path but no multi-hop cycle
  (C1-11).

## [1.1.21] - 2026-08-09

- 2026-08-09 — **The identity gate is documented where a cold-start
  author will actually hit it.** A new integration whose sensor does not
  broadcast a subject identity passes every validation surface and then
  sees an empty TAK screen with no error: CoT projects STATE_EVENT only,
  and the track projector refuses identity-less observations by design.
  That silent wall is now documented at the three surfaces such an
  author (or their AI agent) reads: adapters/AUTHORING.md gains the
  "From A Green Ladder To A Display" section with the identity decision
  table, the failure signature (`refused_no_identity`), the
  identity_paths widening route and its B1-01 sensor-position warning,
  and the honest display options for anonymous detections; the README
  adapter section gains the "if TAK shows nothing" callout; the
  projector README documents widening and its warning. No behavior
  changes; the limit itself stays recorded as deliberate.

- 2026-08-09 — **Doctrine cycle B1 opens: the referent of observation
  `geo` is unstated, and the record now says so.** The contract never
  states whose position `payload.geo` is on an OBSERVATION_EVENT, and
  every shipped ingress adapter answered the question itself: subject
  position (adsb, ais, sapient), sensor position (kraken, moth, bladerf),
  omitted-with-an-ad-hoc-home (signalhunter), or unqualified (klv, the
  example-vendor reference), with eo-cv preferring the subject and
  labeling its sensor fallback. The track projector reads the subject
  convention and is protected from placing tracks on sensors only by its
  narrow identity-path list. Entry B1-01 records the full evidence table
  with file:line citations and the maintainer's 2026-08-09 disposition:
  the doctrine entry lands now, and the one-line normative sentence (geo
  is the subject's position) waits for a governed wave that also brings
  the sensor-position adapters into conformance, because landing it today
  would make fielded adapters retroactively non-conforming with no home
  for a sensor's own position.

- 2026-08-09 — **A1-01 runs its experimental split: power declares its
  reference.** The v1.1.0 experimental branch gains
  `features.power_reference` on RF observations (`DBM_ABSOLUTE`, `DBFS`,
  `DB_RELATIVE`; absent keeps the contract 7.4 calibrated-dBm status quo),
  registered as POWER_REFERENCE (experimental, maintainer-directed
  2026-08-09). The ADS-B reference adapter emits either form by flag:
  `rf_power_reference=True` produces RF-modality observations for entries
  carrying `rssi`, with `power_dbm` holding the dBFS value and its
  reference declared beside it under a forced 1.1.0 stamp; entries
  without `rssi` keep the NETWORK form, and default output is
  byte-for-byte unchanged. The registry entry records on its face that
  the in-repo instances are same-origin and do not meet the independence
  bar: this is the experiment that gathers consumer evidence, not a
  promotion. The doctrine log's A1-01 entry stays OPEN with the
  disposition recorded; the fielded kraken adapter is deliberately
  unchanged. Four new adapter pins cover the flagged form, the
  rssi-less fallback, default-path stability, and the enum refusing an
  undeclared token.

- 2026-08-09 — **The R1-11-01 Class B batch: three reason codes minted,
  diagnostic-first on the wire.** Maintainer adjudication at the forced
  occurrence count closes the reuse-vs-mint class: `NON_FINITE_VALUE`
  (fail) and the command-evidence pair `COMMAND_EVIDENCE_UNRESOLVED`
  (warn) / `COMMAND_EVIDENCE_PROHIBITED` (fail) enter
  `policy/violation-codes.yaml`, `policy/semantics.yaml`, and the 1.1.0
  schema's SCHEMA_VIOLATION enum. The locked v1.0 enum cannot grow and
  every gateway wire diagnostic is stamped v1.0, so the wire posture is
  diagnostic-first: the wire keeps the documented legacy code
  (`SCHEMA_INVALID` / `LINEAGE_PARENT_UNRESOLVED` / `LINEAGE_MISMATCH`,
  mapped by the new policy key `schema_violation_v1_0_wire_fallback`,
  applied by `build_violation_event`/`build_warning_event`) and carries
  the minted code in `metrics.diagnostic_code`; validator-layer JSONL
  diagnostics carry the minted code natively, which is where operators
  filter. No fielded v1.0 consumer sees a changed byte in `reason_code`.
  The require_evidence refusal keeps `LINEAGE_MISMATCH` on the record as
  a policy-strictness refusal outside the adjudicated pair. Test pins
  move with the codes red-first across the non-finite family, the
  command-evidence family, the risk-mode lint, and the reason-code
  sweeps; the E2E pins now assert the fallback pair on the wire.
  Doctrine log R1-11-01 and H1-08 close MINTED; VW-17 records partial
  satisfaction with the pairing difference stated. The tree opens the
  v1.1.21 identity with this batch (manifest, governed baseline against
  the v1.1.20 tag, and the full release-currency surface set), with
  artifact completeness deliberately red until the notes, report, and
  checksums land at cut prep.

- 2026-08-09 — **Records pass: the log catches up to v1.1.20, and the
  packet gate starts meaning what it says.** Doctrine log entries whose
  implementing waves landed in v1.1.20 move to terminal (SIM1-05,
  R1-11-08); R1-11-07 records its fourth class survival; the A1-02
  promotion record gains a post-cut erratum stating that the "two
  independent implementations" citation does not meet the registry's
  independence definition (same codebase, author, organization) and that
  the promotion rests on the 2026-08-02 maintainer adjudication and the
  readiness audit's maritime finding. `docs/release_notes_errata.md` is
  new: the published v1.1.20 release notes describe the reversed
  lock-restoration state as final (the shipped v1.0 schema is
  byte-identical across the release and keeps the subtype consistency
  block; every claim generated from the tree). The checklist A1-02 item is
  ticked as overtaken by promotion, with the render check carried forward.
  `tools/measure_packet_size.py` gains `--validate` (schema legality,
  version-mapped from each event's own stamp, before any byte is counted;
  the required-field-strip refusal and the passing gate corpus are pinned
  in gateway/tests/test_encoding_cli_refusals.py) and its help now states plainly
  that unvalidated byte counts are not legality; the Makefile
  `measure-packets` gate runs `--validate` and moves from the arbitrary
  240 to the documented 236-byte reference bearer budget, with the reason
  named in a comment. `spec/compact-binary-mapping.md` records the
  measured fact that decimal quantization saves zero bytes under the
  fixed-width reference float encoding, so precision reduction is an
  honesty lever, not a size lever.

## [1.1.20] - 2026-08-03

- 2026-08-03 — **The pre-cut panel's fix wave: enforcement catches up to the
  adopted extensions, and two egress honesty gaps close.** The whole-range
  fresh-eyes panel (8 independent lenses, adversarial verification, register
  at `docs/v1_1_20_precut_panel_register.md`) confirmed eight findings; the
  MAJOR/MODERATE set is fixed here, red-first. (1)
  `policy/profile-precision.yaml` and both projection validators now enforce
  what the registry's adopted ERROR_ELLIPSE_M and GEO_DIMENSIONALITY entries
  claim: `payload.geo.dimensionality` and `payload.quality.geo_status` are
  immutable under profile projection, `payload.geo.error_ellipse_m` is
  preserve-or-compact with precision ceilings at M and L, and the
  unconditional `alt_m` requirement gains the A1-02 branch in
  `tools/validate_projection.py`, the copy that demands projected-event
  presence (found only when the first fix attempt in
  `tools/validate_precision_policy.py` failed to make the fixture pass:
  the same defect class one call-stack layer deeper; the attack pass then
  proved the precision-side copy inert under its removal semantics and it
  was restored unconditional with the semantics documented). A declared-2D
  STATE_EVENT now survives conformance; a projector stripping the
  declaration, the token, or the ellipse is caught; stripping the
  declaration and `alt_m` together is caught twice. Nine new precision
  fixtures pin all of it, and `tools/check_compat.py`'s CoT advisory now
  matches the adapter's real skip-versus-sentinel behavior. At the cut
  itself, the pre-tag `sha256sum -c` step caught the manifest builder
  writing platform newlines, which made the on-disk manifest disagree
  with the signer's LF-normalized hash on the exact machine that uploads
  the asset; the builder now writes LF explicitly, so the raw hash and
  the normalized hash agree on every platform.
  (2) CoT egress learns dimensionality: a declared
  2-D STATE keeps the wire-required `hae` sentinel for TAK compatibility but
  now emits a structured `<geo_dimensionality>` detail element carrying the
  declaration and `geo_status` token, so a consumer can tell declared-no-
  vertical from unknown-vertical; the ambiguous no-token case is
  byte-identical to before; the 2-D-with-`alt_m` contradiction refuses at
  the adapter boundary as it already did in SAPIENT. (3) The gateway never
  emits a diagnostic its own outgoing validation refuses:
  `build_violation_event` derives TASK_ACK reason-code legality from the
  loaded policy, so a PROFILE_MISMATCH on a COMMAND_EVENT now reaches the
  wire as a schema-valid SYSTEM_EVENT carrying the true reason code and the
  rejected command's real `original_event_id`, instead of a generic
  SCHEMA_INVALID pointing at an internal never-transmitted UUID. The class
  is closed for every non-TASK_ACK-legal code at every call site: the
  attack pass caught the main-loop rebuild site still omitting the policy,
  and an AST call-site enumeration test now pins that no
  `build_violation_event()` call can be written without `policy=` or an
  explicit `force_schema_violation=True`, alongside the sweep test over
  every stampable reason code. (4)
  Docs: the README Integration Notes section describes this release instead
  of the previous one, the release-focus bullet names the release's one
  breaking change, `release/README.md` and `RELEASE_CHECKLIST.md` point
  checksum verifiers of pre-v1.1.20 tags at the errata doc, the README
  quick-reference `validate.py` command matches its example file's profile,
  and the ts-plausibility rationale cites contract 3.1 instead of the
  unrelated 5.7. The v1.1.19 Integration Notes are archived verbatim below
  instead of repeating the v1.1.17 loss.
- 2026-08-03 — **Phase 4: the documentation describes the stack the push
  built.** The README's Current Release section no longer attributes the
  working tree's governed delta to the published v1.1.19 tag: it states
  plainly that the generated sentence reports main, ahead of v1.1.20, and
  that the published tag changed one governed artifact. schema/README
  carries the six-token geo_status vocabulary, the declared-dimensionality
  form, the four coherence arms, and the adopted registry status of both
  extensions. AUTHORING's all-or-nothing geo rule is scoped to the locked
  v1.0 lane with the v1.1 exception stated. The trailing-Z timestamp claim
  in the CoT and JREAP egress docs is scoped to v1.0, with the v1.1
  structural shape noted. JREAP gains a loss-notes register mirroring
  SAPIENT's, closing the asymmetry where it silently dropped the promoted
  ellipse that CoT projects and SAPIENT documents dropping.
- 2026-08-03 — **The SAPIENT boundary fixes the interop run demanded.**
  Ingress: classification and behaviour entries no longer carry
  observation-denylist key names into the vendor extension at any nesting
  depth (the per-entry `confidence` becomes `native_confidence`, value
  preserved as the producer claim it is), and INFERENCE_EVENTs stamp
  `node_role: GATEWAY` as policy requires instead of the always-refused
  EDGE. Egress: a declared 2-D STATE now exports a SAPIENT DetectionReport
  without a `z` key, resting on a verified proto fact (the dstl Location
  message marks x and y mandatory and z not) and confirmed on the wire by
  the independent Java harness accepting the z-less detection; the
  2D-with-alt_m contradiction refuses instead of exporting a laundered z.
  JREAP distinguishes a declared 2-D geo from the ambiguous no-token shape,
  which now refuses; KLV already carried the 2-D form byte-for-byte and is
  pinned so it stays that way. The SAPIENT test suites now run emitted
  events through the real gateway validators, closing the schema-only
  coverage gap that let both ingress defects ship. The gateway metrics
  summary is now timer-driven, so an idle gateway reports on schedule
  instead of reading identical to a wedged one.

- 2026-08-03 — **A vessel reaches the map: the A1-02 2-D form flows end to
  end.** AIS emits declared 2-D canonical geo (`dimensionality: "2D"`, no
  `alt_m`) with `geo_status: VERTICAL_UNAVAILABLE` and a conditional
  `zmeta_version: "1.1.0"` stamp for every message with a usable position;
  barometric-only ADS-B does the same through the same mechanism, pressure
  altitude staying native; the track projector accepts 2-D observations and
  produces 2-D `FUSION_EVENT`/`STATE_EVENT` pairs. The measured consequence
  that opened doctrine A1-02 (a clean AIS observation projecting to zero
  tracks) now measures two-dimensional tracks. Positionless output on both
  adapters stays byte-stable v1.0. A third coherence arm refuses
  `UNAVAILABLE` beside a present geo. The contract carries the normative
  text (sections 21.1 and 21.8, per the section 20.4 adoption checklist),
  and the registry adopts `ERROR_ELLIPSE_M` and `GEO_DIMENSIONALITY` as
  formal v1.1.0 vocabulary, both risk-relevant with their required notes.
- 2026-08-03 — **A timestamp must look like time (doctrine X1-01,
  closed).** The v1.1.0 `utcDateTime` pattern enforces structural calendar
  shape, killing the year-0001 and month-88 corruption classes while
  staying a shape gate rather than a calendar. The gateway gains a
  config-gated, warn-only `event.ts` plausibility window
  (`ts_plausibility_horizon_ms`, default 24 h, 0 disables) counted as
  `EVENT_TS_IMPLAUSIBLE` with direction, delta and horizon in details,
  per the contract's assignment of cross-event plausibility to the
  runtime layer. The locked v1.0 schema is untouched.

- 2026-08-03 — **The lock has a dated birth certificate, and the restoration
  below is reversed on it.** The contract scout surfaced section 7.3's
  normative subtype mandate, and forensics dated the lock's two candidate
  baselines: the 2026-04-26 "Locked" stamp predated the real hardening,
  and the 2026-05-07 lockdown audit is the baseline every verification
  since descends from, older than all fielded adoption. Maintainer
  adjudication: the lockdown audit is the lock. The v1.0 schema returns
  byte-exact to its enforcing form, the subtype consistency block standing
  as lawful enforcement of contract 7.3; the v1.0.5-era free-form record is
  pre-lock history, pinned INVALID in `gateway/tests/test_v1_lock_baseline.py`,
  which also anchors both the contract text and the v1.0 schema by hash so
  moving either is an on-record adjudication. The contract carries a lock
  provenance note dating its own hardening. Yesterday's open question is
  answered by the contract itself: the discriminator match is v1.0 law.
- 2026-08-03 — **A position with no vertical is sayable on v1.1
  (A1-02, maintainer-approved shape).** Canonical geo gains a declared
  dimensionality on the v1.1.0 branch: absent means 3D so every existing
  event validates unchanged; `"2D"` declares a horizontal-only position and
  prohibits `alt_m`. `quality.geo_status` gains `VERTICAL_UNAVAILABLE`,
  with the description now stating that geo_status describes the canonical
  geo object. Two coherence arms block the lies in both directions: the
  token without a present 2-D geo, and a 2-D geo claiming `AVAILABLE`.
  Nine pins, red-first. The locked v1.0 schema is untouched.
- 2026-08-03 — **Wave 1 of the v1.1.20 push.** The release signer hashes
  text assets on line-ending-normalized content, and
  `docs/release_checksum_errata.md` records the exhaustively generated
  blast radius of the old behavior: 16 wrong checksum entries across 15
  published tags (v1.1.0, v1.1.6 through v1.1.19); published files stay as
  published, corrected values are on the record, v1.1.20 onward is correct
  at source. The ADS-B NACp ellipse moves to `payload.geo.error_ellipse_m`
  with the formal member spellings, stamped `zmeta_version: "1.1.0"` on
  exactly the events that carry it, ellipse-free output staying v1.0;
  CoT egress stops zero-filling missing ellipse members into remarks and
  precisionlocation. Conformance grows: two `ais-*` harness fixtures
  generated from the real adapter, four negative promotion pins for
  jreap-ingress and mavlink, the Profile L payload-budget table
  regenerated from the measurement tool, and the ADS-B fixture regenerated
  to pin the conditional stamp itself. The signalhunter and track-projector
  fixtures are the documented constructed-object carve-out and were not
  faked.
- 2026-08-02 — **The locked v1.0 contract is restored.**
  *[Reversed 2026-08-03 by the entry above: the baseline this entry
  restored to was the premature April stamp, not the lock. Left as
  written because it records what was believed and done at the time.]* The v1.1.0 release
  had silently added a per-event-type `event_subtype` vocabulary into the
  locked v1.0 schema, narrowing a contract that promised any non-empty
  string: a record from the v1.0.5 tag's own example corpus
  (`event_subtype: "RF_OBSERVATION"`) stopped validating, and the corpus
  copy was later edited to match, hiding the breach. Found by running the
  stronger form of the schema gate during the X1-02 one-time inventory;
  maintainer-adjudicated the same day: restore. The consistency block is
  removed from the v1.0 schema; the controlled vocabulary remains in the
  v1.1.0 schema, where producers opt into it. The exact v1.0.5-era record
  is embedded verbatim in `gateway/tests/test_v1_lock_restoration.py` and
  must validate forever; the v1.0 schema byte-identity pin is re-anchored
  at the restored bytes and moving it now requires an on-record
  adjudication. One conformance fixture and four tests that pinned the
  unlawful rules moved to the 1.1.0 stamp. Recorded open question, not
  silently resolved: whether the locked contract's own subtype-discriminator
  sentence independently mandates the match rule for v1.0 (the same
  question applies to the post-lock `subtypePayloadMatch` block, which
  rejects nothing in the historical corpus and was left untouched).

- 2026-08-02 — **An unnamed producer can no longer assert an authoritative
  track.** The `state-projector-*` wildcard is removed from
  `policy/producer-authority.yaml` (maintainer-adjudicated). It authorized any
  producer matching a broad glob to emit `STATE_EVENT`s with no
  external-promotion evidence and no named identity, and no reference
  component used it; the reference track projector runs as `fusion-*`. A
  deployment that runs a state projector now names its producer in policy
  deliberately, as `configs/policy-variants/producer-authority.strict.yaml`
  already does. Breaking for any deployment that relied on the glob: rename
  or add a named producer stanza. Refusal pinned red-first in
  `gateway/tests/test_state_projector_wildcard.py`.
- 2026-08-02 — **Readiness-audit fix wave, every fix demonstrated red
  first.** ADS-B gains an altitude plausibility band (a garbled -9999 ft
  Mode S altitude was becoming canonical `alt_m` below sea level with no
  flag) and stops leaking out-of-range coordinates into native features.
  Kraken, moth and signalhunter gain the non-finite screens the other
  adapters already had; a NaN PSD bin in signalhunter was silently flipping
  the computed bearing 180 degrees, and now refuses the frame before bearing
  math. The MAVLink command translator refuses a `COMMAND_EVENT` carrying
  gateway risk-adjudication records by default; the explicit `allow_flagged`
  opt-in translates it with the records stamped into the MissionIntent, so a
  soft-flagged command no longer becomes a clean intent. Gateway
  `metrics.jsonl` entries carry a bounded `details` field plus `event_id`
  and `producer` where available, the metrics line states `cot_enabled`, the
  `SCHEMA_INVALID` diagnostic truncates instead of echoing a 10 KB payload,
  and the startup banner prints the CoT destination. `deploy/README.md`
  documents the env-var override path the compose files actually use, with
  a verification section; the old text sent a stranger to edit config
  fields the container command silently overrides. `adapters/AUTHORING.md`
  teaches the residue classes Claude-authored adapters shipped with, adds
  the cooperative-broadcast layer row, and steers authors to the
  mapping-pack route. `tools/convert_encoding.py` refuses hostile compact
  input with a one-line diagnostic on decode, matching the encode side.
- 2026-07-31 — **AIS ingress hardened by the pre-push cold read.** Message 27
  carries its own not-available sentinels, speed 63 and course 511, and the
  adapter was carrying them as clean motion data; both are refused now, scoped
  to message 27 because 63 kt is a real Class A speed. Speed and course gained
  range guards, so values the AIS fields cannot encode (a negative speed, a 720
  degree course) are dropped as corruption rather than carried as claims. A
  present but impossible time channel refuses the message instead of borrowing
  another clock: fourteen `rxtime` digits must parse as a calendar moment, an
  epoch `timestamp` below 2000-01-01 is not epoch seconds, and one far outside
  datetime range no longer kills the whole `translate_stream` batch with an
  uncaught OSError. `translate_stream` accepts any iterable including a
  generator, which previously produced an empty list with no error, and raises
  for a non-iterable. The timing test pins the exact governed fallback rather
  than only `!= LOCKED`. 64 colocated tests; the 14 new ones were demonstrated
  failing on the unfixed adapter first. The changelog check's red demonstration
  also moved from a commit-message attestation into an in-tree mutation canary.
  A cold attack pass on the wave then closed its own residue: a single message
  dict or a string passed where a stream belongs raises instead of reading as
  an empty sea, and message 27's speed bound is its own field's 0 to 62 kt
  rather than the Class A 102.2. 68 colocated tests after the residue commit.
- 2026-07-31 — **AIS ingress adapter** (`adapters/ingress/ais/`). Decoded AIS
  position reports (types 1, 2, 3, 18, 19, 27) into `OBSERVATION_EVENT`s, from
  AIS-catcher JSON on the same RTL-SDR dongle as ADS-B. Every AIS observation
  omits canonical geo, because a surface vessel has no height above the
  ellipsoid and substituting sea level would assert a measurement nobody made;
  the real position is demoted to named native features. The standard's
  not-available sentinels (lat 91, lon 181, speed 102.3, course 360, heading
  511, second 60 to 63) are refused rather than carried. Declared codes stay
  codes: MMSI, ship type and navigation status never become a ZMeta identity or
  classification. 49 colocated tests.
- 2026-07-31 — **A1-02 has its second independent implementation and clears the
  promotion bar.** AIS is the total case rather than a variation on ADS-B: every
  vessel, every message. Measured and pinned in a test, a schema-valid AIS
  observation whose identity resolves cleanly and whose position is exact
  projects to zero tracks, because a track requires canonical geo. A third facet
  is recorded with it: the `geo_status` vocabulary has no token for
  "horizontally known, vertically absent", so both adapters report `UNAVAILABLE`
  for a position that is known and present in the native features.
- 2026-07-31 — **SIM1-05 corrected, and the correction is the lesson.** An
  external comparative survey independently reached the same conclusion as the
  previous day's rep, that ZMeta cannot carry positional uncertainty on a track.
  Both were wrong. `ERROR_ELLIPSE_M` is a registered, approved,
  schema-implemented extension allowed on `STATE_EVENT` on the v1.1.0 branch,
  carrying semi-major, semi-minor, orientation and an optional probability
  level. Only the locked v1.0 kernel carries none, which makes this an
  adoption-path question rather than an expressibility gap. One real defect
  survived: the ADS-B adapter writes `semi_major_m` inside the free-form v1.0
  quality object while the v1.1.0 formal contract spells `semi_major`, which is
  what the CoT reader looks for. The wrong spelling fails v1.1.0 validation
  loudly, and on the non-validating CoT path the remarks render a fabricated
  zero-size ellipse, a published-code defect now queued in the handoff.
- 2026-07-31 — **Doctrine cycle renamed S1 to SIM1.** The original identifiers
  collided with the historical `S1-01A` to `S1-19` work-item series, which
  includes a completed item also called S1-05. 33 references moved; the
  historical series was not touched.
- 2026-07-31 — **SAPIENT export requirements documented.** The egress refuses a
  track whose `track_id` is not a ULID unless the caller supplies an
  `object_map`, which is correct because minting identity per report would
  destroy track continuity, and which silently produces nothing for the track
  projector's broadcast-shaped ids. It also fills `classification[].confidence`
  and never `detection_confidence`, because a ZMeta event carries one confidence
  and filling both would assert a detection-existence claim it never made.
- 2026-07-30 — **Track projector: a sensor that names itself can reach a map.**
  `adapters/projector/track/` is a third adapter category, ZMeta in and ZMeta
  out, that associates observations whose subjects broadcast an identity into
  tracks and emits the `FUSION_EVENT` plus `STATE_EVENT` pair a COP needs. CoT
  projects `STATE_EVENT` only, so an ingress adapter alone produced valid ZMeta
  and an empty map: five clean ADS-B observations traversed two nodes and
  produced zero CoT. The same snapshot now produces two tracks on the wire.
  Fusion rather than external promotion, because promotion imports a track
  another system computed while fusion is one you associated. `confidence` is an
  operator-asserted constructor argument with no default: the kernel requires it
  and a cooperative broadcast supplies none. ADS-B `icao24` and AIS `mmsi`
  identity paths ship; 29 colocated tests.
- 2026-07-30 — **A containerized node could not deliver anything it produced.**
  `forward.host` and `cot.host` are `127.0.0.1`, correct on a host and wrong
  inside a container, where it is the container's own loopback: the send
  succeeds, nothing can read the destination, and no error is raised. A
  container reported `recv=722 fwd=722` while a receiver on the host saw zero.
  Both Compose files now pass the destinations on the command line, where they
  override the config. `gateway/tests/test_container_egress_overrides.py` pins
  the precedence the fix rests on.
- 2026-07-30 — **The two Compose files can run on one host.** Both published
  `5555:5555/udp`, so the second failed to bind. Host ports are now overridable
  through `ZMETA_EDGE_PORT` and `ZMETA_GATEWAY_PORT`.
- 2026-07-30 — **Deployment simulation harnesses.** `tools/sim/two_node.py` and
  `tools/sim/throughput.py` stand up real gateway nodes and report what actually
  arrived, with a control mode that measures the zero case rather than assuming
  it. `gateway/tests/test_sim_boundary.py` asserts that nothing governed imports
  or invokes them, so they stay extractable into their own repository. The scope
  question is doctrine log SIM1-04.
- 2026-07-30 — **Field-path documentation corrected against what the stack
  actually does.** The metrics line cannot appear for a finite replay at any
  interval setting, because it is emitted from the datagram path; a profile
  mismatch refuses loudly on the data path and silently on the console;
  `drops=0` does not mean nothing was lost, since loss above capacity happens
  upstream of the process; and `tools/replay.py --loop` forwards nothing after
  its first pass because event dedupe is keyed on `event_id`.
- 2026-07-30 — **Doctrine log cycle SIM1**, five entries, all OPEN, nothing
  minted. SIM1-05 needs a maintainer decision and was corrected on 2026-07-31:
  a v1.0 `STATE_EVENT` carries no positional uncertainty, so the 30 m ellipse
  ADS-B derives from `nac_p: 9` reaches TAK as the unknown-accuracy sentinel,
  but the v1.1.0 branch already carries it as a registered approved extension.
  It is an adoption-path question, not an expressibility gap.

## [1.1.19] - 2026-07-28

- 2026-07-28 — **PUBLISHED.** Annotated tag on `0eebb43`, eight assets,
  checksums-only. Published assets were downloaded back and verified against the
  published `SHA256SUMS_v1.1.19.txt`. The cut was made twice: the first tag was
  created before the publish-path validations had run, `--package-dir` then
  failed on a package built at the prepare commit against a manifest that had
  moved four hours later, and because tagging is what makes checksums immutable
  the fix was correctly refused in place. The tag was deleted before anything was
  published and the cut redone. **Run every publish-path validation before the
  tag exists.**
- 2026-07-28 — **Release artifact completeness is machine-checked.**
  `gateway/tests/test_release_artifact_completeness.py` generates the required
  per-release set (`RELEASE_NOTES_`, `VALIDATION_REPORT_`, `SHA256SUMS_`) and
  asserts it for the current release and every release since the convention
  began at v1.1.0. This cut was found carrying only its release notes through a
  validating manifest, a validating package, a green battery and green CI,
  because the rule had lived only as manual checkboxes.
- 2026-07-28 — **A stale release package can no longer acquire a pinned
  checksum.** `release/sign_release_artifacts.py` refuses to write checksums when
  a package directory exists and fails `validate_release_package.py
  --package-dir`, invoking the governed validator rather than reimplementing it.
  Three paired tests, including one asserting the refusal comes from the
  validator rather than from the directory merely existing.
- 2026-07-28 — **Documentation voice pass across 40 current-facing files**, prose
  only: 300 em dashes to 1, plus inversion-for-emphasis, rhythm bolding and
  metaphor-for-statement. No structure, ordering, facts, claims or code changed,
  verified by a structural invariant check against the pre-pass tree. Governed
  and manifest-hashed files were computed and excluded. Adopted as the repo
  standard in `CLAUDE.md`, which was brought to the standard in the same commit.
- 2026-07-28 — **Doctrine log cycle X1** (recorded, nothing minted). **X1-01**:
  `event.ts` is unconstrained by the kernel beyond a trailing `Z` — `format:
  date-time` is annotation-only under 2020-12, so `garbageZ` and a bare `Z`
  validate; the `FormatChecker` mitigation named in two adapter READMEs cannot
  work as shipped, since `jsonschema` registers no `date-time` checker without
  `rfc3339-validator`. Egress adapters refuse such events; consumers reading
  `ts` are unprotected. Escalated for v1.1.20, which is therefore
  behaviour-changing rather than additive. **X1-02**: a weaker check keeps
  standing in for a stronger one that exists. **X1-03**: the rule retiring
  never-fired rules inverts for constitutional rules, which succeed by silence.
- 2026-07-28 — **ADS-B ingress adapter** (`adapters/ingress/adsb/`), the first
  cooperative-broadcast adapter and the release's largest addition.
  `dump1090`/`readsb` `aircraft.json` → `OBSERVATION_EVENT`, for any decoder
  `adsbcot` supports. It refuses to invent three things: a position (a Mode S
  target with no `lat`/`lon` is a real detection, emitted positionless), an
  altitude datum (`alt_baro` is pressure altitude and never becomes `alt_m`),
  and a calibrated power. NACp maps to a **declared** containment radius;
  absent, no bound is invented. 17 unit tests, 3 harness fixtures, ladder
  green, adapter conformance 51/51. Default producer `rf-sensor-adsb-01`
  matches a reference wildcard so an author does not hit the producer-authority
  wall on their first run.
- 2026-07-28 — **doctrine log cycle A1**: three places where a real thing
  cannot be said in the current alphabet, each with an instance beyond ADS-B so
  no fix would be an accommodation for one source. **A1-01** `power_dbm` is a
  required RF feature but `dump1090` reports dBFS — and
  `kraken_to_zmeta.py:160` already writes `"power_dbm": rssi_db` where its own
  docs call that field "RSSI dB", because the spec leaves no third option.
  **A1-02** all-or-nothing `geo` discards good 2-D positions; AIS is sharper,
  since a vessel has no meaningful altitude ever. **A1-03** `lineage` requires
  `based_on`, so an original observation cannot record what it was translated
  from. Recommendation for all three is a **declaration, not a subtype** —
  constrain the meaning, not the source. The adapter's `NETWORK` modality is
  labelled a workaround, not a design.
- 2026-07-28 — the **stock two-node pair could not deliver one event**
  (`c2668af`, corrected in `7422780`). Edge was Profile L, gateway Profile H,
  and profile matching is exact equality, so the documented quickstart dropped
  100% of traffic silently at the network layer. The first remedy set the
  gateway to L — which is the one profile that excludes `OBSERVATION_EVENT`,
  i.e. everything an ingress adapter emits, leaving no node an adapter author
  could point at. Both nodes are now **H**, verified live: an observation is
  accepted at H and refused at L and M.
- 2026-07-28 — the **adapter-in-an-hour claim had a 30–90 minute wall**: a
  correct adapter failed on `PRODUCER_NOT_ALLOWED` and the entire fix was
  renaming the producer to match a wildcard, which nothing surfaced —
  and the worked example readers are routed to is individually allowlisted, so
  it passes where theirs will not. `AUTHORING.md` §7 now carries the wildcard
  table and says so; the diagnostic names the policy file and the patterns; and
  `tools/validate.py` prints violation messages, so the wall explains itself at
  ladder step 2 rather than step 3.
- 2026-07-28 — **contract hashes were platform-dependent** in two independent
  ways: raw-byte reads (line endings) and `sorted(rglob("*"))` (case-insensitive
  on Windows, byte-order on POSIX). The quickstart makes hash equality the
  interoperability gate and says to STOP when they differ, so a Windows edge and
  a Linux GCS running identical code were told to halt on a false signal. Both
  closed; this tree now produces the same hashes measured in a Linux container.
  A text-suffixed non-UTF-8 file falls back to raw bytes rather than aborting
  gateway startup.
- 2026-07-28 — `requirements-dev.txt` was one line (`pytest`) with no
  `-r requirements.txt`, so the documented dev install produced 48 collection
  errors.
- 2026-07-28 — **PC-12 reversed on measurement.** The dist bundle briefly
  shipped no toolchain, on the premise that those tools import the reference
  gateway; measured, that is true of 12 tools (8 of the 16 the manifest hashes), and removing the rest left dist
  unable to validate the hash manifest it still ships. dist keeps `tools/` and
  carries its own generated `BUNDLE_NOTES.md`. The edge/gateway bundles gained
  `release/zmeta-release-manifest.yaml`, without which both shipped bundle
  builders could not start; nine of ten conformance flags now exit 0 from a
  built edge bundle.
- 2026-07-28 — the bundle-coverage pin now asserts against **built bundles**
  rather than the builders' source text, which a plain `shutil.copytree` had
  defeated; and `BUNDLE_NOTES.md`'s tool list is **generated** rather than
  typed, after three places in one commit carried three different numbers.
- 2026-07-28 — the compat-carrier check now enumerates tracked **and**
  untracked-but-not-ignored files. Tracked-only could not see a new file until
  it was staged, so the battery passed locally and CI failed on the commit —
  the mirror of the gitignored-file defect that motivated tracked-only.

- 2026-07-28 — **the first content-currency guard did not work and was
  replaced before release.** An independent five-lens panel run before tagging
  showed it passing a "Release focus" bullet carried forward wholesale from
  v1.1.16 — the exact defect it existed for — after two one-word edits.
  Backticking the version number satisfied "names something this release
  introduced", because the rule was really "a backticked string in the current
  notes and no earlier notes"; and the governance-claim check knew one
  phrasing, so *"Schema, policy, and event vocabulary are unchanged"* evaded
  it, as did five further paraphrases the reviewer found in one pass. Both
  rules tried to infer truth from prose. The replacement follows
  design gate 5 (`CLAUDE.md`, advisory) — structure is authoritative, free
  text is a projection — note the citation: the design gates live in
  `CLAUDE.md`, the contract defines no numbered gates, and citing it as though
  it did is the same defect as the gate-4 miscitation above, created while
  correcting it. The mechanism: the governance sentence is **computed** by
  `tools/release_focus_facts.py` from the release manifest against the new
  committed `release/governed-baseline.yaml`, and must appear **verbatim**, an
  allowlist rather than a blocklist of phrasings (the B-01 lesson, reached
  again by the same road); The second rule, which tried to judge whether the
  bullet named something this release introduced, was **removed** rather than
  patched a third time — a version literal satisfied it, and with nothing added
  it drew from the same set the mandatory sentence enumerates. The resulting
  gap is deliberate and stated in the code: stale prose beside a true generated
  sentence passes.
  Red-demonstrated against the panel's actual evasions. The baseline is
  committed rather than derived from git because CI checks out without tags,
  so a `git show v1.1.18:` comparison would have passed vacuously there —
  the same failure class again. **Stated limit:** an author who keeps the
  generated sentence and writes a contradicting paraphrase beside it still
  ships the contradiction.
- 2026-07-28 — **`tools/export_policy_json.py` now passes `allow_nan=False`.**
  A YAML `.inf` or `.nan` in any policy file emitted bare `Infinity`, which is
  not JSON — `JSON.parse` throws on the whole file — while every gate stayed
  green, because Python reads `Infinity` back as `float('inf')` and the
  verbatim pin, the freshness pin and the manifest hash all agreed the file
  was fine. Silent corruption aimed exactly at the non-Python consumer the
  artifact exists for. Found independently by two reviewers; it was the only
  silent member of the class.
- 2026-07-28 — PC-09 **closed, not deferred** (superseding the deferral
  recorded a commit earlier). Every hashed artifact now ships in every bundle
  with no exception list: the declared `process_governance` group (`AGENTS.md`
  first among them — `README.md` tells clone users to read it and no bundle
  contained it), the conformance corpus in the dist zip, the release templates
  the shipped tooling consumes, and `release/governed-baseline.yaml`. Raising
  the coverage pin from directory to path granularity found three more gaps;
  fixing those found thirteen more, including the dist zip shipping
  `validate_conformance.py` without the nine sub-validators its flags invoke.
  The dist builder now copies the `spec` and `tools` trees rather than
  enumerating files, with a build-residue ignore.
- 2026-07-28 — **known limitation, pre-existing, NOT closed:** those
  sub-validators import the reference gateway at module load and the dist
  bundle still does not carry `gateway/`, so running them from the dist zip
  fails on import. Recorded rather than fixed inside a cut; the edge and
  gateway bundles are unaffected. Same for `conformance/conformance_classes.yaml`,
  which references five `docs/` process records a bundle deliberately does not
  ship, so `--conformance-classes` fails inside every bundle.
- 2026-07-28 — findings **PC-10** and **PC-11**, previously in commit messages
  only. PC-10: the governance-claim check could not tell quoting from
  asserting, so the notes' own corrective quotation of the false v1.1.16 claim
  would have licensed the README to assert it. PC-11: `tools/README.md`'s
  worked release commands were unpinned, went stale during the cut, and were
  caught only because another pin counts how many current-facing formal builds
  it can see and refuses to run on fewer than four. Both fixed; the pre-cut
  review produced **eleven** findings, not the nine recorded earlier.
- 2026-07-28 — doc-claim corrections found by the panel: `export/README.md`,
  `tools/export_policy_json.py` and this file cited *"semantics-contract gate
  4"*, but the design gates live in `CLAUDE.md`, which is advisory and
  non-normative — an advisory doc cited as normative, inside the artifact whose
  premise is that governed sources are authoritative. `README.md` routed
  readers to integration notes for "v1.1.11 through v1.1.18" when v1.1.17's
  section was overwritten by the v1.1.18 cut and never archived. The errata
  below said v1.1.17 "added two policy files" when it **amended** two existing
  ones — an overstatement inside an errata about overstatement.
- 2026-07-28 — **process note, recorded because the decision to tag depends on
  it.** The v1.1.19 pre-cut review was initially run by the author over his own
  range, which meets the cut tier's coverage but not playbook discipline 6
  (author is not grader). The independent panel that followed found the guard
  failure, the silent `Infinity` corruption, the bundle-coverage gaps and the
  stale records above — none of which the author's own two passes had caught.

> The consumer-access and verification-integrity cut. One new artifact —
> the governed policy as verbatim JSON, for consumers that cannot read
> YAML — and the guards that answer why several current-facing claims in
> this repository were wrong while every check was green. Both came from
> outside: a fielded deployment advancing its ZMeta pin reported a defect
> in our published records, and the same review surfaced the reason it had
> been hand-copying governed data. No schema, policy data, or
> event-vocabulary changes; the locked v1.0 kernel is unchanged.

- 2026-07-27 (post-cut) — `dd5def7`: post-cut sweep of the edits made
  during interruption-affected stretches; two cosmetic defects closed (a
  stranded parenthesis in this file's v1.1.18 entry, a stray lint
  directive in `gateway/src/validators.py`), manifest and claims
  regenerated. The published v1.1.18 assets carry the pre-sweep bytes;
  the fix rolls forward from main per the released-assets rule.
- 2026-07-27 (closeout) — records closeout: after-action entry for the
  cycle, doctrine-log archival sweep (eight terminal entries) and three
  recurrence-threshold decisions put to the maintainer, playbook rule
  scoring, handoff restructure and retention pass, and the
  finding-record dispositions.
- 2026-07-27 (post-closeout) — README front matter and structure
  (`a8fcc7b`, `4cb3f3c`). It now leads with the value proposition — the
  adapt-once thesis, the "ZMeta at a glance" graphic, five reasons to care,
  the semantic-pipeline diagram, and the encoding-size chart — with a direct
  pointer to `docs/zmeta_professional_overview.md` for evaluators. All three
  visuals already existed in `docs/img/` and were reachable only from deep
  inside that overview; none was newly drawn or duplicated. Reordered to
  pitch → field evidence → what it is/isn't → design goals → the ten-minute
  proof → role routing → reference, and the two duplicate quickstart blocks
  merged into one. Six historical per-release Integration Notes sections
  (v1.1.11–v1.1.16) moved verbatim into this file under **Historical
  Integration Notes** — they were 39% of the README and sat between the pitch
  and every piece of reference material. Net 598 → 395 lines with nothing
  lost. Also documents the one-time Windows fix
  (`git config --global core.longpaths true`): a clone into an already-deep
  directory can fail checkout on the 260-character path limit, which reads as
  a broken repository rather than a local setting. Verified alongside it that
  a fresh clone of `main` runs clean for a new user (1420 tests, gate exit 0,
  manifest validates, examples 51/51) — so no clone-a-tag instruction is
  needed for ordinary use; the tag matters only for byte-exact verification
  against published assets.
- 2026-07-27 (errata, P2-01) — **the published `v1.1.17` and `v1.1.18` trees
  carry a stale README "Release focus" bullet.** It describes v1.1.16's
  external bladeRF capture corpus and asserts "No schema, policy, or
  event-vocabulary changes" — true of v1.1.16, and false of both releases
  that inherited it. v1.1.17 added `ENCODING_UNSUPPORTED`,
  `BEARING_FRAME_UNLABELED`, and `NON_FINITE_CONFIDENCE` to the **locked v1.0
  schema's** `reason_code` enum, the `TIME_STATUS.state` enum to the v1.1.0
  schema, amendments to `policy/semantics.yaml` and
  `policy/violation-codes.yaml` (both pre-existing; neither added),
  and 148 normative lines to `spec/compact-binary-mapping.md`; v1.1.18 added
  `policy/command-evidence.yaml`. Each tagged tree's own
  `release/RELEASE_NOTES_v<version>.md` is accurate, so the tagged v1.1.18
  tree contradicts itself — **the release notes, not the README, are the
  authoritative record of what a cut changed.** `main` has been correct since
  the post-closeout README pass (`a8fcc7b`); the published assets and their
  checksums are immutable and are not rewritten, per the released-assets
  rule. A consumer advancing a pin across these releases must re-derive any
  hand-maintained copy of the governed vocabularies rather than trust that
  sentence. Reported by a downstream consumer advancing its own pin, not
  found here — and recorded as a **near miss, not an incident**: that
  consumer worked from the release notes and diffed its consumed surfaces
  directly, so the README is what disagreed with its evidence rather than
  what misled it. The trap was live and a disciplined process stepped around
  it. That is an argument for the guard, not against it — the next consumer
  may read the bullet instead of the diff — but the record should not claim
  a casualty it did not have.
- 2026-07-27 — the release-currency guard now pins CONTENT, not only version
  literals (`gateway/tests/test_release_currency.py`, live-queue item 8 and
  the direct P2-01 remediation). Two checks: the README release-focus bullet
  must name at least one backticked artifact that the current release's notes
  introduce and no earlier release's notes mention — a bullet copied forward
  wholesale cannot satisfy that, while an honest backward reference such as
  v1.1.18's mention of the inherited `TIME_STATUS.state` enum still can — and
  any negative governance claim it makes must appear verbatim in those same
  notes. Both are pinned red-first against the carried-forward bullet exactly
  as it shipped in the v1.1.18 tag, kept in the test as its fixture, because
  four pins earlier in this cycle proved vacuous when some other gate was
  doing the refusing. Prose staleness was machine-invisible; it no longer is.
- 2026-07-27 — **the governed policy is now readable without a YAML parser.**
  `export/policy/*.json` is a generated, verbatim JSON projection of
  `policy/*.yaml` — one file per source, same name, same data, nothing
  renamed, filtered, or interpreted — produced by
  `tools/export_policy_json.py` and hash-pinned in the release manifest under
  the new `policy_json_export` artifact group. Authority is one-directional
  per design gate 4 (`CLAUDE.md`, advisory): `policy/*.yaml` remains the source of truth, a
  hand-edited JSON file is a stale file rather than policy, and `--check`
  fails on it. Motivated by P2-01's second finding: a fielded consumer was
  mirroring the semantics-contract §7.7 STATE denylist in TypeScript and
  re-verifying that alignment by hand at every version advance. Copying was
  not a discipline failure — vendoring a YAML parser or hand-copying were the
  only two options this repo offered a non-Python consumer, and a hand-copy
  of governed data is a private dialect forming around the honesty
  primitives. Deliberately not a curated bundle: folding the schema's
  controlled vocabularies in alongside would mean judging what a consumer
  needs, creating a third artifact that can drift from both parents.
  `policy_bundle_hash` is unchanged by the addition, which is the invariant
  that keeps a derived artifact from perturbing a governed one. Pinned by
  `gateway/tests/test_policy_json_export.py`: freshness, per-file semantic
  equality against the YAML, coverage in both directions, agreement between
  the generator's hash function and the manifest's, and manifest pinning —
  with the drift pins exercised against a synthetic repo root, so they are
  known to fail on the bad state rather than only observed to pass on the
  good one.
- 2026-07-27 — `policy/README.md` now names `command-evidence.yaml` and
  `profile-precision.yaml`, and a test pins that list against the directory.
  Both were governed files the pack's own file list did not mention — found
  while adding the export pointer, and the same machine-invisible prose
  staleness as P2-01: every hash and version pin stayed green while the
  human-readable index of the pack sat two files behind.
- 2026-07-27 — **doctrine: a verification that cannot fail is not a
  verification** (doctrine log **P2-D1**, terminal status CHANGED). The
  tension is not that vacuous pins happen; it is that playbook discipline 5
  already forbade them and seven still occurred, across three surfaces —
  five test pins (one of them *inside the fix for* another), the adapter
  harness's own vacuous-pass in shipped tooling, and a hand-run red-first
  probe this session whose substitution never matched, so it mutated nothing
  and reported success. A rule stated, believed, and quoted while being
  violated at that rate is a rule with no mechanism. Root cause named as a
  gate-5 problem: discipline 5 required a **session act** — revert something,
  watch it go red, attest to it in a commit message — so the proof was
  ephemeral (nothing re-runs it, and a pin honest in March goes vacuous in
  July when a new gate lands upstream and refuses first, with no signal),
  author-attested (discipline 6 was never applied to this claim class), and
  never checked that the mutation applied. Discipline 5 now requires the
  demonstration to be **an artifact in the repo, not an act in a session**: a
  paired check that builds the bad state and asserts the guard reports it,
  beside the guard, re-running in CI. Supporting primitive
  `gateway/tests/vacuity.py::mutate` refuses a substitution that changes
  nothing, and is itself pinned in both directions. The release-focus checks
  gained a live demonstration that swaps the shipped stale bullet into the
  real README in memory, so the pin proves it reaches that file rather than
  only an embedded copy. **Rejected on measurement and recorded so it is not
  re-proposed:** a static "test asserts nothing" lint flags 39 of 1310
  functions, nearly all legitimate delegation to asserting helpers — an
  ignored lint launders coverage. **Honest limit:** none of this detects the
  other five mechanisms automatically, and ~7.8k lines of pre-2026-07-27 test
  mass are not retro-fitted and must not be assumed non-vacuous. The rule 5
  scoring row in the playbook, which read "validated; the rate is falling",
  is corrected in place — the rate was not falling, the class was being
  counted on one surface only.

### v1.1.19 Integration Notes, archived verbatim from the README at the v1.1.20 cut

The v1.1.18 cut overwrote the v1.1.17 Integration Notes without archiving
them, a recorded loss. This archives the v1.1.19 section instead of
repeating that.

- **Nothing previously valid becomes invalid.** v1.0 and v1.1.0 producers
  and consumers need no change. No schema, policy data, or event-vocabulary
  changed in this release.
- **Reading the governed policy without a YAML parser:**
  `export/policy/*.json` is a generated, verbatim JSON projection of
  `policy/*.yaml`, with the same names and the same data. It ships in the
  release bundles and every file is hashed in the release manifest, so you can
  verify what you fetched. Regenerate with `python tools/export_policy_json.py`;
  verify with `--check`.
- **If you hand-maintain a copy of the governed vocabularies**, consume this
  instead and regenerate on each version advance, rather than re-verifying an
  alignment by hand. `policy/*.yaml` stays the source of truth: editing the
  JSON changes nothing and fails `--check`.
- **Record correction for v1.1.17 and v1.1.18.** Both published trees carry a
  README "Release focus" bullet held over from v1.1.16 that asserts *"No
  schema, policy, or event-vocabulary changes"*, which is false for both. Each
  tag's own `release/RELEASE_NOTES_v<version>.md` is accurate. The release
  notes, not the README, are the record of what a cut changed. Published
  checksums are immutable and were not rewritten; full errata in
  [`CHANGELOG.md`](CHANGELOG.md).
- `tools/check_compat.py` gains the `v1.1.19` target; current-facing docs
  re-baseline to the v1.1.19 release manifest.

## [1.1.18] - 2026-07-27

> The event-readiness cut: everything published in v1.1.17 plus the
> post-release hardening, the bladeRF reference adapter, the deployment
> verification and quickstart, the UxS command-loop pair, and the
> pre-cut review's 13 closed findings. Checksums-only, consistent with
> v1.1.5 onward.


- 2026-07-27 (post-v1.1.17) — two CI hotfixes on the release commit, both
  platform-dependent and invisible to a local run whose `cbor2` resolves
  pure-Python: `8175aa7` makes the compact encode path enforce the declared
  nesting maximum **before any backend encoder runs** (a C-extension backend
  recurses on sender-controlled depth and aborted the process where the
  pure-Python backends raise catchably — shipped gateway/edge bundles were
  unaffected, since they bundle and prefer `zmeta_cbor`), and `1fb6fa3` makes
  the v1.0 byte-identity pin EOL-agnostic (it hashed raw checkout bytes, which
  differ under autocrlf, so it held on exactly one platform).
- 2026-07-27 — deployment verification and the CoT pedigree knob (`bbc40e2`):
  the stock compose files were built and run on x86-64 and on ARM64 under
  emulation — dependencies resolve, the gateway processes the example corpus
  with zero violations, and the schema/policy/semantics/contract hashes are
  byte-identical across architectures. The gateway config's `cot.config` block
  now passes deployment-asserted projection knobs (`geopointsrc`/`altsrc`/
  `how`, team names, error defaults) through to the CoT projection; previously
  the serve loop called it bare, so **no deployment could ever assert a
  position pedigree** and the `<precisionlocation>` ellipse detail was
  unreachable. Unasserted still means omitted. Adds
  `docs/zmeta_two_node_quickstart.md` (sensor edge to COP in two stock
  containers, with the honesty-signal field-debugging cheat-sheet).
- 2026-07-27 (pre-cut) — a fresh-eyes review of the whole post-v1.1.17 range
  found 13 verified findings, all closed before the cut; three had survived
  their own per-wave adversarial attacks. Closed here: a re-sent copy of an
  already-seen event could **erase a recorded command prohibition** (recorded
  evidence labels are now sticky — unioned, never downgraded — and an
  unreadable risk shape blocks citation rather than reading as unlabeled); the
  command-evidence policy block had no key-name or value-type lint, so a
  one-character typo reverted a knob to its permissive default with every lint
  green; the bladeRF non-finite screen missed the bearing-demotion and metadata
  arms; the two-node quickstart documented a wire path that could not work
  (the edge forwards to 5556 while the GCS gateway listens on 5555); CoT
  team-name config values could crash the projection; and three records claims
  were corrected.
- 2026-07-27 (post-v1.1.17, later) — bladeRF reference ingress adapter
  (`adapters/ingress/bladerf/`, commit `71f8e18` plus this registration
  follow-up): the merged `edge-comms-bladerf` mapping pack now has its
  runnable reference implementation, authored along the documented
  `adapters/AUTHORING.md` path as the repo's timed receipt that the
  guide takes a new RF sensor from recorded output to a verified
  adapter in one sitting (**~13 min zero-shot authoring by external
  wall-clock, ~25 min for the full verified cycle**; the ~40 min figure
  some records first carried was the authoring agent's own effort
  estimate, superseded by the measured receipt; independent adversarial
  attack — verdict CLEAN, one value-honesty finding — hardened and
  pinned same-sitting), and pinned to the pack's two
  real-capture fixture pairs (colocated tests reproduce both
  `expected.json` outputs exactly, modulo the runtime-minted UUIDv7).
  Honesty decisions carried as the pack governs: the frame-unlabeled
  heading-derived bearing is demoted to `features.native_bearing_*` in
  BOTH cases (contract 6.4 mirror case — no minted `TRUE_NORTH`), null /
  null-island sensor positions refuse canonical geo with
  `geo_status: UNAVAILABLE` (contract 6.8), the `spectrum_fft`
  bin-width `bandwidth_hz` declared sentinel is documented in the
  adapter README, no `quality.measurement_error` is minted from the raw
  error bound, degraded timing stays visible, lineage is omit-or-stamp.
  Fail-closed beyond the happy path: `timestamp_ms` is the only
  `event.ts` authority (the paired `timestamp` rendering never rescues a
  missing mapped source), unparseable/boolean timestamps, missing
  required RF features, and a missing/null `platform_id` all refuse
  rather than crash or coerce, non-dict `metadata` degrades honestly,
  caller lineage ids and supplied timing pass through uncoerced. Eight
  `bladerf-` harness fixtures (two emission pins incl. product
  separation both directions, one caller-lineage transform pin, five
  refusals — one per schema-required input). Non-finite values are
  screened at the boundary per the attack finding (NaN/inf SNR refuses
  the event; a non-finite coordinate refuses geo), red-first pinned.
  This follow-up completes the Class C upstream set the commit
  deferred: `adapters/README.md` table row (+ Reference legend widened
  to real-capture corpora), pack README cross-link, manifest/claims
  regenerated under the current identity (the documented next-cut
  re-baseline pattern), and these records. Battery at completion:
  kernel gate all flags exit 0, examples 51/51, adapter harness 48/48,
  pytest 1377 + 1060 subtests, `check_compat --target v1.1.17`
  0 failures (2 deliberate degraded-timing warnings).
- 2026-07-27 (post-v1.1.17, latest) — the UxS command-loop pair
  (maintainer-directed; the GCS-tasking prerequisite from the 2026-07-17
  fielding roadmap). NEW `policy/command-evidence.yaml` + gateway
  enforcement: a COMMAND_EVENT citing motivating INFERENCE/FUSION/STATE
  parents via existing `lineage.based_on` is checked against what the
  gateway saw upstream — unknown/evicted parent → LINEAGE_PARENT_UNRESOLVED
  (tunable), non-motivating parent type → LINEAGE_PARENT_TYPE_INVALID,
  and a parent whose recorded `risk_adjudication` prohibits
  COMMAND_BASIS/AUTONOMY_TASKING → LINEAGE_MISMATCH naming the parent,
  the blocking uses, and the upstream reason codes: a quarantined or
  degraded track can no longer silently become the basis of a retasking
  order, and automation commands are auditable back to their evidence.
  Zero minted vocabulary; bounded evidence index (4096, eviction =
  unresolved, flood tradeoff documented in the policy file); bare
  operator commands stay legal by default with a strict
  `require_evidence` knob for gated automations; policy risk-mode and
  document-structure lints cover the new block; refusals ride the
  documented schema-valid SCHEMA_VIOLATION shape (a pre-existing
  strict-mode escalation hole got the same guard in passing).
  `docs/zmeta_track_lifecycle_pattern.md` (advisory) expresses track
  new/active/stale/lost/merged/split/retired and the load-bearing
  "command-grade track" criteria entirely in current vocabulary — NO
  lifecycle vocabulary minted (the roadmap candidate stays reserved; its
  evidence fields now record the 2026-07-17 deployment as tripwire leg
  n=1 with the second leg awaited) — plus the fielding-gate ladder:
  display now; GCS tasking behind the evidence check + a SITL
  end-to-end pass; P2P retasking additionally behind authenticated
  transport and lifecycle promotion. Doctrine H1-08 banked (wanted
  evidence codes ride lineage codes pending the R1-11-01/-10 pattern).
  Battery: pytest 1410 + 1070 subtests, kernel gate all flags exit 0.
- 2026-07-27 (post-v1.1.17) — kernel-adjacent residuals closed, each
  red-first pinned and adversarially attacked: the validators'
  naive-timestamp arm (gate-clean naive shapes now refuse at the parse
  seam; an unorderable TIME_STATUS is never recorded, so its source
  keeps the loud MISSING disposition instead of a silent clean pass —
  closing a pre-existing fail-open the attack pass surfaced), and the
  plain-`cbor` envelope ingress (the same fail-closed value-model scan
  as the compact envelope, on both backends, with a probed pre-decode
  depth bound — doctrine H1-07 → CHANGED). Two legacy pins updated to
  the 2026-07-27 clause semantics; residual siblings banked as
  VW-14/VW-15.

## [1.1.17] - 2026-07-27

> **PUBLISHED 2026-07-27** with explicit maintainer direction after review:
> annotated tag `v1.1.17` on release commit `7302073`, main pushed, GitHub
> release with all eight assets, checksums-only. *(This blockquote was
> written at cut time and said "HELD for maintainer review"; the dated
> correction is kept rather than the sentence rewritten.)* This release carries the entire held
> R1-11 cycle and its resume work: the pre-audit waves (bullet list at
> the end of this section), the fresh full-stack audit and six-blocker
> fix pass, the disposition pass, the 2026-07-26 cold re-read, the
> 2026-07-27 health fix wave, and the 2026-07-27 governed waves. The
> in-repo manifest divergence (A-12) is resolved by this cut's new
> identity; published `SHA256SUMS_v1.1.16.txt` is unchanged. Signing:
> checksums-only unless the maintainer attaches signatures at publish.

- 2026-07-27 — Governed waves per the maintainer adjudication (`40be64a`,
  `2a00ef2`, `7027a55`): `spec/compact-binary-mapping.md` gains the
  normative fail-closed value-model clause — no CBOR tags (28/29 named;
  the 11-byte two-meanings exhibit now refuses identically on both
  backends), a declared nesting maximum (64), and a declared expansion
  bound (2^20 nodes, refusal never materializes the expansion) — with
  spec-sync pins for every claim (doctrine R1-11-02/03/18 → CHANGED).
  `schema/zmeta-event-1.1.0.schema.json` TIME_STATUS branch now
  enum-constrains `payload.state` (LOCKED/HOLDOVER/UNSYNCED/UP/DEGRADED/
  DOWN) like its siblings — the B-04 self-contradiction is schema-visible;
  v1.0 untouched and pinned byte-identical; new bad-event fixture (corpus
  30); vocabulary lint covers the mirror (doctrine R1-11-15 → MINTED).
  Manifest/claims regenerated (v1.1.16 identity, explicit provenance).
- 2026-07-27 — R1-11 health fix wave (`25bb5fa`, `ede9bb6`, `dcabcc8`):
  fielded-safety and command-path fixes from the cold re-read record, every
  fix red-first pinned and adversarially attacked. SAPIENT ingress: a
  negative declared latency can no longer narrow `est_error_ms`, and a
  latency declared under an unusable mode_name never silently drops. CoT
  egress no longer fabricates vertical certainty (`semi_minor`→`le`), GPS
  source pedigrees, or a hardcoded `how="m-g"` — all config-asserted or
  omitted. The gate-clean-timestamp crash/localization class is closed
  across CoT, JREAP, and both SAPIENT egress twins (unparseable AND naive
  shapes refuse; nothing localizes silently). MAVLink ingress: LINK_STATUS
  and all nine TASK_ACK verdicts emit schema-valid, carried reason codes
  are never silently dropped, uninterpretable states refuse. MAVLink
  mission intent no longer fabricates `priority=MED`. SAPIENT egress
  export prohibitions fail closed one container down; `target_geo` shape
  errors follow the documented contract. The trigger-polarity pin's third
  arm is no longer vacuous; the release-signing pin runs meaningfully in
  tagless CI and no longer leaks residue on Windows. New advisory
  `tools/lint_adapter_vocabularies.py` holds adapter vocabulary mirrors to
  the governed schema enums. `_cot_skip_reason` names value-honesty
  refusals `NON_FINITE_VALUE`, scoped to exclude tolerated extensions
  (outer-ring token per the 2026-07-27 vocabulary-boundary adjudication).
  Doctrine log: six entries adjudicated with the maintainer (09/16
  CHANGED; 02/03/15/18 DECIDED), six new H1 tensions banked. Battery:
  pytest 1262 + 1021 subtests, kernel gate all flags, examples 51/51.
- 2026-07-26 — R1-11 resume P1, records only (`7eaea97`, `e524c8c`): the
  doctrine-log disposition addendum renumbered 15–21, closing a
  duplicate-ID collision at R1-11-14 (the log holds 21 entries; every
  prior count of 20 was a miscount caused by the collision); the
  fresh-eyes cold re-read of the held range recorded **30 confirmed
  findings** in `docs/r1_11_cold_reread_findings.md` — two code MAJORs
  also present in published v1.1.16 (SAPIENT negative-latency narrowing,
  CoT `semi_minor`→`point@le` vertical-certainty fabrication), one
  records-integrity MAJOR (the round-3 findings were never persisted),
  and 27 further — recorded, not fixed; the handoff resume surface was
  corrected (live-measure directive replacing a twice-stale frozen count,
  honestly-scoped governed-change claim, CR-03 caveat on the P4 queue
  item).

- R1-11 full stack audit (findings record
  `docs/r1_11_full_stack_audit.md`: 1 MAJOR, 11 MODERATE, 4 MINOR,
  3 DOC, 6 second-glance items; every substantive finding adversarially
  verified, zero refuted) and its maintainer-directed fix pass, executed
  in seven waves:
  - Compact encoding fails closed (R11-01 MAJOR): `zmeta_compact.dumps`
    refuses any event it cannot round-trip without changing meaning
    (previously it silently relabeled v1.1.0 events as locked-v1.0 and
    destroyed `geo.error_ellipse_m` — a live-witnessed laundering bypass
    of the default gateway schema gate); the gateway replaces an
    unrepresentable outgoing event with an in-band `ENCODING_UNSUPPORTED`
    diagnostic; the compact spec gains the fail-closed Scope section.
    The equivalence is value-identity, not byte-identity: the mapping
    declares exactly two representation normalizations (UUID hex case,
    since UUIDs travel as 16 raw bytes and RFC 4122 is case-insensitive;
    and timestamp formatting at the declared millisecond resolution).
    Refusing those is itself a failure mode — see the verification passes
    below, where a byte-wise check was found rejecting this repo's own
    real-capture fixtures.
  - SAPIENT adapter honesty (R11-02/-03/-04/-12/-20): state egress fails
    closed on unknown/local `policy_decision` labels (filter_risk
    parity) and keeps use restrictions visible on accepted records;
    TaskAck refuses null correlations instead of fabricating "None";
    **in this adapter family** non-finite numbers refuse at every
    canonical guard and are dropped from its native pass-through blocks
    (scoped deliberately — the sentence is true of the SAPIENT ingress and
    egress paths this bullet covers, and was read repo-wide as a stack-wide
    guarantee it never made; the kernel-wide non-finite gate is a separate,
    later item — see `docs/zmeta_doctrine_review_log.md` R1-11-13); fusion
    promotion allowlists caller keys; egress projections honor their
    documented None-refusal.
  - signalhunter GPS no-lock (R11-06): a (0, 0) header never seeds the
    gradient tracker (previously produced a null-island geodesic
    asserted TRUE_NORTH passing strict-H clean); fabricated dead
    `alt_m: 0.0` removed from GPS-fill frames.
  - Promotion verdict honesty (R11-07): the self-asserted `loop_status`
    default is removed from the cot/jreap/mavlink templates — the
    reflection verdict must arrive message-carried (contract 4.5.1).
  - Checking machinery (R11-05/-08/-09): the harness lints its own
    corpus (typo'd expectation keys fail instead of no-op), events-kind
    fixtures require a count pin, and the sapient-ingress promotion
    policy block gains bad-events, pytest, and structural-lint negative
    coverage; published-checksum immutability gains a pytest pin.
  - Governed diagnostic vocabulary (Class B, both schema `reason_code`
    enums + policy): `ENCODING_UNSUPPORTED` (fail),
    `BEARING_FRAME_UNLABELED` (warn — the recorded R1-11 candidate:
    canonical bearings without frame provenance are now
    machine-visible), `NON_FINITE_CONFIDENCE` (fail).
  - Release machinery honesty (R11-10/-14/-16): formal manifests no
    longer self-describe as non-formal and must carry a real branch
    (validator-enforced); the stale hardcoded "D-003 OPEN" register
    claim is retired everywhere it was produced INCLUDING the package
    validator that machine-enforced it; release-hash-policy states the
    achievable commit-provenance rule; AGENTS.md records the
    post-release manifest-divergence rule.
  - Doc currency + teaching (R11-11/-15/-17/-18/-19/-23/-25): stale
    version claims fixed and machine-pinned (overview body, handoff,
    worked commands); AUTHORING.md teaches the sapient/bladerf pack
    patterns; contract 5.3 states the `last_sync_ts`/`sync_state`
    honest-reading rule; the two teaching examples with unlabeled
    bearings now model both frame-provenance channels.
  - Corpora and enforcement growth: bad-events 27 -> 29, adapter
    harness 39 -> 40 (all fixtures now schema-linted in the gate),
    pytest 687 -> 742 (+237 subtests).
- R1-11 post-fix verification, pass 1 (`d955cd0`) — the fix pass is
  itself an audit surface (the R1-10 lesson), and this one found three
  defects the wave-1 fix had introduced or caused:
  - (MAJOR, crash) The wave-1 recovery path guarded only the first
    encode; the re-encode of the `ENCODING_UNSUPPORTED` diagnostic was
    unguarded, and because the diagnostic copies the original's
    `event_id` into `original_event_id`, an event whose `event_id` was
    the unrepresentable part poisoned its own diagnostic. `main()`
    caught only `KeyboardInterrupt`, so one packet could terminate a
    compact-output gateway for every producer behind it. Replaced with
    a fallback ladder ending at the documented `UNKNOWN` correlation
    sentinel, then a recorded drop.
  - (MODERATE, laundering) `verify_representable` compared an in-memory
    key remap, which preserves object identity; Python container
    equality short-circuits on identity, so NaN — not equal to itself —
    passed verification and reached the wire with no canonical JSON
    form (RFC 8259). Verification now runs through the real
    serialization boundary, and non-finite floats refuse by name.
  - (MODERATE, over-refusal) The byte-wise comparison rejected
    schema-valid events: the `uuid` pattern admits uppercase hex and
    `utcDateTime` admits fractional seconds, so both
    `edge-comms-bladeRF` real-capture fixtures — this repo's own
    v1.1.16 corpus — were refused by compact egress over pure
    formatting. The comparison now recognizes exactly the two
    normalizations the mapping declares and nothing more; genuine loss
    (truncated sub-millisecond instants, non-finite floats, dropped
    fields, version relabeling, bool-vs-numeric) stays refused and
    pinned.
- R1-11 post-fix verification, pass 2 — a full seven-slice audit over
  the fixed stack plus a second sweep over the resulting fixes, every
  finding adversarially verified. 14 findings closed: 2 MAJOR (a
  process-killing crash class and a cross-backend laundering/interop
  hole), 7 MODERATE, 5 MINOR:
  - (MAJOR, crash) The recovery ladder handled only
    `CompactUnrepresentableError`, but the codec itself could raise
    `OverflowError` (an integer >= 2**64), `ValueError` (extension
    nesting past the CBOR decode depth a conforming consumer could
    read), or `OSError`/`RecursionError` on schema-valid input — each
    escaping the ladder and terminating the process. The codec now
    surfaces its own serialization failures as
    `CompactUnrepresentableError`, so they become honest
    `ENCODING_UNSUPPORTED` diagnostics; and the gateway receive loop
    gained a last-resort per-datagram backstop that records a drop and
    keeps serving. The backstop is deliberately scoped: `recvfrom`
    stays outside it, so a dead listener still terminates rather than
    hot-looping, and `except Exception` never catches the `SystemExit`
    that reports an unusable configuration.
  - (MODERATE, crash) `_find_forbidden_key` recursed, tying the process
    stack to sender-controlled nesting depth: a deeply nested but
    schema-valid payload killed the gateway at ingress, before egress,
    on any encoding. The denylist walk is now an iterative
    breadth-first traversal.
  - (MODERATE, laundering) The R11-04 non-finite drop ran on only one
    of five SAPIENT ingress paths, so NaN still rode a verbatim vendor
    block onto a non-RFC-8259 wire from status, alert, task_ack, and
    error. Applied on every path — and a structural pin written to stop
    the guard drifting then showed that "five paths" was undercounted:
    there are six vendor-block sinks. The PLATFORM_STATUS event passes
    the raw SAPIENT `power` block through verbatim, so a non-finite
    field inside it reached the wire even though the `battery_pct`
    derived from the same block was guarded. All six now apply the
    guard at the point of use rather than once earlier in the function,
    an invariant the pin enforces. Fixing this surfaced a second hole in
    the same helper: dropping a bare non-finite *list element* silently
    re-indexed positional numeric arrays, so `[1.0, NaN, 3.0]` would
    arrive as a clean two-element array that no consumer could
    distinguish from a genuine one. A non-finite element now drops the
    containing key instead — an absent key is honestly absent, a
    silently shortened array is not. Lists of objects are unaffected.
  - (MODERATE, enforcement) The R11-05 structural lint covered only
    per-producer promotion rules, not the global
    `external_state_promotion` block where most enforcement keys
    actually live — a typo there silently reverted that gate to its
    `.get()` default while both lints stayed green. The lint now covers
    the global block and its `degrade`/`quarantine`/`use_limits`
    sub-blocks, and additionally flags per-producer overrides of
    global-only keys as the silent no-ops they are (an operator writing
    `always_reject_loop_risk: false` on a producer was changing
    nothing). Stress-testing the new lint then caught it committing the
    same sin — it skipped present-but-mistyped `degrade`/`quarantine`/
    `use_limits` sub-blocks, which are read with `.get()` and silently
    revert to built-in defaults; those now fail the lint, while absence
    stays legal.
  - (MINOR, over-refusal) Compact epoch-ms conversion routed through
    float seconds, so `int(dt.timestamp() * 1000)` landed one
    millisecond off for a date-banded fraction of schema-valid
    timestamps and the round-trip check refused them; out-of-range
    instants raised `OSError` on Windows instead of refusing. Now exact
    `timedelta` integer arithmetic.
  - (MINOR, honesty) A non-string `ts` raised `AttributeError` past the
    documented `None`-refusal contract in both SAPIENT egress
    adapters; and the compact-egress drop reason was the only
    lowercase entry in an otherwise `SCREAMING_SNAKE` `drop_reasons`
    vocabulary, hiding that bucket from an operator's filter. Both
    fixed and pinned.
  - (MINOR, checking machinery) The overview currency guard matched one
    literal phrasing (`currently vX.Y.Z`), so equally stale rewordings
    passed clean — a guard shaped around the sentence the last
    regression happened to use. Replaced with a phrasing-independent
    rule: the overview body may name the current release and the
    semantic branches, never a superseded published release. The first
    cut of the replacement was itself wrong (its lookahead rejected any
    version ending a sentence — the very shape it targeted), so the
    matcher now carries a both-directions self-test.
  - Release machinery: `release/RELEASE_NOTES_TEMPLATE.md` still
    shipped the retired "D-003 remains roadmap-planned" line into
    every packaged release note, four releases after the maintainers
    closed D-003. R11-14 had fixed the validator that machine-enforced
    the claim but not the template that emitted it; the section now
    instructs authors to read the register instead of carrying a
    previous release's list forward.
  - (MAJOR, laundering/interop) Compact representability depended on
    which CBOR library happened to be installed. The mapping's integer
    limit was left to the backend, and the backends disagree:
    `zmeta_cbor` refuses an integer outside `[-(2**64), 2**64-1]`
    (correct — CBOR major types 0/1 cannot carry it and this mapping
    defines no bignum tag), while `cbor2` silently encodes it as a
    bignum tag that a `zmeta_cbor` consumer then decodes as raw BYTES.
    Two conforming nodes would disagree about what the same event means
    based on a local install detail. The round-trip self-check could not
    catch it because it is backend-symmetric — the same library encodes
    and decodes, so the corruption appears only on the receiving node.
    The codec now enforces the range itself, identically on every
    backend, with the boundary pinned exactly and both regression tests
    run against both backends.
  - (MODERATE, honesty) `_same_instant` compared two values already
    truncated identically at microseconds, so it could not see loss
    below that: a 100-nanosecond instant compared equal to its
    millisecond round-trip while the codec claimed to refuse truncation.
    The original's resolution is now checked directly.
  - (MINOR, crash) `_format_ts` is reached from the public decode path
    on a sender-controlled epoch-ms value, outside the encode-side
    guard, so a hostile wire value crashed the consumer with a raw
    `OverflowError`. Decode now fails closed.
  - (MODERATE, checking machinery) Four docs carry the identical
    machine-pinned "Current release context" header but only the
    overview was guarded, so the other three sat five releases stale.
    All four are pinned now, plus a test asserting the pinned list still
    names every doc carrying the header.
  - (MODERATE, release machinery) `build_release_package.py` copied the
    notes template verbatim into each package as its `RELEASE_NOTES.md`,
    and nothing read that file's content — so the published v1.1.16
    package ships notes titled "ZMeta Release Notes Template" with
    placeholder provenance beside metadata declaring `formal_release`,
    while the real notes never entered the package. The builder gained
    `--release-notes`, the validator gained
    `RELEASE_PACKAGE_NOTES_PLACEHOLDER` (formal releases only — a
    candidate may still carry the template), and the checklist gained
    the step. Published checksums untouched; effective at the next cut.
  - (MODERATE, doc currency) `spec/release-signing-attestation.md` — a
    manifest-hash-pinned artifact validated on every release — still
    asserted "D-003 remains the roadmap" for a register item closed at
    the v1.1.12 cut. Also re-baselined: the change-governance worked
    command, TRADEMARK naming examples, the signing help example, and
    the compat CLI test's "current release target", the last now derived
    from the manifest so it cannot go stale again.
  - Enforcement growth across both verification passes: pytest
    742 (+237 subtests) -> 785 (+316 subtests).

## [1.1.16] - 2026-07-21
- External contribution (PR #7, bkershner-torch): mapping pack
  `adapters/mapping-packs/edge-comms-bladerf/` — two real bladeRF /
  ROS2 EW `rf_detection` captures from the 2026-05-14 edge-comms
  flight blackbox paired with schema-valid ZMeta v1.0 RF
  `OBSERVATION_EVENT` expected outputs: the first external real-capture
  corpus, and a second independent RF telemetry source alongside the
  maintainer deployments. The contribution's honesty handling was
  strong as submitted (null/zero-island geo omitted with
  `geo_status: UNAVAILABLE`, no-DOA case omits canonical bearing,
  repo-exact degraded timing fallback, no fabricated lineage).
- Maintainer review fixes applied on merge (adversarial review, PR #7):
  case-02's heading-derived bearing (uas heading + fixed antenna
  offset, no frame assertion in the capture) is demoted from canonical
  `payload.bearing` to `features.native_bearing_deg` per contract 6.4
  and AUTHORING rule 2 — the pack now documents the frame-provenance
  route (`quality.bearing_frame`/`heading_source`) for deployments that
  can assert it; the undocumented `1_SIGMA` measurement-error claim is
  dropped (raw bound kept as `features.native_bearing_error_deg`);
  `features.timestamp_source` preserves receive-time vs
  embedded-telemetry timestamp provenance; `mapping.yaml` is reconciled
  with the fixtures (conditional bearing rules, missing entries); the
  FFT-bin-width `bandwidth_hz` convention is documented.

## [1.1.15] - 2026-07-21
- End-to-end wire validation against official Dstl tooling
  (Apex-SAPIENT-Middleware v4.2.0, shipped BSI Flex 335 v2.0 pb2 modules
  and validator, stock strict configuration): egress dicts parse
  strictly into the official protobuf classes and pass the Apex
  validator clean; official-built ingress messages translate to
  schema-valid ZMeta events with zero findings; a live Apex instance
  accepted Registration and egress DetectionReports with no error
  records and no Error replies. The C# BSI Flex 335 v2 test harness and
  multi-node routing were not exercised (recorded in the pack README).
- SAPIENT egress ULID discipline (found by that validation, fixed
  pre-release): DetectionReport `report_id` is now a canonical ULID
  whose 48-bit timestamp is the event's own `event.ts` (never
  translate-time wall clock; new stdlib-only
  `adapters/egress/sapient/ulid_util.py`); `object_id` passes through
  only valid ULID `track_id` values or resolves via the caller-owned
  `object_map` (else refuses); Task `task_id` must be a valid ULID
  (else refuses) — SAPIENT-bridged command producers mint ULID task
  ids, preserving idempotent re-issue and TaskAck correlation across
  the bridge. Nothing id-invalid reaches the wire.
- SAPIENT (BSI Flex 335 v2.0) mapping pack and reference adapters — the
  first mapping pack targeting a nationally standardized external format
  (UK MOD C-sUAS standard; NATO C-UAS standard per STANREC 4869):
  - `adapters/mapping-packs/sapient-bsi-flex-335/` (schema_id
    `vendor:sapient_bsi335:v2`): declarative field maps, enum tables,
    the registration-declared-units doctrine, canonical-geo eligibility
    matrix, refusal matrix, and documented out-of-scope surface (SAPIENT
    Task ingress/command-safety, effector arming, AlertAck loop, protobuf
    wire encoding, UTM conversion).
  - `adapters/ingress/sapient/`: SapientMessage (protobuf-JSON dict)
    ingress. DetectionReport splits into OBSERVATION_EVENT plus
    per-claim INFERENCE_EVENTs with registration-derived model identity
    (layer separation demonstrated on a format that fuses fact and
    opinion in one message); fusion-node reports promote to STATE_EVENT
    only under caller-supplied `external_promotion` metadata including a
    caller-owned `loop_status` (never self-asserted); StatusReport maps
    to SENSOR_STATUS/PLATFORM_STATUS (1.1.0 branch); TaskAck maps to
    TASK_ACK with refusal when the issued-command correlation is
    unresolvable; Error maps to SCHEMA_VIOLATION. Registration is the
    units-and-error codex: signal/velocity values reach canonical fields
    only via registration-resolved units; unregistered nodes refuse
    detection translation outright (refusal over fabricated modality).
    Send-time timestamps widen `est_error_ms` by the registration's
    declared per-mode `maximum_latency` (conservative cross-mode maximum
    when the active mode is unknown).
  - `adapters/egress/sapient/`: COMMAND_EVENT→Task projection
    (GOTO/TRACK_TARGET/CHANGE_SENSOR_MODE only; altitude structurally
    excluded; everything else refuses) and STATE_EVENT→DetectionReport
    projection with `zmeta.risk`/`zmeta.timing_quality` object_info
    self-labels (label-not-launder), quarantine/rejected/prohibited-use
    export refusal per contract 3.3.
  - 12 adapter-harness fixtures (promotion happy path + refusal register:
    missing lineage, zero-fill geo, unregistered node, missing envelope
    timestamp, null node identity, unresolvable task correlation,
    model-less alert), `sapient-ingress` producer-authority policy block
    mirroring the cot-ingress promotion constraints, and 110 colocated
    adapter tests. Release manifest regenerated (policy_bundle and
    adapter_conformance categories) under the v1.1.14 release identity.

## [1.1.14] - 2026-07-17
- Intake funnel completed (maintainer decision): blank GitHub issues are
  disabled and a fourth minimal template, "General question or report"
  (labeled `question`), catches everything the three structured templates
  don't fit — all intake now arrives labeled.
- Release-flow reconciliation from the v1.1.13 retrospective:
  `release/sign_release_artifacts.py --write-checksums` now builds the
  missing `zmeta-release-package-<version>.zip` from the package directory
  automatically (never overwriting an existing zip; the governed
  `tools/build_release_package.py` is untouched), pinned by two new tests;
  `RELEASE_CHECKLIST.md` documents that behavior, marks the detached-
  signature items as signed-releases-only with an explicit
  signing-decision line, and adds the `sign_release_artifacts.py`
  `VERSION` default to the doc-currency pass.
- R1-10 full stack audit recorded (docs/advisory):
  `docs/r1_10_full_stack_audit.md` is the complete findings record — method
  (R1-09 AAR lessons as lenses; every substantive finding adversarially
  verified by independent live-probe skeptic passes), verified-green
  baseline, tiered findings with evidence anchors, refuted items, the
  positive-assurance record, and the maintainer disposition (fix every
  finding, then a follow-up audit). Summarized in the worklog R1-10 entry.
- R1-10 fixes — reference-adapter honesty pass (Class C reference code,
  colocated tests, adapter READMEs; audit A1-A4, C4, plus two found
  in-pass; no governed artifact touched):
  - example-vendor refuses null `platform_id`/`sensor_id` uniformly across
    all six signature keys; the `str()` identity coercion is removed so
    wrong-typed identity genuinely reaches schema validation (A1).
  - eo-cv refuses absent, null, or non-numeric confidence (the null
    TypeError crash path is gone); claim geo is all-or-nothing per contract
    6.8 (missing altitude omits geo entirely, `geo_source` "unavailable";
    the falsy-0.0 legitimate-altitude mishandling fixed); the README's
    stale `(0,0,0)` tier is corrected (A2).
  - kraken JSON-path fabricated defaults removed: missing `center_freq_hz`
    or `power_dbm` refuses; missing `bearing_error_deg` omits
    `angular_error_deg` and `quality.measurement_error` instead of
    inventing 15.0/`1_SIGMA` (A3).
  - moth JSON-replay missing `center_hz`/`rssi_dbm` refuses; geo is
    all-or-nothing (the `alt_m` 0.0 zero-fill — a live contract 6.8 MUST
    violation — is gone); TRUE_NORTH-mode missing `bearing_error_deg`
    omits the error fields instead of inventing 10.0/`1_SIGMA` (found
    in-pass) (A3).
  - The receiver-class `bandwidth_hz: 0.0` sentinel (receivers physically
    cannot measure emitter bandwidth) is now documented in the moth and
    signalhunter READMEs, mirroring kraken's convention; the kraken README
    covers both input paths.
  - The ingress template's copy-me docstring teaches conditional lineage
    (real parents only; never fabricate `based_on`) — the last residual of
    the v1.1.12 lineage-honesty class (C4).
  - CoT egress honest defaults (A4): `default_ce`/`default_le` default to
    CoT's 9999999.0 unknown-value convention (never invented 15/10 m
    accuracy); `use_wall_clock` defaults False (event-authoritative time;
    wall clock is an explicit replay-display opt-in per contract 9.5);
    confidence is appended to remarks whenever present (no longer dropped
    when `source_summary` exists); the schema-invalid
    `geo.ce`/`geo.le`/`geo.ce_display_m` ladder rungs are removed; the
    README example is corrected to validate against the dispatcher schema.
    The reference gateway's `--emit-cot` path inherits the honest defaults.
- R1-10 fixes — falsifiable checking machinery and release currency (B2,
  B3, C1/C6 residues):
  - Empty-input floors: all eight JSONL gate tools now exit nonzero when a
    fixture/input file parses to zero entries; `validate_conformance`'s
    success line prints counts; a registered examples corpus that exists
    but holds zero events fails under `--strict`/`--require-all`.
  - Checksum coverage: `sign_release_artifacts.py --verify-checksums` fails
    on zero valid lines (GNU `sha256sum -c` parity) and on any expected
    artifact present on disk but unlisted; future checksum files are
    written LF so plain `sha256sum -c` works on Linux (published
    `SHA256SUMS_*.txt` untouched); `validate_release_package` ties package
    checksum lines to the package artifact list the same way.
  - Stale-default class killed: `check_compat`'s default target and both
    bundle builders' version constants now derive from the release manifest
    `release_id` (`--version`/`--target` overrides kept).
  - New `gateway/tests/test_release_currency.py` pins README, installation
    guide, professional overview, `release/README.md`, CHANGELOG, and
    `check_compat` `TARGETS` against the manifest `release_id` — the
    machine encoding for the audit's all-prose doc-currency defect class.
    The three stale docs it pins are fixed (installation guide and
    professional overview to v1.1.13; `release/README.md` rewritten with
    version placeholders, a pinned current-release line, and the auto-built
    package-zip flow — the hand-`Compress-Archive` step contradicting
    RELEASE_CHECKLIST is gone).
  - Claims validator: dead `PLACEHOLDER_HASHES` removed, stale
    `pending_D-002` text fixed, and off-by-default `--verify-contract-hash`
    cross-checks claim `contract_hash` against the manifest's recorded
    value.
  - Projection defense-in-depth: `COMMAND_ALTITUDE_KEYS` in
    `tools/validate_projection.py` aligned to the full contract 7.8 set
    with strip+casefold normalization (drift since v1.1.7).
  - Kernel-gate wiring: the mandated local gate command in `AGENTS.md` and
    `CLAUDE.md` gains the examples gate (`validate_examples --strict
    --require-all`); RELEASE_CHECKLIST names the exact command; a pytest
    shim shells it so pytest covers the teaching corpus.
- R1-10 fixes — machine-encoded honesty checks and harness refusal register
  (audit A5-A7, B1, B4, A6). Class B surfaces, changed in lockstep: both
  schemas' `reason_code` enums (additive diagnostic widening, the
  sanctioned governed pattern), the v1.1 schema's quality `$def` (additive
  constraints; the locked v1.0 schema untouched beyond the shared
  diagnostic enum), policy files, and conformance fixtures:
  - A5 quality frame provenance: the v1.1 quality `$def` gains additive
    `bearing_frame` (enum `TRUE_NORTH`) and `heading_source` (string)
    properties; a version-agnostic `validate_semantics` check — the
    lock-compatible route for v1.0 events, whose only frame-provenance
    channel this is — fails `INVALID_QUALITY_BEARING_FRAME` /
    `INVALID_QUALITY_HEADING_SOURCE`; two bad-event corpus entries pin
    `MAGNETIC` under both versions.
  - B1 INFERENCE laundering completion:
    `inference_event.payload_must_not_contain` now carries the full
    contract 7.5 set (`members`, `estimated_state` join `track_id`); nested
    hits fail the new `INFERENCE_HAS_FUSION_STATE`; two corpus entries pin
    deep-nested smuggling (the recursive treatment STATE/COMMAND received
    at v1.1.10, which the INFERENCE branch never got).
  - B4 zero-fill heuristic: canonical geo at (0,0) now warns
    `GEO_ZERO_FILL_SUSPECTED` (warn-only — null island is a legitimate
    coordinate, so warn is the honest ceiling; contract 6.8 cited at the
    check).
  - A6 protected strip paths: gateway config loading rejects
    `strip_optional_fields` entries under
    `payload.extensions.risk_adjudication`/`external_promotion` at startup
    (fail-fast, citing the governance no-laundering rule); the projection
    field catalog's `never_mutable` declaration now has a runtime guard,
    not just the offline corpus check. configs/README documents the
    protected paths.
  - A7 harness refusal register: a `None` return from a `result: "event"`
    callable registers honest refusal (`event_count: 0` pins it; unpinned
    single-event fixtures implicitly expect exactly one event); surplus
    `expect.events` entries beyond the returned count now fail the new
    `ADAPTER_EXPECTATION_SURPLUS`; `fixture.schema.json` requires
    `event_count` alongside `expect.events` and the sync test pins it.
  - Refusal-fixture rollout: 12 fixtures land (adapter-harness corpus
    15 -> 27) — null identity (example-vendor), missing/null confidence +
    geo-omit (eo-cv), missing freq/power + error-omit (kraken), missing
    freq/power + geo-omit + TRUE_NORTH error-omit (moth); every refusal
    fixture negative-probed. Bad-event corpus 23 -> 27.
  - Diagnostic vocabulary: `INFERENCE_HAS_FUSION_STATE`,
    `INVALID_QUALITY_BEARING_FRAME`, and `INVALID_QUALITY_HEADING_SOURCE`
    join `schema_violation_allowed_reason_codes` and both schemas'
    `reason_code` enums in lockstep; the warn-only zero-fill code stays out
    of the rejection vocabulary. `policy/semantics.yaml`'s command comment
    now points at the v1.1.10 Known Enforcement Limitation so the
    documented synonym residual is not re-raised.
- R1-10 fixes — doc-currency and retention sweep (C5/C6/C8 documentation
  residues plus the audit's doc-currency list): handoff re-baselined to
  v1.1.13 (release-target section, current-release pointers,
  version-generic release-file rows, resolved S1-26 follow-ups, queue
  renumbering, verification-state retention prune to one historical block
  plus a v1.1.13 pointer); worklog stale present-tense claims rephrased as
  historical session records; `adapters/AUTHORING.md` reconciled to the
  harness contract (`event_count` required alongside `expect.events`,
  surplus expectations fail, refusal register for both result kinds) and
  now teaches the receiver-bandwidth sentinel convention and when
  `lineage.transform` applies; adapters README names the harness-pinned
  CoT/KLV template outputs; mapping-pack slug convention reconciled to the
  shipped `example-vendor-pack` exemplar; `policy/routing.yaml` comments
  and `policy/README.md` state that v1.0 enforcement flattens the
  `command_event` keys into origin gating (C5);
  `spec/conformance-classes.md` clarifies the claim model as attestation —
  the validator checks structure/claimability/required-command strings, it
  does not execute tests (C6); the README v1.1.11 historical hash-gate
  line is version-neutral so it never needs per-release edits; the
  RELEASE_CHECKLIST doc-currency item names the professional overview and
  the release-currency test.
- Contract wording clarifications (Class B, maintainer-directed):
  section 2.1's affirmative allowance extended to additive
  diagnostic-vocabulary widening (C3); section 5.7 holdover
  `est_error_ms` "must not decrease" (C7). Release manifest and
  conformance-claims regenerated with full-gate revalidation (release
  identity preserved: zmeta-v1.1.13).
- Post-fix-pass verification audit (six adversarial slices over the
  completed pass; every original audit probe re-run at HEAD) and its
  fixes: `GEO_ZERO_FILL_SUSPECTED` added to both schemas' SYSTEM_EVENT
  `reason_code` enums and the policy allowed list (Class B — the warn
  code's diagnostic was itself schema-invalid and the gateway destroyed
  its own zero-fill warning before egress; proven live, now passing),
  plus an inverse-coverage test asserting every governed violation code
  is emittable as a schema-valid diagnostic; CoT egress `point@hae` now
  uses the 9999999.0 unknown convention when `alt_m` is absent (sibling
  of the fixed ce/le class) and refuses events missing `event.ts`
  outside wall-clock mode; `sign_release_artifacts.py` default version
  is manifest-derived (last of the stale-default class);
  `--verify-contract-hash` with zero claims now fails instead of
  verifying nothing. Recorded, maintainer decision pending: the
  regenerated in-repo manifest diverges from the manifest entry pinned
  in the published `SHA256SUMS_v1.1.13.txt` (published checksums are
  immutable; resolution is the next release cut or an explicit
  accepted-divergence record).

## [1.1.13] - 2026-07-16
- Adapter-harness refusal fixtures (Class B, maintainer-directed — the
  machine-encoding follow-up from the authoring-guide red-team AAR):
  - `tools/validate_adapter_conformance.py` gains the `expect.event_count`
    fixture key — an exact pin on how many events the fixture callable
    returns. `event_count: 0` with `result: "events"` pins a fail-closed
    refusal the same way the existing keys pin emission. A non-integer or
    negative value is a fixture error; a count mismatch is
    `ADAPTER_EVENT_COUNT_MISMATCH`.
  - `conformance/adapter-harness/must-pass.jsonl` grows 11 -> 15: an
    example-vendor emission fixture (pinning the pack's field mapping,
    the visible `UNSYNCED` degraded-timing fallback, and lineage
    omit-not-fabricate via `forbidden_paths`) plus one refusal fixture per
    schema-required RF input field (`bandwidth_hz`, `center_freq_hz`,
    `power_dbm`) — the worked exercise now demonstrates ladder step 4.
  - `conformance/adapter-harness/fixture.schema.json` learns `event_count`
    (result-level, allowed alongside `events`), and a new
    `gateway/tests/test_fixture_schema_sync.py` pins the lint schema to the
    harness's actual fixture surface so future harness keys cannot silently
    turn into false lint failures.
  - Fixture-key reference updated in `adapters/AUTHORING.md` §6 and the
    harness README. Release manifest and example claims regenerated for
    `zmeta-v1.1.13`; `tools/check_compat.py` gains the `v1.1.13` target and
    CI/compat tests re-baseline to it.
- Authoring-guide hardening from its first external review (red-team) pass:
  new `adapters/AUTHORING.md` §3 rule that schema minimums are per-subtype
  (requiredness comes from the schema, never from sample inputs) and four
  review-proven failure-mode lessons for AI agents in §9
  (primaries-not-summaries, refusal tests per required field,
  guide-as-checklist, exact evidence commands); AAR record in the worklog.
- Onboarding batch (docs/advisory + reference; no schema, policy, vocabulary,
  or validation-behavior change):
  - README restructured for first contact: What Is/Is Not moved above the
    release notes, a new "See It Work In Ten Minutes" runnable proof path, a
    persona-based "Start Here By Role" section, and a new "ZMeta In The
    Field" section recording that the Production reference adapters are
    extracted from fielded EO/CV and RF deployments.
  - New worked exercise `adapters/ingress/example-vendor/`: a complete small
    ingress adapter implementing the `example-vendor-pack` declarative
    mapping to the `adapters/AUTHORING.md` requirements — including
    fail-closed refusal of readings missing the schema's required RF
    features (`bandwidth_hz` included) and no gateway-owned `profile` stamp
    — with 12 colocated tests including a structural match against the
    pack's input/expected fixture pair. Listed in the adapters README table
    (which also gains the previously missing JREAP row).
  - New `tools/check_adapter.py`: advisory one-command wrapper for the
    tool-based steps of the authoring-guide validation ladder (fixture lint,
    `validate.py --strict`, `check_compat.py`, adapter harness, optional
    kernel gate); delegates to the governed validators, prints each
    underlying command, and fails on empty events/fixture input instead of
    passing vacuously.
  - New `conformance/adapter-harness/fixture.schema.json`: advisory JSON
    Schema for harness fixture lines (typo guard; all existing fixtures lint
    clean).
  - New GitHub issue templates (adapter authoring friction, semantic
    ambiguity report, deployment field report) and a PR template carrying
    the change-class/validation/no-secrets checklist — structured intake for
    the external-PRs-are-field-telemetry doctrine.
  - New `docs/README.md` index separating advisory guidance from maintainer
    process records; completed worklog task sections S0-01 through R1-05
    archived verbatim to `docs/zmeta_refinement_worklog_archive.md` (active
    worklog 2.7k -> ~0.5k lines); `RELEASE_CHECKLIST.md` gains standing
    doc-currency and retention-pass items so current-facing docs re-baseline
    at every release.
- Adapter authoring guide (docs/advisory): new `adapters/AUTHORING.md` — a
  single consolidated entry point for humans and AI agents building a new
  adapter against a pinned release (orientation, input floor, layer choice,
  the anti-fabrication non-negotiables, the exact validation command ladder,
  a formal adapter-harness fixture-key reference, producer-authority notes,
  and definition-of-done). Consolidates guidance previously spread across
  `adapters/README.md`, the ingress template README, `conformance/README.md`,
  and `tools/README.md`; adds no new rules and changes no validation
  behavior. Linked from `adapters/README.md`.
- Examples: new `examples/zmeta-eo-chain-examples.jsonl` — a worked EO full
  chain (`OBSERVATION_EVENT -> INFERENCE_EVENT -> FUSION_EVENT ->
  STATE_EVENT`, genuine chained `lineage.based_on`, policy-allowed producers,
  local `data_ref` video pointer, no raw features on STATE) as the EO
  companion to the core RF chain; registered in `tools/validate_examples.py`
  and the examples README.
- Recorded the v1.1.12 publication (R1-08: pushed tag/commit `e5a88b1`,
  GitHub release with all eight assets, marked Latest, checksums-only) and
  aligned current-facing docs, the CI compatibility target, and the
  compatibility CLI test with the published `v1.1.12` release.
- Closed D-003 by maintainer decision: the S1-11B future-branch roadmap
  artifact, the extension registry, and the promotion evidence bar now
  track future versioned-branch work individually. The deferred issue
  register is fully closed (D-001 through D-014).

## [1.1.12] - 2026-07-08
- Governance (governed docs): `spec/extension-registry.md` gains a
  "Promotion Evidence Requirements" section — promoting a reserved/proposed
  concept into a named version branch now requires at least two independent
  implementations demonstrating the need plus a documented semantic-contract
  Section 2.6 failure condition that policy, config, profiles, adapter
  mappings, and namespaced extensions cannot solve; the change-governance
  Class D checklist references the bar. Encodes the
  external-PRs-are-field-telemetry intake doctrine into governed process.
- S1-11B (governed baseline): new machine-readable future-branch roadmap —
  `spec/future-branch-roadmap.yaml` (18 candidates with status, priority,
  dependencies, required adoption surfaces, recorded field evidence, and
  promotion tripwires; 3 recorded rejection/defer decisions) plus
  `spec/future-branch-roadmap.md` governance companion,
  `tools/validate_future_roadmap.py` (structure, vocabulary, dependency and
  registry cross-reference resolution, tripwire coverage, and a
  status-leakage check), focused tests, and a new `future_branch_roadmap`
  release-manifest group (groups=19, artifacts=70). The roadmap makes no
  concept valid. The S1-11A Section M condition for closing D-003 is now
  met; closure is recommended and awaits the maintainer.
- Adapter lineage honesty (runtime/reference): kraken (1.2.0), moth (1.2.0),
  signalhunter (1.1.0), KLV template (0.2.0), MAVLink template (1.2.0), and
  eo-cv (1.1.0) no longer fabricate `lineage.based_on` with fresh random
  UUIDv7 values. Observation and system outputs omit lineage unless the
  caller supplies real parent ids (`based_on=[...]`); mandatory-lineage
  events refuse to emit instead of inventing parents (MAVLink STATE requires
  `based_on`/`source_zmeta_event_id`; eo-cv INFERENCE requires
  `parent_event_ids` or a schema-valid UUIDv7 `source_event_id`, which now
  feeds real lineage instead of being dropped). Adapter-harness fixtures pin
  the honest behavior (one new caller-supplied-lineage fixture; total 11);
  new eo-cv ingress tests; the ingress template README lineage rule is now
  "never fabricate — omit or refuse".
- Gateway send-failure containment (runtime): outgoing UDP sends are routed
  through `_send_datagram`, which catches `OSError` (e.g. payloads above the
  ~65507-byte UDP limit), drops that datagram with new `send_failure`
  metrics/log diagnostics, and keeps the main loop alive; forwarded/CoT
  counters only increment on actual sends. Previously an oversize payload
  terminated the gateway process. Covered by new tests including a
  real-socket oversize proof.
- Documentation honesty (advisory): `adapters/mapping-packs/README.md`
  states that packs are declarative descriptions plus test evidence — no
  runtime engine executes `mapping.yaml`;
  `docs/zmeta_professional_overview.md` documents that
  `risk_adjudication`/`external_promotion` are deliberately enforced by
  policy + conformance above the locked schema kernel, with schema-level
  standing parked as an evidence-gated roadmap candidate.
- Process closeout: the handoff's open-ended human-decision list is resolved
  to recorded standing defaults, leaving two genuinely open maintainer
  decisions (release-signing process, v1.1.0 adopted-vs-experimental).
  `tools/check_compat.py` gains the `v1.1.12` target; release manifest and
  example claims regenerated for `zmeta-v1.1.12`.

## [1.1.11] - 2026-07-07
- Field-driven adoption guidance harvested from a live at-scale deployment
  (upstream PR #4, reviewed and not merged): three new advisory docs —
  `docs/zmeta_mqtt_binding_guidance.md` (MQTT topic shape using locked
  vocabulary, retain/tombstone honesty rules, transport-independent command
  governance), `docs/zmeta_vocabulary_crosswalk.md` (mapping common
  deployment concepts such as ais_track, geofence_alert, heartbeat, and
  fleet snapshots onto canonical vocabulary), and
  `docs/zmeta_correlation_pattern.md` (cross-sensor correlation with
  existing v1.0 vocabulary: FUSION identity, INFERENCE/ASSOCIATION bond
  assignment/dissolution with atomic-split semantics, and the
  `correlation_hint` payload extension). Advisory only; no validation or
  dispatch changes.
- Extension registry (governed): added `CORRELATION_HINT` (proposed,
  fusion_extension, optional_omission projection), `DATA_REF_MEDIA_METADATA`
  (proposed, data_evidence, future_branch_required),
  `AGGREGATE_STATE_SNAPSHOT` (reserved, state_extension,
  future_branch_required), and `PAYLOAD_SCHEMA_URI` (rejected, with
  rationale: envelope-level external payload schema pointers reintroduce the
  N-by-N problem; the need is served by adapter mapping packs). Registry
  entries make no new vocabulary valid.
- Examples: new `examples/zmeta-correlation-pattern-examples.jsonl` (7
  events, Profile H, pure locked v1.0 vocabulary) demonstrating the full
  correlation flow — uncorrelated observations, fusion identity creation,
  ASSOCIATION BOND_ASSIGNED, an observation carrying
  `payload.extensions.correlation_hint`, a TRACK_STATE projection, and an
  atomic-split BOND_DISSOLVED; registered in `tools/validate_examples.py`.
- Conformance: two new `conformance/bad-events/must-fail.jsonl` fixtures
  (corpus total 23) proving the correlation hint cannot launder `confidence`
  or `track_id` into an observation payload at any nesting depth
  (`OBSERVATION_HAS_IDENTITY`).
- Aligned post-release current-facing documentation, tool examples, the CI
  compatibility target, and the compatibility CLI test with the published
  `v1.1.10` release, and recorded the v1.1.10 publication (tag, GitHub
  release, checksums-only status) in the handoff/worklog. Current-facing
  surfaces now reference `v1.1.11`; `tools/check_compat.py` gains the
  `v1.1.11` target. Historical release records and published checksums for
  prior versions remain unchanged.

## [1.1.10] - 2026-07-03
- Command-altitude enforcement hardened: `policy/semantics.yaml`
  `command_event.payload_must_not_contain` expanded from `[alt, alt_m,
  altitude]` to the full contract §7.8 altitude set (adds `altitude_m`,
  `alt_hae_m`, `alt_msl_m`, `agl_m`, `target_alt_m`, `target_altitude`; bare
  `alt` retained as a defensive superset). `COMMAND_EVENT` must not specify
  altitude at any nesting depth in payload, `target_geo`, `geometry`, or
  `extensions`; vertical deconfliction remains with the receiving autonomy.
- STATE laundering enforcement hardened: `state_event.payload_must_not_contain`
  expanded from `[features, raw_features]` to the full contract §7.7 set (adds
  `modality`, `measurement`, `measurements`, `t_start`, `t_end`, `data_ref`,
  `data_refs`), and the STATE semantic check in `gateway/src/validators.py` now
  recurses via `_find_forbidden_key` (case-insensitive, reporting
  `{field, path}`) like the observation/inference/command branches. Nested raw
  features, measurements, observation timestamps, and raw-artifact pointers can
  no longer launder into a STATE projection.
- Adapter calibration honesty: the Kraken and Moth reference adapters no longer
  hardcode `calibration_state: CALIBRATED`. `calibration_state` is now a keyword
  parameter defaulting to the conservative, honest `UNCALIBRATED` (enum
  `CALIBRATED`/`UNCALIBRATED`/`DEGRADED`), so `CALIBRATED`/`DEGRADED` are
  asserted only when a deployment substantiates them — mirroring the existing
  `platform_heading_deg` convert-or-config pattern. SignalHunter was already
  honest.
- Egress MAVLink command guard aligned: the altitude guard in
  `adapters/egress/mavlink/zmeta_command_to_mission_intent.py` expanded from
  `{alt, alt_m, altitude}` to the full §7.8 set, so the command→mission-intent
  projection refuses altitude at any nesting depth.
- Denylist key normalization: the semantic forbidden-key check
  (`_find_forbidden_key`) and the egress MAVLink altitude guard now strip and
  casefold keys before matching, so whitespace- or case-padded copies of a
  reserved name (e.g. `"features "`, `"alt_hae_m "`) can no longer evade the
  STATE/command denylists that the schema pins only for the exact bytes. The
  remaining residual — arbitrarily *renamed* raw content or altitude (e.g.
  `z_m`) in free-form objects — is the inherent limit of a name denylist;
  closed payload schemas plus producer conformance, not denylist growth, are
  the mitigation.
- Conformance: added eleven `conformance/bad-events/must-fail.jsonl` fixtures
  exercising deep-nested (schema-valid) STATE laundering across every §7.7
  category, case-insensitive and whitespace-padded evasion, and command altitude
  nested in `extensions` across §7.8 field names; added direct
  `validate_semantics` unit tests asserting the new `{field, path}` STATE detail
  shape. Enforcement was adversarially verified (100+ empirical bypass attempts).
- These changes align policy and reference enforcement with the
  already-normative semantics contract §7.7/§7.8; they add no schema or locked
  v1.0/v1.1.0 vocabulary. Tightened enforcement rejects events that were always
  contract-violating.

## [1.1.9] - 2026-06-18
- Refreshed the README-linked documentation surface after the v1.1.8 closeout:
  `spec/installation-guide.md` now points new installs at the maintained
  `configs/` templates, documents Docker/mapping-pack/validation boundaries,
  and the handoff/worklog no longer treat the pre-closeout `beffed3` cleanup
  commit as the latest pushed integration baseline.
- Clarified v1.1.8 current-main upgrade guidance for Moth tunnel/replay
  bearings, MAVLink headings, Kraken heading compensation, and Kraken CSV SNR
  omission. The docs now also state explicitly that `bearing.frame`,
  `quality.bearing_frame`, and `quality.heading_source` are producer
  assertions/provenance, not proof of calibration, authenticity, or correctness.
- Added advisory industry-sharing and open-specification posture docs:
  `IP_POLICY.md`, `CONTRIBUTING.md`, `CONFORMANCE.md`, `TRADEMARK.md`, and
  `docs/zmeta_defensive_publication.md`. These clarify Apache-2.0 baseline
  limits, contributor authority, private dialects, conformance claims, ZMeta
  name use, and public defensive-publication guidance without changing schemas,
  policy behavior, event vocabulary, or the locked v1.0 kernel.
- Closed D-013 by adding `TIMING_STATUS_AGE_NEGATIVE`, profile-specific
  `max_negative_age_ms`, default warn-mode policy handling, risk-adjudication
  support, schema/policy diagnostic vocabulary coverage, and tests/conformance
  for event timestamps that predate the latest applicable TIME_STATUS beyond
  tolerance.
- Closed D-014 by specifying that unknown compact integer keys are rejected at
  decode, preserving string extension keys, adding decoder enforcement, and
  extending encoding-negative fixtures for the unknown-key path.
- Aligned post-release current-facing documentation, tool examples, CI
  compatibility target, and the compatibility CLI test with the published
  `v1.1.8` release after the stack audit. Historical `v1.1.7` release records
  and published checksums remain unchanged.
- Corrected two remaining current-facing audit references: the adapter
  compatibility example and the change-governance manifest rebuild example now
  target the `v1.1.8` baseline.
- Recorded final baseline audit closeout in the handoff/worklog and refreshed
  local workspace notes. The audit confirmed full local validation, runtime
  smoke checks, package/bundle build validation, Docker Compose config
  rendering, clean GitHub queue, and green CI for the pushed current-main
  closeout commit.

## [1.1.8] - 2026-06-12
- Added a machine-checkable bearing reference-frame marker: optional
  `payload.bearing.frame` with single-value enum `["TRUE_NORTH"]` in the
  v1.1.0 schema, a normative semantics-contract section 6.4 (canonical
  bearings SHALL be degrees true north; sensor-native frames convert or omit;
  `quality.bearing_frame`/`quality.heading_source` provenance path for v1.0
  producers), and an experimental `BEARING_FRAME` extension-registry entry.
  The locked v1.0 schema is untouched and still rejects the `frame` key.
- Enforced the bearing reference-frame contract in governed conformance
  corpora: new `observation-bearing-frame-mislabeled` bad-event entry (corpus
  total 10) and an adapter-harness `expected_values` mechanism that pins exact
  output values per fixture (1e-6 numeric tolerance, distinct
  missing/mismatch codes, boolean pins never match numeric output). The
  kraken fixture now pins the rotation math, a no-heading fixture proves
  convert-or-omit, and Moth/MAVLink fixtures pin unknown-frame omission
  behavior (harness total 10).
- Hardened the Kraken adapter (1.1.0): optional platform-heading compensation
  emits true-north `bearing.az_deg` as `(doa + heading + offset) % 360` with
  frame/heading-source provenance, omits the canonical bearing when no heading
  is supplied, always preserves raw DOA in
  `features.doa_array_relative_deg`, and no longer fabricates CSV
  `quality.snr_db` from RSSI.
- Hardened the Moth adapter (1.1.0): serial and custom-MAVLink omnidirectional
  detections no longer fabricate a `bearing.az_deg 0.0` /
  `angular_error_deg 180.0` placeholder, JSON replay no longer invents a
  bearing when the input carries none, and tunnel/replay measured bearings
  emit canonical `payload.bearing` only when the caller explicitly asserts
  `bearing_frame="TRUE_NORTH"`; otherwise raw unknown-frame bearings are
  preserved under explicit `features.bearing_frame_unknown_*` keys.
- Audited remaining bearing/heading producers: SignalHunter (1.0.1) gradient
  LOBs now assert `TRUE_NORTH`/`GPS_COURSE` provenance (true north by
  geodesic construction); the MAVLink adapter (1.1.0) omits
  `payload.heading_deg` when `hdg` is 65535 (unknown), absent, or present
  without explicit `heading_frame="TRUE_NORTH"` instead of emitting an invalid
  or fabricated canonical heading, while preserving unasserted values under
  `payload.quality.mavlink_hdg_frame_unknown_deg`; CoT egress frame behavior is
  documented; eo-cv, CoT ingress, and JREAP have no bearing/heading exposure.
- Added runtime fabrication and resource guards: MAVLink platform state
  refuses null-island `(0, 0)` TRACK_STATE fabrication when position is
  absent or pre-fix, the gateway gained an opt-in `warn_datagram_bytes`
  oversize-datagram observability setting (default off, send behavior
  unchanged), and the producer rate limiter purges stale windows without
  changing accept/reject decisions.
- Regenerated the release manifest and example claim hashes for the governed
  changes. No event vocabulary became valid under `zmeta_version: "1.0"`.
- Added `docs/zmeta_professional_overview.md`, an advisory overview for
  engineers, operators, and leadership covering ZMeta purpose, architecture,
  schemas, adapters, gateway deployment, profiles, encodings, data governance,
  AI provenance, and RF-to-tasking workflows.

## [1.1.7] - 2026-06-10
- Added formal human/AI agent change governance through `AGENTS.md` and
  `docs/zmeta_change_governance.md`, including change classes, documentation
  requirements, validation gates, release limits, and publication workflow.
- Added downstream clone guidance distinguishing local integration freedom from
  compatibility-breaking private ZMeta dialect or fork changes.
- Added governed `process_governance_hash` release-manifest coverage for
  process guidance.
- Added a release audit record for stale/current-release references, ignored
  local build residue, generated artifact handling, and tracked-source secret
  scans.
- Added machine-checkable profile-projection preservation rules and fixtures for
  `payload.extensions.risk_adjudication` and
  `payload.extensions.external_promotion`, preventing lower-profile exports
  from stripping accepted-risk labels or compact external-promotion evidence.
- Strengthened the extension registry contract with validated projection
  behavior, risk relevance, policy-preservation, security/privacy, and fixture
  reference fields.
- Added post-v1.1.6 integration guidance for external state promotion metadata,
  `trust_ref` limits, and consumer responsibility for accepted-risk labels.
- Added `tools/lint_policy_risk_modes.py` to flag unsafe `ignore` settings on
  material timing, lineage, external-promotion, command, trust, or safety risk.

## [1.1.6] - 2026-06-09
- Added the semantic risk-adjudication baseline: locked, tunable, advisory, and
  future-extension rule classes with bounded reject, warn, degrade, quarantine,
  and ignore behavior.
- Added explicit operator-side accepted-risk filtering with display, fusion,
  state, command, autonomy, AAR, and audit presets.
- Added semantic bad-event fixtures and a shared adapter conformance harness.
- Added kernel-protection doctrine and full kernel-protection validation across
  projection, registry, conformance classes, encoding negatives, precision
  policy, release manifest/package, bad-event corpus, and adapter harness.
- Hardened direct CoT egress so malformed state payloads carrying raw
  observation/evidence fields fail closed.
- Completed an end-to-end stack and runtime audit covering examples,
  compatibility, gateway self-tests, live UDP workflows, Profile L packet size,
  release/package smoke tests, and containerized SDR-derived RF workflow checks.
- Preserved v1.0/v1.1.0 version isolation; no future vocabulary became valid
  and literal raw IQ support remains future work pending real sensor samples.

## [1.1.5] - 2026-05-07
- Hardened the ZMeta semantic-governance baseline through S0/S1 audits covering
  contract lockdown, contract-to-stack alignment, release hashing, and formal
  release packaging.
- Added structured release manifest hashing with category hashes, release bundle
  hash, release manifest hash, builder, validator, tests, and conformance
  integration.
- Added formal release package documentation, templates, package builder,
  package validator, no-secret checks, release-package tests, and optional
  conformance integration.
- Added or audited profile projection preservation, extension registry
  validation, conformance class manifests and claims, encoding-negative
  validation, and profile precision policy validation.
- Preserved strict `zmeta_version` dispatch and v1.0/v1.1.0 vocabulary
  isolation; no new event vocabulary became valid.
- Removed out-of-scope organizational artifact language from active ZMeta scope;
  D-004 is closed as removed from the ZMeta baseline.
- Added the D-003 future versioned semantic branch roadmap while keeping future
  concepts invalid until adopted through versioned implementation and audit.

## [1.1.4]
- Fixed edge/gateway release bundles so downloaded packages include
  `conformance/` and `release/sign_release_artifacts.py`, allowing bundle-local
  gateway self-tests and release-signing tests to run.
- Added regression coverage for release bundle self-test dependencies.

## [1.1.3]
- Fixed GitHub Actions gateway self-test failure by preferring the built-in
  deterministic CBOR encoder/decoder when available, keeping `cbor2` as a
  fallback.
- Added regression coverage for gateway and compact CBOR behavior when `cbor2`
  is present.
- Opted CI into Node.js 24 JavaScript actions to address the hosted runner
  Node.js 20 deprecation warning.

## [1.1.2]
- Added `tools/check_compat.py` for migration-oriented JSON/JSONL diagnostics.
- Added malformed protobuf decoder regression tests for varints, length fields,
  truncated fixed fields, invalid UTF-8, and random byte samples.
- Added gateway timing-quality metrics that distinguish source-provided timing
  from degraded `UNKNOWN`/`UNSYNCED` fallback timing.
- Clarified deployment policy variant hash behavior, adapter invocation style,
  degraded fallback timing interpretation, and release verification instructions.
- Hardened release signing helper GPG discovery for Gpg4win installs and
  signature refreshes.

## [1.1.1]
- Normalized ingress adapter timestamps to the strict UTC trailing-Z schema form.
- Added explicit fallback timing quality to ingress adapter operational events.
- Hardened protobuf decoding with message, field, payload, JSON-depth, and nested-message bounds.
- Added optional strict producer-authority and Profile L timing-degrade policy variants.
- Added CoT skip metrics so unpublishable state events are visible at the gateway boundary.
- Added release checksum/signature helper tooling and refreshed release checklist guidance.
- Tightened pytest collection to ignore generated release/cache directories.

## [1.1.0]
- Added experimental protobuf transport projection with schema, pure-Python codec,
  gateway/tool support, docs, and round-trip tests.
- Added a single-event encoding conversion CLI for JSON, CBOR, compact CBOR, and
  protobuf.
- Hardened CBOR output to use deterministic/canonical map ordering.
- Updated encoding compatibility guidance for JSON, CBOR, compact CBOR, and protobuf.
- Added a canonical version-discriminated JSON schema and tightened v1.1.0
  validation so v1.1-only vocabulary cannot validate under `zmeta_version: "1.0"`.
- Added v1.1.0 semantic extension governance, reserved uncontracted observation
  modalities, and enforced minimum validation for expanded task types.
- Defined `event_subtype` as a normative semantic discriminator and enforced
  subtype/payload discriminator consistency across v1.0 and v1.1.0 schemas.
- Enforced claimed Profile L/M/H export event-type rules in the schemas while
  keeping `profile` optional.
- Prohibited inference payloads and claims from carrying track/fusion authority
  fields (`track_id`, `members`, `estimated_state`).
- Prohibited STATE_EVENT payloads from carrying raw observation features,
  measurements, modalities, timestamps, or raw data references.
- Hardened COMMAND_EVENT payloads against altitude/vertical-control fields and
  moved arbitrary command metadata behind `payload.extensions`.
- Added task-specific COMMAND_EVENT validation for GOTO, ORBIT, HOLD,
  SEARCH_BOX, RETURN_TO_BASE, LAND, LOITER, SCAN_RF, TRACK_TARGET, and
  CHANGE_SENSOR_MODE.
- Added strict UTC-Z timestamp validation across envelope, payload, data
  reference, command, fusion, and timing-status timestamp fields.
- Enforced paired observation windows and RF window midpoint semantic
  validation.
- Tightened geodesy, speed, quality-unit, EO/ACOUSTIC observation, data reference,
  SENSOR_STATUS, and PLATFORM_STATUS semantics.
- Added producer-authority, timing-freshness, and lineage policy packs with
  runtime validators and focused tests.
- Expanded violation reason codes while keeping TASK_ACK reason codes
  task-specific.
- Added conformance fixtures for valid and invalid hardened-schema behavior.
- Added non-normative compatibility normalizer tooling for opt-in adapter-side
  migration from selected legacy wire forms.
- Updated README, adapter guidance, examples, and validation tools to use the
  canonical version-discriminated schema.

## [1.0.5]
- Clarified immutable source-authored events versus profile/export projections.
- Clarified UUIDv7 timestamp bits as identity-generation time, not event time.
- Added TIME_STATUS freshness guidance and stale timing behavior.
- Clarified authoritative envelope lineage versus payload-local provenance.
- Tightened authority-boundary, observation-quality, deduplication, system-event extensibility, confidence-degradation, and merge/split lifecycle wording.

## [1.0.4]
- Added UUIDv7 event identity requirements and aligned schema validation.
- Made timing quality metadata mandatory across all profiles.
- Added normative track persistence, deduplication, and edge failure-mode configuration guidance.
- Clarified confidence semantics and Profile L compact stripping rules.
- Aligned schema, policy, validators, adapters, configs, examples, conformance tests, and CI with the locked semantic contract.
- Added timing-quality enforcement, profile mismatch checks, event/TASK_ACK dedupe checks, and semantic-contract hashing in the reference gateway tooling.

## [1.0.3]
- Added compact binary mapping for Profile L plus reference CBOR/compact encoders and size tooling.
- Expanded schema/policy to cover Observation/Inference/Fusion payloads and SystemEvent requirements.
- Enhanced gateway with JSON/CBOR/compact I/O, strict validation, rate limiting/metrics logs,
  contract-hash gating, and COMMAND_EVENT dedupe.
- Added conformance pack, example validators, and encoding roundtrip examples/tests.
- Added new documentation for compact mapping, field dictionary, profile compatibility, and refreshed specs.
- Fixed MAVLink TASK_ACK ingress to require original_event_id in metrics.
- Set pytest cache to repo-local path to avoid teardown hangs in restricted environments.

## [1.0.2]
- Expanded installation docs with bundle-based step-by-step guidance, prerequisites,
  config references, verification, and troubleshooting.
- Added deployment helpers and configs for edge/gateway installs (Docker Compose + config templates).
- Added end-to-end workflow test tooling with profile variants.
- Tightened routing policy and validator enforcement (producer allowlists, TASK_ACK required fields).
- Updated semantics contract and examples for operating model, lineage, and data_ref guidance.
- Release artifacts refreshed; obsolete Compose `version` removed.

## [1.0.1]
- Added optional timing fields (`t_publish`, `t_receive`) to schema and docs.
- Clarified observation quality vs confidence; tightened role/profile guidance.
- Updated policy/routing enforcement and producer rules; EDGE role restricted to observation + system.
- Added live gateway UDP test tool and Makefile target; expanded README/quickstart instructions.

## [1.0.0]
- Initial public release of the ZMeta specification

---

## Historical Integration Notes

Per-release integration guidance, moved verbatim from `README.md` at the
2026-07-27 closeout so the README leads with what the standard is rather than
with release archaeology. Current-release notes stay in `README.md`.

### v1.1.18 Integration Notes

- **Nothing previously valid becomes invalid.** v1.0 and v1.1.0
  producers and consumers need no change.
- **Deploying two nodes:** start at `docs/zmeta_two_node_quickstart.md`.
  It carries the port topology (both gateways listen on 5555; 5556 is
  each gateway's own local-consumer forward — the transposition that
  silently drops traffic), the five-minute wire check, and the rule that
  the four startup hash lines must match across nodes.
- **To see error ellipses on TAK**, the deployment must assert its
  position-source pedigree in the gateway config's `cot.config` block
  (`geopointsrc` / `altsrc` / `how`). Unasserted means omitted:
  `<precisionlocation>` detail and the `how` attribute are never stamped
  from a source the event did not claim.
- **`policy/command-evidence.yaml` is new and optional.** An absent file
  is a legal deployment and the shipped defaults refuse nothing that was
  previously accepted — a direct operator command with no cited parents
  stays legal. Deployments gating *automations* set `require_evidence`.
- **Writing an adapter:** `adapters/AUTHORING.md`, with
  `adapters/ingress/bladerf/` as the worked RF reference against a real
  capture corpus and `adapters/ingress/example-vendor/` as the teaching
  one. `tools/lint_adapter_vocabularies.py` holds adapter vocabulary
  mirrors to the governed schema enums.
- **CBOR wire peers:** datagrams that previously decoded differently
  depending on which CBOR library an install happened to have — tagged,
  value-shared, over-deep, or over-expanding — now refuse identically
  with explicit diagnostics, on both the compact and plain-`cbor`
  envelopes.
- **v1.1.0 `TIME_STATUS` producers:** `payload.state` is now
  enum-constrained (`LOCKED`/`HOLDOVER`/`UNSYNCED`/`UP`/`DEGRADED`/
  `DOWN`). Map or omit values outside it. The locked v1.0 branch is
  unchanged.
- `tools/check_compat.py` gains the `v1.1.18` target; current-facing
  docs re-baseline to the v1.1.18 release manifest.

### v1.1.16 Integration Notes

- Corpus for RF adapter authors:
  `adapters/mapping-packs/edge-comms-bladerf/` pairs two real bladeRF
  detections with expected ZMeta output, demonstrating the refusal
  doctrine on real data — geo omitted for null and zero-island sensor
  positions (`geo_status: UNAVAILABLE`), canonical bearing omitted in
  both cases because the native bearing is heading-derived with no
  producer frame assertion (values travel as
  `features.native_bearing_deg`/`native_bearing_error_deg`), degraded
  timing fallback carried explicitly, no fabricated lineage. Its
  reference implementation shipped in v1.1.18 as
  `adapters/ingress/bladerf/`.
- The pack README documents the frame-provenance route
  (`quality.bearing_frame: TRUE_NORTH` + `quality.heading_source`) for
  deployments that can assert their heading reference, mirroring the
  kraken reference adapter.

### v1.1.15 Integration Notes

- New mapping pack `adapters/mapping-packs/sapient-bsi-flex-335/`
  (schema_id `vendor:sapient_bsi335:v2`) plus reference adapters:
  `adapters/ingress/sapient/` translates SapientMessage protobuf-JSON
  dicts (DetectionReport → OBSERVATION + per-claim INFERENCE with
  registration-derived model identity; fusion-node reports → STATE
  promotion under caller-owned `external_promotion` metadata;
  StatusReport → SENSOR_STATUS/PLATFORM_STATUS on the 1.1.0 branch;
  TaskAck → TASK_ACK; Error → SCHEMA_VIOLATION), and
  `adapters/egress/sapient/` projects COMMAND_EVENT → Task
  (GOTO/TRACK_TARGET/CHANGE_SENSOR_MODE only; altitude structurally
  excluded) and STATE_EVENT → DetectionReport with
  `zmeta.risk`/`zmeta.timing_quality` self-labels.
- Registration capture is the units-and-error codex: signal and
  velocity values reach canonical fields only through
  registration-resolved units; unregistered nodes refuse detection
  translation. Send-time timestamps widen `est_error_ms` by the
  registered per-mode `maximum_latency`.
- SAPIENT id discipline on egress: DetectionReport `report_id` is a
  ULID minted from the event's own timestamp; `object_id` and Task
  `task_id` are validated ULIDs (caller-owned `object_map` for native
  track ids; SAPIENT-bridged command producers mint ULID task ids).
- SAPIENT Task ingress (external DMMs tasking ZMeta platforms) is
  deliberately out of scope for this release (command-safety boundary).
- `tools/check_compat.py` gains the `v1.1.15` target; the compat target
  and current-facing docs re-baseline to the v1.1.15 release manifest.

### v1.1.14 Integration Notes

- Reference ingress adapters now refuse input they previously translated
  with invented values: null `platform_id`/`sensor_id` (example-vendor),
  absent/null/non-numeric confidence (eo-cv), missing
  `center_freq_hz`/`power_dbm` on the kraken/moth JSON-replay paths.
  Canonical geo is all-or-nothing per contract 6.8 (missing altitude
  omits geo entirely — no more `alt_m: 0.0` fill), and optional error
  bounds are omitted when unmeasured, never defaulted. `bandwidth_hz:
  0.0` from receiver-class RF sensors is a documented sentinel (kraken,
  moth, and signalhunter READMEs).
- CoT egress display defaults changed: unknown accuracy and unknown
  altitude render as CoT's `9999999.0` unknown convention (previously
  invented 15 m/10 m and 0 m); event time is authoritative by default
  (`use_wall_clock` is now an explicit replay-display opt-in); events
  missing `event.ts` are refused outside wall-clock mode; confidence is
  appended to remarks whenever present.
- New governed diagnostic codes in both schemas' SYSTEM_EVENT
  `reason_code` enums: `INFERENCE_HAS_FUSION_STATE`,
  `INVALID_QUALITY_BEARING_FRAME`, `INVALID_QUALITY_HEADING_SOURCE`,
  `GEO_ZERO_FILL_SUSPECTED` (warn). `quality.bearing_frame` /
  `quality.heading_source` are now enforced at the semantics layer for
  both versions (and by enum in the v1.1 schema); nested
  `members`/`estimated_state` in INFERENCE payloads are rejected
  recursively; canonical geo at (0,0) draws a warn-severity diagnostic.
- Adapter-harness fixtures are stricter: `expect.events` requires
  `event_count`, surplus expectations fail
  (`ADAPTER_EXPECTATION_SURPLUS`), and a `None` return from a
  `result: "event"` callable registers refusal (`event_count: 0`).
  Must-pass corpus 15 -> 27; bad-events corpus 23 -> 27. Third-party
  fixtures pinning per-event expectations without `event_count` must add
  it.
- Gateway configs that list `payload.extensions.risk_adjudication` or
  `payload.extensions.external_promotion` under `strip_optional_fields`
  are rejected at startup (accepted-risk labels and promotion evidence
  stay filterable downstream).
- The validation tools fail on empty input instead of passing vacuously;
  checksum verification cross-checks coverage against the artifact list;
  new `SHA256SUMS` files are LF so plain `sha256sum -c` works on Linux.
- `tools/check_compat.py` gains the `v1.1.14` target; the compat target
  defaults in `check_adapter.py`, `check_compat.py`, the bundle
  builders, and `sign_release_artifacts.py` all derive from the release
  manifest now.
- Deployments using release or contract hash gates should update expected
  hashes from the v1.1.14 release manifest (the semantic contract carries
  two Class B wording clarifications: section 2.1 diagnostic-vocabulary
  widening; section 5.7 holdover "must not decrease").

### v1.1.13 Integration Notes

- New adapter-authoring entry point: `adapters/AUTHORING.md` (orientation,
  input floor, layer choice, the anti-fabrication non-negotiables, the
  validation command ladder, the fixture-key reference, and review-proven
  AI-agent failure modes), a worked exercise adapter at
  `adapters/ingress/example-vendor/`, and `tools/check_adapter.py` — a
  one-command wrapper for the tool-based ladder steps that fails on empty
  input instead of passing vacuously.
- The adapter harness can now pin refusal: `expect.event_count` asserts
  exactly how many events a fixture callable returns, and `event_count: 0`
  machine-checks fail-closed behavior. The must-pass corpus grows 11 -> 15
  with one refusal fixture per schema-required RF input field; new adapters
  should ship refusal fixtures the same way.
- New worked EO full chain in `examples/zmeta-eo-chain-examples.jsonl`
  (strict example corpus 47 -> 51) mirroring the eo-cv reference adapter's
  dialect (`claim.bbox` corner format, `translate:` lineage transform).
- Structured intake is live: GitHub issue templates for adapter-authoring
  friction, semantic ambiguity, and deployment field reports (labeled
  `adapter-authoring`, `semantic-ambiguity`, `field-telemetry`), plus a PR
  template carrying the change-class/validation checklist.
- `tools/check_compat.py` gains the `v1.1.13` target; CI and
  `tools/check_adapter.py`'s manifest-derived default re-baseline to it.
- Deployments using release or contract hash gates should update expected
  hashes from the v1.1.13 release manifest.

### v1.1.12 Integration Notes

- Reference ingress adapters no longer fabricate `lineage.based_on`:
  observation and system outputs omit `lineage` unless the caller supplies
  real parent event ids (`based_on=[...]`), and mandatory-lineage events
  refuse to emit instead of inventing parents (the MAVLink state translator
  requires `based_on` or `source_zmeta_event_id`; the eo-cv inference
  translator requires `parent_event_ids` or a schema-valid UUIDv7
  `source_event_id`). Integrations that assumed lineage presence on these
  outputs were consuming fabricated ids; pass real provenance instead.
- The reference gateway now survives oversize outgoing UDP payloads: the
  datagram is dropped with an explicit `send_failure` metric/diagnostic
  instead of terminating the process. Nothing is truncated or retried.
- Extension-registry status promotion now has an evidence bar (two or more
  independent implementations plus a documented semantic-contract Section
  2.6 failure condition); candidate-level evidence and promotion tripwires
  live in `spec/future-branch-roadmap.yaml`.
- Mapping packs are declarative descriptions plus test evidence; no runtime
  engine executes `mapping.yaml` — see `adapters/mapping-packs/README.md`.

### v1.1.11 Integration Notes

- New advisory adoption guidance (non-normative, no validation changes):
  `docs/zmeta_mqtt_binding_guidance.md` (topic shape, retain/tombstone honesty,
  command traffic over MQTT), `docs/zmeta_vocabulary_crosswalk.md` (mapping
  common deployment concepts onto the locked vocabulary), and
  `docs/zmeta_correlation_pattern.md` (cross-sensor correlation with existing
  vocabulary — fusion identity, ASSOCIATION bonds, and the proposed
  `correlation_hint` extension), with runnable examples in
  `examples/zmeta-correlation-pattern-examples.jsonl`.
- The extension registry gains `CORRELATION_HINT` (proposed),
  `DATA_REF_MEDIA_METADATA` (proposed), `AGGREGATE_STATE_SNAPSHOT`
  (reserved), and `PAYLOAD_SCHEMA_URI` (rejected). Registry entries do not
  make new vocabulary valid; reserved/proposed/rejected concepts remain
  invalid under v1.0 and v1.1.0.
- Carried forward from v1.1.10: producers that emitted altitude on a `COMMAND_EVENT` under any contract
  section 7.8 field name, or that nested raw observation fields
  (`features`, `modality`, `measurement`, `t_start`/`t_end`,
  `data_ref`/`data_refs`, ...) inside a `STATE_EVENT` payload, were already
  violating the contract and are now rejected: the reference enforcement
  recurses to any nesting depth and normalizes whitespace-/case-padded key
  names. Move altitude out of commands (the receiving autonomy owns vertical
  deconfliction) and keep STATE projections raw-free, using
  `lineage.based_on` for traceability.
- The Kraken and Moth reference adapters now default
  `quality.calibration_state` to `UNCALIBRATED`. Pass
  `calibration_state="CALIBRATED"` (or `"DEGRADED"`) explicitly only when the
  deployment can substantiate it.
- Deployments using release or contract hash gates should update expected
  hashes from the current release manifest
  (`release/zmeta-release-manifest.yaml` at the pinned tag).
- Downstream clone users should pin to a tagged release and integrate through
  adapters, policy/config, profiles, and namespaced extensions. Local changes to
  core schema, event vocabulary, version dispatch, risk semantics, projection
  behavior, or command authority create a private dialect unless governed and
  versioned. See `AGENTS.md` and `docs/zmeta_change_governance.md`.
- Custom CoT/JREAP/MAVLink and other external-track ingress adapters that emit
  authoritative `STATE_EVENT` output must attach valid
  `payload.extensions.external_promotion` metadata and a `promote:*` lineage
  transform, or the reference producer-authority policy rejects the event.
- `external_promotion.trust_ref` is a policy reference used for promotion
  adjudication. It is not a signature, credential, or standalone proof of
  authenticity.
- Adapter callers that previously consumed Moth tunnel/replay bearings or
  MAVLink headings as canonical must now pass explicit
  `bearing_frame="TRUE_NORTH"` or `heading_frame="TRUE_NORTH"` only when
  deployment configuration actually guarantees that frame. Otherwise those
  native values remain in explicitly named non-canonical fields. Kraken emits
  no canonical bearing without platform heading compensation, and the Kraken
  CSV path no longer fabricates `quality.snr_db` from RSSI.
- `bearing.frame`, `quality.bearing_frame`, and `quality.heading_source` are
  producer assertions and provenance. They make frame handling auditable and
  catch unsupported labels, but they are not a signature, credential, sensor
  calibration proof, or independent verification that the producer's
  `TRUE_NORTH` assertion is correct.
- Downstream consumers must honor `allowed_uses`, `prohibited_uses`, and
  `policy_decision` labels, or run an equivalent filter such as
  `tools/filter_risk.py`; a validated degraded or quarantined event is not clean
  for fusion, state update, command basis, or autonomy by default.
- Use `python tools/lint_policy_risk_modes.py` before deployment to catch
  material risk checks configured to `ignore`.
