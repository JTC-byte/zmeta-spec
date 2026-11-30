# ZMeta Refinement Handoff Notes

## CURRENT STATE (2026-11-26): SIXTY MERGES ON DEVELOP SINCE v1.1.27, NOT RELEASED; THE v1.1.28 CUT IS THE MAINTAINER'S

`develop` stands at 56847a8 on 2026-11-26, not released and not pushed. It
carries 60 first-parent merges since v1.1.27
(`git rev-list --first-parent --merges --count v1.1.27..56847a8`), after
the publication record `fbe6ad4` that `main` carries, and is 29 commits
ahead of `origin/develop` (913fbff). The kernel gate reads red only on the
release manifest's stale pins (34 artifacts, with their groups and
aggregates) in its two release stages, and `python -m pytest -q` fails only
the five release-pin tests (3,096 passed). The contract hash has not moved
since efe9b34 and moves from v1.1.27's at the next cut. The v1.1.28 cut, its
tag, signature and release, and every push are the maintainer's. The case
for the cut, re-read against 56847a8 on 2026-11-26, is a private session
record (`local/v1.1.28_cut_case_2026-11-26.md`); pushes wait for the reset
of 2026-12-01 and his word on a written case. The paragraphs below record
each merge since v1.1.27 as it landed. The first records the v1.1.27 cut as
it was written on 2026-10-27.

`develop` is cut as v1.1.27 on 2026-10-27 on the maintainer's direction
given in this repository's session, after the merge of
`exp/last-seen-ts-7-6` (dcf3428, on his typed sentence of 2026-10-27) was
re-verified here; `main` moves to the cut commit at the tag. The release
carries sixteen first-parent merges since v1.1.26: the 7.6 `last_seen_ts`
definition (a contract 2.1 patch) with four FUSION examples and the
must-pass FUSION vector corrected to it; the section 22 class table row
`ZMETA-GATEWAY-REFERENCE`; the CoT egress hardening (the `cds` stale cap,
the standard profile's XML hardening, the `how` shape check, the position
and name guards); the failure-modes honesty fix; the strict command posture
as two policy variants with `tools/assemble_policy_dir.py`; the two
registry waves and the event-signing design note; and the records waves of
October. Both schemas and the reference `policy/` directory are
byte-identical to v1.1.26; the semantic contract file changes for the first
time since v1.1.20, so the manifest's `semantic_contract_hash` and the
gateway's startup `contract_hash` move. Governed delta relative to v1.1.26,
as the manifest classifies it:
`configs/policy-variants/command-evidence.strict.yaml`,
`configs/policy-variants/routing.command-origin.yaml`,
`conformance/must-pass.jsonl`, `spec/extension-registry.yaml`,
`spec/semantics-contract.md`. Validation at the cut:
`release/VALIDATION_REPORT_v1.1.27.md`. The 2026-10-12 state below counted
thirteen merges and was stale by the cut; it stands as written.

The branch `exp/command-dedupe-validity` (2026-10-01; item 7 of the
2026-10-12 list below), a command-path gateway change, is merged on the
maintainer's selection of 2026-11-16, after the bounded event index, with
develop merged into it first. The gateway holds a command's `task_id` from
admission until `valid_for_ms` after the latest of receipt, `event.ts` and
`valid_from_ts`, plus 60 s, in place of at most 300 s, so the hold reaches
the end of the contract 7.8 window, measured on the gateway's clock. A
command it cannot hold (a hold longer than `command_max_hold_ms`, an
unreadable validity anchor, a full cache) is refused with `TASK_REJECTED`.
Its records conflicts kept both sides: doctrine E1-06 stands at the end of
cycle E1, and its CHANGELOG entry, which a clean merge put inside the
released `[1.1.27]` section, stands last under `[Unreleased]`. The branch
adds lines to `gateway/src/gateway.py`, so the same change moves 38 line
references in `tools/validation_guidance.yaml` and this file to where the
text each named at develop's tip now stands, gives the four `gateway.py`
citations of the `TASK_DUPLICATE` entry the ranges their text stands on,
and moves the gateway's line-count pin from 3424 to 3723 lines. No
manifest-listed file changes. Open from that branch, for a reading by hand:
four guidance references it left as they were (guidance lines 1431, 1439,
1440 and 757) and the `COMMAND_EVIDENCE_UNRESOLVED` citation on line 1760.
On 2026-11-18 a reading by hand found that each had named the wrong code
since before v1.1.26, and moved them, with every `gateway/src/gateway.py`
reference of the `PROFILE_MISMATCH` and `ENCODING_UNSUPPORTED` entries,
onto the text the guidance file's first version cited (the paragraph
"Guidance citations into the gateway" below); the `TASK_DUPLICATE` entry keeps its
`validators.py` line on `command_task_ids` as it was, and the phrase
"unlike the unbounded set above" in its line on `TaskDedupeCache.admit`
leans on that line's note. These stay the maintainer's: whether
`command_max_hold_ms` of one day and `command_dedupe_max_entries` of 4096
stand as shipped defaults; whether `TASK_REJECTED`, which the merged
gateway is the first gateway code path to emit and two ingress adapters
already write, gets a row in `policy/violation-codes.yaml` (a change that
moves the policy hash) and a guidance entry of its own; and doctrine
E1-06's questions 1 and 6, the release of a `task_id` when its hold ends
and a refusal of a command whose validity has ended.

The branch `exp/gateway-state-bound` (2026-10-02; item 8 of the 2026-10-12
list below), the bounded event index, is merged on the maintainer's
selection of 2026-11-16, with develop merged into it first. Its records
conflicts kept both sides, and its CHANGELOG entry stands last under
`[Unreleased]`. The branch adds lines to `gateway/src/gateway.py` and
`gateway/src/validators.py`, so the same change moves 244 line references
in `tools/validation_guidance.yaml` and this file to where the text each
named at develop's tip now stands, and the gateway's line-count pin from
3389 to 3424 lines. Not manifest-listed. Open from that branch: six
guidance references name `ValidationState` code it rewrote and are left
as they were, for a reading by hand (guidance lines 996, 997 and 998
under `LINEAGE_PARENT_UNRESOLVED`, 1632 and 1650 under `EVENT_DUPLICATE`,
and the first number on line 1679 under `TASK_DUPLICATE`, whose second
number moved); that line's note calls `command_task_ids` an unbounded
set, which holds only for a state built without the cap, as the offline
tools build it; the `LINEAGE_PARENT_UNRESOLVED` remediation does not name
a parent that has left the index among the causes it gives; and whether
the index's default of 65536 entries stands as the shipped default is the
maintainer's.

The branch `exp/tak-protocol-egress-2026-11` (2026-11-09) adds the TAK
Protocol Version 1 egress adapter (`adapters/egress/tak_protocol/`, Class C,
Reference), a wire step over the CoT projection with no new dependency; built
on the maintainer's selection of 2026-11-09 taking the egress recce's first
recommendation of 2026-11-03, and, once the gates are green, merges into
`develop` under his delegation. The recce's next recommendations, each of
which needs his word to open: MISB ST 0601 binary behind the KLV tag dict (the FMV
plane's named gap; a build writes the target-location tags itself and
verifies with a checksum-checking decoder), ASTERIX CAT021 for ADS-B
observations and CAT062 for tracks (the items read from the editions first),
GeoJSON as a labelled container, OGC SensorThings for observations at rest,
DIS Entity State on the replay side. Not manifest-listed, so the release
manifest's state is unchanged by the merge.

The branch `exp/tak-protocol-first-contact-2026-11` (2026-11-10) changes
that adapter before its first contact with a server or client, on the
maintainer's selection of 2026-11-10 after an independent review against the
published protocol documents: `how` is required; the typed route follows
the published required items and the published sender rule;
`tak_control_message` writes the mesh announcement; the README states what a
sender does on mesh and on a stream. The adapter is still unreleased. By the
maintainer's selection of the same day, three field legs come before the
next cut, each the other lane's act on his word: the plane drives this
adapter against a TAK Server and one client, a real sender exercises the
`DECODE_AMBIGUOUS` refusal, and one consumer runs a `develop` gateway for a
day.

The branch `wave/records-lookup-held-firm-2026-11` (2026-11-10) is a records
wave on the maintainer's selections of 2026-11-10. The registry gains two
entries and holds 70: `OSINT`, rejected as an observation modality or event
kind, and `COLLECT_EXTERNAL_RECORDS`, reserved as a possible command task
type and marked risk-relevant. The advisory note
`docs/zmeta_enrichment_results_note.md` gives the pattern both entries point
to: a receipt observation and an association inference for a result looked
up in an outside source, with existing vocabulary only. The doctrine log
gains F9-01 (OPEN) and three terminal statuses: F8-01 and F8-02 HELD-FIRM,
and SIM1-01 HELD-FIRM after the TAK plane answered that no CoT consumer
there reads confidence by machine. The release checklist's container step
names its command and what verified means. The registry is manifest-listed,
so the kernel gate reads three more release-pin lines, on the registry,
until the next cut. Two governed reason codes for looked-up results stay
booked until a real result exists to serve as each one's fixture.

The branch `exp/contract-json-duplicate-2026-11` (2026-11-10) adds one
paragraph to contract 3.5 on the maintainer's selection of that day: a JSON
text in which one object repeats a member name, at any depth, is not a
valid encoded event. The reference decoders already refused it; the
sentence binds every implementation. Four more reference tools refuse such
a text, the contract anchor moves, and the gateway's startup
`contract_hash` moves with the contract, so every consumer's pinned hash
stays its tag's until it re-pins to the cut that carries this. The same
branch re-anchors the contract line citations in
`tools/validation_guidance.yaml`, most of which had sat above their text
since the contract sentences of 2026-11-02, and adds two tests: one reads
where every citation begins and ends, the other fails on a contract line
number written as prose. A contract edit that adds or removes lines has to
move those citations in the same change. The tests are tripwires for a
shift that was not made; they do not read what the cited lines say.

The branch `exp/state-observed-at-2026-11` (2026-11-10) names `observed_at`
in contract 7.7's list of prohibited state payload fields and in the policy
list the validators enforce, on the maintainer's selection of that day. A
STATE that carries the member at any depth is refused as
`STATE_HAS_RAW_FEATURES`. A fielded producer's STATE carries it today, so
the cut that ships this follows two acts in the other lanes, in this order:
the consumer's dating fix, then the producer's removal of the field. The
contract hash and the policy hash both move, and with them the gateway's
startup `contract_hash`. Four items are booked from this branch and wait for
the maintainer's word. The first is the two code copies of the nine names
that read the payload's top level only (`tools/validate_projection.py`,
`adapters/egress/cot/zmeta_to_cot.py`), with
`conformance/profile_projection_field_catalog.yaml`, which lists the nine
paths. The second is a repair of the guidance file's line citations into
the validators, where the two read on this branch began 64 lines above
their code, the schemas and the gateway. No test reads them. The third is
`last_seen_ts` as a candidate for the 7.7 list: contract 7.6 defines it as
the `event.ts` of an observation, and a STATE that carries it passes the
check today. The fourth is a check that refuses a map key that is not text
in a STATE payload; a byte-string key passes the check for all ten names,
as it did before this branch. The citations
into the policy file, 32 of which two commits of 2026-11-02 had left on
other text, were repaired in this branch's first commit, and four tests
now read them. A policy edit that adds or removes lines has to move those
citations in the same change.

The branch `wave/records-f10-acoustic-2026-11` (2026-11-11) is a records
wave on the maintainer's selections of 2026-11-10. The doctrine log gains
cycle F10: F10-01 (a track placed at its sensor's own site), F10-02
(`payload.quality` on a STATE is an open key) and F10-03 (the 2D geo form
used for an estimate) are OPEN for the adjudication pass, and F10-04 (a
wire standard's own fallback rule) is CHANGED. SIM1-01 carries the
maintainer's confirmation of 2026-11-10 that HELD-FIRM stands on the
corrected facts. The roadmap candidate `acoustic-level-carriers` holds a
second evidence item, a sensor simulator's level reference under an
unregistered token. Whether that item counts toward the candidate's first
tripwire waits for the maintainer's adjudication. The second of the three
field legs ran on 2026-11-11 against `develop` at 65366f7: each tampered
message was refused as `DECODE_AMBIGUOUS` and every clean one forwarded.
Its protobuf half used this repository's encoder, so the refusal is to be
run once more against the first fielded protobuf sender. Three notes from
that leg wait for a README pass: `tools/run_gateway.py` passes only some
of the gateway's flags, `--profile` is required, and the default lane is
the v1.0 schema (written into `gateway/README.md` on 2026-11-12). The
other two legs have not run.

The branch `exp/json-readers-refuse-2026-11` (2026-11-11) moves the twelve
remaining readers of event and fixture JSON to the refusing reader of
contract 3.5, on the maintainer's selection of 2026-11-10. In
`gateway/src` it changes `gateway.py` alone, in two places, and keeps its
line count: the import line and the self-test reader of
`examples/encoding-roundtrip.jsonl`. The decoder of the traffic the
gateway receives is not touched. Five of the tools are manifest-listed,
so the kernel gate reads four more release-pin lines until the next cut.

The branch `wave/cot-golden-2026-11` (2026-11-11) adds the golden CoT
outputs on the maintainer's selection of 2026-11-10:
`conformance/cot-golden/golden.jsonl`, the reference CoT XML or refusal
for each example STATE event under the `standard` and `cds` profiles,
checked by `tools/validate_cot_golden.py` and required by the
`ZMETA-COT-PROJECTION` class. A change to an example STATE event, or to
the CoT projection's output for one, now fails a test until the corpus
is rebuilt and the change recorded.

The branch `exp/state-last-seen-ts-2026-11` (2026-11-11) names
`last_seen_ts` in contract 7.7's list of prohibited state payload fields
and in the policy list, on the maintainer's selection of that day. It is
the third of the four items the `observed_at` branch booked; the other
three stay booked. No STATE in the fielded samples read carries the
member, so, unlike `observed_at`, it sets no order for the cut. It stays a
required FUSION_EVENT member. The contract hash and the policy hash move
again. The fourth booked item, a check that refuses a map key that is not
text, now covers eleven names. A third top-level copy of the nine names,
in `adapters/projector/track/test_track_projector.py`, joins the first
booked item.

The branch `wave/payload-json-sentence-2026-11` (2026-11-11) adds to
`spec/protobuf-encoding.md` the sentence that the bytes of `payload_json`
are a JSON text under contract 3.5, on the maintainer's selection of that
day. It is the sentence item 3 of the list below had booked as waiting;
the CBOR and compact duplicate-key branches stay selected for after
the next cut.

The branch `wave/contract-4-2-clause-2026-11` (2026-11-11) adds to contract
4.2 three lines pointing to the 4.5.1 bullet on admission caps, on the
maintainer's selection of that day: a 2.1 clarification (doctrine F4-04).
Two other questions on the contract's text, both open in gap (x) below,
wait for his word: whether the 2.1 concurrence of 2026-11-02 covers the 4.3
clause, and whether 4.2, 4.7 and 10.4 should except `valid_from_ts`. The
contract hash moves again.

The branch `wave/clause2-classification-2026-11` (2026-11-12) records the
maintainer's selection of that day: his 2.1 concurrence of 2026-11-02
covers the 4.3 clause, so the clause is a 2.1 patch and sets no minor
version for the next cut. Gap (x) records the answer. Whether 4.2, 4.7 and
10.4 should except `valid_from_ts` still waits for his word. No contract
byte moves.

The branch `wave/clause3-valid-from-ts-2026-11` (2026-11-12) adds to
contract 7.8 one bullet: a same-event projection of a command keeps the
`payload.valid_from_ts` the source wrote, and the omission and precision
permissions of 4.2, 4.7, 8.4, 10.4 and 18.2 do not reach it. It is a 2.1
patch on the maintainer's selection of that day, and gap (x) records the
answer. Two must-fail projection vectors pin it (projection conformance
reads 39). The contract hash moves again. Whether `valid_from_ts` may
precede `event.ts` stays open.

The branch `wave/gateway-readme-run-notes-2026-11` (2026-11-12) adds two
notes to `gateway/README.md` "Run locally" that cover the three traps of
the producers' field leg, on the maintainer's selection of that day: a
profile is required (from `--profile` or the config file), the default lane
is the v1.0 schema, and the helper passes only the flags it names. The
helper change that would pass every flag stays available as its own branch.

The branch `wave/governance-develop-green-2026-11` (2026-11-12) amends the
governance Branching section on the maintainer's selection of that day:
`develop` is expected to be green apart from the release manifest's pins,
which stay stale between cuts, and the paragraph on stale manifests says
that `develop` reads those pins red after a merge.

The branch `wave/governance-manifest-passages-2026-11` (2026-11-12) brings
three more passages into line with the Branching section, on the
maintainer's selection of that day: the governance Class B list, its step 6,
and the AGENTS.md list now say the manifest is regenerated at the next cut,
and the stale-manifest paragraph names wave branches. A code follow-up the
same read suggested (the gate running every sub-check, the package tests on
a manifest built from the tree) is not selected.

The branch `wave/clause1-followup-2026-11` (2026-11-12) applies two findings
of a read of Clause 1: the `EVENT_DUPLICATE` guidance
carries 4.5.1's condition whole, and the worklog dates Clause 1's review.

The branch `exp/ais-typeless-records-2026-11` (2026-11-14) lets the AIS
adapter read a position record that carries no message type, on the
maintainer's selection of that day: the record must declare a shipborne
transceiver class (A or B) and carry a usable position; its event carries
`ais_transceiver_class` and no `ais_message_type`; message 27's sentinels
apply to it. The producers' local replay can pass the class and drop its
declared inferred type once it runs on a tree with the change. A consumer
that pins a tag has the change from the next cut.

The branch `wave/gate-every-stage-2026-11` (2026-11-14) builds the code
follow-up that the 2026-11-12 paragraph above records as not selected, on the
maintainer's selection of 2026-11-14: `tools/validate_conformance.py` runs
every stage and names them all when one fails; the release-package tests
build from a manifest of the tree that carries the committed manifest's
release identity; every CI validation step runs when an earlier one fails. Between cuts the expected red is now the gate's
`release_manifest` and `release_package` stages and five tests that read the
committed manifest. The gate tool's own pin is stale until the next cut.

The branch `wave/precut-release-facts-2026-11` (2026-11-14) classifies the
manifest group `cot_projection_golden` as governed in
`tools/release_focus_facts.py`, a correction from the pre-cut range review
of 2026-11-14 under the maintainer's selection of 2026-11-10 that opened the
golden CoT outputs. Without it the release-facts step of the next cut raises
once the manifest is rebuilt, and the five release-currency tests that
classify the committed manifest's groups fail with it. That set is apart from
the five tests of the paragraph above, which are about the committed manifest
itself.
A new test reads the groups the manifest builder defines from the tree, so a
new group fails in its own commit instead of at the cut. Two items belong to
the cut commit and are not made on the branch, because the gate and
`gateway/tests/test_release_manifest.py` read the committed manifest and an
earlier change would add a red line that is not a hash mismatch: (1)
`cot_projection_golden` in `REQUIRED_GROUPS` of
`tools/validate_release_manifest.py`, with a decision on a top-level hash
field, as 9b4ba26 did for `bad_event_corpus` and `adapter_conformance`; (2)
the five groups that `spec/release-hash-policy.md` does not list:
`cot_projection_golden`, `bad_event_corpus`, `adapter_conformance`,
`future_branch_roadmap` and `policy_json_export`.

A follow-up commit on the same branch (2026-11-14) applies a seeded review
of it: the CHANGELOG and worklog now say that the checks that classified the
groups read the committed manifest until the change, since the
release-manifest and release-package tests build a manifest from the tree;
the exactly-once test's classification assertions moved into a helper that a
second control runs on doctored sets; the CHANGELOG entry names the
golden-path assertion.
The vacuity floor of 20 groups stays as it is. No rule or pin changes.

The branch `wave/precut-tests-2026-11` (2026-11-14), based on
`wave/precut-release-facts-2026-11`, adds two tests from the pre-cut range
review of 2026-11-14. Under the maintainer's selection of 2026-11-14 that
opened Option E of the gate change, T5 of
`gateway/tests/test_kernel_gate_runs_every_stage.py` now fails on a red gate
unless the failing stages are within `release_manifest` and `release_package`
and every line beginning `FAIL ` is a hash mismatch of a failing one of them;
a small classifier carries the judgement, with unit controls. A consequence
of the test follows for every branch until the cut: a branch that renames or
removes a manifest-listed file turns T5 red, because the gate reports the
listed file missing, and the red lasts until the cut regenerates the
manifest. `tools/README.md` states the consequence. The governance Branching
section speaks of the manifest pins only and does not name this case; it is
not changed on this branch, and whether it should name the case is not
decided here. Under the maintainer's selection of
2026-11-14 that opened the AIS records with no message type, a test class in
`adapters/ingress/ais/test_ais_ingress.py` runs the typeless event through
the reference schema-and-policy validation at profiles H and M, with controls
for the class key renamed `class_name` and `Entity_Class`. No rule or pin
changes.

A follow-up commit on the same branch (2026-11-14) applies a seeded review
of it: the classifier no longer accepts a mismatch of the manifest's own
hash, which a stale pin does not move, and T6b gains that line, a mismatch
body with text after it, a short hash and a package line with another
message before the body; the AIS test helper counts every schema violation
as a failure, takes an optional validation state and records a passing event
in it, as `tools/validate.py` does; new controls refuse the typeless event at
profile L and as a duplicate the second time, compare the helper's eight
policy checks with the tool's calls and check that the schema is the one the
stamp's lane names; the paragraph above calls the rename case a consequence
of the test instead of a rule. No rule or pin changes.

The pre-cut range review of 2026-11-14 read the range from v1.1.27 to
`develop` at a84c329 (e3eb5ae since the messages-only reword of 2026-11-17) as one surface, in the form of the v1.1.20 and
v1.1.21 pre-cut registers, and found it NOT READY for the next cut: two
must-fix findings, six should-fix and eight nits. The review says of the
two must-fix findings that neither is a defect in the standard's text. A
second reader confirmed both must-fix findings; it counted five failing
tests for M1 where the review counted four, and found that the two acts M2
names had both happened. Three stacked branches of the same day take its
findings: `wave/precut-release-facts-2026-11` closes M1;
`wave/precut-tests-2026-11` closes S4 and N4; `wave/precut-records-2026-11`
closes M2 as a record (item 8 below), S6 and N2. A fourth branch,
`wave/precut-gateway-docs-2026-11`, closes N1 and S5 except S5's part in
`spec/field-dictionary.md`, as its own paragraph below records. Three
more were decided on the maintainer's selections of 2026-11-16: N5 (two
stale lines in `RELEASE_CHECKLIST.md`), for the cut's records; N6 (a
MAVLink quality key named for an unknown heading frame), renamed on its
own branch; N8 (the unpushed commit bodies of 2026-11-14), reworded on
2026-11-17 by a messages-only rewrite, trees unchanged. N3 (a class scoped to version 1.0 whose
required corpus holds two 1.1.0 cases) was decided on 2026-11-16 on the
maintainer's selection: no CoT projection claimant implements ZMeta 1.0
only, and on `wave/cot-class-scope-2026-11` the `version_scope` of
`ZMETA-COT-PROJECTION` names both branches, `["1.0",
"1.1.0-experimental"]`. Two questions it leaves stay open for him: whether
`ZMETA-ADAPTER`, whose required adapter harness file holds three 1.1.0
cases under a scope of `["1.0"]`, follows; and whether
`ZMETA-COT-PROJECTION` gains a dependency on `ZMETA-V1-1-EXPERIMENTAL`.
S1 (the MAVLink egress projected a command whose
validity window had not opened) was decided on 2026-11-16 on the
maintainer's selection: the egress now refuses such a command. The
behaviours its evidence also measured are in gap (x) below: the gateway's
task dedupe horizon, decided on the maintainer's selection of 2026-11-16 by
the merge of `exp/command-dedupe-validity`, and a window already closed at
issue, which stays open. S3 (246
displaced line citations in `tools/validation_guidance.yaml`) was decided
on 2026-11-16 on the maintainer's selection: the repair branch
`wave/guidance-citations-2026-11` is merged, and what it left for a
reading by hand is listed below its paragraph. S2 is closed by the
maintainer's selection of 2026-11-16, and its branch is merged with the
specification paragraph he approved. Of N7,
the two detached worktrees were throwaway trees
and are removed, and `pr/8-review` is in item 6 below. The full register of
the findings and their dispositions lands with the cut-prep commit, as at
earlier cuts.

The branch `wave/mavlink-heading-key-2026-11` (2026-11-17) takes N6 on
the maintainer's selection of 2026-11-16. The MAVLink ingress template
wrote the retained `hdg` as `payload.quality.mavlink_hdg_frame_unknown_deg`
also when the caller asserted `heading_frame="TRUE_NORTH"`, beside
`quality.mavlink_hdg_frame: "TRUE_NORTH"`. Under an asserted frame it now
writes `quality.mavlink_hdg_true_north_deg`, with the frame key and, when
given, `quality.mavlink_hdg_source` beside it, and it writes the
`_unknown_` key only when no frame is asserted. The key names its frame
because contract 6.4 asks a raw sensor-native angle to carry its frame in
its own named field, and the reference track projector already reads a
frame from a key name (`adsb_track_deg_true`). `ADAPTER_VERSION` moves to
1.3.1: develop's unreleased 1.3.0 wrote the old pairing from 2026-11-02,
and the new version keeps any events it made with an asserted frame apart
from later ones. The maintainer may keep 1.3.0 by stating that no such
events are held anywhere. The README's usage example now sets the
`loop_status` the template requires, so it returns the event its comment
describes, and a test runs it as printed. The adapter harness fixture is
unchanged, and no manifest-listed file changes. For the cut: the release
notes' MAVLink paragraph names both keys and says which one an asserted
frame writes.

The branch `wave/precut-records-2026-11` (2026-11-14), based on
`wave/precut-tests-2026-11`, is a records branch from the pre-cut range
review of 2026-11-14. For M2, under the maintainer's selection of
2026-11-10 that opened the `observed_at` refusal, it adds item 8 to the
list below and a dated worklog entry: the two acts the refusal's cut
follows were made on 2026-11-11 in the stated order, neither is yet on its
lane's deployed line, and no validating consumer re-pins to that cut until
the fielded producer runs an image without the field. For S6 it corrects
the last sentence of this block, which still gave the v1.1.27 publication
as the next session's work. For N2 it corrects the CHANGELOG entry of
2026-11-02 on admission caps: only the promotion path records a declined
factor (`reduction_declined`), and the two timing paths decline it with no
record on the event. It also rewords two worklog entries and one paragraph
of this block, all of 2026-11-14, that carried clock times and names the
other records do not carry, to the form the other records use; the
rewording removes that detail and alters no fact of the change each one
records. No code, rule or pin changes.

A follow-up commit on the same branch (2026-11-14) applies a seeded review
of the records branch: the review paragraph above says "not a defect in
the standard's text" of the two must-fix findings only, as the review
does, and gives the gateway documents' branch as a fourth branch to
follow, since it is not yet made; item 8 says that the records state its
condition as the two acts in their order, that both are made, so the
condition is met, and that deployment governs only the re-pin order, and
the closing sentence of this block names that order; S2's timing is given
as the review's advice; the CHANGELOG sentence on a declined factor is
scoped to a factor above 0 and below 1, and this branch's CHANGELOG entry
names item 6's `pr/8-review` and N7; the reworded entries no longer say
that no fact changes, and the AIS entry no longer repeats its date. No
code, rule or pin changes.

The branch `wave/precut-gateway-docs-2026-11` (2026-11-14), based on
`wave/precut-records-2026-11`, closes S5 and N1 of the pre-cut range review
of 2026-11-14, under the maintainer's decisions of 2026-11-02 that the
changed text documents. `configs/README.md` names the three protected strip
prefixes and gives `payload.valid_from_ts` its reason, the start of a
command's validity window (contract 7.8). `gateway/README.md` gains two
sections: Admission records, which names `effects.confidence_claimed`,
`effects.valid_for_ms_claimed` and `effects.reduction_declined` and states
that the producer's figure for a member is the claimed value in the first
record that carries it (contract 4.5.1, doctrine F4-04); and Decode
refusals, which states what `DECODE_AMBIGUOUS` refuses, its v1.0 wire form
(`SCHEMA_INVALID` with `metrics.diagnostic_code`), and the `auto` lane's
behavior as it then was, named as open under finding S2, which then
waited for the maintainer's word. `policy/README.md` names the three members. S5 also
names `spec/field-dictionary.md`; this branch leaves it unchanged, so that
part of S5 stays open. In `gateway/src/gateway.py` the
strip guard gives each protected prefix its own reason
(`PROTECTED_STRIP_PATH_REASONS`), and the comment on the decode-failure
branch now says that the `auto` lane can report a damaged datagram as
`DECODE_AMBIGUOUS`. Each edited block keeps its line count, so the file
stays at the 3389 lines its pin test asserts and no citation into it moves;
the citation `gateway/src/gateway.py:2884-2900`, moved there with its text
by the bounded event index's merge of 2026-11-16 and again by the command
dedupe's merge of 2026-11-17, names the same branch. New
tests read the prefixes, the member names and the wire fallback from the
code and the policy, and three of them hold the README's account of the
`auto` lane to the code, so the decision on S2 changes those tests and the
section together. No rule or pin changes.

A follow-up commit on the same branch (2026-11-14) applies a seeded review
of the gateway documents' branch, from the pre-cut range review of
2026-11-14. In `gateway/README.md` the sentence that any other decode
failure reads `SCHEMA_INVALID` names the four dedicated lanes; duplicate
map keys on the CBOR and compact lanes are given as selected on
2026-11-11 for a branch after the next cut, as item 3 below records; the
two timing paths decline a factor above 0 and below 1, and a
`confidence_reduction_factor` of 0 or less is read as 2.0 on the
promotion and timing-freshness paths and declined on the `timing_loss`
path; `reduction_declined` is a mapping from each declined factor's name
to its value; a datagram that opens with `{` or `[` and is not JSON is
read as CBOR and the compact mapping only; the open `auto`-lane decision
is named as finding S2 of the review. `policy/README.md` says that a
record carries either claimed value or both. The strip guard's refusal
states the rule before the prefix and its reason, and the decode-failure
comment names S2, each within its present lines, so `gateway.py` stays at
3389 lines. The CHANGELOG entry no longer says that the decode refusal
was stated only in the code and the process records, since
`spec/protobuf-encoding.md` and the tools' documents stated it. New tests
read the admission members from the records the code writes and hold the
declined-factor range, each `auto`-lane case the README names and the
refusal's composed text to the code. No rule or pin changes.

The branch `exp/asterix-cat062-egress-2026-11` (2026-11-14) adds the
ASTERIX CAT062 edition 1.21 egress adapter (`adapters/egress/asterix/`,
Class C, Reference) on the maintainer's selection of that day: one
`STATE_EVENT`/`TRACK_STATE` to one system track record, a data block
builder, and no new dependency. Its README records each item's source,
every refusal and the loss register. As that branch built it, an event
whose timing was in holdover, unsynchronized or absent was refused unless
the caller passed `allow_degraded_timing=True`, and a malformed
`timing_quality` was refused whatever the allowance said. The split booked
here before the next cut, a statement of the feed's timing status for
events that carry none (contract 5.3) and an allowance for stated
`HOLDOVER` and `UNSYNCED`, both in the declarations beside SAC and SIC
(from the seeded review of 2026-11-14, accepted by ZMeta), is built on the
maintainer's selection of 2026-11-16, as the next paragraph records. Open
from the branch: an adapter for ADS-B observations as target reports, a
later branch; I062/080's first extent, which would let a simulated track be
marked; and the doctrine log's F11-01 and F11-03, F11-02 being decided by
the same selection. Not manifest-listed.

The branch `wave/asterix-timing-split-2026-11` (2026-11-17) builds that
split in Class C. The keyword `allow_degraded_timing` is removed, and a
call that passes it raises `TypeError`. The configuration gains
`sync_state_when_absent`, optional and exactly `LOCKED`, `HOLDOVER` or
`UNSYNCED`, the sync state the deployment asserts for the node of an event
that carries no timing quality (`LOCKED` or `HOLDOVER` only on a current
TIME_STATUS from that node with that state, `UNSYNCED` for such a status or
for none), and `allow_holdover_or_unsynced`, a required boolean that
exports a stated `HOLDOVER` or `UNSYNCED`, whether the event or the
statement states it. The statement applies only to an event with no timing
quality at any of the three per-event paths the reference policy reads. The
adapter reads only `payload.timing_quality`, so an event with no
`payload.timing_quality` whose timing quality sits at
`payload.quality.timing_quality` or in `payload.quality` is refused as
absent whatever is declared. An event with no timing quality
and nothing declared is refused whatever the allowance says; under the
keyword of 2026-11-14 the allowance exported it. No refusal reason is
added, and `ADAPTER_VERSION` stays 1.0.0. Not built, each a later change
if wanted: a checked basis for the statement, which would bring a timing
freshness threshold into the adapter and is the maintainer's to open; and
reading the other two per-event paths as the gateway reads them, a larger
change than the booking. Not manifest-listed.

The branch `wave/asterix-timing-completeness-2026-11` (2026-11-18) has the
adapter refuse, as `CAT062_TIMING_MALFORMED`, a `payload.timing_quality`
that lacks any of the four timing fields the reference gateway requires of
a per-event path, or whose `est_error_ms` is poisoned in the sense of
`adapters/ingress/time_utils.py`, whatever is declared and whatever the
allowance says, so that the adapter exports on an event's own timing
quality only from the member the gateway's reader takes. The same branch
keeps the adapter's omission of I062/500 at a pole, with the reason in its
README, qualifies the README's accuracy statement near a pole, and books a
rule for positions near a pole as its own change, built on 2026-11-25 by the
branch below.

The branch `wave/asterix-near-pole-2026-11` (2026-11-25) has the adapter
leave I062/500 out when the ellipse's larger semi-axis A and smaller B meet
A > 0 and A² · tan|lat| ≥ N · B / 8, N the prime vertical radius, whatever
the orientation: there the converted deviations and the spread of the
positions' latitude and longitude can part by more than 1 percent under the
adapter's tangent-plane reading of a `1_SIGMA` ellipse, which the README
names as the adapter's reading. Records of such events lose the item and
are otherwise unchanged. No refusal reason is added, and `ADAPTER_VERSION`
stays 1.0.0. Open for the maintainer: what a direction from true north
means at exactly 90 degrees, and what surface, mapping and distribution a
`1_SIGMA` ellipse stands for; an answer can move the constant or remove
the region away from a pole. Not manifest-listed.

The branch `wave/precut-hash-note-2026-11` (2026-11-14) is a records
correction. The gateway documents branch edited `policy/README.md`, and the
gateway's runtime policy hash covers every file under `policy/`, so that
hash and each lane's contract hash differ from the tree before it, though no
policy rule differs. A gateway started with a required policy or contract
hash from the earlier tree exits at startup. Open for the maintainer:
whether a file that states no rule belongs in the hashed directory.

The branch `wave/guidance-citations-2026-11` (2026-11-14) is the repair of
finding S3 of the pre-cut range review of 2026-11-14, merged on the
maintainer's selection of 2026-11-16. It moves 271 of the line references in
`tools/validation_guidance.yaml` that commits after v1.1.27 left off their
text, each to the place where the text it named at v1.1.27 now stands: 251
where that text stands at one place, and 20 where it stands at more than
one and git's own line mapping from v1.1.27 lands on one of them (from the
seeded review of 2026-11-14). It adds a registry test that requires every
citation into `policy/violation-codes.yaml` to name the whole block of a
code its entry is about, and an entry that cites the registry to cite its
own code's block; an entry that makes no line reference into the registry
is outside the rule. Four references that stand as part of a block or
begin on a comment are listed with the text of the registry line each
begins on, and the test reports one whose line no longer holds that text.
Twelve named citations are read at their first line. It is the repair the
2026-11-10 paragraph above books for the validator, schema and gateway
citations, and it also covers the registry citations, which that booking
does not name. The mutants and the full validation ran on it on
2026-11-16, before the seeded review of that day added one test row, and
found only the red that develop has between cuts, on the release
manifest's pins. The gateway's line-count test holds
`gateway/src/gateway.py` at 3723 lines since the command dedupe's merge
(3424 after the bounded event index's merge, 3389 before); a branch that
changes that file's length moves its citations in the same change, as
those merges did. The `gateway/src/gateway.py` numbers quoted in the list
below are the ones the command dedupe's merge gave, each naming the text
it named before.

Open from that branch, for a reading by hand, none of it moved:

- 12 references the range displaced whose cited text it changed, so that
  moving one is a judgment about what the citation meant. 5 now begin off
  their text (guidance lines 52 twice, 754, 1565 and 1568), 5 begin on it
  and end short of a block that gained lines inside the cited range (1046,
  1058 twice, 1107 and 1370), and 2 name text the range changed in place
  (804 and 809).
- 3 references that named blank lines already at v1.1.27 (guidance lines
  167 and 1419, `gateway/src/gateway.py:1909`, and 1082,
  `gateway/src/gateway.py:1690-1691`). The reference on line 1419, in the
  `PROFILE_MISMATCH` remediation, moved on 2026-11-18 to the
  `validate_profile` call it first named.
- 5 references that were off their text before the range: on guidance line
  167, `tools/validate.py:160` and `gateway/src/gateway.py:2710`; on line
  499, the 1.1.0 schema's `:1878`; on line 1319, the 1.1.0 schema's
  `1815-1824`; and the `NON_FINITE_VALUE` entry's schema line, which moved
  with the text it named then and still names
  `LINEAGE_FUSION_MEMBERS_NOT_IN_BASED_ON`.
- A sixth reference of that kind, found by the seeded review of the bounded
  event index's merge: the `COMMAND_EVIDENCE_UNRESOLVED` entry's gateway
  citation on guidance line 1760 names the first
  `if timing_state is not None:` in `gateway/src/gateway.py`, while its note
  is about the later `timing_state.record(instance)`; at the tag v1.1.27 it
  named the same first line (2712, against the record call at 2964 and
  2965). The named row that reads it checks only the text
  `if timing_state is not None:`, which both places hold. Moved on
  2026-11-18 to the record call, and the row now reads
  `timing_state.record(instance)`.
- No general test reads the citations into `gateway/src/validators.py`,
  `gateway/src/gateway.py`, the schemas, the tools or the adapters;
  twenty-two named rows read a first line each (twelve until
  2026-11-24).
- **Guidance citations into the gateway** (found 2026-11-18). The
  guidance file's `gateway/src/gateway.py` references drifted off their
  text before v1.1.26, and the re-anchorings since v1.1.27 kept each on
  the text it named at v1.1.27. Mapped by text from the file's first
  version (b1dcb26, 2026-08-26) onto develop at 38dcdcb, the 31 references
  that pair with that version stand as follows: none sits on its first
  text, 18 have their first text once elsewhere, and 13 have it nowhere or
  in more than one place. On 2026-11-18 the `PROFILE_MISMATCH`,
  `ENCODING_UNSUPPORTED` and `COMMAND_EVIDENCE_UNRESOLVED` entries were
  moved onto their first text: 15 references, 11 in their citation lists
  (8 of the 18 and 3 of the 13) and 4 in the `PROFILE_MISMATCH`
  remediation. On 2026-11-24 the other ten of the 18 were moved, in
  `EVENT_TYPE_NOT_ALLOWED_FOR_PROFILE` (one citation string holding two
  references), `INVALID_GEO_FIELD`, `SCHEMA_INVALID` (three),
  `SCHEMA_VIOLATION_INVALID_REASON_CODE` and `TIMING_STATUS_UNSYNCED`
  (four), with four of the 13 in the same entries placed by a reading
  where their block grew (`SCHEMA_INVALID` two, `TIMING_STATUS_UNSYNCED`
  two). Open: the other six of the 13 for a reading by hand, the
  references in remediation prose, the references added after the
  first version, and the `gateway/src/validators.py` references, which
  were not measured.
- Whether the nine entries that make no line reference into
  `policy/violation-codes.yaml` should cite their code's block:
  `OBSERVATION_HAS_IDENTITY`, `OBSERVATION_HAS_CLASSIFICATION`,
  `INFERENCE_HAS_TRACK_ID`, `INVALID_QUALITY_HEADING_SOURCE`,
  `LINEAGE_PAYLOAD_BASED_ON_NOT_SUBSET`, `TASK_ACK_INVALID_STATE`,
  `LINK_STATUS_MISSING_REASON_CODE`, `RF_WINDOW_MIDPOINT_MISMATCH` and
  `COMMAND_EVIDENCE_UNRESOLVED`. The registry test does not read an entry
  that makes none, and this branch moves citations and adds none.

The branch `wave/mavlink-window-refusal-2026-11` (2026-11-16) builds the
maintainer's selection of 2026-11-16 on finding S1, its option (A), in
Class C. The MAVLink egress returns None for a command whose
`valid_from_ts` is later than its `event.ts`, compared strictly as the
SAPIENT egress compares them, for a `valid_from_ts` it cannot read, and
for a `valid_from_ts` beside an `event.ts` that is absent or cannot be
read. A command without `valid_from_ts`, or with a null one, goes out as
before. The reader is a copy of the SAPIENT egress's, and the tests hold
the two copies to the same code and the two egresses to the same refusals
on the window cases. What stays open is in gap (x). Not manifest-listed.

The branch `wave/auto-lane-ambiguity-2026-11` (2026-11-16) closes finding
S2 of the pre-cut range review of 2026-11-14 on the maintainer's selection
of 2026-11-16, option (a) of the S2 evidence, with the structural test of
the build ruling's amendment. After the strict protobuf decode refuses a
datagram as ambiguous, the `auto` input lane re-raises the refusal only
when the new `zmeta_proto.carries_event_members` finds the datagram to be
one whole protobuf message whose top-level field numbers include 2, 3 and
4, whatever their wire types; any other datagram falls through to the
UTF-8/JSON attempt as at v1.1.27 and reads `SCHEMA_INVALID`. A compact or
CBOR datagram cut short, a compact datagram with one trailing byte and
plain text no longer read `DECODE_AMBIGUOUS` on that lane, so link loss no
longer raises the count the third field leg reads. A complete event with a
stray, mistyped or repeated field stays `DECODE_AMBIGUOUS` on both lanes.
The held class, a refused message that is also cut short or malformed at
its top level after the refused field or lacks field 2, 3 or 4, reads
`SCHEMA_INVALID` on `auto` and `DECODE_AMBIGUOUS` on `proto`; tests hold
seven members on both lanes, among them the three edge cases put to the
maintainer: a stray field with no `payload`, a stray field alone, and a
stray field followed by a one-byte cut. The test decodes nothing, so the
gateway still never asks for
the forensic skip mode. `gateway/src/gateway.py` keeps its 3389 lines and
its pin, and no citation into it, into `zmeta_proto.py` or into
`spec/protobuf-encoding.md` moves. One fixture in
`conformance/encoding-negative/gateway-must-fail.jsonl` holds a cut compact
datagram on `auto` to `SCHEMA_INVALID`. No contract, schema or policy file
changes, and no runtime hash moves. The paragraph it adds to
`spec/protobuf-encoding.md`, after line 131, states the `auto` lane's
rule; it was added on the maintainer's word of 2026-11-16, since doctrine
F7-01 records the rule the specification states among his words.

Open from that branch:

- Option (c3), not selected and not built: on `auto`, a cut compact
  datagram reads the UTF-8 attempt's error text, not the CBOR attempt's
  "unexpected end of data", which the `compact` lane reports.

The branch `wave/ais-static-keys-2026-11` (2026-11-24) is maintainer item
M1 of the AIS static ruling of 2026-11-18, as adopted with corrections on
2026-11-24 after its refutation. The AIS ingress adapter (1.2.0) carries
static and voyage data that a merging step placed in a position report:
`ais_imo`, the four `ais_to_*_m` dimension keys under the all-or-none rule,
`ais_draught_m`, `ais_destination`, the ETA as two pairs
(`ais_eta_utc_month` with `ais_eta_utc_day`, `ais_eta_utc_hour` with
`ais_eta_utc_minute`) and `ais_static_rx_ts`, the receipt time. The input
keys are AIS-catcher's JSON names (`imo`, `to_bow`, `to_stern`, `to_port`,
`to_starboard`, `draught`, `destination`, `month`, `day`, `hour`,
`minute`) and one adapter-defined key, `static_rxtime`, the static
message's own `rxtime`. These keys ride only with a usable `static_rxtime`;
one that is present and unusable drops every merged field, the name, call
sign and ship type included, and never the report. The ship type is bounded
to its eight-bit field on every report. The AIS harness pair pins the keys
and `payload.features.ais_static_rx_ts` under `utc_z_paths`, and its
absence on a report with no merge. The producers pass the fields to the
adapter after a cut and a re-pin, both the maintainer's; until then they add
the same names after the pinned adapter.

Open from that branch:

- M5 is built: the branch `wave/ais-unaged-static-drop-2026-11` below drops
  a merged name, call sign and ship type that come with no receipt time.
- M2 is answered: on 2026-11-25 the maintainer confirmed these names as
  reference names in waiting (his answer (a) to Q2).
- The candidate `ais_length_m` and `ais_beam_m` for a declaration with no
  reference point (adoption B1) are not built; such a declaration carries no
  dimension keys.
- The judgements the lane rules on before merging are in the branch's
  hand-back.

The branch `wave/cbor2-place-naming-2026-11` (2026-11-24) has the gateway
name the decoder when cbor2 refuses a datagram itself. The three
`cbor2.loads` calls on the gateway's decode paths go through
`cbor2_loads_naming_refusal` in `zmeta_decode_guard.py`, which raises a
ValueError naming the cbor2 backend, the governing clause of
`spec/compact-binary-mapping.md` and cbor2's own message. The datagram is
still refused as `SCHEMA_INVALID`, and it is not `DECODE_AMBIGUOUS`. The
requirement reads `cbor2>=6.1.2,<7`, in place of the bound of 2026-11-18.
`gateway/src/gateway.py` stays at 3723 lines, so no guidance citation
moves, and no changed file is manifest-listed.

The branch `wave/guidance-gateway-citations-rest-2026-11` (2026-11-24)
moves the 15 `gateway/src/gateway.py` references of five guidance entries
(`EVENT_TYPE_NOT_ALLOWED_FOR_PROFILE`, `INVALID_GEO_FIELD`,
`SCHEMA_INVALID`, `SCHEMA_VIOLATION_INVALID_REASON_CODE` and
`TIMING_STATUS_UNSYNCED`) onto the text the guidance file's first version
(b1dcb26) cited, the drift recorded here on 2026-11-18. Ten rows added to
`gateway/tests/test_validation_guidance.py` fail on the old citations and
pass on the moved ones. No code or manifest-listed file changes.

The branch `wave/consumer-profile-docs-2026-11` (2026-11-24) records
doctrine cycle F12, three OPEN tensions: no text says which profile a
receiving consumer validates against (F12-01, also an occurrence of
R1-11-14); the `profile` stamp selects a more tolerant rule set at L and
nothing authenticates it (F12-02); and a static claim heard earlier rides
on an observation (F12-03, beside F4-02). `tools/README.md` now validates
the L-authored command examples at `--profile L`, and `README.md` says to
validate one's own events at the profile they declare. The governed
consumer-profile sentence, a `--profile` event mode in `tools/validate.py`
and R1-11-14 touch profile projection and stay the maintainer's.

The branch `wave/ais-fixture-made-up-values-2026-11` (2026-11-24) replaces
a vessel name and call sign that appear to belong to a real vessel with
`ZMETA SHIP` and `Q0XX`, in 16 places: the AIS ingress fixture, the SAPIENT
egress test that reuses it, and four AIS conformance vectors. Each test and
vector checks what it checked before. The maintainer answered on
2026-11-25 to fix forward with a release-notes line (Q4 (b)); earlier
releases and the repository's history keep the former values. The vectors
are manifest-listed, so their pins read stale until the cut.

The branch `wave/compact-mapping-state-data-ref-2026-11` (2026-11-25), on
the maintainer's answer of that day (Q8 (a)), drops `payload.data_ref` and
`payload.data_refs` from the Profile L size tips and from the
STATE_EVENT/TRACK_STATE row of the payload budget table in
`spec/compact-binary-mapping.md`, and says why: contract 7.7 prohibits raw
artifact references in a STATE payload. No validation changes. The file is
manifest-listed, so its pin reads stale until the cut.

Four branches of the documentation audit of 2026-11-25 correct documents
against the code, each finding kept by an Opus refutation, with no
behaviour change. `wave/audit-docs-2026-11` counts the checksums-only
releases v1.1.5 through v1.1.22 as eighteen in `RELEASE_CHECKLIST.md`,
corrects what `CONTRIBUTING.md` says `tools/check_adapter.py` runs (a
manifest-listed file), and gives `tools/README.md` an "Other Tools"
section. `wave/audit-quickstart-2026-11` has the quickstart's Docker steps
repeat the service's install and say that `gateway/docker-compose.yml`
forwards to the container's own loopback.
`wave/audit-adapter-readmes-2026-11` corrects five adapter READMEs and two
code comments, and `wave/audit-adapter-readmes-b4-2026-11` six more and
the MAVLink ingress README a second time, eleven distinct files in all. The
signed `release/RELEASE_NOTES_v1.1.23.md:74` and
`docs/zmeta_doctrine_review_log.md:2347` still read "Sixteen releases";
whether an erratum corrects them at the cut is the maintainer's.

Two more units of that audit merged on 2026-11-26.
`wave/audit-sapient-docs-2026-11` corrects the SAPIENT ingress README and
docstring and the `sapient-bsi-flex-335` mapping pack's README,
`enums.yaml` and `mapping.yaml` against the adapter, with no behaviour
change; the pack's `tests/expected.json` is regenerated from the adapter,
and a new test compares the two. Its raw-provenance wording is option (a)
of question Q-NEW2: a detection report's raw blocks ride on the
observation, when one is emitted. Option (b), carrying them on an
inference event too, is a runtime change and stays the maintainer's.
`wave/audit-leftovers-2026-11` has the ingress template's
`load_mapping_pack()` find a pack through its `pack.json` (it found none
before), a change in a teaching template that no shipped adapter imports,
with a new test that fails on the old loader; it also fixes the bladeRF
pack's step order and names, in the MAVLink mission-intent egress README,
the altitude refusal inside a copied `risk_adjudication` record. Neither
changes a manifest-listed file.

The branch `wave/ais-unaged-static-drop-2026-11` (2026-11-26) is item M5
of the AIS static ruling, built on the maintainer's answer of 2026-11-25
(Q3 (a)). The AIS ingress adapter (1.3.0) drops a merged name, call sign
or ship type that comes with no receipt time, on types 1, 2, 3, 18 and 27
and on a record with no message type, since none of the three is that
report's own. A message 19 keeps its own name and ship type with no
receipt time, and a call sign does not ride on it. With a usable
`static_rxtime` all three ride as before, with `ais_static_rx_ts`. The
tests that pinned the old behaviour now pin the new one, with a control
beside each drop, and the conformance vectors are unchanged. What the
step to 1.3.0 means is open as doctrine H1-01 and is the maintainer's.

Open, in order of proximity:

1. **The consumers' re-pin to v1.1.27**, once at this tag in the order the
   maintainer chose on 2026-10-26: the hub, the COP, the plane with the
   partner's far-side `cds` re-check (the `cds` output changes for any track
   whose remaining validity at projection is shorter than the window), the
   producers last. Every
   consumer's pinned `contract_hash` stays its tag's until it re-pins.
2. **Follow-ups from the 7.6 definition's reviews.** Still open, its own
   branch: (a) a relation check that reads a FUSION_EVENT's `last_seen_ts`
   against its members' times, with its own failing negative control,
   which also decides what the reference projector's late-input stamping
   means (it stamps the just-processed observation's time, so a late
   arrival yields a `last_seen_ts` earlier than the latest member's; the
   never-later clause still holds). The three candidate relations (never
   later; some member's time; the latest member's time) and a prototype
   with four controls seen failing are in the private session record
   `local/evidence_relation_check_last_seen_ts_2026-10-28.md`; on
   2026-11-02 the maintainer selected the sentence as written (never later
   AND the latest member's time), so the projector change rides that
   branch, which opens after the v1.1.28 cut on the maintainer's selection
   of 2026-11-16. Done in the records pass of 2026-11-02: (b) the two inline
   test fixtures that carried the old relation
   (`gateway/tests/test_lineage_semantics.py`,
   `tools/test_workflow_end_to_end.py`) now give the member observation's
   `event.ts`; (c) the 92 contract line citations in
   `tools/validation_guidance.yaml` past the 7.6 insertion point, and
   seven continuation references on six of its lines, shifted by the two
   inserted lines, each verified to name the same text as before; (d) the 2026-10-27 changelog entry's "follow-up work for the
   next records pass" wording. The same pass added one evidence bullet
   (the demonstration's photograph path, PHOTO-01) to the roadmap
   candidate `raw-data-absent-evidence-status` on the maintainer's
   selection of 2026-10-28; same organization as the 2026-09-30 entry, no
   promotion asked.
3. **The maintainer's definitions and bookings, with the evidence put to
   him first** (the session records of 2026-10-27, each with seeded
   refuters): the media-evidence bookings; hazard 4 (whether
   `ENCODING_UNSUPPORTED` extends to every output lane); F4-02 (a
   cooperative broadcast received by relay: who measured it). The
   `heading_deg` definition left this item on 2026-11-02: contract 6.4
   defines it as the course over ground, and the MAVLink template was made
   conformant in the same branch (doctrine F6-01). The rebuild ruling's
   hazards 1 and 3 left this item on 2026-11-02 (doctrine F7-01): the
   reference decoders refuse a duplicate JSON key and an unknown, mistyped or
   repeated protobuf field under `DECODE_AMBIGUOUS`, on the post-lock route.
   From that decision the contract sentence stating the JSON duplicate-key
   rule landed on 2026-11-10 (contract 3.5), on the maintainer's selection
   of that day, together with the move of four reference tools to the
   refusing reader (`tools/check_compat.py`, `tools/validate_examples.py`,
   `tools/validate_bad_events.py` and `tools/validate_conformance.py`).
   The twelve other readers of event or fixture JSON, eight tools, the
   gateway's self-test reader and three development harnesses, moved to
   the refusing reader on 2026-11-11 on his selection of 2026-11-10
   ("Yes, before the cut"; branch `exp/json-readers-refuse-2026-11`).
   Reads of schema files and of the gateway's config file stay as they
   were. The sentence in `spec/protobuf-encoding.md` that a member repeated
   inside `payload_json` falls under contract 3.5 landed on 2026-11-11 on
   his selection of that day (branch `wave/payload-json-sentence-2026-11`).
   Selected the same day, for branches after the
   next cut: duplicate map keys on the CBOR and compact lanes, which this
   repository's `zmeta_cbor` (the reference CBOR path) and the cbor2 fallback
   both resolve last-wins (a change to `zmeta_cbor` here, a later branch);
   trailing CBOR bytes on the cbor2 fallback only (`zmeta_cbor` refuses them).
4. **The signing tripwire** (Tier 2 item 6 below; the downstream decision
   register outside this repository carries it as DR-15): not yet, by the
   maintainer's word of 2026-11-02. The registry bar is two independent
   organizations and a documented 2.6 failure the outer rings cannot
   solve; no second organization's need is on file, and the downstream
   deployments file the independent-need evidence when their DMZ exists.
   Re-affirmed 2026-11-09 on the maintainer's selection, after a reading of
   the downstream records: a peer organization's STATE and FUSION reach a
   domain display, against producer authority and under a failure banner,
   as display only, not as a fusion input or a command basis; the
   downstream admission boundary's first slice is merged code deployed on
   no host, and a boundary from the same maintainer cannot be the second
   organization (the independence rule of 2026-09-30); the partner
   federation is outbound only with an empty inbound group. Nothing moves
   the candidate past `proposed`.
   What would make the question arguable is recorded: a peer's
   COMMAND_EVENT or STATE_EVENT used as a command basis or a fusion input on
   the strength of its declared producer; human authorization of a movement
   command; a label whose scope reaches a trust boundary. The
   counter-reading stays his to weigh (Tier 2 item 6 calls the condition
   arguably met for coalition or contested use; C1-06 calls the adversarial
   trust boundary the deployment class most likely to evaluate ZMeta).
   **C1-07** (canonical byte form) is DECIDED 2026-11-02 (doctrine C1-07);
   its text change rides the `canonical-byte-form` branch when the first
   hashing need appears; the design note gives the order.
5. **Forward edits from the 2026-09-21 share-readiness scan** (private
   session record), each the maintainer's election, unchanged.
6. **Local hygiene:** `refs/backup/*` holds the pre-rewrite tips; delete
   them once satisfied. On 2026-11-10 the maintainer selected the deletion
   of the merged local branch refs, and 31 were deleted that day in the
   working clone, `exp/last-seen-ts-7-6` among them; each was merged into
   `develop`, and the remote's branches were not touched. Merged refs made
   after that day are kept until he says otherwise. The local branch
   `pr/8-review` (2026-08-11, finding N7 of the pre-cut range review of
   2026-11-14) was bundled outside the repository on 2026-11-25 and
   deleted on his answer (a) to Q1 of that day, with 50 merged branches
   bundled and deleted beside it; the remote's branches were not touched.
7. Items 5 through 10 of the 2026-10-12 state below (guidance gaps (a)
   through (af), the two gateway defects held then, the CoT `how` default,
   the `event_id` recorded twice) carry, items 7 and 8 as updated there:
   their fixes, the command dedupe hold and the bounded event index, are
   merged on the maintainer's selection of 2026-11-16.
8. **The next cut's condition for the `observed_at` refusal, and the re-pin
   order it sets.** The cut that carries the refusal of a STATE whose
   payload holds `observed_at` (the branch `exp/state-observed-at-2026-11`
   above) follows two acts in the other lanes, in this order: the
   consumer's dating fix, then the producer's removal of the field. Both
   acts were made on 2026-11-11, in that order, each merged into its own
   lane's integration branch. Neither is yet on its lane's deployed line:
   the consumer's fix is not promoted, and the fielded producer's image
   predates the removal, measured by that lane on 2026-11-14. The re-pin
   order at that cut: no validating consumer re-pins to it until the
   fielded producer runs an image without the field, because a gateway on
   the cut's policy refuses every STATE from the present image as
   `STATE_HAS_RAW_FEATURES`. The live evidence is the third field leg's
   count of that refusal, zero on the producer's STATE once it runs an
   image without the field. The records state the cut's condition as the
   two acts in their order; both are made, each merged into its lane's
   integration branch, so the condition is met. Deployment is not part
   of the condition and governs only this re-pin order. The cut itself
   stays the maintainer's word.
   This item is from the pre-cut range review of 2026-11-14 (its M2), which
   found no tracked record that either act had happened. It is appended
   rather than placed by proximity so that the item numbers the worklog
   and the CHANGELOG cite stay as they are.
9. **The overview's edge figures and their two data files** (branch
   `wave/edge-overview-2026-11`, 2026-11-30). Figures g1 to g6 in
   `docs/zmeta_professional_overview.md` come from
   `docs/diagrams/generate_figures.py`. g6 draws the adapter authoring path
   and is not drawn if `adapters/AUTHORING.md` loses a heading, ladder line,
   repeated statement or ladder tool it shows; change the figure's lists in
   the generator with the guide. g1 and g2 run the reference adapters
   and the two projection validators at generation time, so the generator
   now needs `requirements.txt` installed; a change to an adapter's output,
   the projection catalog or the precision policy shows up as a redrawn
   figure or a refusal to draw. g5 draws from
   `docs/diagrams/edge_footprint.json`, a record of `tools/sim/footprint.py`
   runs rather than a generation-time measurement: re-run its commands and
   replace the runs when the gateway's cost may have moved, and the
   overview's footprint tables with them. Only runs longer than 330 seconds
   show the steady state, because `EventDedupeCache` keeps 300 seconds of
   `event_id`s and scans the whole table on every event; the steady-state
   cost per event therefore rises with the rate (2.93 ms at 60 per second,
   3.32 ms at 150 per second on the measured core). Whether that scan
   should change is a runtime question for a gateway wave. The generator also redraws
   `d3-true-today.svg` with current counts, which the ontology reference
   (verified at v1.1.25, prose included) does not yet match; d3 is kept at
   its committed state until that document is refreshed. The overview's
   egress table marks the TAK Protocol and ASTERIX CAT062 adapters as not
   yet released; the next cut clears that sentence.

The v1.1.27 publication was completed on 2026-10-27: the tag, the
signatures, the push and the seventeen-asset release, verified as
published (the worklog entry "v1.1.27 published" of that day). Next
session: the re-pins as each consumer's session reports, and the v1.1.28
cut on the maintainer's word, on the case re-read against 56847a8, after
the two remaining field legs, with item 8's re-pin order in force. Of the
three field legs he set before the cut on 2026-11-10, the second ran on
2026-11-11. These records hold no run of the first (the TAK Protocol
adapter against a TAK Server and a client) or of the third (a consumer
running a `develop` gateway for a day), and no word of his releasing them.

## Previous state (2026-10-12): THIRTEEN MERGES ON DEVELOP SINCE v1.1.26 PLUS THIS RECORDS WAVE, NOT RELEASED; TWO GATEWAY FIXES HELD ON BRANCHES

`develop` == `origin/develop` at the merge 0231151 plus this records wave
(`wave/records-pass-2026-10-12`; 0231151 is the records wave of
2026-10-07, merged on the maintainer's go of 2026-10-11 with the first
edit to `spec/semantics-contract.md` since v1.1.20 and its lock anchor;
the merge list below is as written on 2026-10-01; the two held gateway fixes are
`exp/command-dedupe-validity` and `exp/gateway-state-bound`);
`main` == `origin/main` == a2e4d7a, the v1.1.26 line, unchanged. Everything
below landed on the maintainer's go of 2026-09-30, which handed this
repository's open questions to its own recommendations as revertible
decisions. Independent agents reviewed the command wave and the last
registry wave before they merged; the F3 rule came from a top-tier review of
the question; a records and disclosure check covered every wave, three of
them after their merge; and each new guard was mutation-tested:

- `wave/registry-candidates-2026-09` (merge 9045a5d): the five upstream asks
  through the registry; doctrine U1-02 decided as the routing proposed;
  `event-signing-anti-replay` depends on `canonical-byte-form`.
- `wave/command-authority-2026-10` (merge 83a969c): the strict command
  posture as two policy variants and `tools/assemble_policy_dir.py`
  (doctrine E1-01, E1-02); the reference `policy/` directory is unchanged.
- `wave/cds-f3-2026-10` (merge b674c77): the `cds` profile's stale is capped
  at the event's own claim; lapsed claims refuse or go out stale by option;
  `VALIDITY_LAPSED` and `AFFILIATION_ASSERTED` are counted by name (doctrine
  F3-03, F3-04, F3-05 decided).
- `exp/cot-standard-hardening` (merge 93b4122): the three booked
  standard-profile items.
- `wave/registry-candidates-2026-10` (merge 9a6ee74): the destroyed-with-
  receipt candidate state on `RAW_DATA_ABSENT_STATUS`, proposed
  `SEARCH_PATTERN`, and `docs/zmeta_event_signing_design_note.md` (doctrine
  E1-03, E1-04).
- `wave/scope-check-2026-10` (merge a79376b): the fixes from a scope check
  of the five waves above; the doctrine status DECIDED (delegated).
- `exp/failure-modes-honesty` (merge 17c1a15): the shipped edge configs
  name only the failure modes the gateway reads; a startup warning for any
  other (doctrine E1-05).
- `wave/records-corrections-2026-10` (merge 492a920): the `translate:`
  transform claim corrected; needs and gaps booked.
- `wave/records-evidence-2026-10` (merge edf1905): records only. Evidence
  on the CoT `how` default, the gateway's validation-state growth with
  measurements, the held branch's review history, guidance gaps (x) and
  (y).
- `exp/cot-how-shape`: a configured CoT `how` that does not have the shape
  of a how token is a configuration error under every profile. An absent
  `how` is still omitted; that default is item 9 below.

The last two landed on 2026-10-01 under the maintainer's grant of that day
for merges of a session's own finished, verified work, each after an
independent review.

This paragraph states the branch as it stood on 2026-10-12; it is merged
on the maintainer's selection of 2026-11-16 (the current state above).
Held, not merged: `exp/command-dedupe-validity`. The gateway forwards a
duplicate command once 300 s have passed, against contract 13.2; the branch
holds a `task_id` for the command's whole validity (doctrine E1-06, OPEN,
recorded on that branch; item 7 below). The first fix was not ready: it
went through five rounds of independent review on 2026-10-01 and was
revised after each. The fifth read the whole branch cold, found no defect
in the code, and judged it ready to merge; what changed after it is a
docstring, one word of the README and tests. The doctrine entry on the
branch records every review. It is a command-path change, so its merge is
the maintainer's.

On 2026-10-01 the repository also answered several dozen questions from
downstream implementations. Two rounds of independent audit against
the v1.1.26 text did not uphold 43 of 101 answers in the first round and 32
of 73 corrections and later answers in the second; each recipient was sent
the corrections. The lesson is recorded in the worklog: an answer about
the standard quotes the text it rests on, says so when the documents are
silent, and is checked by an independent reader before it is relied on.

Change classes (docs/zmeta_change_governance.md): the two registry waves are
Class B registry records with Class A notes; the command wave is Class B
(the variants are manifest-listed in `policy_bundle`) with Class C for the
tool; the F3 and hardening waves are Class C (adapter and gateway). The
registry and roadmap commits left the release manifest stale on purpose, as
every change between cuts does; the next cut regenerates it.

A scope check of the five waves (2026-10-01, three independent reviews
against the North Star, the design gates, the governance, the contract and
the registry rules) found all five inside ZMeta's defined scope and none
widening the kernel or the governed vocabulary. Its fixes landed on
`wave/scope-check-2026-10`. U1-02, F3-03, F3-04 and the F3-05 opt-in carry
the doctrine status DECIDED (delegated): the repository decided them on the
maintainer's go of 2026-09-30, and they stand until the maintainer reviews
them.

Counts: registry 68 entries, roadmap 22 candidates. The battery reads the
release-pin band until the next cut: the kernel gate's nine
`RELEASE_MANIFEST_*` lines on the registry, roadmap and semantic contract
files, and
`test_release_manifest.py` (3) and `test_release_package.py` (10) in
`python -m pytest -q`; every other check passes.

Open, in order of proximity:

1. **The next cut** is the maintainer's: it carries the thirteen merges on
   `develop` since v1.1.26 (the ten listed above, the 2026-10-02 records
   merges 78ea97b and 9ae0028, and 0231151) and this records wave, the
   dedupe fix and the bounded event index (`exp/command-dedupe-validity`,
   `exp/gateway-state-bound`) if the maintainer accepts them, and, with
   `wave/records-gaps-2026-10` merged on 2026-10-11
   (0231151), the first
   edit to `spec/semantics-contract.md` since v1.1.20 (the section 22
   class table's `ZMETA-GATEWAY-REFERENCE`, on the maintainer's go of
   2026-10-07), which changes the manifest's `semantic_contract_hash`,
   the value the optional `--verify-contract-hash` cross-check compares a
   claim's `contract_hash` with from that tag on. The reference
   gateway's startup `contract_hash` (`tools/compute_contract_hash.py`)
   moves with this edit too, the only change since v1.1.26 that moves it
   for the default schema and policy, so a deployment that sets
   `require_contract_hash` recomputes it when it re-pins. The
   `cds` output changes relative to v1.1.26 for any track whose
   `valid_for_ms` is shorter than the window, so a consumer that re-pins to
   the cut confirms the shape with the far side first.
2. **The signing tripwire** (handoff Tier 2 item 6) and **C1-07** (canonical
   byte form) stay with the maintainer; the design note gives the order.
3. **Forward edits from the 2026-09-21 share-readiness scan** (private
   session record), each the maintainer's election, unchanged.
4. **Local hygiene:** `refs/backup/*` holds the pre-rewrite tips; delete
   them once satisfied.
5. **Guidance gaps the scope check found**, each a question the documents
   do not answer, for the maintainer to settle in the named document:
   (a) whether a recorded go may delegate open doctrine decisions, and what
   makes them revertible (governance, Human And Agent Responsibilities);
   (b) who judges a wave good to merge into `develop` (governance,
   Branching); (c) which command-policy knobs are tunable and which are
   locked command safety (`configs/policy-variants/README.md`); (d)
   whether gateway-internal metric tokens such as `cot_skip_reasons` are
   governed vocabulary (`gateway/README.md` and governance Class C); (e)
   the registry category for a command-payload extension, what a proposed
   record may fix, and whether `risk_relevant` must be decided
   (`spec/extension-registry.md`); (f) what a display projection does with
   an event already past its validity (contract Section 14, Class B); (g)
   whether a change in a reference adapter's output makes a cut a patch or
   a minor, and what the notes must say (governance, Versioning Rules, and
   `RELEASE_CHECKLIST.md`); (h) whether an advisory note scoping a Class D
   branch is its plan-only document (governance, Class D); (i) whether a
   manifest-listed file under `configs/policy-variants/` is Class B or a
   Class C overlay (governance, Change Classes).
6. **Further guidance gaps from downstream questions (2026-10-01).** Four
   downstream implementations asked questions their reading of v1.1.26 did
   not settle. Each was answered from the documents, in the narrowest way the
   text supports, and the answers are recorded privately. Where the documents
   were silent: (j) how a prefix other than `vendor.<owner>.<name>` is
   approved, and whether vendor keys on STATE belong at the payload root or
   under `payload.extensions` (`spec/extension-registry.md`, Collision And
   Namespace Rules); (k) `STRUCTURED_QUALITY_BLOCK` lists OBSERVATION_EVENT
   only while contract 21.1 allows `payload.quality` on other payloads, and
   neither schema applies `$defs/quality` on STATE (registry and schema,
   Class B); (l) a canonical carrier for synthetic and replay labels, whose
   tripwire fired on 2026-08-26 (roadmap `replay-synthetic-labels`); (m)
   whether a consumer may refuse on an ignorable extension's value as a
   diagnosed policy decision (contract 3.3); (n) which source field a
   deployment binds to an authenticated credential, and whether a
   whitespace-only identifier is valid (contract 4.5, schema); (o) what a
   non-reference CoT egress may do with `payload.class`, including that it
   must not supply an affiliation the event did not carry, whether the CoT
   uid must equal `track_id` byte for byte, and the CoT egress adapter's
   status (contract 14, ontology tension 14); (p) a convention for an unknown
   `model.version`, where the reference estate writes `unknown` in one
   adapter and its own version in another (contract 7.5); (q) a stability
   contract for the experimental 1.1.0 schema across releases, which today
   changes under one `$id` (`spec/versioning.md`); (r) whether a per-event
   UNSYNCED label on a STATE satisfies contract 5.8 without a confidence or
   TTL change (contract 5.8); (s) an honest LINK_STATUS form for a link
   that is down and cannot be measured, since the reference rule is measure
   or refuse and the three link metrics are required (contract,
   LINK_STATUS; `adapters/ingress/mavlink/README.md`); (t) who may author
   a TASK_ACK, where contract 15 names the Comms/Deconfliction Node or
   command-authorized producer and the released examples have the
   platform's own producer author it; (u) whether a transport-level
   identity attestation may serve as a deployment trust input (contract
   4.6 and 16.1 are silent); (v) how long a command's `task_id` is held,
   and who dedupes ordinary events for how long (contract 13.2 names the
   keys and no horizon; contract 15 assigns `task_id` dedupe to the
   Comms/Deconfliction Node or command-authorized producer, and Section 22
   lists dedupe in the gateway class without assigning ordinary-event
   dedupe to an actor); (w) a consumer's display of data that is not
   ZMeta, such as a rejected private dialect (contract 13.5 and 14 govern
   display projections derived from STATE_EVENT and do not say whether a
   consumer may show non-ZMeta data beside them); (x) how a command's
   `valid_from_ts` relates to `event.ts` and `valid_for_ms` (contract 7.8
   lists the field and gives it no rule; contract 5.1 calls a command's
   `event.ts` "the command issue time or validity anchor"), so two
   consumers may compute different validity windows for one command
   (decided 2026-11-02: contract 7.8's last command rule now says the
   window begins at `valid_from_ts` when present, otherwise at `event.ts`,
   and ends `valid_for_ms` after that start; the SAPIENT egress computes
   `task_end_time` from that start and refuses a window that opens after
   `event.ts`, which its end-only bound cannot carry; the profile
   projection catalog preserves `valid_from_ts`; 4.3 names a command's
   `event.ts` its issue time when `valid_from_ts` is present; the reference
   gateway's strip guard protects `payload.valid_from_ts`. Measured by the
   rule: the MAVLink mission intent carries `valid_for_ms` and neither
   anchor, so a receiver can only start the duration at receipt (decided
   2026-11-16 on the maintainer's selection: the MAVLink egress refuses a
   command whose window opens after `event.ts`, by the SAPIENT egress's
   strict comparison, and one whose `valid_from_ts`, or whose `event.ts`
   beside a `valid_from_ts`, it cannot read; a window that has opened by
   `event.ts` still goes out with `valid_for_ms` and no anchor). The
   reference gateway's task dedupe held a `task_id` from receipt for
   min(`valid_for_ms`, 300 s), shorter than a window that opens later
   (decided 2026-11-16 on the maintainer's selection: the branch
   `exp/command-dedupe-validity` is merged, and the gateway holds a
   `task_id` from admission until `valid_for_ms` after the latest of
   receipt, `event.ts` and `valid_from_ts`, plus 60 s, so the hold reaches
   the end of the 7.8 window, measured on the gateway's clock). Still open:
   both reference command egresses send a
   window already closed at issue (a start before `event.ts` whose end
   precedes it); the MAVLink intent for a window that opened before
   `event.ts` ends, at a receiver that starts it at receipt, at least the
   time from `valid_from_ts` to `event.ts` after the window's end, of which
   the closed window is the extreme case. For the next cut: whether this
   change in a reference adapter's output makes the cut a patch or a minor
   (gap (g)); and whether class `ZMETA-COMMAND-GOVERNANCE` lists the
   SAPIENT command egress as a required surface, since two tests in the
   MAVLink egress's test file now import it (a change that moves the
   manifest pin of `conformance/conformance_classes.yaml`). Open on the
   text, for the maintainer: whether `valid_from_ts` may precede `event.ts`;
   whether the 2.1 concurrence of 2026-11-02 covers the 4.3 clause (it picks
   one of the two readings 5.1 already offered; answered 2026-11-12: it
   does, on the maintainer's selection of that day, so the clause is a 2.1
   patch); whether 4.2, 4.7 and 10.4, which permit omitting optional
   members, should except `valid_from_ts` as the projection catalog now
   does (answered 2026-11-12: a bullet in 7.8 excepts it, a 2.1 patch on the
   maintainer's selection of that day)); (y)
   whether a copy with trimmed lineage keeps its `event_id`. Contract 4.2
   lets a profile export stay "the same event" when it only makes listed
   changes, among them "Omit optional fields for bandwidth", and says
   "Such projections preserve the original `event_id`"; the same section
   lists `lineage` among the fields a gateway, bridge, adapter, exporter or
   consumer MUST NOT change. Contract 10.7 lets an edge node under memory
   pressure drop "older lineage references while retaining the most
   recent", and adds that even under degradation "Required lineage remains
   present." What the documents do not say is whether dropping older
   lineage references counts as omitting optional fields, so that the
   trimmed copy is the same event, or as a change to `lineage`. Same-event
   projection dedupe is named as future work (Section 22,
   ZMETA-PROJECTION-ORIGIN), so a consumer that compares copies under one
   `event_id` has no rule for this one difference.

   **Five more, from a field sample read and a downstream ruling on
   2026-10-01.** (z) How a promoted external track with no ZMeta parent is
   emitted. Contract 4.5.1 says "When the external report has no ZMeta
   parent event, promotion metadata MUST preserve enough source identity
   and lineage status for audit", and `policy/producer-authority.yaml`
   allows the lineage status `EXTERNAL_SOURCE`. Both schema lanes require
   `lineage` on a STATE_EVENT with at least one `based_on` entry, and
   neither can check that the id resolves. `policy/lineage.yaml` ignores a
   parent that is not in the store at profile L, warns at M and H, and
   admits only a FUSION_EVENT or a STATE_EVENT as the parent of a
   STATE_EVENT. AUTHORING rule 1 says a family whose lineage is mandatory
   refuses rather than invent a parent, and the four shipped promotion
   paths (CoT, JREAP, MAVLink, SAPIENT fusion node) refuse without parent
   ids. The parentless case the contract and the policy provide for can
   therefore be emitted only by inventing a parent id. Contract 4.5.1 goes
   on to say that a future observation subtype for network and tactical
   reports "may provide a cleaner parent evidence event" and is not valid
   in v1.0; no text says what an adapter emits until a version branch
   adopts one. (aa) A source clock known to be far from UTC. Contract 5.5
   says unsynced clocks "must be marked as UNSYNCED with realistic error
   bounds". The unknown-clock convention in `tools/validation_guidance.yaml`
   widens `est_error_ms` to 60000 ms "so the bound overstates rather than
   understates"; for a clock known to be off by more than a minute that
   value understates. Contract 5.1 says `event.ts` "does not represent
   publish time, transmit time, or receive time", and doctrine F1-01
   records a producer's re-stamp to wall-clock time as a breach of it,
   while the bladeRF adapter stamps one of its two cases with adapter
   receive time and records which in `features.timestamp_source`. No text
   says whether an adapter may correct a known constant offset, or what it
   does with a source timestamp it knows to be wrong. (ab) A sensor that
   runs its own tracker. Contract 4.5.1 names "CoT/TAK, JREAP-style
   gateways, MAVLink bridges, and vendor COPs" as external track sources
   and the vocabulary crosswalk sends a radar track from an external system
   to that path, while the contract lets a sensor emit OBSERVATION_EVENT
   and SYSTEM_EVENT and reserves `track_id` to fusion authority. For the
   modality, the crosswalk's answer is "If you own the sensor and need the
   modality, propose it". The documents do not say whether a sensor's own
   track is an external report to promote, and (z) applies to that path
   whatever the modality, because an observation is not an admitted parent
   of a STATE_EVENT. (ac) A carrier for how a position was derived.
   `adapters/egress/cot/README.md` says "No ZMeta field carries that
   claim"; the 1.1.0 `quality.geo_status` carries two partial statements
   (CONFIGURED, ESTIMATED), and the schema applies that block on
   observations only (gap (k) above covers STATE). A projection into a
   format that requires a derivation claim, such as CoT `how`, has to take
   it from deployment configuration, per sensor at best. (ad) TIME_STATUS
   has no declared place for the basis of its bound: `est_error_basis` is
   registered as a member of `payload.timing_quality` only (registry
   `TIMING_ERROR_BASIS`). Neither schema lane closes the TIME_STATUS
   metrics object, so an undeclared `est_error_basis` key there validates,
   and no text defines it.
   **One more, from a consumer's question on 2026-10-07.** (ae) FUSION_EVENT
   has no governed validity window. Both schema lanes define `valid_for_ms`
   on TRACK_STATE and on commands only, and the FUSION payload is open, so a
   `valid_for_ms` a producer writes on a FUSION_EVENT validates on both lanes
   with no definition and no type check (a string value validates too); one
   deployment's producer wrote one when the question was asked on
   2026-10-07. Contract 5.1 makes a FUSION_EVENT's `event.ts` "the time the
   fused estimate is valid for", and 7.6 gives the payload `last_seen_ts`.
   Contract 13.3 says that at STALE "confidence and TTL must decay" and that
   at LOST state emission stops or stays stale "until TTL expires", without
   naming the field that carries the TTL; where the contract names the field
   behind a track's TTL, it is the STATE_EVENT's `valid_for_ms` (10.7, 14).
   The documents set no window for a fusion estimate: 13.3 leaves STALE and
   LOST to "a configured threshold", 13.4 leaves decay formulas to "policy
   or producer guidance", and the advisory track lifecycle pattern judges a
   track active by the latest TRACK_STATE's `valid_for_ms`
   (`docs/zmeta_track_lifecycle_pattern.md`, section 2). The reading given
   to the consumer, recorded as a reading and not as a ruling of the
   standard: until a second independent implementation needs a governed
   window (roadmap candidate `track-lifecycle`), a consumer ages a fusion
   estimate by its own labelled policy (13.4), and a producer that states a
   window on a FUSION_EVENT puts it under a namespaced vendor key (20.3)
   rather than in `valid_for_ms`, a field the contract defines on
   STATE_EVENT and COMMAND_EVENT (7.7, 7.8) and which 4.11 bars a vendor
   from redefining. Two things for the maintainer to weigh: the projection
   rules are keyed by path, not by event type, so a FUSION `valid_for_ms` is
   held to "may be preserved or shortened, never increased"
   (`spec/profile-precision-policy.md`; `tools/validate_projection.py`), a
   guard a vendor key would not get; and FusionPayload has no `extensions`
   member in either lane, so where the vendor key sits is the placement
   question of gap (j). Booked on the maintainer's go of 2026-10-07.
   **One more, from a consumer's question on 2026-10-05.** (af) No text
   names a deterministic, non-learned detection. Contract section 1 defines
   inferences as "algorithmic or analytic claims derived from observations"
   and 7.4 says "AI detections or classifications derived from raw
   observations are INFERENCE_EVENTs"; the advisory crosswalk routes the
   deterministic `geofence_alert` to INFERENCE_EVENT. A satellite
   fire-detection product (described downstream as a radiometric threshold;
   its algorithm basis is to be verified before a producer is built) was the
   first case, and the maintainer's own recorded example of 2026-09-01
   draws the line at AI or ML. The reading given, as a reading: the product
   splits into an IR observation candidate and an INFERENCE_EVENT carrying
   the fire call and its confidence; what counts as an inference where no
   model is involved is the maintainer's to settle (doctrine F4-01). Booked
   at the records pass of 2026-10-12.
7. **Reference defect, booked for the maintainer (command safety).** This
   paragraph states the defect as it stood on 2026-10-12; the branch that
   fixes it, described below, is merged on the maintainer's selection of
   2026-11-16. The
   gateway caps the command dedupe window at 300 s
   (`ttl_ms_from_payload`, `gateway/README.md`), while contract 13.2 says a
   duplicate COMMAND_EVENT "MUST NOT be forwarded for execution a second
   time" with no time bound, and five of the eight shipped example
   commands are valid for 600 s. The gateway holds a `task_id` for the
   smaller of `valid_for_ms` and 300 s from first receipt, in memory, and
   excludes commands from `event_id` dedupe and checks no command
   validity. A duplicate that arrives after that window, or after a
   restart, is forwarded; the command is still valid at that point when it
   is valid for longer than 300 s or its `valid_from_ts` lies after
   receipt. An independent probe of `process_message` saw the command
   forwarded at 0 s, refused as a duplicate at 10 s and forwarded again at
   301 s. It is not changed on `develop`, because a command-path change is
   the maintainer's (design gate 6). A fix is on
   `exp/command-dedupe-validity`. As revised: a `task_id` is held from
   admission until `valid_for_ms` after the latest of receipt, `event.ts`
   and `valid_from_ts`, plus a 60 s margin; a later copy changes nothing;
   a command is refused, not forwarded unheld, when its hold would exceed
   a maximum (default one day), when a validity anchor is unreadable, or
   when the cache is full; and an admitted command that does not leave the
   gateway gives its id back. The first four rounds of independent review
   each found something: in the first fix, a standing refusal of all
   commands; in its first revision, a full cache kept full and a second
   forwarded duplicate; in its second, an id held for an undelivered
   command; in its third, error-path and test-coverage points only. The
   fifth found no defect in the code. That history is the reason the
   branch was not offered for merge on its first green battery. The
   doctrine entry on the branch leaves six questions with the merge: does
   the duty in 13.2 expire when the hold ends; is refusing a long-lived
   command acceptable, and is one day the right default; is refusing an
   unreadable anchor acceptable; how `valid_from_ts` relates to `event.ts`
   (answered 2026-11-02 by 7.8's last command rule, see gap (x); the
   pre-dating question stays);
   whether held ids survive a restart; and whether the gateway refuses a
   command that has already expired. With the merge, doctrine E1-06's
   questions 1, 2 and 6 (the first two and the last above) stay the
   maintainer's; the selection does not answer 3 and 5; contract 7.8
   answered 4 on 2026-11-02.
8. **Reference defect, brought forward for the maintainer (gateway memory).**
   This paragraph states the defect as it stood on 2026-10-12; the branch
   that fixes it, described below, is merged on the maintainer's selection
   of 2026-11-16. Bounding `ValidationState.events` has been an open
   register candidate
   since the v1.1.18 pre-cut review of 2026-07-27
   (`docs/r1_11_cold_reread_findings.md`), deferred as a scoped wave
   because it is behavior-visible. It is restated here with measurements. The
   gateway keeps every event it forwards for as long as it runs. `main()`
   hands one `ValidationState` to `process_message`, and
   `ValidationState.record` stores each forwarded event whole, with its id,
   and never evicts (`gateway/src/validators.py`). A probe sent 3,000
   events and found 3,000 held; a shipped example event of 542 bytes held
   about 3.9 KB, which is about 13.5 GB a day at 40 events a second. The
   store also resolves lineage parents: in the running gateway the lineage
   check reads it for a parent's `event_type`, so a bound changes which
   parents resolve. Where the policy mode for an unresolved parent is
   `warn` (profiles M and H in the shipped pack), strict validation turns
   that warning into a refusal. The
   proposal put to the maintainer, held on `exp/gateway-state-bound`, is a
   bounded index of recent events that
   keeps only what the lineage check reads, as the command-evidence index
   already does at 4,096 entries; a parent older than the index is then
   reported with the existing `LINEAGE_PARENT_UNRESOLVED` diagnostic under
   the existing policy mode. Bounding `events` alone would not end the
   growth. `record` also adds every forwarded event's id to `event_ids`,
   every command's `task_id` to `command_task_ids` and every acknowledgement
   key to `task_ack_keys`, with no eviction; only the offline tools read
   those three sets, through `validate_deduplication`, so the running
   gateway could stop filling them. `latest_timing` and `timing_sources`
   grow with the number of distinct sources and are a smaller form of the
   same question. Until it is fixed, a gateway that runs for days needs a
   restart, and the README does not say so.

   **Built on `exp/gateway-state-bound`, 2026-10-02, held for the
   maintainer, and merged on his selection of 2026-11-16.** The gateway
   keeps the `event_type` and `event_subtype` of the most recently accepted
   events, sized by the setting
   `event_index_max_entries` (default 65536). The id sets are bounded by
   the same number in place of being left unfilled, so that a caller of
   `validate_deduplication` on a bounded state still gets an answer for
   recent ids, and a long id is kept as a digest. The offline tools are
   unchanged. The bound has two costs. A parent of the wrong type is
   refused only while it is in the index. A correct event whose parent has
   aged out draws a warning at profiles M and H, and a refusal under
   `strict_validation`. The gateway README describes the index, those
   costs, its limits and the restart behavior. Still open after this
   branch: the per-source timing stores and the size of a command-evidence
   entry, a program other than the gateway that builds its own
   `ValidationState`, and the twelve questions in doctrine G1-01.
9. **CoT `how` and the base-event schema (doctrine H1-05, evidence
   received 2026-10-01).** The CoT base-event schema declares `how`
   required, and the standard profile omits it unless the config asserts a
   token. The adapter README now states that the default output is not
   schema-valid CoT, and that ATAK fills a missing `how` with `m-g-g`. The
   default itself is the maintainer's: keep omitting, assert `m-r` (which
   also asserts machine-generated coordinates), or require the deployment
   to choose a token or an explicit omission. A downstream hub asked which
   token it should write and was answered on 2026-10-01 on the maintainer's
   direction; the answer is recorded privately and the evidence it turned
   up about a TAK client is in doctrine H1-05.
10. **Reference behavior, brought forward for the maintainer (an
   `event_id` recorded twice).** Found on 2026-10-02 by an independent
   review of unmerged gateway work and reproduced on the integration line
   through the real `main()` loop. Contract 4.2 says an emitted event "is
   never modified or deleted" and that "Any semantic payload change ...
   requires a new event with a new `event_id` and lineage". By those
   sentences a different event needs a different id. The contract does
   not say what a gateway does when a reused id arrives. The running
   gateway drops a repeated non-command `event_id` for 300 s
   (`EventDedupeCache`) and keeps commands out of that cache, as it has
   since v1.0.4, whose notes say "Kept COMMAND_EVENT dedupe anchored on
   `payload.task_id`". That is consistent with contract 13.2,
   "COMMAND_EVENT dedupes by `payload.task_id`"; no document names 13.2 as
   the reason. Item 7 above already records the exclusion. The offline
   tools do refuse a reused id of any event type, through
   `validate_deduplication` (`EVENT_DUPLICATE`), and the gateway does not
   call it. Two results were run. First, an event of another type that
   reuses a forwarded command's `event_id` is forwarded, and the
   validation state then holds that id under the newer event's type,
   because it keeps the latest record of an id. A FUSION_EVENT that cites
   a COMMAND_EVENT's id is refused with `LINEAGE_PARENT_TYPE_INVALID`;
   after an OBSERVATION_EVENT reuses the id, the same citation is
   forwarded with no diagnostic (run at profiles M and H). By the code,
   and not run, the same overwrite follows for a non-command id reused
   after the 300 s and for a command that reuses an earlier event's id.
   Second, a command sent again under one `event_id` with a new `task_id`
   each time is forwarded each time (40 of 40 as run, at profile L). The
   command-evidence index unions each copy's `prohibited_uses` tokens and
   reason codes into the one entry for that id. The union is deliberate
   and dates from v1.1.18, so that a later copy cannot erase a recorded
   prohibition. What is new is that nothing limits an entry: 40 copies,
   each carrying a distinct use token and a distinct reason code of about
   1,000 characters, left 80,380 characters in one entry. The index's
   4,096-entry cap (`policy/command-evidence.yaml`) bounds how many ids it
   holds and not how large an entry is. Nothing was changed. Both results
   arise from how the gateway treats a command's `event_id`, which is a
   command-path matter under design gate 6, although the first shows in
   the handling of an observation and a fusion. The questions for the
   maintainer are whether the running gateway refuses an `event_id` it
   has already forwarded under another event type or another `task_id`,
   as the offline check does; which type an id keeps when the validation
   state records it twice; and whether a command-evidence entry needs a
   size limit.

Next session: the cut when the maintainer directs it.

## Previous state (2026-09-29): v1.1.26 CUT FROM DEVELOP; MAIN FAST-FORWARDED

`main` == `develop` == the v1.1.26 cut commit, tagged `v1.1.26`, signed and
published on 2026-09-29 on the maintainer's direction given in this
repository's session. The release carries the `cds` CoT profile (the shape
one partner's cross-domain guard passed on 2026-09-29), the CoT type parse,
the gateway identity setting, the gateway's diagnostics on the 1.1.0 lane,
and the integration line's held content (the experimental 1.1.0 acoustic
entries, the validation guidance, the ontology reference, the notice set).
The v1.0 schema and the semantic contract file are byte-identical to
v1.1.25; the policy pack is unchanged. Governed delta relative to v1.1.25:
`schema/zmeta-event-1.1.0.schema.json`, `spec/extension-registry.yaml`,
`spec/extension-registry.md`, `spec/field-dictionary.md`,
`spec/future-branch-roadmap.yaml`, and the advisory `schema/README.md`.
Validation at the cut: `release/VALIDATION_REPORT_v1.1.26.md`.

Open, in order of proximity:

1. **F3-03 with the maintainer:** whether the `cds` profile should carry
   `valid_for_ms` into `stale` when shorter than the window (contract
   section 14), and whether the window should announce itself in
   `remarks`; F3-05, whether a deployment may opt into passing an asserted
   affiliation; F3-04, whether the roadmap candidate
   `coalition-release-export` records the 2026-09-29 validation as
   evidence (a governed edit).
2. **`wave/registry-candidates-2026-09`**, local and unmerged: the
   DIALECT_LABEL proposal and the roadmap canonical-byte-form entry, with
   the five U1-02 questions open.
3. **Booked follow-ups from the cds refutation rounds:** a profile-specific
   `cot_skip_reasons` token; three standard-profile hardening items (a
   control character or lone surrogate in a callsign is sent unparsed, a
   string `payload.geo` value is written into a point attribute unescaped,
   a non-numeric `default_le` or `default_ce` is written as given).
4. **Forward edits from the 2026-09-21 share-readiness scan** (private
   session record), each the maintainer's election, unchanged from the
   previous state.
5. **Local hygiene:** `refs/backup/*` holds the pre-rewrite tips; delete
   them once satisfied.

Next session: item 1 as the maintainer rules; the registry wave when U1-02
is answered.

## Previous state (2026-09-22): DEVELOP PUSHED AFTER THE PRE-PUSH REWRITE; MAIN CARRIES THE NOTICE SET

`develop` == `origin/develop` == a305c92, pushed 2026-09-22 after the
pre-push history rewrite the maintainer directed on 2026-09-21: the
fielding organization's consent for Cycle F1 recorded (yes, 2026-09-21),
the capture-apparatus specifics, the named downstream consumer and two
build-host paths generalised in their introducing commits, the three
attribution trailers removed (F2-09 CHANGED), and a second message-only
pass the same night for three commit bodies that still named the consumer.
`main` == `origin/main` == 7d5638b: the open-specification notice set
(`NOTICE`, `CITATION.cff`, the README paragraph, a CHANGELOG entry) landed
as a docs-only exception on the maintainer's direction; the tip is untagged
and v1.1.25 remains the published release baseline. Only current `main`
and `develop` changed; no governed artifact moved and no release was cut.

Validation at a305c92, the expected hold state unchanged: 14
`RELEASE_MANIFEST_*` lines on the kernel gate and no other kernel failure;
strict examples 51 of 51; roadmap 20 candidates; registry 66 entries;
`python -m pytest -q` 13 failed (the release-pin tests) and 1859 passed;
`git diff --check` clean. The worklog entry of 2026-09-21 carries the
commands and the identifier map. Original to final: 9814f2b df781b3,
7a01d35 b1dcb26, b0666d0 aa070cd, 8930fb8 f1cf0d3, c7819bb 0ad6c1e,
e7c1959 2d4195c, e434096 d8b5c53, 80d8181 76e7692, 4932afb 62b02ea,
29dd5b6 3e399c8, 893ca9b f79c808, 05be3c5 72049fb; record a305c92. The
merge review register, the doctrine log and the previous-state section
below cite the pre-rewrite identifiers.

Open, in order of proximity:

1. **Gateway diagnostics on the 1.1.0 lane** (item 1 of the previous
   state, unchanged): Class C, its own branch from `develop`, before the
   downstream COP is pointed at `develop`.
2. **The cut** from `develop` when live acoustic evidence arrives; the
   manifest, notes and hashes regenerate then.
3. **Forward edits from the 2026-09-21 share-readiness scan** (private
   session record), each the maintainer's election: a statement of who
   holds the schema `$id` domain in `schema/README.md`; the disclosure rule
   for real-capture provenance in mapping packs; a `permissions` block in
   the CI workflow; a loopback default for the shipped listen host; the
   published build-host paths in three audit records.
4. **Local hygiene:** `refs/backup/*` holds the pre-rewrite and first-pass
   tips for recovery; delete them once satisfied. They are outside
   `refs/heads` and are not pushed by `push --all`.

Next session: item 1 on its own branch from `develop`; the cut when the
evidence lands; the scan's forward edits as elected.

## MERGED (2026-10-01): `wave/registry-candidates-2026-09`

Merged into `develop` on 2026-10-01 after doctrine U1-02 was decided as
the routing proposed, on the maintainer's go of 2026-09-30: DIALECT_LABEL stays
`proposed` with its carrier open; one organization's implementations
count as one instance; live streams in `data_ref` are a question for a
`data_ref` branch; `event-signing-anti-replay` now depends on
`canonical-byte-form`. Whether the signing tripwire has fired stays with
the maintainer. The section below is the record as written on the
branch.

The branch is based on `develop` f622d0b. On the maintainer's go of
2026-09-28, five upstream asks were taken through the registry and the
roadmap (doctrine U1-01 and U1-02). Two open as new candidates: registry entry
DIALECT_LABEL (`proposed`) with roadmap candidate `dialect-label`, and roadmap
candidate `canonical-byte-form`. Three are recorded on existing records: the
F2-04 booking on SENSOR_STATUS's record, the live-versus-recording question on
DATA_REF_MEDIA_METADATA, and the signing concepts, which were already open.
Counts on this branch: registry 67 entries, roadmap 22 candidates. The branch
merges into `develop` on the maintainer's word, and like `develop` it reads
red on the release-manifest pins until the cut.

Left for the maintainer from this wave (doctrine U1-02, ratified 2026-11-02):
the routing of the five asks; whether the dialect label is needed at all,
given the `translate:` lineage transform adapters already stamp; whether a
`data_ref` branch amends Section 9.3 for live streams or carries them
outside `data_ref`; the canonical byte form and the strength of the
determinism clause (C1-07; decided 2026-11-02); and whether the signing
tripwire has fired (Tier 2 item 6; not yet, 2026-11-02).

**Correction (2026-10-12):** "adapters already stamp" above overstates it. The
`translate:` transform is stamped when translating with real parents, and an
original observation with no ZMeta parent carries none (doctrine U1-02's
correction of 2026-10-01; `adapters/AUTHORING.md`).

## MERGED AT THE v1.1.26 CUT (2026-09-29): `exp/cot-cds-profile`

Merged into `develop` on 2026-09-29 and shipped in v1.1.26. The section
below is the record as written on the branch.

The branch is based on `exp/cot-type-parse` 980357c and depends on it: the
profile refuses any type off the unknown branch, and the type parse is what
keeps a label class on that branch. It merges into `develop` after
`exp/cot-type-parse`, on the maintainer's word; the maintainer directed on
2026-09-29 that, once every check passes, the adapter is merged and on
`main` for public use, which under the branching rule means a release cut
from `develop`. This is a Class C change to a reference adapter and the
reference gateway's config validation; no governed artifact moves.

The `cds` profile is the shape one partner's cross-domain guard passed on
2026-09-29 (n=1). The adapter README's "Profiles" section states what is and
is not claimed, and doctrine log cycle F3 records the tensions: a redaction
done by an adapter (18.3), the 2-D declaration carried as words (gate 5
against A1-02), `stale` as a fixed window against contract section 14's
`valid_for_ms` rule (open), `how` as a deployment claim, the n=1 evidence
bar, and the refusal of asserted affiliations.

Left for the maintainer: whether the roadmap candidate
`coalition-release-export` should record this validation as evidence (a
governed artifact, not touched on this branch); whether a deployment may ever
opt into passing an asserted affiliation across a guard; whether the profile
should carry `valid_for_ms` into `stale` when it is shorter than the window
(F3-03); and whether the window should announce itself in `remarks`, which
the validated shape does not do. Booked as follow-ups: a profile-specific
`cot_skip_reasons` token (a refusal by the profile lands in the generic
`UNCONVERTIBLE` bucket today); and three standard-profile hardening items
the second refutation round exposed and this branch leaves as they were,
since the gateway validates events before egress: a control character or
lone surrogate in a callsign is sent unparsed, a string `payload.geo` value
is written into a point attribute unescaped, and a non-numeric `default_le`
or `default_ce` is written as given.

## MERGED AT THE v1.1.26 CUT (2026-09-29): `exp/cot-type-parse`

Merged into `develop` on 2026-09-29 and shipped in v1.1.26. The section
below is the record as written on the branch.

The branch is based on `develop` f622d0b. On the maintainer's ruling of
2026-09-28, the reference CoT egress uses `payload.class` as the CoT type only
when it parses as a CoT atom type, and otherwise sends `a-u-G` with the label as
a quoted token in `remarks`. This is a Class C change to a reference adapter;
no governed artifact moves. The branch merges into `develop` on the
maintainer's word. It edits the same record files as
`wave/registry-candidates-2026-09`, so whichever merges second resolves the
record entries by keeping both.

Left for the maintainer: whether "parses as a CoT type" should stay
grammatical, which admits a well-formed type that denotes nothing, or become a
lookup in a type table, which would refuse real types the table lacks; and
whether the label should also reach the map's callsign, which today shows the
track id.

Found by this branch's review and booked, not changed here: `payload.source_summary`
members are joined into `remarks` with `; ` and no delimiting, so a summary
entry can pass for a remarks fragment in the way the class label could before
this change; and `_esc` in the same adapter escapes XML markup but not the C0
control characters XML 1.0 forbids, so such a character in any other rendered
field produces a document that does not parse.
## MERGED AT THE v1.1.26 CUT (2026-09-29): `exp/gateway-identity`

Merged into `develop` on 2026-09-29 and shipped in v1.1.26. The section
below is the record as written on the branch.

The branch is based on `develop` f622d0b. On the maintainer's concurrence of
2026-09-28, the reference gateway's diagnostic identity, its producer name and
node role, is configurable, with the historical values as defaults and a
startup check against the loaded policy for a non-default identity. This is a
Class C change to the reference gateway; no governed artifact moves. The branch
merges into `develop` on the maintainer's word. It edits the same record files
as `wave/registry-candidates-2026-09` and `exp/cot-type-parse`, so each later
merge resolves the record entries by keeping both.

Left for the maintainer: whether `platform_id`, which stays `zmeta-gateway`,
should also become a setting, since two gateways with the same producer name
remain indistinguishable in their own diagnostics until it is.
## MERGED AT THE v1.1.26 CUT (2026-09-29): `exp/gateway-lane-diagnostics`

Merged into `develop` on 2026-09-29 and shipped in v1.1.26. The section
below is the record as written on the branch.

The branch is based on `develop` f622d0b and carries item 1 of the
2026-09-12 list below, as the maintainer ruled it that day: the outgoing
self-check validates a diagnostic the gateway minted against the schema its
own declared version selects, the v1.0 stamp stays, and the TV-09 pins run on
the v1.0 lane, the 1.1.0 lane and the union. This is a Class C change to the
reference gateway; no governed artifact moves. The branch merges into
`develop` on the maintainer's word, before the COP is pointed at `develop`.
It edits the same record files as the other 2026-09-28 branches, so each
later merge resolves the record entries by keeping both. It also conflicts
with `exp/gateway-identity` in one hunk of `gateway/src/gateway.py`, where
both branches add helpers immediately before `build_violation_event` and each
side of the hunk ends with that function's signature line. The resolution
keeps both helper blocks and the identity branch's signature, which adds
`identity=None`; the builders' return blocks merge cleanly. A trial merge
resolved that way passes both branches' gateway tests together. After
that merge, the identity branch's `check_gateway_identity` docstring, which
leaves the schema check out because it depends on the lane, is no longer true
for diagnostics, and its startup check could run the version-selected schema
check as well.

Still open from item 1, and unchanged here: whether a gateway may ever author
a 1.1.0-stamped diagnostic, on which the `RF_ZERO_FILL_SUSPECTED` notes in
`README.md` still say that consumers on the 1.1.0 lane see the native code,
an erratum under the ruling because every gateway diagnostic is v1.0-stamped
and carries the fallback pair; and the default lane, reserved by F2-06. Found by this branch and
booked: on the dispatching union schema, a refused producer event is reported
as the whole event with an empty `path`, so a deployment serving both
versions loses the refusal's location; and the contract hash covers the lane
file only, so on the 1.1.0 lane the v1.0 schema that now checks every
diagnostic is not pinned by `--require-schema-hash` or
`--require-contract-hash`. Widening the hash would change every deployment's
hash, which couples it to the default-lane question.

## Previous state (2026-09-12): THREE WAVES ON DEVELOP, HELD FOR LIVE EVIDENCE

Identifiers in this section are as they were before the 2026-09-21
rewrite; the worklog entry of 2026-09-21 maps each to its final one.

`develop` carries, on top of the published `282c9cf`, the branching rule
(9814f2b) and three merged branches in dependency order:
`wave/f1-field-evidence` (7a01d35, the F1 records and the validation
guidance system), `exp/acoustic-1.1.0` (b0666d0, ACOUSTIC_LEVEL_REFERENCE
and TIMING_ERROR_BASIS experimental on 1.1.0, the launcher lane fix) and
`exp/acoustic-pressure` (8930fb8, c7819bb and e7c1959: the
linear-pressure level on the 1.1.0 ACOUSTIC arm, ACOUSTIC_PRESSURE_LEVEL
experimental, the hint correction and the ruling records). Nothing is cut,
tagged or pushed. The hold ends when live
acoustic evidence arrives from the downstream COP, which consumes the 1.1.0 lane
from `develop` during the hold; the cut then regenerates the manifest,
notes and hashes from `develop` into `main`.

Expected state of `develop` while held, to check a re-run against rather
than trust a self-reported figure: 14 `RELEASE_MANIFEST_*` lines
on the kernel gate and 13 red release-pin tests, all manifest hash mismatches,
with every other gate green (1859 tests pass); an intermittent fourteenth
failure in `test_release_signing.py` is a pre-existing mtime race. The
worklog entry of 2026-09-12 carries the commands.

Review record: `docs/merge_review_2026-09-12_findings.md` (47 verified
findings, 24 refuted). Open from it, in order of proximity:

1. **Gateway diagnostics on the 1.1.0 lane** (moderate, pre-existing): the
   reference gateway stamps every diagnostic `zmeta_version: "1.0"` and
   refuses its own diagnostic when launched with
   `--schema-path schema/zmeta-event-1.1.0.schema.json`, so a refused
   producer on the documented lane gets a content-free SCHEMA_VIOLATION.
   Ruled 2026-09-12 on the documents: the v1.0 stamp stays (R1-11-01
   decides it); the outgoing self-check validates a minted diagnostic
   against the schema its own declared version selects (contract 2.4),
   never against the inbound lane; the TV-09 pins are parameterised across
   the 1.0 lane, the 1.1.0 lane and the union; and the README lane notes
   say that until it lands the dispatching `schema/zmeta-event.schema.json`
   is the lane for legible 1.1.0 diagnostics. Class C, its own branch from
   `develop`, before the COP is pointed at `develop`. Left for the
   maintainer: whether a gateway may ever author a 1.1.0-stamped diagnostic
   (README.md:249-250 promises native codes on the 1.1.0 lane that no code
   produces; under this ruling it is an erratum), and the default lane,
   reserved by F2-06 and coupled to the contract hash.
2. **`level_reference` with no `spl_db`**: ruled 2026-09-12 on playbook
   discipline 10, no binding; live-test checklist question F2-Q1; the
   description and registry scoped (doctrine F2-08 orphan note). Closed
   unless the checklist answers yes.
3. **Attribution trailers** (doctrine F2-09): three unpushed commits carry
   one; they stand, no new commit carries one, and the rewrite before push
   is the maintainer's election, `9814f2b` first. Resolved 2026-09-21:
   the maintainer elected the rewrite; the three were reworded without
   the trailer before the push (F2-09 CHANGED 2026-09-21).
4. **Guidance line citations into the 1.1.0 schema**: 65 of 79 point at
   moved lines; re-anchor, and pin that citations resolve.
5. The remaining minor and observation items in the register, and the
   documentation defects the rulings' documentation test surfaced (the
   register's rulings section).

The section below is the state as of 2026-08-13 and is kept as written.

## STATE AS OF 2026-08-13 (post v1.1.25): RELOCKED FOR FIELD TESTING

Three signed releases published on 2026-08-13, every set verified against
its published assets:

- **v1.1.23** (tag `0f97e3b`): the PR #8 external fix wave merged
  (Barrett Downs, Torch: three doc/scan-consistency fixes, each with a
  set-equality guard), the maintainer record corrections that the merge
  probe surfaced, and the first signed release since v1.1.4.
- **v1.1.24** (tag `9118e19`): the health-and-hygiene wave that converts
  this cycle's process findings into mechanisms. Validate CLI lane
  diagnostics; `coerce_timing_quality` degrade with poisoned-bound
  pass-through; claims `release_hashes` currency gate (X2-01 CHANGED);
  changelog-guard entry-derived dates with loud sentinel mismatch (X2-03
  CHANGED); signature-trio completeness for signed regimes (X2-02
  addendum); slot-scoped vocabulary-token guard; single-sourced
  snapshot exclusions; `.gitattributes` and checklist publish-path
  hardening. No governed artifact moved in v1.1.23 or v1.1.24.
- **v1.1.25** (tag `2f49d59`): `RF_ZERO_FILL_SUSPECTED` minted from the
  field evidence, the first governed vocabulary change since v1.1.21
  (doctrine log X2-04: three maintainer adjudications, including the
  paired predicate that keeps the documented receiver-class bandwidth
  sentinel sanctioned). Governed delta: the violation registry, the
  semantics policy, the 1.1.0 schema enum, and two bad-event corpus warn
  vectors. The locked v1.0 schema and the semantic contract remain
  byte-identical to the lock, each pinned by its own guard.

The stack is relocked: field telemetry drives the next waves. Items
below stay decision-due or field-gated unless marked otherwise. The
items most likely to fire next, in order of proximity:

1. **Barrett's follow-ups** (external, timing theirs): the sanitized
   fixture/provenance exchange (shape agreed on the PR thread; our
   provenance field sketch is in the posted reply), a fresh live capture
   after their producer fixes land, and his list of twelve validate.py
   diagnostic cases, which become test vectors for the landed lane fix.
2. **Item 19 below: EXECUTED 2026-08-13.** The RF zero-fill mint was
   adjudicated and shipped the same day (v1.1.25, doctrine log X2-04).
3. **Item 17 below: CLOSED 2026-08-13.** The apparatus audit's
   retire-or-keep decisions all executed.
4. The 15-concept experimental registry session (item 5), deliberately
   deferred by the maintainer until adoption clarifies priorities.

Session records for the 2026-08-11 through 2026-08-13 cycle live in the
gitignored `local/` folder; the public record is the worklog entries for
those dates, doctrine pressure log cycle X2, and the two releases'
notes and validation reports.

## FIELD-EVIDENCE ADJUDICATIONS (2026-08-26): the 2026-08 sonar/chat edge deployment

Doctrine cycle F1. A second edge organization fielded an imaging sonar with
its own fusion pipeline plus a bidirectional tactical-chat bridge, publishing
a self-declared dialect onto the live bus the private capture station
records. Two adversarially verified audits ran against live packets, and the
maintainer ruled on every open question from the evidence on 2026-08-26. The
rulings, the raw specimens, the measurement numbers, and the capture-loss
manifest live in the private evidence record (gitignored `local/`, keyed to
this deployment); the public reasoning is doctrine log cycle F1. Standing
after the rulings:

1. **Replay tripwire FIRED (F1-01).** The deployment is recorded as the
   second independent instance on `replay-synthetic-labels` in
   `spec/future-branch-roadmap.yaml`, dialect caveat kept with the evidence,
   and a promotion blocker is booked in the same entry for the four reserved
   replay records' droppable-label flags. No governed vocabulary moved; the
   promotion decision itself waits for the AAR window.
2. **Chat ruled in scope, evidence-gated (F1-02).** The incoming chat
   adapter is received as field telemetry under the intake doctrine; name
   reservation waits for the artifact. Pre-delivery review questions are
   drafted in the private record for the maintainer to send.
3. **`RF_ZERO_FILL_SUSPECTED` generalization booked for the AAR (F1-03).**
   The mesh-radio lane's `rssi`/`snr` zero pair is the second field instance
   of the class; the predicate question is examined at the AAR, not changed
   during the lock.
4. **C1-04 closed, no mint (doctrine log C1-04 resolution).** The residue is
   booked for the AAR as four narrow items: a declaration floor for
   geospatial uncertainty (a token for "position present, no error model,"
   the Section 4.9 MUST that nothing enforces), the AIS/ADS-B adapter
   inconsistency on declared-accuracy mapping, `probability` declarations in
   every ingress adapter that emits an ellipse, and precision-policy
   coverage for the fusion-nested `estimated_state.geo.error_ellipse_m`
   path. Sibling schema-governance asymmetries recorded with the audit:
   `$defs/quality` is enforced only on observations, and `FusionPayload`
   requires `geo` while leaving it ungoverned.
5. **Diagnostics graduate during the lock (F1-04).** Remediation guidance
   for all 61 violation codes, drafted against primary sources with an
   adversarial refuter per hint, landing as a separate advisory file read by
   the tooling, never a compliance surface; cut as a release when verified.
6. **Registry surface-coherence item, booked post-lock.** The registry
   prose's six-surface validity rule, the three-surface `experimental`
   definition, and the per-entry status fields disagree: all 70 entries
   carry `adapter_gateway_status: none` and 69 of 70 carry
   `encoding_status: none` (counts refreshed 2026-11-10 after `OSINT` and
   `COLLECT_EXTERNAL_RECORDS`, and before that on 2026-10-01 after
   SEARCH_PATTERN; the substance is unchanged), including `adopted`
   entries, so read strictly
   even adopted vocabulary fails the prose rule. Either the rule
   over-claims or the ladder needs per-status surface requirements stated.
7. **Unwired violation codes, surfaced by the guidance verification.**
   Three codes are governed reason-code vocabulary with no emitter
   anywhere in gateway/, tools/, or adapters/:
   `OBSERVATION_HAS_CLASSIFICATION` (the observation denylist check emits
   `OBSERVATION_HAS_IDENTITY` for every denylisted name, classification
   included), `INVALID_MODALITY_FEATURES` (feature-contract failures
   surface as `SCHEMA_INVALID`), and `RF_WINDOW_MIDPOINT_INVALID` (the
   implemented Section 5.6 check emits `RF_WINDOW_MIDPOINT_MISMATCH`).
   Their guidance entries state that standing honestly. Same class as the
   backlog item on command-evidence codes lacking corpus vectors: decide
   at the AAR whether each gets an emitter, stays reserved wire vocabulary
   for producer-authored SCHEMA_VIOLATION events, or is retired.
8. **Capture apparatus finding (F1-06).** The deployment's raw feed before
   the final captured window was discarded by the station's default rolling
   mode because no pull ran for a stretch of the deployment window; the
   prune manifest records every lost file. The recovered final window is
   preserved in the private capture record with its inventory, which
   surfaced two items for later analysis, one bearing on the raster gap and
   one on the correlation tripwire. Open apparatus
   decision: pull cadence tighter than the retention window, or retain-all
   mode with
   disk monitoring, during any active deployment.

## ACOUSTIC WAVE (2026-09-10): the Orcasound evidence and the 1.1.0 extension

Doctrine cycle F2. Maintainer direction: the acoustic modality is active
work on the experimental 1.1.0 branch so the downstream COP can visualize it. What
this wave lands on 1.1.0, v1.0 byte-identical, items 1 to 3 additive and
item 4 a relaxation of a required list:

1. **ACOUSTIC_LEVEL_REFERENCE (experimental).** `features.level_reference`
   on the ACOUSTIC arm; `spl_db` description corrected; discrimination
   fixtures; guidance. The producer switches from Form A (`level_dbfs`, v1.0
   lane) to `spl_db` plus the marker when this is published.
2. **TIMING_ERROR_BASIS (experimental).** `timing_quality.est_error_basis`
   on 1.1.0; the live R1-11-04 instance; v1.0 rejects the key.
3. **D1-01 launcher fix** and the guidance lane gate (F2-06, F2-07).
4. **Linear-pressure level on the 1.1.0 ACOUSTIC arm (F2-08),** on a
   second branch `exp/acoustic-pressure` stacked on the acoustic branch,
   from the COP evidence note of 2026-09-11 (three acoustic sources
   investigated, one running producer): `center_freq_hz` plus a level as
   `spl_db` or as `pressure_pa` with `pressure_statistic`, the pair bound
   both ways and the pressure greater than zero; the `spl_db` and
   `center_freq_hz` descriptions state the window, the absent statistic
   and the dominant-frequency meaning; ACOUSTIC_PRESSURE_LEVEL registered
   experimental with the bar stated unmet, and the reserved-leak check
   gains a feature-contract arm; the `acoustic-missing-level`,
   `acoustic-pressure-without-statistic` and
   `acoustic-statistic-without-pressure` guidance rules; nine schema
   fixtures. Held: a `level_statistic` marker for `spl_db`, behind a
   second independent implementation, no name reserved. Booked: the
   EarthScope/CTBTO redistribution question the note left unsettled.
   Merge order into develop: wave, acoustic, pressure.

Booked from this cycle, not landed: a producer-authority pattern for
environmental stations (Class B); a governed `geo` on the SENSOR_STATUS arm
with precision coverage (R3, AAR wave); the single-concept generalization
of POWER_REFERENCE and ACOUSTIC_LEVEL_REFERENCE into one level-reference
concept (AAR); the ENVIRONMENTAL scope mismatch (the registry entry allows
OBSERVATION_EVENT only while the roadmap's `future-modality-contracts`
declares affected_events [OBSERVATION_EVENT, SYSTEM_EVENT]); D11-01, whose
disposition is ruled in F2-05 (the two-leg bar governs status-only tokens)
while the guard change that records it is not landed; and the contract 6.5
and 21.4 sentences plus the R1-11-04 closure text for the post-lock
contract pass (the contract file is byte-anchored). Records: the private
evidence store carries the Orcasound capture, the templates and their
verdicts, the Class D plan, and the COP exchange.

## PRIORITIZED BACKLOG after doctrine cycle C1 (2026-08-10)

Written at the close of the C1 fix wave, updated at the close of the
altitude-datum sweep wave later the same day. Items landed by the sweep wave
are marked DONE inline with a pointer to their record; everything unmarked
remains unstarted.

Ordering rule, stated so it can be argued with: fielded-safety classes first,
then work that unblocks other work, then decisions that need no new data, then
design waves, then hygiene, then anything genuinely waiting on field evidence.

### Tier 1 — next, and two of the three are cheap

1. **Finish the v1.1.22 cut.** **DONE 2026-08-10.** Tagged on the final
   cut, seven assets uploaded, checksums verified. Signing was skipped
   because no signing key has ever been configured (verified against git
   config, the keyring, and every published release's asset list);
   setting one up before the next release is the recorded follow-up, and
   the tooling already supports it
   (`release/sign_release_artifacts.py --sign`). ZMeta is relocked for
   field testing: telemetry drives the next wave.
   *(Correction 2026-08-12: the signing claim above is false. A release
   signing key was configured on 2026-04-28 and signed v1.1.2 through
   v1.1.4; its public half ships in the tree as
   `release/ZMETA_RELEASE_SIGNING_KEY_v1.1.2.asc` through `_v1.1.4.asc`.
   The keyring named as verified was the shell's, which is empty; the
   keyring `release/sign_release_artifacts.py` resolves held the key
   throughout. The key was test-verified end to end on 2026-08-12 and is
   the signing key going forward. Doctrine pressure log X2-02 records the
   full failure chain; `RELEASE_CHECKLIST.md` now requires the signing
   decision to name the release authority and the date, and requires key
   existence to be re-derived at each cut.)*

2. **Sweep every remaining ingress adapter for the altitude-datum class.**
   **DONE 2026-08-10.** Twelve surfaces swept (ingress, egress, command,
   projector), every finding verified through three adversarial lenses: 21
   findings, 20 confirmed, 1 refuted, and every confirmed finding fixed in
   the same wave to the C1-01 pattern with per-surface regression tests. KLV
   was indeed the predicted hit; JREAP, CoT (the 9999999.0 unknown-altitude
   convention), bladerf, and eo-cv carried live paths; moth, kraken, and the
   teaching surfaces carried the undocumented-boundary form. Full record and
   the standing lesson in doctrine entry C1-12; the sweep's secondary notes
   are triaged as item 18 below.

3. **Specify canonicalization (C1-07).** Both shipped CBOR backends satisfy
   every bullet of the determinism section and emit different bytes for the
   same event, demonstrated on the repository's own fixture value `120.0`.
   Pin float width, and decide whether the determinism rules move from SHOULD
   to MUST. Worth doing before the signing question rather than inside it: a
   signature over an undefined byte form proves nothing, so this blocks item 9
   and is independently correct regardless of whether signing is ever built.

### Tier 2 — decisions that need no new data, only the maintainer

4. **Covariance for fusion and state uncertainty (C1-04). DECIDED
   2026-08-26: closed with a recorded rationale, no mint.** The question
   arrived a second time as a field correlation failure, and the audit
   corrected the premise: an ellipse with a declared `probability` is a 2x2
   covariance, and the field failure traced to the adapter and declaration
   layer. Resolution and residue are in the doctrine log C1-04 entry; the
   four booked follow-on items are in the 2026-08-26 field-evidence section
   above.

5. **The 15-concept experimental registry adoption session.** The oldest
   outstanding item, queued since 2026-07-08 under the standing direction to
   decide all of them in one session rather than prolonging. It was the sole
   remaining decision-due kernel item before this cycle and it still is.

6. **Decide whether the signing tripwire has fired (C1-06).** The
   `event-signing-anti-replay` candidate carries `promotion_evidence: []` and
   a tripwire naming deployments that need an adversarial trust boundary. If
   ZMeta is being evaluated for coalition or contested use, that condition is
   arguably already met, and "it is on the roadmap" is a weak answer to that
   adopter. This is a yes-or-no call, not a build.

7. **Declare `rfc3339-validator`, or do not (C1-08 residue).** Deferred by
   adjudication this cycle. Declaring it makes `format: date-time` genuinely
   enforce, which closes the locked v1.0 lane's timestamp residual at the
   validator layer without moving locked bytes. It also starts rejecting v1.0
   producers whose timestamps are currently tolerated, which is a fielded
   behavior change and belongs in a wave that can absorb it.

### Tier 3 — governed waves, each with real adapter work behind it

8. **The B1-01 geo-referent normative sentence.** Already DECIDED as an entry
   with the sentence deferred. Landing it makes kraken, moth, bladeRF and the
   example-vendor reference retroactively non-conforming, moves the contract
   hash anchor, and needs an agreed home for a sensor's own position first.
   The coupling with the datum sweep is now resolved in one direction: the
   sweep landed first, so the B1-01 sentence arrives on adapters whose
   altitude boundaries are already named. The KLV README now states the
   sensor-position referent explicitly, which is a down payment on this item.

9. **Event signing envelope design.** Depends on item 3. The shape is
   constrained and the constraint is worth carrying into the design: the event
   root is `additionalProperties: false`, so this provably cannot be met in
   the outer rings and is one of the few genuine Design Gate 6 exceptions.
   Recommended split, recorded here so the wave does not relitigate it:
   canonicalization normative in the spec, an optional signature member on a
   versioned schema branch, and everything about keys, algorithms, trust
   anchors and failure behavior in policy where deployments legitimately
   differ. Adopt COSE and JWS wholesale; write no cryptography.

10. **Cooperative-mesh gap detection.** Now booked as its own roadmap
    candidate with its own tripwire. The design question recorded there is
    whether continuity is envelope vocabulary or a SYSTEM_EVENT-carried
    periodic assertion, with the outer-ring form preferred unless it proves
    insufficient. Relevant to the multi-UxS fielding work.

### Tier 4 — cheap, and mostly documentation

11. **A PROV crosswalk.** **DONE 2026-08-10.** Landed as the "Crosswalk: W3C
    PROV" section of `docs/zmeta_vocabulary_crosswalk.md`: `based_on[]` to
    `wasDerivedFrom`, `transform` to `Activity`, with the non-goals stated.

12. **A current-state header on the doctrine pressure log (C1-09).**
    **DONE 2026-08-10.** The log now opens with "How to read this log"
    (entries are point-in-time, status lines authoritative, terminal bodies
    describe resolved past states), and C1-09 carries a dated addendum; the
    entry itself stays open until the next external survey tests whether the
    header changes the reading.

13. **C1-10, the altitude asymmetry.** After the C1-01 fix, an absent
    altitude refuses emission while an unusable one degrades to 2-D. Needs a
    reason or needs removing.

14. **C1-11, lineage acyclicity.** Self-reference is guarded on the
    external-promotion path; no multi-hop cycle is detected anywhere. Low
    severity for a cooperative producer using UUIDv7 identity, which is why it
    is here and not higher.

15. **`CallSitePolicyCoverage` `policy=` hardening.** Banked from the v1.1.21
    pre-cut panel and still open.

16. **Command-evidence conformance vectors need runner wiring first.** The
    2026-08-10 apparatus audit's sharpest coverage finding was that two
    adjudicated features had no conformance vectors. The A1-02
    dimensionality half landed the same day (one declared-2D must-pass
    vector generated through the real AIS adapter, three coherence
    must-fail vectors). The command-evidence half
    (`COMMAND_EVIDENCE_UNRESOLVED` / `COMMAND_EVIDENCE_PROHIBITED`) cannot
    land as corpus lines alone: `tools/validate_conformance.py`'s
    `_run_checks` wires the lineage policy but not `command_evidence`, so
    the codes are unreachable from the corpus runner today. The fix is a
    deliberate governed-tool change (wire the command-evidence adjudication
    into `_run_checks`, likely with `preload` seed events as the evidence
    index) plus the vectors, as one scoped wave.

17. **Apparatus-audit decision items. CLOSED 2026-08-13.** The maintainer
    adopted the full recommendation set and the executable items landed
    the same day (commits `07b0dd5` and `75dcd0f`): retirements, bundle
    curation, the runtime-harness re-wiring, the records freeze, battery
    single-sourcing (lever 1, with its guard), and the recorded keeps.
    The one item still open is a single hygiene call: the
    `backup-pre-scrub` branch is an unmerged pre-scrub snapshot, kept
    until the maintainer explicitly decides its fate.

18. **Triage the datum sweep's secondary notes.** The sweep's finders logged
    non-altitude instances of the same laundered-plausible-value class plus
    adjacent hygiene, recorded in C1-12's wave and preserved with the sweep
    record. The standouts, none fixed in the wave because its charter was the
    altitude class: the KLV ingress hardcodes EO subtype/modality regardless
    of `sensor_mode` (an IR stream publishes as EO, and the old test pinned
    it vacuously); the track projector maps ADS-B ground track into
    `heading_deg`, which diverges from airframe heading by the crab angle
    (triaged 2026-11-02: contract 6.4 defines `heading_deg` as the course
    over ground, so that mapping is the defined one and the note closes);
    the CoT egress emits a `course="0.0"` placeholder when heading is absent;
    the command-egress `_ALTITUDE_FIELDS` denylist omits `z`, the one synonym
    SAPIENT itself uses for its vertical (a policy-list question); kraken and
    signalhunter publish uncalibrated RSSI under `power_dbm` (the booked
    power-reference alphabet gap, now at n=3); the track projector drops
    observation `quality.*` in synthesis, so preserved non-canonical MSL
    context dies at the fusion boundary; and `mapping-packs/README.md` marks
    `units.yaml` optional while it is the sole carrier of a load-bearing
    datum declaration for any pack with an altitude field.

19. **RF zero-fill policy check. EXECUTED 2026-08-13** in a focused
    adjudication session the same day it was booked: the maintainer
    decided mint-now (class completion over occurrence-holding), and
    after the pre-cut verification pass surfaced the declared-sentinel
    collision, re-adjudicated the trigger to the paired signature
    (`bandwidth_hz` and `power_dbm` both exactly 0.0, and only the
    pair). `RF_ZERO_FILL_SUSPECTED` shipped as a warn-severity governed
    change in v1.1.25. Doctrine pressure log X2-04 records all three
    adjudicated tensions, including the no-contract-anchor severity
    ceiling and the generalized-6.8 versioned-branch note. The original
    proposal text follows as the decision's input record.
    Booked 2026-08-13 from the PR #8 field-evidence pass, with credit to
    Barrett Downs (Torch). Evidence: a naive line-of-bearing mapping
    carrying four laundering instances (zero-filled `bandwidth_hz` and
    `power_dbm` fabricated from source records that carry neither field, a
    datum-unqualified `alt_m` 0.0, and a `1_SIGMA` metric asserted from a
    bare error bound) produced fifteen warnings, all
    `BEARING_FRAME_UNLABELED`, and nothing else. Policy has
    `GEO_ZERO_FILL_SUSPECTED` and no RF analogue. Design caveat that makes
    this a decision rather than a fix: `power_dbm` 0.0 is a physically
    legitimate value (one milliwatt), so the geo null-island predicate does
    not transfer; candidate predicates are exact-zero `bandwidth_hz` alone,
    or the co-occurrence signature (both fields exactly 0.0 together). The
    mint is a Class B governed vocabulary change (a warn-severity,
    wire-materialized code parallel to the geo check) plus must-fail corpus
    vectors, which must be synthesized fresh: the motivating event lives in
    a private not-for-publication bundle.

### Tier 5 — genuinely field-gated, or belongs to another repository

16. **Praesens: the CesiumJS transition and the pin-advance review.** The pin
    is now three releases behind, and v1.1.22 changes MAVLink ingress
    behavior, so the advance review has new content to consider.
17. **The SITL gate** before any live command-path exercise.
18. **A1-03 translation provenance**, the roadmap candidates sitting at n=1,
    and the held-firm tripwires. These are correctly waiting on field data and
    should not be pulled forward.

### What this cycle says about the backlog itself

Two of the three Tier 1 items came from verifying an external review rather
than from the review's own findings. The review's specific claims were roughly
a third accurate; its value was almost entirely in the questions it forced
someone to check. That is worth remembering the next time an outside read
arrives: the findings are not the deliverable, the audit path is.

## THE BIG PUSH: v1.1.20 closes every audit gap and the release delta

Maintainer's direction, 2026-08-02, in his framing: this effort is the big
one. Full audit of the stack (done, 2026-08-02, ten axes), full fixes,
test harnesses, simulations and validations, then the documentation
refresh to reflect current state, then the release. Coalition redaction is
explicitly out of scope for the push (it becomes example profiles in a
separate repository later; ZMeta already does the enabling work).
Operator-debug work folds INTO the push where it fits, which it does: the
TIME_STATUS-to-clock-health linkage is gateway code, not governed.

**WAVE 1 LANDED 2026-08-03** (three commits: A1-02 schema, the four
workstreams, the lock-baseline adjudication; battery 1655 plus 1074 at the
wave tip). Done: A1-02 dimensionality + VERTICAL_UNAVAILABLE + coherence
arms on the v1.1.0 schema, nine pins red-first; signer LF-normalization
with the generated 15-tag errata (docs/release_checksum_errata.md); ADS-B
ellipse relocated to geo with formal spellings under conditional 1.1.0
stamping; CoT zero-default fabrication fixed; two ais-* harness fixtures,
four jreap/mavlink negative pins, Profile L size table regenerated; the
lock-baseline forensics and adjudication (L1-01, and X1-02 closed TERMINAL
with the inventory's result on the entry). The signalhunter and
track-projector harness fixtures are the documented constructed-object
carve-out, not deferred work. Yesterday's match-rule open question is
answered by contract 7.3: v1.0 law, machinery stands.

**WAVE 2 LANDED 2026-08-03** (three commits; battery 1704 plus 1081 at the
wave tip; one process interruption mid-wave recovered via the workflow
journal, two workstreams replaying from cache and two re-running clean).
Done: AIS and barometric-only ADS-B emit the declared 2-D form with
VERTICAL_UNAVAILABLE under conditional 1.1.0 stamping; the track projector
produces 2-D tracks, closing A1-02's measured consequence in the right
direction; the third coherence arm; X1-01 closed at both lawful layers;
contract sections 21.1 and 21.8 drafted per the section 20.4 checklist;
ERROR_ELLIPSE_M and GEO_DIMENSIONALITY adopted in the registry; both
doctrine entries CLOSED on the log.

**PHASE 3 RAN 2026-08-03** (four read-only streams against 720774e; full
results in the worklog entry and the session archive). Sims PASS
(throughput consistent with the ~422 events/s datum), containers PASS
through the rewritten README followed verbatim, which closes the readiness
audit containers BLOCKER, retask PASS 24/24 on both fielded shapes, and
the SAPIENT interop achieved the first acceptance by an independent
implementation while finding the three boundary defects below.

**THE SAPIENT BOUNDARY FIX WAVE LANDED 2026-08-03** (commit 15f4792,
attack pass CLEAN including the decisive wire proof: the independent Java
harness accepted the z-less 2-D DetectionReport). All three cut-blockers
below are closed, the SAPIENT suites now carry real gateway-validator
coverage, and the idle-metrics queue item shipped with the same commit.
New non-blocking ripples queued: JREAP lacks any lat/lon presence check
(a geo of only alt_m emits a null-position track), and the kraken, moth,
signalhunter and adsb ingress suites should gain the same
gateway-pipeline coverage the SAPIENT suite just did. NOTHING CUT-BLOCKING
REMAINS: phase 4 (documentation refresh) then phase 5 (the cut) are the
whole board. The original fix specs, kept as the decision record:

1. Ingress, BLOCKER: strip or rename every observation-denylist key
   (confidence is the demonstrated one) inside the vendor extension copies
   of classification and behaviour entries; correct the README sentence
   that claims this already happens; and add gateway-validator runs to the
   adapter test suite, because schema-only validate() is how this class
   survives.
2. Ingress, BLOCKER: INFERENCE_EVENTs must not stamp node_role EDGE
   (policy/roles.yaml allows inference from GATEWAY only); fix the
   stamping, pin it through the gateway validators.
3. Egress, MAJOR: decide and implement 2-D STATE handling for the SAPIENT
   detection (the dstl protos say whether location z is optional; if it
   is, emit without z; if not, refuse VISIBLY with a counter and a loss
   note). Sweep the other egress adapters (jreap, klv) for the same
   all-or-nothing geo gate, because no egress adapter currently knows
   dimensionality exists.

Also queued from phase 3, not cut-blocking: the gateway metrics summary
line is datagram-driven so an idle gateway goes silent (timer-drive it or
document it); tools/udp_receiver.py block-buffers when redirected (add
flushing); sim tooling guidance for the ts-plausibility warning on
replayed historical corpora (set the horizon to 0 in sims, or note it).

**PHASE 4 LANDED 2026-08-03** (docs refresh, `72d8e66`; pat-down
`34bde8b`). **PHASE 5 COMPLETE, v1.1.20 PUBLISHED 2026-08-03:** currency
pass (`869af74`), the whole-range fresh-eyes panel over the 45-commit
range (eight lenses, adversarial verify), the fix wave with its attack
pass (`050704a`), the release triad and checksums (`a7d1806`,
`677f3ca`, `887446f`). The finding-by-finding record with standalone
verification commands is `docs/v1_1_20_precut_panel_register.md`. An
independent verification session then re-derived the prepared cut's
claims from scratch (register re-executed, errata confirmed on all
sixteen rows, first-run walk clean, battery 1727 plus 1081 at
`887446f`, package mode ok, checksums both ways) before the annotated
tag was created on `887446f` at the maintainer's direction and the
GitHub release published with eight assets, each downloaded back and
re-verified against the published checksums. `develop` is
fast-forwarded to `main`. Queued from the post-publish verification,
below the floor: the combined conformance command prints no success
line for `--release-manifest`/`--release-package` (they run and fail
loudly; success is silent); the dist and release-package builders copy
working-tree text with builder-machine line endings while edge and
gateway normalize (v1.1.20's checksums match its actual published
bytes; the class is the signer defect one layer deeper); the errata
prose glosses absent-manifest tags as "already matched" where the
generator skips them as nonexistent.

**REPO STATE AFTER THE PUSH (2026-08-03): MAINTENANCE MODE.** The
maintainer's direction at hand-off: the stack runs live as published;
field defect reports drive the next scoped fix waves; no further internal
hardening cycles are planned. Before the first live event, operators run
the pre-flight card in `docs/zmeta_live_test_checklist.md` section E. Two
preconditions remain open in checklist section C: SITL before live
GCS-originated tasking, and the TAK render check of the
`<geo_dimensionality>` detail element. The maintainer's development focus
moves to the Praesens deployment.

The campaign, in order:

1. **Governed wave** (every gate decision is now made; see below): A1-02,
   ellipse promotion, X1-01, fixtures, pins, size table, plus the three
   adjudications of 2026-08-02 recorded in the next section.
2. **Remaining scoped fixes folded in**: CoT zero-default ellipse fix
   (natural companion to the ellipse promotion, same reader), the
   track-projector stage in the reference deployment, TIME_STATUS feeding
   clock-health counters, value-scan classification pins, the uuid import
   convention sweep, the 4.5.1 diagnostic teaching.
3. **Validation battery before the cut**: the SAPIENT interop harness run
   (both directions, entry below; prerequisite check first, it needs Java
   17 and Maven, neither installed locally, so plan on a Maven/JDK-17
   container), the two-node and throughput simulations re-run on the fixed
   stack, the container path re-verified, the retask chain re-run against
   the new fail-closed MAVLink behavior, and the **X1-02 one-time gate
   inventory** (adjudicated 2026-08-02): every gate the battery, CI and
   closeouts cite, the stronger check each stands in for, the stronger
   forms run once, findings fixed, the entry closed with the result.
4. **Documentation refresh**: full currency and content pass so every doc
   describes the v1.1.20 state, not a remembered one; the release-currency
   suite enforces literals, a content read enforces the rest.
5. **The cut**, per the playbook cut tier: currency pass first, manifest
   last, rebuild after any edit, whole-range fresh-eyes review before
   tagging (the range is twenty-plus commits; budget a real panel), then
   tag, sign, publish.

## Adjudication of 2026-08-02, fourth round — the A1-02 shape is APPROVED

The maintainer reviewed and approved the drafted A1-02 shape: optional
geo dimensionality ("2D"/"3D", absent means 3D for backward compatibility,
"2D" forbids alt_m entirely), the VERTICAL_UNAVAILABLE geo_status token
with the geo-status-describes-the-object normative sentence and a
token-to-form coherence rule, landing on the v1.1 branch with the locked
v1.0 kernel untouched. His rationale, which the normative text should
carry in spirit: a large share of real traffic will never have vertical
data; nothing is laundered by accepting it, and denying good pings for
data they will never have is the wrong failure; the label tells the
operator why it is 2-D so the go/no-go stays theirs. Two clarifications
resolved with the approval: adapters DEFAULT to declaring "2D" when the
source has no altitude (the schema's absent-means-3D rule is purely
compatibility for the existing corpus, which all carries alt_m); and the
vocabulary starts with the single token, the specific reason staying
discoverable in native features, with reason-granular tokens available
later as an additive change if field feedback demands them. Next session
drafts the normative text and schema from this without further gates.

## Adjudications of 2026-08-02, third round — the ellipse promotion's shape

The blast-radius scout surfaced four sub-decisions the promotion cannot
proceed without; all four adjudicated:

1. **Mechanism: registry adoption on the v1.1 branch.** The extension
   registry status moves experimental to adopted; the field stays on the
   version-discriminated v1.1.0 schema branch, which v1.1.20 ships as the
   formal adoption vehicle. The locked v1.0 kernel is untouched and every
   v1.0-purity invariant stays true.
2. **Compact stays v1.0-only.** Profile L's mapping keeps refusing v1.1.0
   events with its existing honest diagnostic; no new integer keys. A real
   constrained link needing v1.1 STATE is the field evidence that would
   reopen this. The same reading applies to the A1-02 dimensionality form:
   no compact additions in this wave.
3. **Conditional version stamping.** A writer stamps zmeta_version 1.1.0
   only on events that actually carry a declared geo ellipse, 1.0
   otherwise; the version field declares the contract each event genuinely
   uses. This is how the ADS-B writer's wrong-location ellipse
   (payload.quality under a 1.0 stamp) gets resolved.
4. **risk_relevant moves to true**, with the required registry fields
   (security_privacy_notes, fixture_references, projection-behavior
   constraints) written as part of the wave.

## Adjudications of 2026-08-02, second round — all three gate decisions

1. **Contract 4.5.1: teach the refusal.** Semantics stay exactly as
   written; promotion metadata alone is the audit trail for a first-seen
   external track, and source_event_uid already carries the linkage. The
   fix is the diagnostic (point the refused integrator at the
   metadata-alone path) and ingress adapter documentation. No governed
   semantic change.
2. **data_ref: preserve at Profile H.** The default gateway config keeps
   payload.data_ref at Profile H where bandwidth is not the constraint;
   M and L keep stripping; the strict variant keeps stripping everywhere.
3. **zmeta_uuid imports: plain top-level import everywhere.** ADS-B drops
   its guarded fallback, AIS drops its lazy import, AUTHORING.md states the
   rule: id generation fails loudly at import, never degrades silently.

## Superseded 2026-08-02 by the campaign above — the interim queue as written

The live-readiness audit ran to completion on 2026-08-02: ten axes, every
verdict from executed paths, roughly 1.9 million subagent tokens. Verdicts:
encoding READY; normalize-rf, visualize, retask, lineage and zero-shot
READY_WITH_GAPS; normalize-tactical, containers, redact and operator-debug
GAPPED. The confirmed small fixes landed the same day as a four-fixer wave
(see the CHANGELOG's 2026-08-02 entries), and the maintainer adjudicated
four decisions, recorded on their doctrine entries: A1-02 (declared
dimensionality plus a geo_status token), MAVLink command translation
fail-closed with explicit override (shipped in the wave), the
state-projector-* wildcard removed (shipped, governed commit), and
error_ellipse_m promoted into v1.1.20 with the spelling reconciliation.

**The v1.1.20 governed wave, in one cut, all behaviour-changing items
together:**

1. A1-02: declared-dimensionality form on canonical geo plus the geo_status
   token, normative text drafted for maintainer review before anything
   lands. This unblocks maritime tracks reaching a COP at all.
2. error_ellipse_m promotion from the v1.1.0 branch into the formal schema,
   reconciling the semi_major_m adapter spelling in the same wave.
3. X1-01: constrain event.ts beyond the trailing Z.
4. Harness fixtures now that must-pass.jsonl moves anyway: AIS,
   signalhunter, and the track projector.
5. jreap-ingress and mavlink negative promotion pins in the bad-events
   corpus (the refusals work live; the corpus does not pin them).
6. Regenerate the stale Profile L size table in spec/compact-binary-mapping.md
   from tools/measure_packet_size.py output.

**Awaiting maintainer decisions, evidence assembled:** the contract 4.5.1
promoted-track lineage contradiction (external promotion with no ZMeta
parent versus lineage pointing at the ingest observation); the shipped
reference configs stripping payload.data_ref at every profile by default;
the X1-02 terminal call (N=6, terminal-call input on the entry); the
adapter zmeta_uuid import convention (three patterns now coexist: guarded
top-level, lazy, plain).

**Scoped waves queued, no decisions needed:** the CoT egress zero-default
ellipse fabrication fix (published code, still open, wants its own
red-first test); a track-projector stage in the reference deployment so the
documented containers can put a raw sensor feed on a map; TIME_STATUS
feeding the gateway's clock-health counters; value-scan forms of the AIS
no-classification pins.

**Parallel tracks:** the coalition egress example repository (adjudicated
direction: redaction is projection, canonical immutability untouched) with
its one spec-side residue, a declared-redaction extension registration; the
maintainer's Cesium experimentation COP; an awareness pass over
github.com/nkuntz1934/idahopulse.

**SAPIENT interop validation against an independent implementation**
(maintainer-supplied 2026-08-02): github.com/mdudel/sapient-harness-java is
a pure-Java BSI Flex 335 v2 test harness, Apache-2.0, reusing dstl's
protobuf definitions verbatim and mirroring the reference wire framing
(4-byte little-endian length-prefixed protobuf over TCP), with detection
and status generators, message validation, and a headless CLI. Two runs,
both directions: our sapient egress output into its receiver and
validation, and its generated detection reports into our sapient ingress,
checking the ZMeta side stays schema-valid with honest labels. The wire
framing is exactly the layer our parsed-dict SAPIENT adapters never
exercise, so this measures the disclosed Template-status gap rather than
re-testing our own fixtures. Local runs first; wiring its CLI into CI would
add a Java 17 plus Maven dependency and is a separate decision. Relevant to
the coalition lane: BSI Flex 335 is the coalition-standard family, and
interop proof against an implementation we did not write is the credible
kind.

## Superseded 2026-08-02 — the tier-2 list this replaced

The 2026-07-31 sequencing ran to completion the same day, in the order given:
the cold re-read first, the fixes it forced, then the push. Eight independent
lenses read the four commits with the producing context gone, and every
finding was adversarially verified. **The read did not come back green: 31
findings, 16 verified with none refuted, three MAJOR, all three in the AIS
adapter.** The must-fix set was fixed red-first in the same session, a cold
attack pass on the fixes reopened nothing and found no vacuous pins, and the
push follows the attack pass's own residue commit. Details are in the
worklog's newest 2026-07-31 entry and the CHANGELOG; the X1-02 terminal-call
input from the read is on the doctrine entry.

The two named targets both earned their naming. The changelog-check
strengthening was confirmed to be another cheaper sibling of its intent; its
residue is now documented in the check's own docstring as known limits, and
its red proof moved from a commit-message attestation into an in-tree
mutation canary. The SIM1 rename audit came back exact: 33 references
independently re-derived, the historical series untouched.

Discipline 6 is answered for this range: the cold panel found three MAJOR
defects the author's own reading had not.

**Queued from the 2026-07-31 pre-push review**, each outside the reviewed
range or below the fix bar, none blocking:

- `adapters/egress/cot/zmeta_to_cot.py` renders `<remarks>` and
  `<precisionlocation>` ellipse members with `.get(key, 0)` defaults, so an
  ellipse dict carrying wrong member spellings becomes a fabricated zero-size
  ellipse claim. Published code. A small fix that wants its own red-first
  test.
- Sibling-parity pass on `adapters/ingress/adsb/`: it demotes out-of-range
  coordinates with no bounds check where AIS refuses them, it lacks the epoch
  plausibility floor AIS now has, and the two differ on the guarded
  `zmeta_uuid` import. One scoped wave, both READMEs in the diff.
- The AIS no-classification pins enumerate key names, so a classification
  laundered under an unlisted key would pass the suite; a value-scan form is
  stronger.

## Tier 2 — resolved 2026-08-02 except item 1; kept as the decision record

Adjudications: item 2 (A1-02) DECIDED, declared dimensionality plus token,
v1.1.20; item 3 (experimental split) DECIDED by promoting error_ellipse_m
into v1.1.20; item 4 (state-projector-*) DECIDED and SHIPPED, the wildcard
is removed; item 5 (X1-01) rides the v1.1.20 cut as planned. Item 1, the
X1-02 terminal call, remains the maintainer's. Original list as written:

The maintainer's direction at the 2026-07-31 closeout. Tier 1 is complete and
committed. Everything below needs a call, not an implementation, and each has
its evidence already assembled.

1. **X1-02 terminal call.** Past the N=3 lifecycle threshold at five instances
   across two repositories, held open by a detection question its own text calls
   answerable in an afternoon. **A sixth instance landed on 2026-07-31 and it is
   the sharpest yet:** the check written at the previous closeout to catch
   records-lag passed while the records were stale, because it tested for an
   empty section rather than a current one. Written by the author of the X1-02
   note, one day after writing it. Either the detection question gets answered
   or the entry goes terminal as HELD-FIRM with the question recorded as
   declined.
2. **A1-02 disposition.** The promotion bar is met: two independent
   implementations, ADS-B and AIS, different sensor classes, same wall. The
   recommendation on record is a declaration of dimensionality rather than a
   subtype. Three facets now, and the third is much the cheapest: the
   `geo_status` vocabulary has no token for "horizontally known, vertically
   absent", so both adapters say `UNAVAILABLE` for a position that is known and
   present in the native features. That one is a vocabulary token or a normative
   sentence, independent of the dimensionality question.
3. **The experimental-split experiment.** Carries more weight since SIM1-05 was
   corrected: uncertainty already lives on the v1.1.0 branch as a registered,
   approved, schema-implemented extension, so this is the concrete thing v1.1.0
   buys rather than a hypothetical.
4. **`state-projector-*` promotion evidence.** The wildcard can assert an
   authoritative track with no promotion evidence at all; demonstrated by
   stripping the whole block and getting an identical result. Policy change,
   therefore yours.
5. **X1-01 disposition**, already queued for v1.1.20 and unchanged.

**Queued for the v1.1.20 cut** and cheap only there, because
`conformance/adapter-harness/must-pass.jsonl` is manifest-hashed: harness
fixtures for both `adapters/projector/track/` and `adapters/ingress/ais/`, plus
the three items grouped at the previous cut.

**Three commits are local and unpushed** as of this closeout: `4e37e54`,
`12df155`, `d81ada3`. *[Corrected 2026-07-31: false the moment it was
committed, because the commit carrying this sentence was the fourth. A count
of unpushed commits written inside an unpushed commit undercounts itself;
generate such counts, or date them to a named tree.]*

## CLOSEOUT — 2026-07-31

Two commits since the last closeout, reviewed against the intent that drove
them, battery verified by hand, records reconciled.

**The finding is that the previous closeout's own fix did not hold.**
`test_changelog_keeps_up.py`, written on 2026-07-30 to close the records-lag
watch-item, passed this session while the CHANGELOG described none of the work.
It asserted `[Unreleased]` was non-empty, and yesterday's entries were still
there. That is X1-02 in its purest available form, committed by the author of
the X1-02 note one day later. Strengthened red-first: the newest dated entry
must now be at least as recent as the worklog's last-updated date, demonstrated
failing on the real stale state before the fix.

**The other three checks were clean.** No governed artifact moved, no
manifest-hashed file was touched, the SIM1 rename left every historical
reference intact, and the AIS adapter's claims are pinned in colocated tests
rather than asserted in prose.

## Previous closeout — 2026-07-30

Three commits, 19 files, `main` pushed and CI green at `9fca0e1`, tree clean.
Battery verified by hand rather than accepted: kernel gate all flags exit 0,
strict examples 51/51, pytest 1518 passed plus 1074 subtests, both lints clean,
roadmap validator and policy JSON export clean.

**Four things the closeout found.**

1. **The CHANGELOG's `[Unreleased]` was empty** after three commits of
   user-facing work. This is the fourth instance across three cycles of records
   reconciling at points while commits land continuously, and the v1.1.19 rule
   scoring had already carried it with a pre-committed disposition: if it
   recurs, build something. It recurred, so
   `gateway/tests/test_changelog_keeps_up.py` now asserts that work recorded
   after the newest released version is described somewhere. It deliberately
   does not judge *what* the description says, because the rule that tried to
   judge whether prose meant the right thing failed twice on the release-focus
   bullet.
2. **X1-02 is past the lifecycle threshold and still OPEN.** The rule says a
   tension reaches a terminal status on its third recurrence; this one is at
   five across two repositories, held open by a detection question its own text
   calls answerable in an afternoon and which is now two days unstarted. Either
   the question gets answered or the entry goes terminal without it. Recorded on
   the entry, and it is the maintainer's call.
3. **Discipline 6 went unmet.** No independent panel read any of this cycle,
   including two deployment fixes and a new adapter category. The v1.1.19 cycle
   is the evidence for why that matters: an author-run pre-cut review produced a
   cut that looked ready, and independent panels then found the headline guard
   did not work. One cycle is not a pattern; two would be, and the work now
   sitting in front of a live event is the work most wanting a cold read.
4. **Considered and cleared:** the `recv=722 fwd=722` measurement is asserted in
   six places. The moving-fact rule counts that as a future defect count, but
   the fact is frozen and every instance is framed in the past tense as a
   defect that was corrected, so all six stay true. No action. *[Corrected
   2026-07-31: the clearance holds, the count did not. A generated recount
   (`grep -rn "recv=722"` over the canonical tree) finds nine places asserting
   the measurement and two more asserting this count of places. Six was a hand
   count inside a paragraph applying the counting rule.]*

**Nothing is half-done.** Every deferral is explicit and named: harness fixtures
for the projector wait for the v1.1.20 cut because `must-pass.jsonl` is
manifest-hashed, and the open doctrine entries are decisions rather than work.

## CURRENT STATE (track projector 2026-07-30)

**`adapters/projector/track/` closes the observation-to-track gap for sources
whose subjects broadcast an identity.** The same synthetic ADS-B snapshot that
produced zero CoT earlier the same day now produces two tracks on the CoT wire,
verified through two live gateway nodes. Nothing governed moved and no
manifest-hashed file was touched.

**A third adapter category, and the reason it is not ingress or egress.** A
projector takes ZMeta in and emits ZMeta out. It changes what an event *is*
rather than what format it is in. Ingress translates a foreign format inward,
egress projects outward, and neither describes promoting observations into a
track.

**Why fusion and not external promotion, since both reach a `STATE_EVENT`.**
Promotion is for importing a track another system already computed, which is
what the CoT and JREAP ingress adapters do. Fusion is for a track you associated
yourself. An aircraft broadcasts instantaneous position and identity; it does not
decide that successive broadcasts are one object or when that object is stale.
The lineage rules agree: `policy/lineage.yaml` allows a `STATE_EVENT` to cite
only `FUSION_EVENT` or `STATE_EVENT` parents, so a state citing an observation is
refused with `LINEAGE_PARENT_TYPE_INVALID`, and going straight from observation
to state would require citing a parent that does not exist.
`FusionPayload.members` is `minItems: 1`, so a single-member association is
schema-legal and no invention is needed. All three refusal paths were confirmed
by running them.

**`confidence` is a required constructor argument with no default, and that is
the finding underneath the component.** The kernel requires `confidence` on both
emitted event types. A cooperative broadcast supplies none: `nac_p` and `sil` are
accuracy and integrity, already projected into an error ellipse, and neither is a
probability that the claim is true. The only honest source is the operator, so
the projector refuses to construct without one. Deriving it from `sil` was
considered and rejected as an unadjudicated modelling decision.

**Doctrine log SIM1-05, CORRECTED 2026-07-31.** As first written this said a
v1.0 `STATE_EVENT` has nowhere to carry positional uncertainty and framed it as
a kernel gap. That overstates. `ERROR_ELLIPSE_M` is a registered, approved,
schema-implemented and conformance-implemented extension allowed on
`STATE_EVENT`, on the v1.1.0 branch, carrying semi-major, semi-minor,
orientation and an optional probability level. What is true is narrower: a
deployment on the locked v1.0 kernel, which is every shipped artifact and the
gateway default, carries none, so the 30 m ellipse ADS-B derives from
`nac_p: 9` reaches TAK as `ce="9999999.0"`. That makes it an adoption-path
question belonging with the experimental-split experiment, not a new gap.

One real defect survived the correction: the v1.0 generic quality object spells
the members `semi_major_m` / `semi_minor_m` and the v1.1.0 formal contract
spells them `semi_major` / `semi_minor`, which is what the CoT reader looks for.
A deployment moving between them gets silence rather than an error. Small, cheap
and independent of the adoption question.

**The correction is the lesson.** An external comparative survey reached the
same conclusion from a literature angle on the same day, and the agreement made
it feel settled. Two sources reaching the same wrong answer is not
corroboration when neither checked the extension registry. When an outside
claim matches your own, that is the moment to verify it, not to stop.

**Deferred to the v1.1.20 cut on purpose:** registering the projector in
`conformance/adapter-harness/must-pass.jsonl`. That file is manifest-hashed, so
adding fixtures now would regenerate the manifest under the published `v1.1.19`
identity and diverge `main` from its published checksums. It joins the three
items already grouped for that cut.

## Previous state (simulation reps 2026-07-30)

**`v1.1.19` remains the published release and nothing governed moved.** The work
on 2026-07-30 was a set of internal simulation reps run while field feedback is
pending, plus the fixes they justified. No schema, policy, semantics or
event-vocabulary change; no manifest-hashed file touched, so the published
`v1.1.19` manifest and checksums stay valid.

**Two real breaks in the deployment path, found by running the shipped
containers and fixed the same session.**

- **A containerized node could not deliver anything it produced.**
  `forward.host` and `cot.host` are `127.0.0.1`, correct on a host and wrong in
  a container, where it is the container's own loopback. The send succeeds and
  the datagram is unreadable, so nothing errors. Measured: the container
  reported `recv=722 fwd=722` while a receiver on the host's `127.0.0.1:5556`
  saw zero. `deploy/*/docker-compose.yml` now pass `--forward-host`,
  `--cot-host` and `--forward-port` on the command line, where they win over the
  config, defaulting to `host.docker.internal`. Re-run after the fix: ZMeta JSON
  on the host's 5556 and CoT on 6969, where both had measured zero.
- **The two Compose files both published `5555:5555/udp`**, so the pair failed
  to co-host with `Bind for 0.0.0.0:5555 failed: port is already allocated`.
  Host ports are now overridable and the corrected pair was run end to end on
  one machine.

`gateway/tests/test_container_egress_overrides.py` pins the invariant the fix
rests on, which is that CLI values are applied after the config and beat it. It
carries a control asserting the config's own values survive when no override is
given, and its docstring states plainly that the Compose text assertions guard
against silent removal and are not evidence of delivery.

**The finding that matters most before a live event, and it is not a code
defect.** CoT projects `STATE_EVENT` only. Five clean ADS-B observations
traversed both nodes and produced zero CoT, while the example corpus produces
one because it happens to contain a `STATE_EVENT`. The documented pre-event
rehearsal therefore passes and the real sensor then shows nothing on the COP.
The quickstart now says so at the top. Logged as **SIM1-03**: a fixture chosen to
demonstrate every event type is not a fixture representative of the input.

**Doctrine log cycle SIM1, three entries, all OPEN, nothing minted.** SIM1-01
`confidence` reaches CoT only as free text with no structured element, which is
gate 5 against gate 4 and the second instance across two stacks. SIM1-02 `drops=0`
is read as a loss counter though it can only see what arrived. SIM1-03 above. Each
carries the live question that would settle it, because none of the three is a
defect with a known fix.

**Verified working, by running rather than by reading:** the command-evidence
gate refuses a prohibited-parent citation with `LINEAGE_MISMATCH` while an
identical command citing a clean parent forwards; Profile L compact maxes at 150
bytes against the 240-byte budget; contract hashes are byte-identical across a
Windows host and a Linux container; the ADS-B adapter's refusals and demotions
behave exactly as its README claims on realistic input.

**Measured for the first time, so the Raspberry Pi visit is now a comparison
rather than a design exercise:** one gateway sustains 100% delivery at 400
events/s on an x86 host, saturates near 422/s, and at 1000/s offered delivers
44% while reporting `drops=0`, because loss above capacity happens in the kernel
upstream of the process.

**X1-01 confirmed live and deliberately untouched.** Six of six nonsense
timestamps pass the governed schema, including `banana-Z` and bare `Z`, with
both controls behaving; `rfc3339-validator` is absent and `date-time` is
unregistered, so the mitigation the adapter READMEs name is confirmed vacuous.
Run through the gateway, those events reach a downstream ZMeta consumer with no
violation or warning, while CoT egress refuses them. The protection is real for
TAK and absent for every ZMeta consumer. It stays sequenced for v1.1.20 as
already adjudicated, since minting a governed change inside a fix wave is
exactly what the playbook forbids.

**The rep harnesses are now committed, under a boundary that keeps them
extractable.** `tools/sim/two_node.py` and `tools/sim/throughput.py`, with the
control mode and the fresh-`event_id` generator that the session proved were
load-bearing. The maintainer flagged the real risk in committing them: a data
standard whose repository fills with operational tooling stops being a thing you
can read and adopt. That is recorded as doctrine **SIM1-04** with an extraction
criterion and a trigger, and it is enforced rather than promised by
`gateway/tests/test_sim_boundary.py`, which asserts nothing governed imports or
invokes anything under `tools/sim`. While that holds, extraction is a directory
move and a pointer. The trigger to stop deferring the question is a third
harness, a dependency outside the standard library, or a request to run these in
CI.

**The method note worth reusing.** Every rep had its pass and no-op criteria
written before the run. That caught three bad measurements of mine before they
became findings: a false "node did not come up" from a block-buffered pipe, a
throughput number that was measuring duplicate suppression because the generator
cycled `event_id`s, and a four-case command corpus in which every case failed
for an unrelated reason. Each would have been reported as a result.

## Previous state (closeout 2026-07-28)

**`v1.1.19` is PUBLISHED.** Annotated tag on `0eebb43`, eight assets, CI green
on the release commit. The published assets were downloaded back from GitHub and
verified against the published `SHA256SUMS_v1.1.19.txt`; all seven checksummed
artifacts matched. Checksums-only, consistent with v1.1.5 onward — no detached
signatures. The maintainer delegated tag and upload explicitly, which is the
condition AGENTS.md Release Limits require.

**Battery at closeout:** kernel gate all flags exit 0, strict examples 51/51,
adapter conformance 51/51, pytest **1477 + 1070 subtests**, both lints clean,
roadmap validator clean, `export_policy_json --check` clean, release manifest ok,
release package ok **in package mode**. `main` is pushed, CI green, tree clean.

**The cut was made twice, and the record says so.** The first tag was created
before the publish-path validations had been run, and
`validate_release_package.py --package-dir` — the command this release's own
body publishes — then failed on a package built at the prepare commit against a
manifest that had moved four hours later. Tagging is what makes checksums
immutable here, so the fix was correctly refused in place and the tag was
deleted before anything was published. **The durable rule: run every
publish-path validation BEFORE the tag exists**, specifically `--package-dir`
and `sha256sum -c`, not just the battery. Both gaps are now closed by checks
rather than by checklist items; see "Verification integrity" below.

### What v1.1.19 contains

- **`export/policy/*.json`** — the governed policy as a verbatim JSON
  projection, so a consumer outside the Python stack need not vendor a YAML
  parser or hand-copy governed data. Built because a fielded deployment was
  doing the latter.
- **The ADS-B ingress adapter** (`adapters/ingress/adsb/`) — first
  cooperative-broadcast adapter, and the release's most useful failure report.
- **Field-readiness fixes** that a first-run review found: the stock two-node
  path delivered zero events; the adapter-in-an-hour claim hid a 30–90 minute
  producer-authority wall; contract hashes differed across platforms two
  independent ways; the documented dev install was broken.
- **Packaging** — every hashed artifact now ships in every bundle, asserted
  against BUILT bundles rather than builder source.
- **Content currency** — the release-focus governance sentence is computed and
  required verbatim. The rule that tried to judge whether prose described the
  right release was removed after failing twice; see below.

### Verification integrity: two gaps closed during the cut itself

Both were the same shape — a weaker check standing in for a stronger one — and
both were invisible to every automated gate.

- **A release is now machine-checked to ship its full tracked artifact set.**
  This cut was found carrying only `RELEASE_NOTES_v1.1.19.md`, with no validation
  report and no checksums, through a validating manifest, a validating package, a
  green battery and green CI. The completeness rule had lived only as manual
  checkboxes in `RELEASE_CHECKLIST.md`.
  `gateway/tests/test_release_artifact_completeness.py` generates the required
  set and asserts it for the current release and every release since the
  convention began at v1.1.0.
- **A release package that fails package-mode validation can no longer acquire a
  pinned checksum.** `sign_release_artifacts.write_checksums` now invokes the
  governed validator before writing, so a stale package cannot become a published
  claim. Three paired tests, including one asserting the refusal comes from the
  validator rather than from the package directory merely existing.

Counting X1-01, that is **three instances in one day of a stronger check
existing while something cheaper ran in its place**: `--templates-only` for
`--package-dir`, a manual checklist for artifact completeness, and
`pattern: "Z$"` for `format: date-time`. Logged as an observation, not minted
as doctrine — see the doctrine log's lifecycle rules on earning promotion by
recurrence.

### The documentation voice pass

An outside reader found the README reads as machine-written; the identified
tells are heavy em-dash use and a rhetorical, catch-phrase tone. The target is
flat declarative technical prose. This is a voice pass only. The README's
structure and content were reworked deliberately last cycle and both are sound.

**COMPLETE for its scope, 2026-07-28, in three commits: `595e386` (README),
`287209d` (docs index, authoring guide, three densest adapter READMEs),
`a6a4383` (every remaining current-facing document).** 40 files, 300 em dashes
down to 1, plus the rhetorical constructions: inversion for emphasis, bold carrying
sentence rhythm rather than marking a scanning point, punchy fragments, and
metaphors standing in for statements. No structure, ordering, facts, claims or
code changed anywhere in the pass. The README is 24 words longer, so this was
not compression wearing a voice-pass label.

**Scope was set by measurement, and the exclusions are by category rather than
by omission.** Counting em-dash density across every markdown file put
`docs/README.md` worst in the repository at 52 per thousand words and showed
`docs/zmeta_professional_overview.md` already effectively clean at 0.5, the
opposite of what this handoff predicted. Deliberately untouched, holding about
1900 dashes between them:

- the three governed markdown files, since a prose edit to a governed artifact
  is a governed change;
- the twelve manifest-hashed files, where a comma would force a manifest
  regeneration for no reader benefit;
- process records, since rewriting them falsifies what was true when they were
  written (the exclusion `test_release_currency.py` already documents);
- `CLAUDE.md`, which is agent guidance written in a directive voice on purpose.

One in-scope dash survives, inside the maintainer's quoted rule in
`docs/zmeta_live_test_checklist.md`. Rewriting a quotation would misreport what
was said.

**Method note worth reusing.** Every substitution ran through a script
asserting each pattern matched exactly once, so a pattern that stopped matching
halted the run instead of reporting success over an unedited file. That check
caught nothing this time, which is the outcome it is supposed to have.

**ADOPTED AS THE REPO STANDARD, 2026-07-28.** The maintainer approved the
result and asked that this become the house voice: simple, clean, upfront and
detailed, professional without sounding like a sales pitch. It is written into
`CLAUDE.md` under "How we work here", with the specific tics to avoid, the
warning against over-correcting into hedging or padding, and the two exceptions
(quotations are copied exactly, process records are never restyled). `CLAUDE.md`
was itself brought to the standard in the same commit, because a style rule
stated in the one file that breaks it is the exemplar-violates-its-own-rule
defect `adapters/AUTHORING.md` section 9 already names.

**The one deferred piece, and one that is not deferred at all.** These are
different cases and were briefly written up as one:

- **Manifest-hashed but ungoverned: 5 dashes across 4 files** (`AGENTS.md` 1,
  `docs/zmeta_change_governance.md` 2, `spec/release-hash-policy.md` 1,
  `spec/future-branch-roadmap.md` 1). Skipped only because a comma is not worth
  a manifest regeneration on its own. That cost goes to zero at the next cut,
  when the manifest is rebuilt anyway, so folding them into the version bump is
  the cheap moment. The other eight hashed files already carry none.
- **Governed: 12 dashes, and they stay.** `spec/compact-binary-mapping.md` has
  11 and `spec/semantics-contract.md` has 1. A prose edit to a governed artifact
  is a governed change at any time, so the next cut does not make these cheaper.
  They move only through the normal escalation, if ever. The house voice does not
  override the change process.

**The honest limit.** The countable tells were counted and are at zero. Whether
the prose now reads as a person wrote it cannot be judged by its author, and an
outside reader is what that claim needs. If the calibration is wrong in either
direction, over-corrected into flatness or still too rhetorical, the fix is
cheap and uniform across all 40 files.

### NEW FINDING 2026-07-28: the kernel does not constrain `event.ts`

**Full record: `docs/zmeta_doctrine_review_log.md`, cycle X1, entry X1-01.**
Reproduction, the vacuous-mitigation half, the four options and the sequencing
live there and are not restated here on purpose — this finding is one fact and
gets one home. (The consumer's own §9 lesson, adopted the hour it arrived:
count where a moving fact is independently asserted; more than one is your
future defect count.)

One-line status: the governed schema accepts any `event.ts` ending in `Z`,
including `Z` itself; egress adapters refuse, consumers reading `ts` are
unprotected; **escalated, not fixed**, because there is no observed failure
(discipline 10). Sequencing: **tag v1.1.19 as-is — it stays a clean additive
cut — and handle this in v1.1.20, which is then behaviour-changing rather than
additive.** That distinction is what the fielded consumer's pin-advance review
keys on, so it is worth more to them stated in advance than discovered in a diff.

### Queued for the v1.1.20 cut — three things that are cheap only then

All three touch manifest-hashed files. Doing any of them now regenerates the
manifest under the published `v1.1.19` identity and diverges current `main` from
the published `SHA256SUMS_v1.1.19.txt` — the documented A-12 pattern. At the next
cut the manifest is rebuilt anyway, so the marginal cost of all three is zero.
Grouped here so they are found together rather than rediscovered separately.

1. **X1-01 enforcement**, if the maintainer chooses a closing option. This is
   what makes v1.1.20 behaviour-changing rather than additive, and the fielded
   consumer has already recorded that classification in advance.
2. **The conformance summary line.** `tools/validate_conformance.py:331` prints
   `conformance ok pass=20 fail=27`, which is accurate and reads alarming. A
   downstream reviewer had to run the identical command at `v1.1.18` as a control
   to establish that the 27 are the negative corpus refusing correctly. **The
   need is theirs; the constraint and the wording below are ours** — an earlier
   version of this entry credited them with finding the constraint, which they
   corrected. See the note under it.

   `gateway/tests/test_tool_input_floors.py:83-89` asserts **two** things about
   this line: `summary.startswith("conformance ok pass=")` and `" fail=" in
   summary`. Any replacement must satisfy both. Verified candidate:

   ```
   conformance ok pass=20 fail=27 (20 must-pass OK, 27 must-fail correctly refused)
   ```

   Keeps the machine-readable head intact and states the expectation a reader
   needs. **Do not use the bare form `20 must-pass OK, 27 must-fail correctly
   refused`** — it satisfies neither assertion and turns that test red.
3. **The hashed-file voice sweep**, 5 em dashes across 4 files (`AGENTS.md`,
   `docs/zmeta_change_governance.md`, `spec/release-hash-policy.md`,
   `spec/future-branch-roadmap.md`). The governed three stay out permanently;
   a prose edit there is a governed change at any time.

**Provenance note on item 2, kept rather than tidied away.** The first version
of this entry credited the fielded consumer with finding the
`conformance ok pass=` constraint. They did not; it was found here by grepping
for assertions on that output, and they corrected the attribution against their
own interest. They also pointed out that the wording they *had* proposed breaks
both assertions, so the entry as first written carried a fix that would turn a
test red, under a credit belonging to the party who did not write the
constraint. Both are corrected above.

The rule this produced, theirs: **credit is a claim too.** Verify attributions
in your favour at least as carefully as ones against you, because nobody else is
incentivised to. It is §9.15 pointed at praise instead of criticism, and it cost
one command to check.

### The decisions waiting on the maintainer

**Decision 1 of the original four is CLOSED: v1.1.19 is tagged and published.**
The rest stand, and none blocks running the standard live.

1. **X1-01, the `event.ts` disposition** (new this session). Four options are
   recorded in the doctrine log, outer rings first. Sequencing already decided:
   this lands in **v1.1.20**, which is therefore behaviour-changing rather than
   additive — the axis the fielded consumer's pin-advance review keys on. Not
   urgent: no observed failure, zero external producers anywhere.
2. **Doctrine log cycle A1** — three alphabet gaps from the ADS-B adapter, each
   with a second instance. The recommendation for all three is a *declaration,
   not a subtype*. **A1-01 already clears the 2+ independent implementation
   promotion bar** (kraken and ADS-B, both in-repo); A1-02 has one, and AIS on
   the same RTL-SDR dongle is the natural second.
3. **The experimental-split experiment** (maintainer's proposal, recorded in
   the doctrine log): put the candidate discriminators in the v1.1.0
   experimental branch, have the adapter emit either by flag, and let consumers
   decide. Not started — v1.0 stays locked and nothing has been minted.
4. **The `kraken` laundering** (`kraken_to_zmeta.py:160`). It works in the
   field today and the spec leaves no honest alternative, so it is recorded
   rather than patched. It resolves for free if A1-01 does.

### What was deliberately NOT done, and why

Per **playbook discipline 10**, adopted this cycle: hardening that cannot be
live-validated is written down rather than built.
`docs/zmeta_live_test_checklist.md` carries those questions in yes/no form —
including whether anyone actually needs calibrated power, whether anyone misses
the dropped 2-D positions, and whether anyone uses the dist bundle at all.
**"Nobody cared" is a complete answer** and closes the item.

### The lesson this cycle actually produced

Four independent panels ran. The code converged — no test, fixture or
conformance expectation regressed across the whole cycle. The **claims about
the code** did not: every late defect was an enumeration or measurement written
into prose without being run, and at one point three places carried three
different counts of the same thing.

**When a claim enumerates, generate it.** Applied in **two** places so far —
the governance sentence and the dist bundle's tool list. The conformance flag
list is still hand-typed prose that no generator writes and no test reads, and
it already carries an enumeration error of its own; it is the obvious third
candidate. (Superseded text follows.) The
governance sentence, the conformance flag list, and the dist bundle's tool
list. It is the one rule from this cycle that removes work rather than adding
it.

The corollary, from the guard that failed twice: a rule that must judge whether
prose *means* the right thing is not machine-checkable, and three rounds of
evidence say attempts to make it so keep producing new holes. Compute the fact
and require the generated text; do not parse the author.

---

---

## Previous state (closeout 2026-07-27)

**The R1-11 cycle is CLOSED and published. Two releases shipped 2026-07-27:
`v1.1.17` (the R1-11 audit/hardening cut, tag on `7302073`) and `v1.1.18`
(the event-readiness cut, tag on `157d41f`). Both checksums-only, both CI
green, `main` pushed and in sync with `origin`.** Nothing is held; there is
no frozen range.

**Current release: `v1.1.18`.** Clone the **tag** for deployment — the
published `SHA256SUMS_v1.1.18.txt` matches the tagged tree. `main` carries
post-tag commits (`dd5def7` cosmetic sweep, plus this closeout), so it
diverges from the published assets by design; published checksums are
immutable and the next cut re-baselines the manifest (the documented A-12
roll-forward pattern).

**Battery at closeout:** kernel gate all flags exit 0, strict examples 51/51,
pytest 1420 + 1070 subtests, adapter harness 48/48, policy risk-mode and
adapter-vocabulary lints and the roadmap validator clean, Profile L packet
max 150/240.

### What this cycle delivered

- **v1.1.17** — the R1-11 audit's full closure: the health fix wave (three
  MAJORs including two live in published v1.1.16 — a SAPIENT latency
  declaration that could *narrow* an uncertainty bound, and a CoT projection
  putting horizontal error into a vertical-error field), the records wave,
  and two maintainer-adjudicated governed waves (the compact fail-closed
  value-model clause; the `TIME_STATUS.state` Class B enum).
- **v1.1.18** — event readiness: the bladeRF reference ingress adapter,
  container verification on x86-64 and ARM64 (contract hashes byte-identical
  across architectures), the two-node quickstart, the `cot.config` pedigree
  knob, the command-evidence gate, and the track-lifecycle pattern expressed
  in current vocabulary with no vocabulary minted.

### Live queue — everything agent-executable is done

**Gated on hardware or access (not on work):**

1. **Real-Pi throughput** — a five-minute replay smoke when hardware arrives.
   Build, dependency resolution, startup, and semantics are already verified
   under ARM64 emulation; only throughput is unmeasured.
2. **TAK/COP display validation** with live tooling. The `cot.config`
   pedigree knob that enables `<precisionlocation>` detail is shipped and
   pinned but has never rendered on a real COP.
3. **SAPIENT live-enclave** validation against the official BSI Flex 335
   harness and multi-node routing (recorded not-exercised since v1.1.15).
4. **The SITL end-to-end gate** — the maintainer's own stated precondition
   for live GCS-originated tasking. The command-evidence check is its
   repo-side prerequisite, not a substitute.

**Maintainer decisions, none blocking:**

5. **The v1.1.0 adoption decision** (fourteen experimental concepts) — see the
   Next Work Queue below. The multi-UxS event is the second evidence leg the
   promotion bar wants.
6. **Three doctrine tensions at the recurrence threshold**, put to the
   maintainer at this closeout rather than left to drift: the reuse-vs-mint
   class (R1-11-01 with H1-08), the tolerated-warn corpus question
   (R1-11-14, with R1-11-19 merged into it), and — already decided —
   R1-11-07 HELD-FIRM. Nineteen further tensions remain OPEN by design.
7. **The SAPIENT follow-ups** (Task ingress needs command-safety escalation;
   the harness registration entry point).
8. **Extend the currency guard from version literals to content — DONE
   2026-07-27, and it stopped being a records-hygiene item before it was
   built.** The queued rationale was that the guard pins version *literals*,
   so the README's release-focus prose carried v1.1.16 content through two
   cuts with every pin green and only a human reading caught it. What
   arrived next was the consequence: **P2-01**, reported by a downstream
   consumer advancing its ZMeta pin, who found that the carried-forward
   bullet asserts *"No schema, policy, or event-vocabulary changes"* — true
   of v1.1.16, **false of both v1.1.17 and v1.1.18**, which between them
   added three `reason_code` values to the locked v1.0 schema, the
   `TIME_STATUS.state` enum, amendments to two pre-existing policy files
   (neither added), 148 normative lines to the
   compact mapping, and `policy/command-evidence.yaml`. A stale paragraph
   became a false governance claim in two published tags, aimed at exactly
   the reader who most needs it to be true: one deciding whether a pin
   advance requires re-deriving a hand-maintained vocabulary copy.
   **It was a near miss, not an incident, and the record says so.** That
   consumer worked from the release notes and diffed its consumed surfaces
   directly; the README is what disagreed with its evidence, which is how it
   was caught. A disciplined process stepped around a live trap. The guard
   still earns its place — the next reader may take the bullet instead of
   the diff — but nothing here was actually mis-advised, and our own
   honesty rule applies to our incident records too.
   **Two corrections to the first write-up of this finding, both from that
   consumer and both verified against our tags:** its pin was at v1.1.16,
   not the v1.1.9 line (five reviewed advances had happened since a stale
   private note), so the consumed gap is v1.1.16→v1.1.18 and the locked v1.0
   schema gained exactly **three** `reason_code` tokens over it —
   `ENCODING_UNSUPPORTED`, `BEARING_FRAME_UNLABELED`, `NON_FINITE_CONFIDENCE`.
   The other four arrived at v1.1.16 and were adjudicated at that advance.
   Lesson for this repo's own analysis: a downstream pin is *their* live
   state, never ours to assume — ask, or read their pin record.
   Implemented as two checks anchored to `release/RELEASE_NOTES_v<current>.md`
   — the authoritative record of what a cut changed — rather than to commit
   ranges, so they hold in a fresh clone: the focus bullet must name at least
   one artifact that release introduced, and any negative governance claim it
   makes must appear in those notes. Both pinned red-first against the real
   shipped bullet. Errata for the two tags is in the CHANGELOG; published
   assets and checksums are immutable and were not touched.
   **The transferable lesson: version literals were machine-visible and the
   claim they sat next to was not, and the claim was the load-bearing part.**
   Worth asking of the other release-facing surfaces before the next cut.
9. **Re-homed from the R1-10 second-glance register** at the 2026-07-27
   retention pass, so archival cannot bury them: the pre-existing worktree at
   `.tmp/review-pr-2` (branch `review/pr2-frame-fixes`) is still present and
   its keep-or-prune is a maintainer call; the `.gitattributes` LF-normalization
   decision remains escalated-not-applied (it would retire the CRLF
   materialization class but changes working-copy bytes for hashed files); and
   the deployment-side halves of the UxS command loop — authenticated transport
   and the SITL gate — remain open (items 1–4 above cover the gated work).

10. **A machine-consumable projection of the governed vocabularies —
   ADJUDICATED AND DONE 2026-07-27.** The governed
   vocabularies ship only as `policy/*.yaml`, so every non-Python consumer
   either vendors a YAML parser plus the raw files or hand-mirrors the parts
   it needs. The consumer that reported P2-01 does the latter: its
   `zmeta_semantics.ts` hand-codes the §7.7 STATE denylist as a mirror of
   `policy/semantics.yaml`. It was byte-aligned across this advance —
   verified by hand, again, which is exactly the point. That is manual
   alignment re-verified at every pin advance, and it is the **live,
   evidenced instance** of the paused Praesens review's finding #3 (policy
   reimplemented rather than sourced), which until now was a drift
   hypothesis. They rate it a workstream input, not a pin blocker, and that
   is the right severity.
   The shape that would fit doctrine, if it is wanted: a *generated,
   derived, hash-pinned* export of the vocabularies that already exist — a
   projection under gate 4, adding no vocabulary under gate 1, living in the
   outer rings under gate 6. It changes no semantics; it removes the reason
   a consumer hand-copies them. This bears directly on the multi-sensor
   event, where participants clone this repo and write adapters in stacks
   that are mostly not Python.
   **Maintainer chose the verbatim projection over a curated bundle or
   generated language bindings, and it shipped:** `export/policy/*.json`,
   one file per governed policy file, same name, same data, generated by
   `tools/export_policy_json.py` and hash-pinned in the manifest under the
   new `policy_json_export` group. The curated-bundle option was declined
   for the right reason — deciding what a consumer needs is a judgement,
   and a judgement creates a third artifact that can drift from both
   parents. `policy_bundle_hash` is unchanged by the addition; that
   invariant is what keeps a derived artifact from perturbing a governed
   one, and it is worth re-checking on any future export.
   Pinned by `gateway/tests/test_policy_json_export.py` — freshness,
   per-file semantic equality, coverage both directions, hash-function
   agreement with the manifest, and manifest membership — with the drift
   pins run against a synthetic repo root so they are known to fail on the
   bad state. **Side finding closed en route:** `policy/README.md` did not
   list `command-evidence.yaml` or `profile-precision.yaml`; the list is
   now complete and pinned to the directory.
   **Still open, and the honest limit of this:** it removes the *reason* to
   hand-copy, it does not remove an existing copy. Whether the fielded
   consumer adopts it is theirs to decide, and finding #3 stays open until
   one does. First real adoption is the evidence to watch for.

**Banked register candidates** live in `docs/r1_11_cold_reread_findings.md`
(CR ledger + VW-01..17) and the doctrine log. Nothing is recorded only in a
commit message. *(Re-checked 2026-07-28 and it had become FALSE: an entire
commit's findings, PC-10, PC-11, and the author-graded-review caveat were
commit-message-only until an independent panel found them. All are now in the
CHANGELOG. A tripwire sentence only works if somebody re-checks it — that is
the lesson, not the sentence.)*

### The lesson worth carrying forward

An interruption once left a **half-applied two-layer fix** that looked
complete and was caught only by reading the working diff. The interruption
ledger and the full execution continuity record live in
`docs/r1_11_full_stack_audit.md` ("HOLD state" / "Execution continuity").
**Resume from the tree, never from the transcript.** This closeout applied
the same rule to its own edits and found two defects no test could see.

---

## Current Position

The semantic contract has been audited, rewritten, and crosswalked against the current implementation stack. The locked v1.0 baseline was verified, and no S1-01B targeted schema implementation task is currently needed. Profile projection preservation has been implemented and audited as sidecar conformance tooling without changing v1.0 schema or event vocabulary. The extension registry has been implemented and audited. The conformance class manifest and claim model have been implemented and audited without changing schemas or making new vocabulary valid. Encoding-negative validation has been implemented and audited for compact CBOR and protobuf invalid-after-decode paths. Profile precision and quantization policy has been implemented and audited as a reference conformance default. The D-011 `TAKEOFF` crosswalk cleanup is complete. The D-001 MAVLink ingress README state payload drift cleanup is complete. S1-09A planned the contract hash and release hash follow-up for D-002, S1-09B implemented the reference release hash policy, manifest, builder, validator, claim hash updates, and optional conformance integration, and S1-09C audited that implementation and closed D-002. S1-10P removed FORGE-derived organizational artifact scope from the ZMeta baseline. S1-10B was stopped before commit, no stopped implementation files remain, and D-004 is closed as removed from ZMeta scope. S1-11A planned the D-003 future versioned semantic branch roadmap and left D-003 open as roadmap-planned. S1-12A planned formal release tag, signature, checksum, and attestation packaging for D-012, S1-12B implemented the release packaging framework without creating real tags/signatures/keys/secrets or semantic drift, and S1-12C audited it and closed D-012. R1-01 published `v1.1.5` from commit `d4d406b43a705ca5b7a314e1d5388c3ca39c750a` with release notes, validation report, release manifest, release package zip, edge/gateway/source bundles, and checksum manifest. S1-13A audited the stack for semantic conformance and stale files, corrected the live compatibility checker/CI target to `v1.1.5`, added explicit v1.0/v1.1.0 observation extension boundary tests, and closed D-009 without changing schemas, policy, adapters, encodings, the semantic contract, or event vocabulary. S1-14 implemented external projection promotion hardening so CoT/JREAP/MAVLink ingress state must carry policy-scoped promotion evidence before becoming authoritative ZMeta state, with operator-tunable reject/warn/degrade/quarantine modes that preserve diagnostics and bandwidth discipline. S1-15A added the risk adjudication semantic baseline: locked/tunable/advisory rule classes, bounded policy actions, filterable risk diagnostics, and operator override constraints. S1-15B conformed the stack to that baseline across policy use limits, validator diagnostics, gateway runtime degradation labels, conformance fixtures, tests, schemas, and docs. S1-15C cleaned up feedback on the contract text, conformance classes, claims, crosswalk, and future-only boundaries. S1-16A added the semantic bad-event corpus and shared adapter harness, promoted generic adapter and CoT projection conformance evidence, and kept broader sensor-adapter certification as planned future work. S1-16B added the kernel-protection doctrine: ZMeta is complete without becoming exhaustive, future core changes must clear a concrete need threshold, and `FUTURE_EXTENSION` remains non-claimable until versioned adoption. S1-17A audited the tracked stack against that doctrine, added full kernel-protection conformance to CI and Makefile, and clarified policy/config tunability boundaries. S1-18A added consumer-side risk filter tooling so operators can choose display, fusion, command, autonomy, AAR, or audit intake posture using existing risk labels without mutating events. S1-18B completed an end-to-end stack and runtime audit, hardened direct CoT egress so malformed state payloads carrying raw observation/evidence fields fail closed, and confirmed the full local validation/runtime/package sweep passes. R1-02 published `v1.1.6` from commit `a42f1b1d538cf2f2318a81203f28d7c656c22ce8`. P1-01 addressed partner feedback by adding post-v1.1.6 integration guidance for external-promotion metadata, clarifying that `trust_ref` is policy-scoped evidence rather than proof of authenticity, strengthening consumer responsibilities for accepted-risk labels, and adding `tools/lint_policy_risk_modes.py` with tests to flag unsafe `ignore` settings on material risk. P1-02 added machine-checkable profile-projection preservation for `payload.extensions.risk_adjudication` and compact `payload.extensions.external_promotion` evidence, strengthened extension registry entry metadata for projection/risk/security/fixture behavior, and rebuilt the current-main release manifest plus example claim hashes. P1-03 added `AGENTS.md` and `docs/zmeta_change_governance.md` as the formal human/AI agent change process, linked them from README/release surfaces, and added governed `process_governance_hash` release-manifest coverage plus downstream clone compatibility limits. R1-03 audited the stack for stale current-release references, ignored local build residue, tracked-source secret risk, and generated artifact residue, then prepared v1.1.7 as the current formal patch release without changing schemas, event vocabulary, or the locked v1.0 semantic kernel. P1-04 (branch `worktree-bearing-frame-fixes`, dated 2026-06-11) closed the bearing reference-frame ambiguity: semantics-contract section 6.4 now normatively requires canonical `payload.bearing.az_deg` to be degrees true north with a convert-or-omit rule for sensor-native frames; the v1.1.0 schema gained an optional `bearing.frame` marker with single-value enum `["TRUE_NORTH"]` (v1.0 untouched and still rejecting the key); the extension registry gained the experimental `BEARING_FRAME` entry; the bad-event corpus gained `observation-bearing-frame-mislabeled` (total 10); the adapter harness gained a value-pinning `expected_values` mechanism (1e-6 numeric tolerance, distinct missing/mismatch codes, boolean pins never match numbers) with the kraken rotation math pinned and a no-heading convert-or-omit fixture (total 9); the Kraken adapter (1.1.0) gained platform-heading compensation and stopped fabricating CSV SNR; the Moth adapter (1.1.0) stopped fabricating omnidirectional bearings; SignalHunter (1.0.1) asserts `TRUE_NORTH`/`GPS_COURSE` provenance for geodesically constructed gradient LOBs; the MAVLink adapter (1.1.0) omits unknown headings (`hdg=65535`/absent) and refuses null-island `(0, 0)` TRACK_STATE fabrication; and the gateway gained opt-in `warn_datagram_bytes` oversize-datagram observability plus a decision-preserving rate-limiter stale-window purge. P1-04 also recorded two verified deferred findings, D-013 and D-014; S1-19 closed them on current `main` with governed timing negative-age diagnostics and compact unknown-integer-key rejection.

Current stack status:

- S1-24 (2026-07-03) prepared the v1.1.10 fielded-safety enforcement release on
  current `main`, aligning policy and reference enforcement with the
  already-normative semantics contract §7.7/§7.8. No schema or v1.0/v1.1.0
  vocabulary change; tightened enforcement rejects events that were always
  contract-violating.
  - Command altitude: `command_event.payload_must_not_contain` now carries the
    full §7.8 set (bare `alt` retained as a superset); `COMMAND_EVENT` altitude
    is refused at any nesting depth (payload/target_geo/geometry/extensions).
    The egress MAVLink command→mission-intent altitude guard was aligned to the
    same set.
  - STATE laundering: the STATE branch in `gateway/src/validators.py` now
    recurses via `_find_forbidden_key` (case-insensitive, reports
    `{field, path}`) like its sibling branches and enforces the full §7.7
    raw-artifact list; deep-nested raw features/measurements/observation
    timestamps/data-refs no longer launder into a STATE projection.
  - Adapter honesty: Kraken and Moth no longer hardcode
    `quality.calibration_state: CALIBRATED`; it is now a keyword parameter
    defaulting to the conservative `UNCALIBRATED`, asserted otherwise only when
    a deployment substantiates it. SignalHunter was already honest.
  - Hardening from adversarial verification: the semantic forbidden-key check
    (`_find_forbidden_key`) and the egress MAVLink altitude guard now
    strip+casefold keys before matching, closing a whitespace-/case-padding
    bypass of the exact-name denylists across all four event families. The
    residual — arbitrarily *renamed* raw content/altitude in free-form objects
    (e.g. `z_m`) — is the inherent limit of a name denylist (closed schemas +
    producer conformance are the mitigation, not denylist growth).
  - Coverage/validation: eleven new deep-nested (schema-valid) bad-event
    fixtures in `conformance/bad-events/must-fail.jsonl` (total 21) plus two
    direct `validate_semantics` unit tests; enforcement was adversarially
    verified with 100+ empirical bypass attempts. The release manifest and
    example claims were regenerated for `zmeta-v1.1.10` (2026-07-03). The full
    kernel gate (incl. `--release-manifest --release-package --bad-events
    --adapter-harness`) and pytest (`444 passed`, 110 subtests) are green.
  - R1-06: the release authority published `v1.1.10` on 2026-07-04: annotated
    tag `v1.1.10` on release commit `6ce4f29`, GitHub release with all seven
    expected assets plus `SHA256SUMS_v1.1.10.txt`, GitHub CI green for the
    pushed release commit. Published checksums-only, consistent with v1.1.5
    through v1.1.9; detached signatures remain an optional release-authority
    step. Published v1.1.9 assets/checksums are unchanged.
  - Post-publication alignment (2026-07-07): current-facing docs, tool
    examples, the CI compatibility target, and the compatibility CLI test were
    aligned with the published `v1.1.10` release (README, installation guide,
    tools README, professional overview header, `.github/workflows/ci.yml`,
    `gateway/tests/test_check_compat_cli.py`). No published release assets,
    manifests, checksums, tags, or signatures were changed.
- S1-25 (2026-07-07) prepared the v1.1.11 field-driven adoption-guidance
  release on current `main`, harvesting upstream PR #4 (a v1.2.0 proposal
  from a live at-scale deployment; reviewed, found kernel-breaking, and NOT
  merged — review posted on the PR with empirical evidence).
  - Advisory docs (Class A): `docs/zmeta_mqtt_binding_guidance.md`,
    `docs/zmeta_vocabulary_crosswalk.md`, and
    `docs/zmeta_correlation_pattern.md` re-derive the PR's fielded needs from
    the locked kernel outward — locked-vocabulary MQTT topic shapes with
    retain/tombstone honesty rules, a dictionary-to-alphabet concept
    crosswalk, and cross-sensor correlation expressed entirely in existing
    v1.0 vocabulary (FUSION identity + INFERENCE/ASSOCIATION bonds with the
    atomic-split invariant credited to the PR).
  - Governed baseline (Class B): four extension-registry entries —
    `CORRELATION_HINT` (proposed), `DATA_REF_MEDIA_METADATA` (proposed,
    future branch), `AGGREGATE_STATE_SNAPSHOT` (reserved),
    `PAYLOAD_SCHEMA_URI` (rejected with rationale so the concept is not
    re-litigated). No new vocabulary becomes valid.
  - Examples/conformance: `examples/zmeta-correlation-pattern-examples.jsonl`
    (7 events, Profile H, registered in `tools/validate_examples.py`) and two
    bad-event fixtures (corpus total 23) proving the correlation hint cannot
    launder `confidence`/`track_id` into observation payloads.
  - Intake doctrine applied (standing): external PRs are field telemetry —
    harvest requirements, re-derive from the kernel outward, never merge
    dialect surfaces, record rejections in the registry, credit contributors,
    and compare our implementation against the contributor's revisions.
  - R1-07: `v1.1.11` was published on 2026-07-08 with explicit release-authority
    direction: annotated tag `v1.1.11` on release commit `922f0ca`, GitHub
    release with all eight expected assets including `SHA256SUMS_v1.1.11.txt`,
    CI green for the pushed release commit. Published checksums-only,
    consistent with v1.1.5 through v1.1.10; detached signatures remain an
    optional release-authority step. Published v1.1.10-and-earlier
    assets/checksums are unchanged.
- S1-26 (2026-07-08) prepared the v1.1.12 governance and honesty closeout
  release on current `main`, working the full relock-gap list per explicit
  maintainer direction. No schema or v1.0/v1.1.0 vocabulary change.
  - Promotion evidence bar (governed docs): `spec/extension-registry.md`
    "Promotion Evidence Requirements" — reserved/proposed concepts enter a
    named version branch only with two or more independent implementations
    demonstrating the need plus a documented contract Section 2.6 failure
    condition the outer rings cannot solve; referenced from the
    change-governance Class D checklist. Encodes the intake doctrine
    (external PRs are field telemetry) into governed process.
  - S1-11B implemented (governed baseline): `spec/future-branch-roadmap.yaml`
    and `.md` — 18 candidates with status, priority, dependencies, required
    surfaces, recorded evidence, and promotion tripwires (including the
    PR #4 tranche-3 candidates and honesty-primitive schema standing), plus
    3 recorded rejection/defer decisions; validated by
    `tools/validate_future_roadmap.py` (registry cross-references, tripwire
    coverage, status-leakage check) with focused tests; new
    `future_branch_roadmap` release-manifest group (groups=19,
    artifacts=70). D-003's closure condition was met; closure was
    recommended and the maintainer closed D-003 at the v1.1.12 cut.
  - Lineage honesty (runtime/reference): kraken/moth/signalhunter/klv/
    mavlink/eo-cv no longer fabricate `lineage.based_on` with random
    UUIDv7s. Observation/system outputs omit lineage unless callers pass
    real `based_on`; mandatory-lineage events refuse to emit without real
    parents (mavlink STATE: `based_on`/`source_zmeta_event_id`; eo-cv
    INFERENCE: `parent_event_ids` or UUIDv7 `source_event_id`). Adapter
    versions bumped; harness fixtures pin the honest behavior (total 11);
    new eo-cv test file; ingress template README states the never-fabricate
    rule (omit or refuse).
  - Gateway containment (runtime): `_send_datagram` catches OSError on the
    two UDP send paths (oversize ~65507-byte payloads previously crashed the
    main loop), drops the datagram with new `send_failure`
    metrics/diagnostics, and counts forwarded/CoT only on actual sends;
    real-socket oversize test included.
  - Documentation honesty (advisory): mapping packs documented as
    declarative descriptions plus test evidence (no runtime engine executes
    `mapping.yaml`); professional overview documents policy + conformance as
    the deliberate enforcement home for `risk_adjudication`/
    `external_promotion`, with schema standing parked as an evidence-gated
    roadmap candidate.
  - Process closeout: the open-ended human-decision list in this handoff is
    resolved to standing defaults (see Next Work Queue); genuinely open:
    release-signing process (maintainer generating a signature, 2026-07-08)
    and v1.1.0 adopted-vs-experimental status.
  - Validation: full kernel gate, roadmap validator, strict examples
    (47/47), policy lint, pytest (465 passed, 110 subtests), workflow
    end-to-end (H/M), live gateway (JSON/compact), gateway self-tests,
    check_compat `v1.1.12` for all eight corpora, packet-size max=150/240,
    release package validation, and verified `SHA256SUMS_v1.1.12.txt`.
  - R1-08: `v1.1.12` was published on 2026-07-08 with explicit
    release-authority direction: `main` and the annotated tag pushed
    (release commit `e5a88b1`), GitHub CI green, GitHub release with all
    eight assets, marked Latest, checksums-only (the maintainer is standing
    up the signing process for the next release). Post-publication
    alignment moved current-facing docs, the CI compatibility target, and
    the compatibility CLI test to `v1.1.12`, and D-003 was closed by
    maintainer decision — the deferred issue register is now fully closed.
- P1-06 (2026-07-15) added the onboarding batch on current `main` (Class A +
  Class C reference; no governed-artifact change): README first-contact
  restructure (ten-minute proof, Start Here By Role, ZMeta In The Field),
  the `adapters/ingress/example-vendor/` worked exercise, the
  `tools/check_adapter.py` one-command ladder wrapper plus advisory harness
  fixture schema, GitHub issue/PR templates, the `docs/README.md`
  guidance-vs-process index, worklog retention (S0-01..R1-05 archived to
  `docs/zmeta_refinement_worklog_archive.md`), and standing RELEASE_CHECKLIST
  doc-currency/retention items. Maintainer decisions deferred: naming the
  fielded deployments in ZMeta In The Field; the MAVLink template-file
  rename; RF golden sample pairs (need sanitized field captures); the
  physical docs/process/ move; a mechanical conformance-claim generator.
  Details in the worklog Current Resume Note.
- P1-05 (2026-07-15) added adapter-author onboarding consolidation on current
  `main` (Class A; no schema, policy, vocabulary, or validation-behavior
  change): `adapters/AUTHORING.md` as the single consolidated authoring entry
  point for humans and AI agents (linked from `adapters/README.md`), plus the
  worked EO full-chain corpus `examples/zmeta-eo-chain-examples.jsonl`
  registered in `tools/validate_examples.py` (strict examples corpus is now
  51 events). Driven by external-adopter demand; details in the worklog
  Current Resume Note.
- The P1-04 bearing reference-frame integrity pass and P1-04R review fixes are
  adopted on `main` for v1.1.8. Schema 1.1.0 gained the optional
  `bearing.frame` marker; the locked v1.0 schema is untouched.
- Moth tunnel/replay and MAVLink `hdg` values no longer emit canonical
  bearing/heading fields unless callers explicitly assert `TRUE_NORTH`;
  unasserted native values remain auditable under explicitly named
  non-canonical fields.
- Use tag `v1.1.27` for current formal release assets and checksums. (The
  rest of this item records the v1.1.25 publication as written then.)
  Published 2026-08-13 at the maintainer's direction: PR #8 merged with its
  record wave completed, and the release signed with the Incept.IO release
  key, the first signed release since v1.1.4. The signing decision names
  the release authority and date in the release notes, per the hardened
  checklist. `v1.1.22` (published 2026-08-10, checksums-only, see the
  claims erratum and doctrine pressure log X2-02) is the baseline before
  it.
  *This line is machine-pinned on its version literal only, so it went on
  naming a tag that had never been created while the pin stayed green — the
  prose-beside-a-pinned-literal blind spot this cycle was convened to fix,
  found inside the record announcing the fix. Second instance, 2026-08-09:
  the v1.1.21 wave bumped the pinned literal and left this prose asserting
  v1.1.20 unpublished after it had shipped; five lenses of the pre-cut
  panel caught it and it was corrected the same day.* Use tag `v1.1.18` for the baseline before that. Use tag
  `v1.1.15` for the SAPIENT-bridge baseline and `v1.1.14` for the
  audit-driven honesty-hardening baseline.
- Use current `main` for the latest integration baseline with bearing-frame
  integrity, policy-risk linting, projection preservation for risk/promotion
  extensions, stricter extension registry metadata, formal human/AI agent
  change governance, downstream clone interoperability limits, and
  stale-release-reference audit cleanup.
- Post-release cleanup commit `9fc526e` is pushed to `origin/main`; it aligned
  current-facing docs, tools examples, CI compatibility target, and the
  compatibility CLI test with `v1.1.8`. No published v1.1.8 release assets,
  manifests, checksums, tags, or signatures were changed.
- Final baseline audit cleanup aligned two remaining current-facing guidance
  examples with `v1.1.8`: the adapter `check_compat` command and the
  change-governance manifest rebuild command. Published
  `SHA256SUMS_v1.1.8.txt` and release assets remain unchanged.
- Final baseline audit closeout is pushed at `c814d95` on `origin/main`
  (`beffed3` was the preceding guidance-cleanup commit).
  The full local validation suite, focused validators, workflow/live gateway
  smoke tests, package/bundle build checks, Docker Compose config rendering,
  GitHub PR/issue queue check, and GitHub CI passed. The tracked worktree is
  clean; only ignored local cache/build residue remains.
- S1-23 refreshed the README-linked documentation surface on 2026-06-18. The
  tracked Markdown/TXT link audit found no broken relative links, `git
  ls-files --others --exclude-standard` returned no rogue untracked files, and
  `spec/installation-guide.md` now points new installs at the maintained
  `configs/` templates while keeping release-publication boundaries explicit.
- R1-05 publishes the post-v1.1.8 current-main documentation freshness,
  governance hygiene, timing/compact follow-up, and release-process cleanup as
  `v1.1.9`. Historical `v1.1.8` release notes, validation report, assets, and
  checksums remain preserved.
- D-013 (timing-freshness negative-age clamp) and D-014 (compact codec
  unknown integer payload keys) are closed on current `main`. The stack now
  labels out-of-tolerance negative TIME_STATUS age with
  `TIMING_STATUS_AGE_NEGATIVE` and rejects unknown compact integer keys at
  decode instead of degrading them to strings.
- Current `main` also adds advisory industry-sharing posture docs:
  `IP_POLICY.md`, `CONTRIBUTING.md`, `CONFORMANCE.md`, `TRADEMARK.md`, and
  `docs/zmeta_defensive_publication.md`. These docs clarify Apache-2.0
  baseline limits, contributor authority, conformance/private dialect claims,
  ZMeta name use, and public defensive-publication posture without changing
  schemas, policy behavior, event vocabulary, or the locked v1.0 kernel.
- Future work is optional and should be driven by real sensor captures, a versioned semantic branch decision, release-authority signing process, formal legal review, or standards-body adoption.

Current release target:

- Release URL: <https://github.com/JTC-byte/zmeta-spec/releases/tag/v1.1.18>
- Tag: `v1.1.18` (annotated, on release commit `157d41f`, published
  2026-07-27 with all eight assets including `SHA256SUMS_v1.1.18.txt`;
  CI green on both the tag and `main` runs).
- Previous releases: `v1.1.17` (R1-11 audit/hardening cut, tag on
  `7302073`, published the same day), `v1.1.16` (edge-comms bladeRF
  corpus), `v1.1.15` (SAPIENT bridge). Their published assets,
  checksums, and release records are unchanged and immutable.
- Signature status: `v1.1.18` is published checksums-only per the
  maintainer's signing decision, consistent with v1.1.5 through
  v1.1.17; signing remains the maintainer's external process. Verify
  with `SHA256SUMS_<version>.txt`, the structured release manifest, and
  the release package checksum file.
- Post-release main note: post-tag commits regenerate the in-repo
  manifest under the current identity, so `main` diverges from the
  published `v1.1.18` manifest/package pins. Published checksums are
  immutable; the next cut resolves it. This is the documented A-12
  roll-forward pattern, not a defect — **deploy from the tag.**

## Key Docs

| Document | Purpose |
| --- | --- |
| `AGENTS.md` | Root quick-start guide for human maintainers and AI agents working in this governed repository. |
| `docs/zmeta_change_governance.md` | Formal change process, authority order, left/right limits, documentation matrix, validation gates, and release publication workflow. |
| `IP_POLICY.md` | Advisory open-specification, contributor authority, and industry-sharing posture. |
| `CONTRIBUTING.md` | Contribution license, authority, sign-off, semantic-boundary, and validation expectations. |
| `CONFORMANCE.md` | Definitions for ZMeta-conformant, compatible, derived, private dialect, and experimental extension claims. |
| `TRADEMARK.md` | Advisory name-use guidance for ZMeta compatibility and conformance statements. |
| `docs/zmeta_defensive_publication.md` | Public technical disclosure intended to make the open ZMeta architecture easier to cite and socialize. |
| `docs/zmeta_professional_overview.md` | Advisory overview for engineers, operators, and leadership explaining ZMeta purpose, architecture, profiles, governance, provenance, and enabled workflows. |
| `spec/semantics-contract.md` | Authoritative hardened semantic contract. Schemas, policy packs, adapters, encodings, examples, gateways, and conformance tests must preserve it. |
| `docs/zmeta_semantic_contract_lockdown_audit.md` | S0-01 audit of the prior contract against intended ZMeta roles, implementation surfaces, and future ISR/edge AI/coalition/mesh trust needs. |
| `docs/zmeta_contract_to_stack_crosswalk.md` | S0-03 contract-to-implementation crosswalk and prioritized implementation backlog. |
| `docs/s1_01_v1_baseline_verification_plan.md` | S1-01A v1.0 baseline verification. Confirms current v1.0 schema/policy coverage and states S1-01B is not needed. |
| `docs/s1_02_profile_projection_preservation_plan.md` | S1-02A plan for profile projection invariants, field catalog, fixture format, positive/negative conformance cases, and S1-02B file-by-file implementation. |
| `spec/profile-projection-field-catalog.md` | Human-readable guide to the profile projection field catalog and fixture semantics. |
| `conformance/profile_projection_field_catalog.yaml` | Machine-readable projection field catalog. |
| `conformance/profile-projection/` | Source/projected projection fixture suite. |
| `docs/s1_03_extension_registry_plan.md` | S1-03A plan for extension registry artifacts, statuses, categories, collision rules, adoption requirements, and validation. |
| `spec/extension-registry.md` | Human-readable extension registry governance, status definitions, collision rules, and adoption requirements. |
| `spec/extension-registry.yaml` | Machine-readable extension registry. Existing v1.1.0 entries are experimental; future entries are reserved/proposed. |
| `docs/s1_03c_extension_registry_audit.md` | S1-03C audit confirming extension registry implementation, validation behavior, and version-boundary protection. |
| `spec/future-branch-roadmap.md` | Governance companion for the S1-11B machine-readable future-branch roadmap: authority limits, field definitions, and usage. |
| `spec/future-branch-roadmap.yaml` | Machine-readable D-003 roadmap: candidates with status, dependencies, required surfaces, recorded evidence, promotion tripwires, and rejection/defer decisions. Not a vocabulary source. |
| `tools/validate_future_roadmap.py` | Standalone validator for the future-branch roadmap (structure, registry cross-references, tripwire coverage, status-leakage check). |
| `docs/s1_04_conformance_class_manifest_plan.md` | S1-04A plan for conformance class artifacts, claim model, dependencies, validation, and implementation path. |
| `spec/conformance-classes.md` | Human-readable conformance class and claim model. |
| `conformance/conformance_classes.yaml` | Machine-readable conformance class manifest. |
| `conformance/claims/` | Example implementation claim files for reference gateway and core producer. |
| `docs/s1_04c_conformance_class_manifest_audit.md` | S1-04C audit confirming conformance class implementation, claim validation, and no schema/contract/registry drift. |
| `docs/s1_05_encoding_negative_validation_plan.md` | S1-05A plan for compact/protobuf invalid-after-decode fixtures, validator tooling, gateway/CLI negative coverage, and D-007 closure path. |
| `conformance/encoding-negative/` | S1-05B compact/protobuf/gateway invalid-after-decode fixture suites. |
| `docs/s1_05c_encoding_negative_validation_audit.md` | S1-05C audit confirming encoding-negative validation coverage and closing D-007. |
| `docs/s1_06_profile_precision_quantization_policy_plan.md` | S1-06A plan for profile precision ceilings, utility floors, conservative rounding, packet-budget interaction, and S1-06B implementation. |
| `spec/profile-precision-policy.md` | Human-readable profile precision and quantization policy guide. |
| `policy/profile-precision.yaml` | Reference conformance default precision policy; requires mission review. |
| `conformance/profile-precision/` | Source/projected precision policy fixture suite. |
| `docs/s1_06c_profile_precision_quantization_policy_audit.md` | S1-06C audit confirming profile precision policy implementation and closing D-010. |
| `docs/s1_07a_takeoff_crosswalk_cleanup.md` | S1-07A cleanup note confirming the crosswalk typo was removed and `TAKEOFF` remains invalid current vocabulary. |
| `docs/s1_08a_mavlink_state_payload_drift_cleanup.md` | S1-08A cleanup note confirming MAVLink STATE_EVENT documentation no longer maps raw telemetry into `payload.features.*`. |
| `docs/s1_09_contract_release_hash_plan.md` | S1-09A plan for contract hash taxonomy, release manifest structure, deployment gates, claim integration, and S1-09B implementation. |
| `spec/release-hash-policy.md` | S1-09B release hash policy for narrow semantic contract hashes, broader release manifests, canonicalization, and deployment/claim guidance. |
| `release/zmeta-release-manifest.yaml` | Reference hardening-baseline manifest with governed artifact hashes. |
| `docs/s1_09c_contract_release_hash_audit.md` | S1-09C audit confirming release hash reproducibility, claim integration, and D-002 closure. |
| `docs/s1_10p_forge_scope_purge.md` | S1-10P cleanup note removing out-of-scope organizational artifact scope from the ZMeta baseline. |
| `docs/s1_11_future_versioned_semantic_branch_roadmap_plan.md` | S1-11A roadmap for future versioned semantic branches under D-003. |
| `docs/s1_12_formal_release_tag_signature_attestation_plan.md` | S1-12A plan for formal release tag, checksum, signature, attestation, and verification packaging under D-012. |
| `docs/s1_12c_formal_release_packaging_audit.md` | S1-12C audit closing D-012 after verifying release packaging support. |
| `docs/s1_13a_stack_conformance_and_stale_file_audit.md` | S1-13A audit confirming stack conformance, stale-file posture, v1.1.5 compatibility target alignment, and D-009 closure. |
| `docs/s1_14_external_projection_promotion_contract.md` | S1-14 implementation note for external projection promotion policy, profile behavior, and bandwidth guardrails. |
| `docs/s1_15b_risk_adjudication_stack_conformance_audit.md` | S1-15B folder-by-folder audit confirming policy, gateway, conformance, tests, and docs emit filterable accepted-risk semantics. |
| `docs/s1_15c_semantic_contract_feedback_cleanup.md` | S1-15C cleanup note for semantic-contract feedback on CoT promotion, self-labels, overrides, diagnostics, conformance classes, and future-only boundaries. |
| `docs/s1_16a_bad_event_adapter_harness.md` | S1-16A implementation note for semantic bad-event fixtures and the shared adapter conformance harness. |
| `docs/s1_16b_kernel_protection_contract_alignment.md` | S1-16B alignment note for completeness without exhaustiveness, the core semantic change threshold, and future-extension non-claimability. |
| `docs/s1_17a_kernel_protection_stack_audit.md` | S1-17A stack audit confirming live tracked surfaces conform to kernel-protection doctrine and wiring full kernel conformance into CI/local release flow. |
| `docs/s1_18a_operator_risk_filter_tooling.md` | S1-18A implementation note for consumer-side accepted-risk filtering and operator posture presets. |
| `docs/s1_18b_end_to_end_stack_runtime_audit.md` | S1-18B audit note for folder-by-folder semantic conformance, runtime workflow sweep, package smoke tests, and CoT egress hardening. |
| `docs/r1_03_v1_1_7_stack_audit_release.md` | R1-03 audit and release note for v1.1.7 stale-reference, generated-residue, secret-scan, and release-package cleanup. |
| `docs/r1_04_v1_1_8_bearing_frame_release.md` | R1-04 audit and release note for v1.1.8 bearing-frame integrity, adapter hardening, and release publication. |
| `conformance/bad-events/` | Semantic bad-event fixture suite for dishonest or unsafe events that must not be treated as clean data. |
| `conformance/adapter-harness/` | Shared fixture-driven adapter output harness for schema/policy validity, layer separation, lineage, timing, and external promotion. |
| `spec/release-signing-attestation.md` | S1-12B release signing, attestation, no-secret, and verification framework. |
| `release/RELEASE_PACKAGE_README.md` | S1-12B release package template guidance. |
| `release/RELEASE_NOTES_v<version>.md` | Published release notes, one file per formal release (v1.1.7 onward; the "Current release target" section above names the current version). |
| `release/VALIDATION_REPORT_v<version>.md` | Published validation report, one file per formal release. |
| `release/SHA256SUMS_v<version>.txt` | Published checksum manifest for each formal release's standard assets. |
| `tools/lint_policy_risk_modes.py` | Policy lint for unsafe `ignore` settings on material risk. |
| `docs/zmeta_refinement_worklog.md` | Running worklog: Current Resume Note (recent sessions), pending work items, and the deferred issue register. |
| `docs/zmeta_refinement_worklog_archive.md` | Completed task sections S0-01..R1-05, archived verbatim per the release-checklist retention pass. |

## Completed Recently

Completed work items S0-01 through R1-05 (contract lockdown, projection
preservation, registry, conformance classes, encoding-negative, precision
policy, release hashing/packaging, risk adjudication, bad-event corpus and
adapter harness, bearing-frame integrity, and the v1.1.5-v1.1.9 releases)
are recorded verbatim, one section each, in
`docs/zmeta_refinement_worklog_archive.md`. Later sessions (S1-24 onward)
are summarized in "Current stack status" above and in the worklog Current
Resume Note.

## Current Decisions

- The semantic contract is authoritative; implementation surfaces must preserve it.
- Humans and AI agents should follow `AGENTS.md` and
  `docs/zmeta_change_governance.md` before changing governed artifacts.
- Downstream clone users can integrate locally around pinned releases, but
  schema, vocabulary, version-dispatch, projection, risk, or command-authority
  changes are private dialect/fork work unless governed, versioned, documented,
  and backed by conformance evidence.
- Current formal release is `v1.1.18` (published 2026-07-27); latest integration baseline is
  current `main`.
- v1.0 remains locked.
- Do not add v1.1.0 or future concepts to v1.0.
- S1-01A found no schema-enforceable v1.0 gap requiring S1-01B.
- Profile projection preservation is now covered by a sidecar field catalog and source/projected conformance pairs.
- Compact Profile L and protobuf remain encoding projections; both must decode to canonical JSON before schema, policy, and projection checks.
- Existing strict conformance remains stable by default. Projection checks are explicit via `tools/validate_projection.py` or `tools/validate_conformance.py --strict --profile-projection`.
- The extension registry should be implemented as spec-owned artifacts:
  `spec/extension-registry.md` and `spec/extension-registry.yaml`.
- Existing v1.1.0 extension concepts should remain `experimental` by default
  until a version/release decision promotes them.
- Reserved/proposed concepts are not valid event vocabulary.
- Registry validation is standalone and opt-in through
  `tools/validate_extension_registry.py` or
  `tools/validate_conformance.py --strict --extension-registry`.
- D-006 is closed after S1-03C verified the registry implementation.
- D-011 is closed. S1-07A removed the erroneous crosswalk `TAKEOFF`
  current-vocabulary reference while preserving the validator/test guard proving
  `TAKEOFF` remains invalid.
- Conformance classes organize implementation claims and required evidence.
  They do not create semantics or make future classes claimable.
- Conformance class validation is standalone and opt-in through
  `tools/validate_conformance_classes.py` or
  `tools/validate_conformance.py --strict --conformance-classes`.
- `ZMETA-ADAPTER` and `ZMETA-COT-PROJECTION` are now implemented with shared
  adapter-harness evidence. Broader `ZMETA-SENSOR-ADAPTER` certification remains
  planned until more native-message variants are covered.
- ZMeta is complete enough to prevent semantic corruption without becoming an
  exhaustive mission ontology. Mission-specific behavior belongs in policy
  packs, deployment configuration, adapters, profiles, extension branches,
  operator views, or mission plugins unless a concrete ambiguity, failure, or
  safety/audit gap requires core contract work.
- Contract and policy rules are classified as `LOCKED`, `TUNABLE`, `ADVISORY`,
  or `FUTURE_EXTENSION`. Future-extension concepts are visible for governance
  but remain non-claimable until versioned schema/policy/adapter/encoding and
  conformance evidence exists.
- CI and `make validate-kernel` run the full kernel-protection conformance path:
  profile projection, extension registry, conformance classes,
  encoding-negative, precision policy, release manifest/package, bad-event
  corpus, and adapter harness.
- `tools/filter_risk.py` lets consumers filter JSONL streams by existing
  `risk_adjudication` and diagnostic labels. Presets include `display`,
  `fusion`, `state`, `command`, `autonomy`, `aar`, and `audit`; the tool passes
  accepted events unchanged and can emit dropped-event reasons to a sidecar.
- Profile projection treats `payload.extensions.risk_adjudication` as
  preserved policy/use-limit evidence when present. Profile L/M/H projections
  must not strip accepted-risk labels in ways that make degraded data appear
  clean.
- Profile projection requires compact
  `payload.extensions.external_promotion` evidence to preserve policy ID,
  trust reference, lineage status, and loop/reflection status while allowing
  Profile L to omit selected H-only audit detail when producer-authority policy
  still validates the projected event.
- Extension registry entries declare and validate
  `profile_projection_behavior`, `risk_relevant`,
  `must_preserve_when_used_for_policy`, `security_privacy_notes`, and
  `fixture_references` so future vendor or edge extensions cannot hide
  policy-relevant behavior behind ignorable metadata.
- Example claim files now use the narrow semantic `contract_hash` from
  `release/zmeta-release-manifest.yaml` and record broader category hashes under
  `release_hashes`. `release_manifest_hash` is omitted from claims to avoid
  circularity because the reference manifest includes the claim files.
- S1-04C verified the conformance class implementation. D-008 is closed.
- S1-05A planned encoding-negative validation only. Compact/protobuf remain
  wire projections, and S1-05B should prove invalid decoded compact/protobuf
  events cannot bypass schema, policy, projection, gateway, CLI, registry, or
  conformance expectations.
- S1-05B implemented encoding-negative validation as an opt-in suite. Default
  `--strict` remains unchanged. The compact/protobuf classes now include
  encoding-negative evidence, but no new conformance class was added.
- S1-05C verified encoding-negative validation. D-007 is closed. Remaining
  policy-specific examples from S1-05A are optional future breadth, not an
  encoding-layer bypass gap.
- S1-06B implemented the reference conformance default precision policy,
  precision fixture suite, validator, focused tests, optional
  `--precision-policy` conformance flag, and profile/projection class evidence
  updates.
- S1-06C audited precision policy quality, conservative rounding, utility
  floors, validator behavior, fixture coverage, packet-budget guardrails,
  projection interaction, conformance integration, and docs. D-010 is closed.
- Precision policy is profile/export policy, not schema, release policy, trust
  policy, emergency mode, UI policy, or transport semantics. Reference defaults
  require mission review.
- D-001 is closed. MAVLink ingress README guidance now prohibits STATE_EVENT
  raw `payload.features.*` and points telemetry into state-safe fields,
  `payload.quality`, SYSTEM_EVENT status, OBSERVATION_EVENT where appropriate,
  and lineage. Implementation inspection found no MAVLink STATE_EVENT
  raw-feature emission, so no D-012 follow-up was added.
- S1-09C verified the reference release hash system and closed D-002. It keeps
  `tools/compute_contract_hash.py` focused on the existing gateway-compatible
  schema/policy/semantic hash workflow, while `release/zmeta-release-manifest.yaml`
  records broader governed baseline hashes. Committed reference manifests use
  stable placeholder git metadata by default; formal release generation must
  pass explicit metadata. Formal tagged-release signatures and post-release
  attestations are tracked separately as D-012.
- S1-10P removed out-of-scope organizational artifact content from the ZMeta
  baseline. ZMeta remains focused on event semantics, profiles, adapters,
  encodings, validation, conformance, and release baselines.
- D-004 is closed as `CLOSED - REMOVED FROM ZMETA SCOPE`.
- S1-11A established a plan-only roadmap for future versioned semantic
  branches. D-003 remains `OPEN - ROADMAP PLANNED`; no future branch was
  implemented or approved.
- S1-12A established a plan-only path for formal release tags, checksums,
  detached signatures, release attestations, key-handling guardrails, and
  consumer verification. It made no tags, signatures, keys, schemas, release
  manifests, validators, runtime code, or vocabulary changes.
- S1-12B implemented the release package framework. The builder supports
  dry-run/no-signature mode and explicit package writes; the validator supports
  template-only and package-output validation, checksum checks, attestation hash
  checks, and no-secret checks.
- S1-12C audited the release package framework, verified template/package
  validation, no-secret behavior, release manifest integration, optional
  conformance integration, and absence of real tags/signatures/keys/secrets or
  semantic drift. D-012 is closed.
- R1-01 published the validated `v1.1.5` GitHub release and pushed `main` and
  the annotated `v1.1.5` tag. The release includes source, edge, gateway, release
  package, release manifest, release notes, validation report, and checksum
  assets. No `.asc` signatures were attached because no approved local signing
  key was available.
- S1-13A corrected stale live `v1.1.4` compatibility-checker and CI targets to
  `v1.1.5`, verified ignored local artifacts are expected generated/local state,
  and closed D-009 with explicit boundary tests for v1.0 generic observation
  extensions versus v1.1.0 formal contracts.
- S1-14 treats external tactical state ingress as a promotion boundary.
  CoT/JREAP/MAVLink state producers remain allowed only when
  `payload.extensions.external_promotion` satisfies producer-authority policy;
  Profile L may carry compact handles only, preserving bandwidth efficiency.
  The reference policy rejects invalid promotion by default, but operators can
  tune the response to warn, degrade, or quarantine while retaining explicit
  diagnostics and confidence/TTL effects.
- S1-15A establishes risk adjudication as the semantic model for configurable
  operational behavior: locked interoperability rules stay strict, tunable
  runtime rules may use reject/warn/degrade/quarantine/ignore within bounds, and
  soft acceptance must remain filterable through labels or correlated
  diagnostics. Policy can also declare allowed/prohibited operational uses, such
  as display-only, AAR-only, blocked-from-fusion, or blocked-from-command-basis.
- S1-15B implements that baseline in the live stack. Timing, lineage, external
  promotion, and runtime timing-loss degradation now produce explicit risk
  labels and use limits when accepted under soft policy.
- S1-15C aligns the contract text and conformance classes with that behavior:
  lossy CoT/TAK ingress now defers to external promotion, material risk labels
  are mandatory when diagnostics may not travel, and projection-origin,
  network-report parent evidence, and policy-adjudication subtypes remain
  future-only.
- S1-18B verified the tracked stack end to end against the semantic contract
  and local runtime workflows. Direct CoT egress now rejects malformed
  `STATE_EVENT` payloads that still carry raw observation/evidence fields,
  matching the layer-separation rule already enforced by gateway validation.
- P1-04 makes canonical bearings true north by contract (section 6.4):
  sensor-native frames must convert (with a heading source) or omit the
  canonical bearing while preserving the raw measurement in `features`.
  `bearing.frame` is an optional v1.1.0 marker with single-value enum
  `["TRUE_NORTH"]`; `BEARING_FRAME` is experimental in the registry; v1.0
  producers carry `quality.bearing_frame`/`quality.heading_source`
  provenance instead. Adapters must not fabricate bearings, SNR, headings,
  or positions; refuse-to-emit/omit is the schema-legal response to
  unavailable data. Moth tunnel/replay and MAVLink `hdg` inputs now require
  explicit `TRUE_NORTH` assertions before emitting canonical bearing/heading
  fields; otherwise the native values are retained only under explicitly named
  non-canonical fields.
- The adapter harness can pin exact output values per fixture through
  `expected_values` (1e-6 numeric tolerance, distinct
  `ADAPTER_EXPECTED_VALUE_MISSING`/`MISMATCH` codes, and a boolean type
  guard so a boolean pin never matches numeric output).

## Resolved Recent Findings

- **D-013 (timing freshness)**: closed on current `main`. Negative event age
  against the latest applicable TIME_STATUS is no longer clamped to zero.
  `policy/timing-freshness.yaml` now defines profile-specific
  `max_negative_age_ms` and default `negative_age_mode: warn`; validators emit
  `TIMING_STATUS_AGE_NEGATIVE` with timing risk labels when the tolerance is
  exceeded. Deployments may tune the mode to reject or degrade.
- **D-014 (compact codec)**: closed on current `main`. Compact v1 decoders now
  reject unknown integer keys in governed compact maps instead of converting
  them to decimal string keys. String extension keys remain preserved.

Follow-up notes (candidates for future hardening decisions, not register
entries):

- RESOLVED in v1.1.12 (S1-26 gateway containment): oversize outgoing UDP
  payloads (roughly 65507+ bytes) no longer raise an unhandled `OSError` in
  the gateway main loop — `_send_datagram` catches OSError, drops the
  datagram with explicit `send_failure` metrics/diagnostics, and counts
  forwarded/CoT only on actual sends.
- RESOLVED in v1.1.12 (S1-26 lineage honesty): ingress adapters no longer
  fabricate `lineage.based_on` with fresh random UUIDv7s — observation and
  system outputs omit lineage unless callers pass real parents, and
  mandatory-lineage events refuse to emit without them.
- Bearing frame provenance is still producer/configuration asserted. The
  `TRUE_NORTH` marker and `quality.heading_source` make the assertion auditable
  and reject unsupported labels, but they do not prove calibration,
  authenticity, or frame correctness. Treat deeper verification as future
  trust/PNT/integrity work rather than a current release blocker.

## Next Work Queue

1. **R1-11 full-stack audit — ✅ COMPLETE (closed 2026-07-27).** The audit
   ran, its findings were worked across the health/records/governed waves,
   and the cycle published as `v1.1.17` then `v1.1.18`. Findings record:
   `docs/r1_11_full_stack_audit.md`; the fresh-eyes re-read and its
   disposition ledger: `docs/r1_11_cold_reread_findings.md`. The history
   below is retained for provenance only.
   *(original entry follows)*
   - History: the R1-10 cycle (audit + fix pass + verification audit +
     v1.1.14) completed 2026-07-17 and left open whether a fresh
     full-stack audit runs before the backlog resumes. The maintainer
     then directed the SAPIENT lane (P1-07 mapping pack + official
     Apex end-to-end validation + **v1.1.15 released 2026-07-21**,
     worklog P1-07 entries), and on 2026-07-21 closed the decision:
     a full audit, run safely in a fresh session, precedes the
     backlog.
   - R1-11 inputs (gather at audit start): the R1-10 flagged residuals
     (signalhunter replay wall-clock ts; GPS no-lock (0,0)
     sensor_position_2d; dead internal alt_m 0.0 dict); the
     second-glance register (worklog R1-10 closeout entry: unencoded
     SHOULD-level checks — fusion-confidence ceiling warn,
     gateway-backfilled t_publish marker, lineage.transform prefix
     opt-in scope, published-SHA256SUMS immutability pin;
     .gitattributes decision; .tmp/review-pr-2 worktree; resume-note
     retention) plus the P1-07 additions (CoT-template loop_status
     default sync with the paused CoT egress cluster; harness
     registration-object entry-point gap); and the new-since-R1-10
     surface (the whole SAPIENT pack/adapters/fixtures/policy block,
     v1.1.15 release artifacts) — already build-verified and
     Apex-validated, but not yet covered by a full-stack audit pass —
     and the P1-08 merge (PR #7 edge-comms-bladerf pack + maintainer
     review fixes) including its second-glance candidate: canonical
     bearing without frame provenance passes every machine gate
     (bearing_frame is value-when-present; contract 6.4 tolerates
     legacy-unlabeled v1.0 bearings) — a presence-when-bearing-emitted
     warn-check is an R1-11 candidate.
   - Method precedent: R1-10 (finder lenses from prior AAR lessons,
     one adversarial verifier per substantive finding, live probes,
     falsifiable evidence, commit-truth checks) —
     `docs/r1_10_full_stack_audit.md` is the findings-record template.
   - Everything below this item is queued behind the R1-11 audit.

1a. **Queued (maintainer direction 2026-07-21): two adapter work
   items behind R1-11** — *(status 2026-07-27: the **bladeRF ingress adapter
   is DONE** — `adapters/ingress/bladerf/`, commit `71f8e18`, shipped in
   v1.1.18 with 67 colocated tests and 8 harness fixtures. The SAPIENT
   follow-ups below remain the surviving item.)*
   - **bladeRF ingress adapter** implementing the merged
     `edge-comms-bladerf` mapping pack (PR #7): detect/translate/
     validate per `adapters/AUTHORING.md`, the pack's two real-capture
     fixture pairs as acceptance evidence, harness fixtures + colocated
     tests per the kraken/moth precedent. If the PR #7 contributor
     supplies a producer frame assertion for the heading-derived
     bearing, the adapter gains the canonical-bearing path
     (quality.bearing_frame TRUE_NORTH + heading_source).
   - **SAPIENT follow-ups** (the ingress/egress adapters themselves
     shipped in v1.1.15): the deliberately-deferred SAPIENT Task
     ingress (external DMMs tasking ZMeta platforms — command-safety
     escalation required before any work), live-enclave validation
     against the official C# BSI Flex 335 v2 test harness and
     multi-node Apex routing (recorded as not-exercised in the pack
     README), and the harness registration-object entry point (P1-07
     second-glance item b) that would make the four inexpressible
     registration-dependent harness fixtures one-liners.

2. **Queued: v1.1.0 adoption decision (all fourteen concepts)**
   - Maintainer direction (2026-07-08): build the per-concept evidence
     worksheet (repo-side evidence for all fourteen experimental v1.1.0
     registry concepts, field-side evidence supplied by the maintainer)
     and make the adopt-vs-stay-experimental decision for every concept in
     that same session — no prolonging.
   - Evidence standard: the promotion evidence bar in
     `spec/extension-registry.md` (two or more independent implementations
     demonstrating the need plus a documented semantic-contract Section 2.6
     failure condition). Candidate telemetry: the maintainer's fielded
     deployment plus the upstream PR #4 deployment. RESOLVED 2026-07-21
     (P1-09): PR #4 closed unmerged with credit — no contributor
     revisions ever arrived; its telemetry stands as recorded n=1
     evidence on the registry/roadmap candidates, and the adoption
     session should treat those records (not the PR) as the evidence
     source. The PR #7 edge-comms deployment (P1-08) is a potential
     second evidence leg where its telemetry overlaps.
   - Expected shape for concepts that clear the bar: registry status
     changes (`experimental` -> `adopted`), conformance-class and doc
     updates, one release; no schema file changes. Expanded command-task
     concepts stay experimental absent fielded command-loop evidence.
   - Aside from that queued session, the stack is closed for the downstream
     integration baseline: S1-11B is implemented, the deferred issue
     register is fully closed, and remaining follow-ups activate only on
     real sensor data, an evidence-bar tripwire, or release-authority
     signing inputs.

3. **Standing defaults (recorded 2026-07-08 by maintainer direction)**
   The former open-ended "human decisions for future hardening" list is
   resolved to standing defaults: the shipped reference behavior stands
   unless field evidence or a promotion-evidence-bar tripwire
   (`spec/extension-registry.md`, `spec/future-branch-roadmap.yaml`) forces a
   revisit. Specifically:
   - Precision policy reference defaults (values, profile scoping,
     quantization basis, confidence rounding, command-vs-display strictness,
     RF variation) stand as reference conformance defaults requiring mission
     review; enforcement stays in conformance, not gateway exports.
   - Opt-in conformance flags (`--encoding-negative`, `--precision-policy`,
     `--extension-registry`) remain opt-in for downstream users; CI and
     `make validate-kernel` already run the full kernel path, which is the
     gate that protects releases.
   - Conformance class statuses stay `implemented`; claim files keep
     command/result summaries without captured-output artifacts.
   - Encoding-negative fixtures keep their current byte-storage format; no
     separate `ZMETA-ENCODING-NEGATIVE-VALIDATION` class — evidence stays
     folded into the compact/protobuf classes.
   - Vendor/private namespaces keep the `vendor.<owner>.<name>` convention;
     classified/restricted name representation is deferred to the
     future-branch roadmap.
   - Adapter-harness breadth grows only with real sensor captures; broader
     `ZMETA-SENSOR-ADAPTER` certification stays planned until then.
   - S1-11B is implemented (`spec/future-branch-roadmap.yaml` +
     `tools/validate_future_roadmap.py`); that decision is closed.

4. **Genuinely open maintainer decisions**
   - Release signing: releases since v1.1.5 are checksums-only. The release
     authority is standing up a signature (in progress 2026-07-08); whether
     future formal releases publish detached signatures and post-release
     claim attestations (including `release_manifest_hash`) follows from
     that process.
   - Whether v1.1.0 remains permanently `experimental` or is adopted as a
     baseline (open question from the future-branch roadmap, Section N).

5. **Deferred issue cleanup**
   - D-001 MAVLink Adapter README State Payload Drift is closed.
   - D-002 Contract Hash / Release Hash Follow-Up is closed.
   - D-003 Future Semantics Require Versioned Implementation Branches is
     closed (2026-07-08, maintainer decision after S1-11B): the
     future-branch roadmap artifact, extension registry, and promotion
     evidence bar now track future branch work individually. The deferred
     issue register is fully closed.
   - D-007 Encoding Negative Validation Gap is closed.
   - D-008 Conformance Class Manifest Missing is closed.
   - D-004 is closed as removed from ZMeta scope by S1-10P.
   - D-009 v1.0/v1.1 Observation Extension Boundary Needs Explicit Tests is closed.
   - D-010 Profile Precision / Quantization Policy Floors is closed.
   - D-011 Crosswalk TAKEOFF Mention Cleanup is closed.
   - D-012 Formal Release Tag, Signature, and Attestation Packaging is
     closed.
   - D-013 Timing-Freshness Negative-Age Clamp is closed.
   - D-014 Compact Codec Unknown Integer Payload Keys is closed.

6. **Later versioned semantic branches**
   - Markings/releasability.
   - Integrity, signing, anti-replay, mesh trust, and quarantine.
   - MODEL_STATUS / assurance and drift monitoring.
   - UAS identity and behavioral trust.
   - Track lifecycle extensions.
   - Coalition export and cross-domain guard metadata.
   - Compute status and degraded runtime behavior.

7. **P1-06 deferred maintainer decisions (recorded 2026-07-15; queued so
   they do not age out of prose)**
   - Name and link the fielded deployments in the README "ZMeta In The
     Field" section, or keep it generic (disclosure/positioning call).
   - RF golden sample pairs: sanitized real captures (Kraken DOA CSV window,
     Moth serial lines, small SignalHunter PSD `.bin`) plus expected ZMeta
     output as `samples/` input->expected pairs for the RF adapters —
     requires maintainer-supplied sanitized field data.
   - `mavlink_to_zmeta_template.py` rename to match its Production status —
     Class B follow-up (governed `must-pass.jsonl` + `conformance_classes`
     references + release-manifest regeneration).
   - Physical `docs/process/` move for the dated s1_*/r1_* records —
     optional; blocked-ish on 5 governed references in
     `conformance/conformance_classes.yaml`; the `docs/README.md` index
     covers the need for now.
   - Mechanical conformance-claim generator (`tools/make_claim.py`) —
     touches claim governance; follow-up if wanted.

## Guardrails for Next Prompt

- Do not change schemas unless the prompt explicitly moves into a schema implementation item.
- Do not recompute formal release/tag hashes until a release packaging task explicitly asks for it.
- Do not make v1.1.0 or future concepts valid under `zmeta_version: "1.0"`.
- Keep profile projection checks pairwise and external to v1.0 event payloads.
- Keep registry work plan-first and branch-scoped. A registry entry alone does
  not make vocabulary valid.
- Keep conformance class work evidence-driven. A class record alone does not
  prove an implementation claim.
- Document any newly discovered issues in the deferred issue register in `docs/zmeta_refinement_worklog.md`.

## Verification State

Most recent validation: the v1.1.18 release validation record lives
in `release/VALIDATION_REPORT_v1.1.18.md` (v1.1.17's is the prior
generation) and the worklog v1.1.18 cut/publication entry
(`docs/zmeta_refinement_worklog.md`); the v1.1.15 and v1.1.14 records live
in their respective `release/VALIDATION_REPORT_*.md` files and worklog
entries. The single block below is retained as the most recent full command
inventory recorded in this handoff; older validation generations were
pruned from this rolling brief and live in git history.

Validation command inventory **as recorded for the S1-26 v1.1.12 release
preparation (2026-07-08, Windows, Python) — historical; superseded by the
newest `release/VALIDATION_REPORT_v*.md`.** Keep it labelled that way: the
command set is *not* unchanged in shape since v1.1.12. It gained
`tools/compute_contract_hash.py` and
`tools/validate_conformance_classes.py --verify-contract-hash` at v1.1.14
and dropped `tools/validate_future_roadmap.py` at v1.1.16, so the block
below is a shape from three releases ago, not a per-release template.
**Take the inventory for a live cut from the most recent
`release/VALIDATION_REPORT_v*.md` and `RELEASE_CHECKLIST.md`, not from
here.** Reproduce the divergence with:

```bash
for v in 13 14 15 16; do f=release/VALIDATION_REPORT_v1.1.$v.md; \
  printf '%s roadmap=%s contract_hash=%s\n' "$f" \
    "$(grep -c validate_future_roadmap $f)" "$(grep -c compute_contract_hash $f)"; done
```

The results recorded beneath the block are likewise v1.1.12-era
(`465 passed, 110 subtests`; `total=47 passed=47`) and are **not** current.

```powershell
python tools\build_release_manifest.py --release-id zmeta-v1.1.12 --release-name "ZMeta v1.1.12" --release-status formal_release --release-date 2026-07-08 --branch main --update-claims
python tools\validate_release_manifest.py --manifest release\zmeta-release-manifest.yaml
python tools\validate_conformance.py --strict --profile-projection --extension-registry --conformance-classes --encoding-negative --precision-policy --release-manifest --release-package --bad-events --adapter-harness
python tools\validate_examples.py --strict --require-all
python tools\lint_policy_risk_modes.py
python tools\validate_future_roadmap.py
python -m pytest -q
python tools\test_workflow_end_to_end.py
python tools\test_workflow_end_to_end.py --profile M --listen-port 5665 --forward-port 5666 --cot-port 5667
python tools\test_gateway_live.py --listen-port 5675 --forward-port 5676 --cot-port 5677
python tools\test_gateway_live.py --profile L --encoding compact --input-encoding compact --listen-port 5695 --forward-port 5696 --cot-port 5697
python gateway\src\gateway.py --profile H --self-test
python gateway\src\gateway.py --config configs\gateway-config.json --self-test
python gateway\src\gateway.py --config configs\edge-config.json --self-test
python tools\check_compat.py --target v1.1.12 --strict <each examples\*.jsonl>
python tools\measure_packet_size.py --file examples\zmeta-profile-L-examples.jsonl --encodings compact --max-bytes 240 --summary-only
python release\build_mvp_packages.py --version v1.1.12
python release\build_release_bundle.py --version 1.1.12
python tools\build_release_package.py --manifest release\zmeta-release-manifest.yaml --output-dir release\package-v1.1.12 --release-id zmeta-v1.1.12 --release-state formal_release --no-signatures --allow-dirty --clean-output
python tools\validate_release_package.py --manifest release\zmeta-release-manifest.yaml --package-dir release\package-v1.1.12
python release\sign_release_artifacts.py --version v1.1.12 --write-checksums --verify-checksums
git diff --check
```

Full kernel conformance result: `projection conformance ok total=37`,
`extension registry ok entries=61`, `conformance classes ok classes=34
claims=2`, `encoding negative ok total=50`, `profile precision policy ok
total=32`, `bad-event corpus ok total=23`, `adapter conformance ok
total=11`, `conformance ok`.
Roadmap result: `future-branch roadmap ok candidates=18
rejected_or_deferred=3`.
Examples result: `overall total=47 passed=47 failed=0 warnings=0`.
Policy lint result: `policy risk mode lint ok`.
Release manifest result: `release manifest ok groups=19 artifacts=70`.
Release package result: `release package ok mode=package`.
Full pytest result: `465 passed, 110 subtests passed`.
Workflow/live gateway results: Profile H/M end-to-end and JSON/compact live
paths passed with CoT wire output; gateway self-tests passed for Profile H,
gateway config, and edge config.
Compatibility result: `issues=0 failed=0 warnings=0` for all eight example
corpora against target `v1.1.12`.
Packet-size result: compact Profile L `min=98 avg=116.0 max=150` under the
240-byte check.
Checksum result: `checksums ok: SHA256SUMS_v1.1.12.txt`.
Docker Compose config rendering was not re-exercised this session (deploy
YAML unchanged since the last validated baseline).
