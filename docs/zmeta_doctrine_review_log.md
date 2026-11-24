# ZMeta Doctrine Review Log

**Standing artifact. Accumulates across cycles. Advisory / non-normative.**

## How to read this log

Entries are point-in-time records. Each body describes the repository as it
stood when the entry was written, and later cycles append rather than rewrite,
because rewriting a process record falsifies what was true at the time. The
status marker on an entry's heading is the authoritative current state: a body
that describes a defect in the present tense under a terminal status (CHANGED,
MINTED, HELD-FIRM, DROPPED) is describing a past state that has since been
resolved. Reading the open entries as an inventory of current defects will
systematically overstate what is broken; C1-09 records an external review that
made exactly that error. For current state, consult the CHANGELOG, the release
notes, and the conformance corpus at the tag you are evaluating.

## What this is

A record of every point where the guiding documents came under real pressure —
**including, deliberately, the cases where the documents won.**

ZMeta's semantic kernel is locked, and the governance apparatus exists to
enforce that lock. But a doctrine that is only ever enforced and never
re-examined closes itself off from evolution, which is its own failure mode.
This log is how both things stay true at once: the kernel stays protected in
the moment, and the guiding documents stay under continuous review.

## Why the wins are logged too

The value of this log is **not** any individual verdict. It is the **pattern
over time**.

A single tension resolved in doctrine's favour is evidence the doctrine is
working — noise, not signal. The same doctrine point taking pressure across
several cycles is signal that it may need to evolve. **Recording only the
unresolved cases destroys exactly that signal**, because it removes the
baseline that makes an outlier recognizable.

So the entries below are mostly expected to read "the guiding document was
right." That is the point, not a defect in the log.

## The bar for changing a guiding document is high

Both failure modes are real, and they pull in opposite directions:

- **Stagnation** — enforcing a doctrine that keeps causing unnecessary,
  harmful, or breaking issues.
- **Formlessness** — revising and doubting the guidelines so often that they
  stop constraining anything, which breaks the entire point of having them.

The asymmetry that resolves it: **logging is cheap, changing is expensive.**
Log freely and without judgement in the moment — it costs nothing and requires
no verdict. Reserve judgement for the review pass, when the whole pattern is
visible. Then change **rarely**, and only on a demonstrated recurring pattern —
never on a single compelling instance, however sharp it felt at the time.

Design gate 7 (*essentials-complete, not endlessly optimized*) applies to the
governance documents themselves, not only to the kernel.

## Protocol

When work collides with a governed document:

1. **Implement what doctrine already permits** — the detection, the refusal,
   the honest failure — using existing vocabulary and the outermost ring that
   works.
2. **Never mint** a governed change, and **never silently drop** the fix.
3. **Log the tension here** with its rationale and a recommendation.
4. **Adjudicate as a separate pass**, after closeout — never inside a fix wave,
   where the fix's momentum would decide a governance question.

Three kinds of entry are in scope:

- A fix recommendation a governed document forbids.
- **Code that contradicts documentation** — a doc asserting a guarantee the
  implementation does not keep. These frequently resolve *toward* the doc.
- A tension doctrine settled cleanly, where the tension itself is worth
  revisiting later.

Statuses: **OPEN** (awaiting adjudication) · **DECIDED** (the maintainer has
set direction; terminal when the implementing wave lands) · **CHANGED** (a
guiding document was amended) · **MINTED** (a governed change was made) ·
**HELD-FIRM** (doctrine upheld as final — re-open only on genuinely new
evidence) · **DROPPED** (recommendation withdrawn) · **DECIDED (delegated)**
(added 2026-10-01: decided by this repository's own recommendation under a
recorded maintainer go that handed the question to it; it stands until the
maintainer reviews it, and a reversal is a revert of the implementing
change).

*(Reconciled 2026-07-27: this legend and the Lifecycle section had drifted —
the legend said "HELD", the Lifecycle names HELD-FIRM/MINTED as terminal, and
the adjudication pass introduced DECIDED. Pre-lifecycle **HELD** ≡
**HELD-FIRM**. The terminal set is CHANGED / MINTED / HELD-FIRM / DROPPED.)*

---

## Cycle R1-11 — 2026-07-22

Seeded from the fresh full-stack audit and the two adversarial fix rounds that
followed it, then extended by the records/teaching-corpus pass. Fourteen
entries. **No governed artifact was modified in any of them** —
`spec/semantics-contract.md`, `schema/*.json`, `policy/violation-codes.yaml`
and `policy/semantics.yaml` are untouched across the entire fix pass.

| # | Tension | Gates in play | Status |
|---|---|---|---|
| R1-11-01 | No governed reason code for a non-finite value | 1 vs 3 | **MINTED 2026-08-09** |
| R1-11-02 | CBOR value-sharing tags 28/29 undefined; backends disagree | 4, 6 | **CHANGED** |
| R1-11-03 | Compact mapping declares no maximum nesting depth | 4, 6 | **CHANGED** |
| R1-11-04 | `timing_quality` cannot say "bound unresolved" | 2, 3 | OPEN |
| R1-11-05 | `TASK_ACK` has no `UNKNOWN` state | 1, 3 | **HELD** |
| R1-11-06 | Adapter refusals are invisible to the wire | 3, 6 | OPEN |
| R1-11-07 | `bandwidth_hz: 0.0` sentinel is a documented convention | 3 | **HELD-FIRM** |
| R1-11-08 | CoT `error_ellipse` zero defaults | 3, 4 | **CLOSED 2026-08-09** |
| R1-11-09 | New `metrics_sink_gap` JSONL record type | 1, 6 | **CHANGED** |
| R1-11-10 | `risk_dimension: routing` — existing vocabulary or new? | 1 | OPEN |
| R1-11-11 | Policy `event_subtype` vocabulary: open or closed? | 1, 6 | OPEN |
| R1-11-12 | Collapsed-to-no-constraint now refuses (posture change) | 3, 6 | OPEN |
| R1-11-13 | CHANGELOG claim true-as-scoped, false read repo-wide | 3, 5 | OPEN |
| R1-11-14 | `--strict` makes a *tolerated* warn unrepresentable in the corpus | 3, 7 | OPEN |

### R1-11-01 — No governed reason code for a non-finite value · **MINTED 2026-08-09**

**Two gates pull against each other, which is what makes this the interesting
one.** Gate 3 (honesty) says a refusal must be filterable by the consumer.
Gate 1 (alphabet, not dictionary) says do not grow the vocabulary.

`policy/violation-codes.yaml` (56 entries, read in full) has no code meaning
"non-finite value" generally. Three candidates were evaluated:

- `NON_FINITE_CONFIDENCE` — **rejected.** Reporting a NaN *latitude* under a
  code that says "confidence" is itself a laundering: the operator filters on
  `reason_code`, and it would name the wrong field and the wrong failure.
- `INVALID_GEO_FIELD` — honest for geo, already in the schema enum, currently
  unused. **Rejected** because it forces a second code for non-geo fields
  (bearing, features, kinematics, extensions), fragmenting one condition across
  two filters — re-creating the per-field mapping that *was the defect*.
- `SCHEMA_INVALID` — **chosen and shipped.** NaN/Infinity are not JSON numbers
  under RFC 8259, so the datagram is not a valid instance of the data model;
  jsonschema cannot see it because min/max comparisons against NaN are vacuous.
  The fault is the producer's, so there is no misattribution.
  `details.field` carries the exact dotted path.

**Recommendation:** mint `NON_FINITE_VALUE` (severity `fail`) as a Class B
change. Two reasons beyond tidiness: (a) `SCHEMA_INVALID` is emitted from many
places, so an operator cannot filter or count non-finite refusals separately —
the honest-refusal-is-filterable property is weaker than gate 3 wants; (b) an
operator who legitimately downgrades `SCHEMA_INVALID` severity would silently
downgrade non-finite refusals with it.

**Counter-argument to weigh:** gate 1 is not satisfied by "it would be tidier."
The question is whether a consumer can *responsibly act* on `SCHEMA_INVALID` +
`details.field` — if yes, the existing code suffices and the recommendation
should be dropped.

**Occurrence count 3 reached 2026-07-27 — the lifecycle now forces a terminal
decision, and it is the maintainer's.** The reuse-vs-mint class has now taken
pressure three times: (1) this entry (non-finite refusals riding
`SCHEMA_INVALID`); (2) R2-30, the CoT skip-reason token, resolved outer-ring
by the 2026-07-27 vocabulary-boundary adjudication; (3) **H1-08** —
command-evidence refusals riding `LINEAGE_MISMATCH` /
`LINEAGE_PARENT_UNRESOLVED`, plus the TASK_ACK vocabulary being unable to name
an evidence refusal at all. Each reuse was individually correct under gate 1;
the question the threshold forces is whether the *accumulation* has degraded
the filterability gate 3 exists to protect. **Deliberately NOT decided inside
this closeout** (the protocol forbids deciding a governance question inside
the pass that surfaced it): the decision is either MINT the narrow codes
(`NON_FINITE_VALUE`, and a command-evidence pair) as one Class B batch, or
HELD-FIRM on reuse with the reasoning recorded once so the class stops being
re-litigated. The multi-UxS event is the natural evidence window — an operator
who cannot filter these apart in the field settles it either way.

**MINTED 2026-08-09, maintainer adjudication at the forced count.**
`NON_FINITE_VALUE` (fail) and the command-evidence pair
`COMMAND_EVIDENCE_UNRESOLVED` (warn) / `COMMAND_EVIDENCE_PROHIBITED` (fail)
enter `policy/violation-codes.yaml` and the 1.1.0 schema enum as one
Class B batch. The wire posture is diagnostic-first, because the locked
v1.0 reason-code enum cannot grow: a v1.0-stamped wire diagnostic keeps
its documented legacy code (`SCHEMA_INVALID`, `LINEAGE_PARENT_UNRESOLVED`
and `LINEAGE_MISMATCH` respectively; the mapping is policy data at
`policy/semantics.yaml` `schema_violation_v1_0_wire_fallback`, never
hardcoded) and carries the minted code in `metrics.diagnostic_code`,
while the gateway's JSONL diagnostics and the 1.1.0 enum carry it
natively. The filterability gate 3 was tracking is restored at the layer
the operator filters. On the wire, reason_code values are unchanged for
v1.0 consumers; the diagnostic gains one new metrics member,
diagnostic_code, which is schema-legal free-form metrics content that a
consumer ignoring unknown members never sees. Two residues, named rather than implied: the
require_evidence refusal (citations absent under the strict knob) keeps
`LINEAGE_MISMATCH`, a policy-strictness refusal outside the adjudicated
pair and filterable via `policy_ref`; and `NON_FINITE_CONFIDENCE`
remains the more specific code for the confidence sites, unchanged.
H1-08 closes with this batch. R2-30's outer-ring resolution is
undisturbed.

### R1-11-02 — CBOR value-sharing tags 28/29 undefined · **CHANGED 2026-07-27**

The same 11-byte payload `d81ca16473656c66d81d00` decodes to a genuinely
self-referential dict under `cbor2`, and to `{'self': 0}` under `zmeta_cbor`
(tag 28 ignored, tag 29's argument read as a literal integer). A repo-wide grep
finds no mention of value sharing, tag 28, tag 29, `shareable` or `sharedref`
in any spec, schema, policy or code file.

So the wire format is **silent**, and one datagram means two different things
on two conforming nodes depending on which library each installed — the exact
interoperability failure the format exists to prevent, and a near-twin of the
bignum tag 2/3 disagreement already documented in `zmeta_compact.py`'s header.

This was found while closing a hang, and it is worse than it first looked: the
cycle it creates made two ingress walkers non-terminating, i.e. **an
unauthenticated remote hang of the gateway receive loop from a 586-byte
datagram**. That half is now fixed in code and nothing is blocked on this entry
— but defence-in-depth is not a decision.

**Recommendation, in outer-ring order:** (1) state in
`spec/compact-binary-mapping.md` that the ZMeta CBOR profile defines no
value-sharing tags and a decoder MUST reject tags 28/29 rather than interpret
them — which also makes `zmeta_cbor`'s current silent-integer behaviour
non-conforming and worth correcting; (2) then have the `cbor2` fallback reject
such datagrams at the ingress boundary so the backends agree. Step 1 is
normative MUST text — Class B.

### R1-11-03 — Compact mapping declares no maximum nesting depth · **CHANGED 2026-07-27**

An event with extensions nested 65–400 deep **encodes** under `cbor2` and
**refuses** under `zmeta_cbor` (`DEFAULT_MAX_DEPTH = 64`). A cbor2-backed node
emits a compact datagram a conforming `zmeta_cbor` consumer cannot decode.

This is precisely what `zmeta_compact.py`'s own docstring says must never
happen — *"Representability is a property of the MAPPING, not of the local
install"* — stated and enforced there for the 64-bit integer range, while
nesting depth never got the same treatment.

**Recommendation:** a mapping-level max-depth pre-check inside
`_verified_compact_bytes`, mirroring the existing integer check. Mechanically
small; needs a maintainer decision on the normative number and a clause in
`spec/compact-binary-mapping.md` first. Same family as R1-11-02 — adjudicate
them together.

### R1-11-04 — `timing_quality` cannot say "bound unresolved" · OPEN

`$defs/timing_quality` is `additionalProperties: false` with exactly
`{time_source, sync_state, est_error_ms, last_sync_ts}`; `sync_state` is enum
`[LOCKED, HOLDOVER, UNSYNCED]`. There is no in-vocabulary way to state what is
actually true when a SAPIENT node declares a capture→send latency bound that
cannot be resolved: *"a bound was declared and we could not resolve it, so no
finite `est_error_ms` is defensible."*

Implemented the closest honest thing the locked vocabulary allows — degrade to
`UNKNOWN`/`UNSYNCED` and widen to `max(caller, unknown-clock default)`.

**The cost, stated plainly:** this *overstates* clock uncertainty (labelling a
possibly GPS-locked clock `UNSYNCED`) to avoid *understating* absolute
timestamp error. Overstating is the correct direction for an uncertainty field,
but it conflates two different unknowns — clock sync and latency bound — into
one label a consumer cannot pull apart. `60000 ms` is a repo convention, not a
proven bound.

**Recommendation (Class B):** option (2) preferred — a governed `reason_code`
the gateway attaches, leaving `timing_quality` alone and out of the locked
kernel. Option (1), a `bound_status` / `est_error_basis` member, is more
expressive but requires relaxing `additionalProperties` on a locked structure.

### R1-11-05 — `TASK_ACK` has no `UNKNOWN` state · **HELD**

**Logged precisely because doctrine won cleanly.** `$defs/SystemPayload`
constrains `TASK_ACK` state to nine definite verdicts. `LINK_STATUS` gets
`UNKNOWN`; `TASK_ACK` does not. A MAVLink message carrying no ack verdict has
nothing honest to degrade into.

Closed by **refusing** (`ValueError`) rather than by adding an enum member.

**Verdict — leave the enum alone.** An "unknown acknowledgement" is not a state
a task can be in; it is the *absence* of an ack. Emitting a `TASK_ACK` to say
"no ack" would be its own quiet fiction. Refusal is the right shape, matches
how the adapter already handles missing `task_id`/`original_event_id`, and an
enum member here would be a Class B change made to paper over an event that
should not exist. **Gates 1 and 3 agree; no change recommended.**

### R1-11-06 — Adapter refusals are invisible to the wire · OPEN

Ingress adapters refuse by omission — `translate()` returns the subset it can
honestly emit, `[]` when it can emit nothing. A refused detection is *silently
absent* to a standalone caller: no in-band, operator-filterable marker saying
"this detection existed and was refused."

This is the modules' own documented contract and the pre-existing convention
across the template family, so it was not changed. **The gateway path is
already covered** — the A-01 work refuses these at `validate_semantics` with a
governed `SCHEMA_INVALID` diagnostic — so exposure is limited to deployments
embedding an adapter without the gateway.

**Open question:** should ingress refusals be a filterable bucket rather than
an absence? That needs a governed diagnostic code. Interacts with R1-11-01.

### R1-11-07 — `bandwidth_hz: 0.0` sentinel convention · **HELD-FIRM 2026-07-27**

Three adapters (`kraken:159`, `moth:176,362,453`, `signalhunter:387`) emit
`bandwidth_hz: 0.0` as a "not measured" sentinel. **This is the same
fabricate-a-sentinel class as A-06** — 0 Hz is a physical claim about an
emitter — but unlike A-06 it is a deliberate, documented, cross-adapter
convention (`moth README:41-46`; the kraken docstring states it explicitly).

Not changed: three adapters plus READMEs plus a convention decision is well
outside minimal-and-in-class. Flagged because the gate-3 argument that
condemned the MAVLink altitude zero-fill applies here verbatim — an
unmeasurable quantity should be omitted, not reported as zero.

**This is the entry most likely to become a pattern.** The zero-fill class has
now been closed in moth (R1-10), signalhunter (R1-11 wave 3) and MAVLink
(R1-11 wave 6) while this documented convention survived each time.

**Fourth survival, recorded 2026-08-09.** The class closed a fourth time in
v1.1.20 (CoT egress ellipse zero-fill, R1-11-08) while this convention stood,
and the convention is now codified for new adapters in `adapters/AUTHORING.md`
alongside the kraken, moth and signalhunter READMEs. A future in-repo adapter
that omits rather than zero-fills would be the first counter-example, and
earns a line here if it arrives.

### R1-11-08 — CoT `error_ellipse` zero defaults · **CLOSED 2026-08-09** (rescoped 2026-07-27)

**Rescope and anchor refresh (cold re-read CR-20 + the health wave).** The
line anchors this entry originally carried matched no committed tree. Half the
tension is now closed: the point-level `ce`/`le` defaults were fixed by the
health wave (CR-02 — `le` no longer inherits the horizontal ellipse) and by
the `cot.config` knob, which makes the defaults deployment-asserted rather
than fabricated. **The surviving member** is the zero-filled
`ellipse_major`/`ellipse_minor`/`ellipse_angle` in the `<precisionlocation>`
detail when a partial ellipse is present, plus the remarks free-text twin —
`adapters/egress/cot/zmeta_to_cot.py` (search `ellipse_major=`). That is what
stays OPEN.



`zmeta_to_cot.py:235-237, 268-270` use `error_ellipse.get("semi_major", 0)`,
rendering `ellipse_major="0.0"` — a **sub-metre precision claim on an ATAK
screen** — for a partially populated ellipse. Same class as R1-11-07, on the
egress side, where gate 4 (egress is a lossy projection, never an upgrade in
apparent certainty) also applies.

**CLOSED 2026-08-09 (records pass; the fix landed 2026-08-03 in v1.1.20).**
The surviving member closed in the v1.1.20 fix wave: CoT egress stopped
zero-filling missing ellipse members into `<precisionlocation>` and remarks
(`CHANGELOG.md` `[1.1.20]`: "CoT egress stops zero-filling missing ellipse
members into remarks and precisionlocation"; `zmeta_to_cot.py` now renders
`ellipse_minor` and `ellipse_angle` only when the member is present). The
point-level `ce`/`le` half was already closed by the health wave and the
`cot.config` knob, as rescoped above. This status line is bookkeeping
catching up: the entry was not moved to terminal when its wave landed.

### R1-11-09 — New `metrics_sink_gap` JSONL record type · **CHANGED 2026-07-27**

The metrics-degradation fix introduced a new value of the `type` field in the
gateway's metrics JSONL log. That log is gateway-internal observability — not a
ZMeta event, no JSON Schema, not in the release manifest, no in-repo consumer
but tests — so **by the letter of the rules it is not governed vocabulary.**

But it *is* a consumer-visible token an operator's log tooling may key on. The
alternative (no marker) was measured as silent loss of 200 records with the
summary still reporting 204.

**Recommendation:** accept, or redirect to an existing record type
(`type: "warning"` with a code) — a one-line change, pins move with it. The
broader question worth adjudicating: **where is the boundary of "governed
vocabulary"?** Operator-visible tokens outside the event model currently have
no doctrine at all.

### R1-11-10 — `risk_dimension: routing` · OPEN

The new routing lint issues carry `risk_dimension: "routing"` rather than the
`"external_promotion"` the producer-authority lint uses, because
`spec/semantics-contract.md:317-319` explicitly lists `routing` and
`producer_authority` as risk dimensions. Read as *using existing governed
vocabulary*, not minting — but it is the one place a value was chosen that does
not yet appear in code. **Overrule if the dimension list reads as closed.**
The existing producer-authority lint was deliberately *not* re-labelled from
`external_promotion` to the more accurate `producer_authority` — churn on a
shipped surface for no defect.

### R1-11-11 — Policy `event_subtype` vocabulary: open or closed? · OPEN

`allowed_event_subtypes` entries were deliberately **not** vocabulary-checked.
The schema declares subtypes per event type, but `spec/extension-registry.yaml`
registers subtypes that are not yet schema-valid (`SENSOR_STATUS`,
`RETURN_TO_BASE`, `LOITER`, …) — so "unknown subtype token" is not decidable
from the schema alone, and asserting it would itself be a vocabulary claim.
The gap is fail-closed in direction.

**If the answer is "policy entries must name currently-valid subtypes"**, the
check is a one-line table addition and the deriver already extracts the
constants. The real question is whether the extension registry is a staging
area for the schema or a parallel vocabulary.

### R1-11-12 — Collapsed-to-no-constraint now refuses · OPEN

A policy block or producer rule that is *present but collapsed to no
constraint* now refuses instead of admitting. This is the fail-closed direction
and it names itself in the diagnostic — but it is a **runtime posture change**,
not merely a lint change: it will refuse a deployment that is silently
mis-configured today rather than continuing to admit traffic.

**Recommendation: accept.** Flagged because a posture change on a shipped
surface deserves an explicit decision rather than arriving as a side effect of
a lint fix.

### R1-11-13 — CHANGELOG claim true-as-scoped, false read repo-wide · OPEN

`CHANGELOG.md:37-38` asserts "non-finite numbers refuse at every canonical
guard and are dropped from native pass-through blocks." The bullet is headed
"SAPIENT adapter honesty (R11-02/-03/-04/-12/-20)", and **as scoped to SAPIENT
it is now true** — the code was brought up to the claim rather than the claim
down to the code, which is the healthy direction.

Read repo-wide the sentence is still false. **Recommendation:** narrow the
wording at closeout. Logged as a documentation-precision pattern worth
watching: a scoped claim under a scoped heading is easy to read unscoped.

**Disposition (2026-07-22, records group):** wording narrowed in place —
`CHANGELOG.md` now carries the scope inside the sentence ("in this adapter
family") rather than relying on the heading, and points back at this entry.
The recommendation is applied; the entry stays OPEN because the underlying
*pattern* judgement (whether scoped-heading inheritance is acceptable in the
CHANGELOG at all) is the maintainer's, not a records fix.

### R1-11-14 — `--strict` makes a *tolerated* warn unrepresentable in the corpus · OPEN

Raised while dispositioning **A-21** (teaching-corpus doctrine).

`BEARING_FRAME_UNLABELED` is `warn`, and the contract's own §6.4 language
*tolerates* legacy-unlabeled v1.0 bearings — a deliberate, documented
tolerance. But `tools/validate_examples.py:131-133` promotes warnings to
failures under `--strict`, and `--strict --require-all` is part of the
mandated kernel gate. The consequence is structural: **no shipped example
can ever demonstrate the case the contract says is tolerated.** The only
pressure the gate can apply to the teaching corpus is *toward stamping a
frame label* — which is how `c1eb9d0` came to add `TRUE_NORTH` provenance to
two examples in the same commit that introduced the warn.

That is a gate-3 problem pointed at the teaching surface rather than at the
wire: the corpus can teach "always labeled" but cannot teach "unlabeled is
tolerated and here is what it looks like", so an adapter author reading the
corpus infers a stricter rule than the contract states, and the honest
legacy shape has nowhere to live.

**What the fix wants:** a way for the corpus to carry an example whose
*expected* diagnostic is a specific warn — an expectations sidecar, a
`warn-tolerated` corpus, or a `--strict` that fails on unexpected warnings
rather than on all of them.

**What blocks it here:** all three land in `tools/validate_examples.py`
and/or a new corpus file plus its gate wiring — outside a records pass, and
a change to the *mandated release gate's* semantics is a maintainer call
under gate 6, not a documentation fix. Narrowing `--strict` would also
weaken a gate that currently catches real regressions.

**What was done instead:** nothing to the gate. The falsifiable half of
A-21 was closed on its merits (the RF example now carries the
`features.doa_array_relative_deg` provenance the reference adapter it names
always emits, so the example depicts a shape `kraken-sdr` can actually
produce). The doctrinal half is logged here rather than guessed at.

**Recommendation:** adjudicate alongside R1-11-06 (adapter refusals
invisible to the wire) — both are the same shape, a *deliberately tolerated
or refused* condition having no representable place in the artifacts a
consumer or author reads.

---

## Pattern notes for the next review

Observations that only become meaningful across cycles. Not verdicts.

- **The fabricate-a-sentinel class keeps recurring** (R1-11-07, R1-11-08, plus
  the A-06 altitude and the R1-10 moth fix). Doctrine is unambiguous — gate 3
  forbids it — yet a *documented convention* has survived three consecutive
  cycles of the same class being closed elsewhere. If it survives a fourth,
  the question is no longer whether the doctrine is right but why enforcement
  keeps stopping at the convention boundary.
- **Honesty (gate 3) and alphabet-not-dictionary (gate 1) genuinely conflict**
  when a new failure mode has no governed code (R1-11-01, R1-11-04, R1-11-06).
  Each was resolved by reusing the nearest honest existing code, which is
  correct in isolation. Watch whether repeated reuse gradually overloads a few
  general codes to the point that filtering — the property gate 3 exists to
  protect — stops working.
- **"Governed" has no defined boundary outside the event model** (R1-11-09,
  R1-11-10). Log record types, lint dimensions and diagnostic detail strings
  are all consumer-visible and none is covered by the change-class rules.
---

## Cycle R1-11 — disposition pass addendum (2026-07-22)

Seven further entries, surfaced by working the remaining findings per doctrine.
Same rule as above: **no governed artifact was modified** to produce any of
them. Several are the same tension arriving from a new direction, which is
exactly the pattern this log exists to make visible.

*(Renumbered 2026-07-26: these seven were first recorded as R1-11-14..20,
colliding with the first pass's R1-11-14 — they are now R1-11-15..21, and the
log holds twenty-one entries, not the twenty the cycle records first counted.
In-repo cross-references were swept in the same commit.)*

| # | Tension | Gates | Status |
|---|---|---|---|
| R1-11-15 | `TIME_STATUS.state` is not enum-constrained while its two siblings are | 1, 3 | **MINTED** |
| R1-11-16 | Adapter-declared vocabularies mirror governed enums by hand, unlinted | 1, 6 | **CHANGED** |
| R1-11-17 | Formal release identity has no stated grammar | 5 | OPEN |
| R1-11-18 | Compact mapping declares no size or expansion bound | 4, 6 | **CHANGED** |
| R1-11-19 | *(merged into R1-11-14 — same tension, counted once)* | 2, 3 | MERGED |
| R1-11-20 | Two conventions the new pins now enforce, chosen not discovered | 5, 7 | OPEN |
| R1-11-21 | Illustrative-example currency policy left inconsistent | 7 | OPEN |

### R1-11-15 — `TIME_STATUS.state` is unconstrained by the schema · **MINTED 2026-07-27**

**This is why B-04 was invisible.** `$defs/SystemPayload` enum-constrains
`state` on the `LINK_STATUS` and `TASK_ACK` branches, but the `TIME_STATUS`
branch constrains `metrics` only and leaves `state` as the base
`{type: string, minLength: 1}`. Probed live: `payload.state = 'NOMINAL'` over
`metrics.sync_state = 'UNSYNCED'` is schema-OK and passes `validate_semantics`
without complaint — a self-contradicting event the kernel cannot see.

Closed adapter-side by declaring the vocabulary and its severity ordering in
the MAVLink template and refusing there. **That makes one adapter honest; it
does not make the kernel enforce it for all of them.**

**Recommendation:** decide whether the `TIME_STATUS` branch should
enum-constrain `state` the way its siblings do. Class B. This is the clearest
case in the log of a *missing* constraint rather than a contested one — the
asymmetry between the three branches reads as an oversight, not a design.

### R1-11-16 — Hand-mirrored vocabularies with no lint · **CHANGED 2026-07-27**

Three vocabularies now live in `mavlink_to_zmeta_template.py` duplicating
governed enums by hand: `_LINK_STATUS_STATES` (pre-existing),
`_LINK_STATUS_REASON_CODES` and `_TASK_ACK_STATES` (new). They mirror rather
than load the schema because the file is a **template meant to be copied into
a bridge with no ZMeta repo alongside it** — loading the schema at runtime
would add a filesystem dependency to an adapter.

Drift is fail-closed in one direction (adapter over-refuses a code the kernel
allows — covered by a pin that runs all twelve codes through the shipped
validator) and **fail-open in the other** (under-refuses — not covered).

**Recommendation:** a repo-side lint asserting adapter-declared vocabularies
are subsets of the schema enums. Closes it for every adapter at once, costs
nothing at runtime, and keeps the template dependency-free. Cheap and
outer-ring — this one probably just wants doing.

### R1-11-17 — Formal release identity has no stated grammar · OPEN

A-09 is closed to the letter of what `spec/release-hash-policy.md` already
promises: a formal manifest can no longer keep the builder's *default*
identity. But **nothing in any governed document says what a valid formal
identity looks like**, so a manifest carrying a wrong-but-plausible one — the
previous release's id, or a date that is not the cut date — still validates
clean.

**Recommendation:** if tag/identity agreement should be enforced, it belongs in
`spec/release-hash-policy.md` first and the validator second, and the natural
enforcement point is **the cut, not the committed manifest**. Note the shape:
a validator can only ever enforce a rule the spec has stated.

### R1-11-18 — No size or expansion bound in the compact mapping · **CHANGED 2026-07-27**

CBOR value sharing lets a small datagram expand enormously. Measured: an
~800-byte shared-DAG datagram costs 2.77 s inside `dumps()` before refusing at
2^20 paths, and materialises 786 KB at 2^16. The mechanism to refuse it cheaply
already exists — the walk's memo makes the exact expanded node count computable
in linear time.

**What blocks it is that every candidate number is a normative choice.**
`zmeta_compact.py`'s own docstring rejects node budgets outright: *"any node
budget refuses some large-but-honest event, and discarding good data is not a
safe default."* `zmeta_cbor`'s 1 MiB default is a self-declared receive-side
DoS knob, not a mapping limit; adopting it would newly refuse honest large
events on cbor2-only installs — the same runtime posture change as R1-11-12.

**Adjudicate with R1-11-02 and R1-11-03.** All three are the same missing
clause in `spec/compact-binary-mapping.md`, and answering them separately risks
three inconsistent answers.

### R1-11-19 — `--strict` makes a tolerated warn unrepresentable · OPEN
### → MERGED INTO R1-11-14 (2026-07-27)

**This is R1-11-14, recorded twice.** Cold re-read CR-27 flagged the
duplication; the records wave did not close it, so it is closed here. The two
entries are the same tension arriving from the first pass and the disposition
pass, and later records already cite them jointly ("doctrine R1-11-14/19").
**They count as ONE tension in any tally**, and its occurrence count is 3
(first pass, disposition pass, and the VW-17 citation when the command-evidence
corpus example could not be written). The body below is retained for its
distinct framing; the live entry is R1-11-14. The threshold decision is the
maintainer's, same shape as R1-11-01 above: either a warn-expectations
mechanism for the teaching corpus, or HELD-FIRM that teaching-by-example is
deliberately scoped to the pass/fail boundary.



The teaching corpus is validated with `--strict --require-all`, which means a
condition the standard deliberately **tolerates as a warning** cannot be shown
in an example. So the corpus can teach what is valid and what is refused, but
not what is *permitted-with-a-caveat* — which is precisely where an integrator
most needs an example.

**Recommendation:** decide whether the corpus should carry a warn-bearing
example under a relaxed flag, or whether teaching-by-example is deliberately
scoped to the pass/fail boundary. Gate 2 argues the former; gate 7 argues the
latter. No change made.

### R1-11-20 — Two conventions the new pins now enforce · OPEN

Listed so they are **chosen rather than discovered**, which is the whole point
of writing them down before they harden:

1. A future compact normalization must close its spec-table row with
   `"Same <thing>."` **and** be implemented as `_same_<thing>(original,
   restored)` inside `_semantic_difference`. A naming convention promoted to a
   machine-checked contract.
2. `release/zmeta-release-manifest.yaml`'s `known_open_issues` is now
   **authoritative over prose** in `spec/*.md`, the release templates,
   `release/README.md`, `RELEASE_CHECKLIST.md`, `AGENTS.md` and `README.md`: a
   genuinely open issue must be listed there before a forward-facing document
   may say it is open.

Both are narrower than the surfaces they bind, and both were adopted by a pin
rather than by a decision. **Endorse or loosen them deliberately.**

### R1-11-21 — Illustrative-example currency policy · OPEN

`TRADEMARK.md:22,24` and `adapters/README.md` carry structurally identical
release-named examples. The previous cycle re-baselined one and deliberately
declined the other, and this pass pinned neither.

This is a taste call about what the standard promises to keep current. Either
pin the family or record the exclusion in the currency suite's docstring —
**the current silence is the only real problem.** Relates to the
fabricate-a-sentinel note above: a convention survives partly because nobody
wrote down that it was a convention.

### Pattern note added this pass

**"Governed" still has no defined boundary, and it is now blocking work.**
R1-11-09 raised it; this pass hit it three more times — the CoT skip-reason
vocabulary, a new metrics JSONL token, and adapter-mirrored enums. Two
otherwise-mechanical fixes are parked *solely* because nobody can say whether
an operator-visible token outside the event model is governed vocabulary.

This is the highest-leverage entry in the log: adjudicating it unblocks several
others at once, and unlike the kernel questions it costs nothing to answer —
it is a scope definition, not a semantic change.

---

## Adjudication pass — 2026-07-27 (maintainer)

Four decisions taken with the maintainer in-session, per the protocol's
separate-pass rule. New interim status **DECIDED**: the maintainer has set
the direction; the entry reaches its terminal status (CHANGED / MINTED) when
the implementing wave lands.

1. **Governed-vocabulary boundary (R1-11-09, R1-11-16, both pattern notes) —
   governed = the event model only.** Schema enums, reason codes, policy
   vocabulary, and wire semantics are governed. Operator-visible tokens
   outside the event model — gateway JSONL record types, lint dimensions,
   diagnostic detail strings, adapter-declared vocabularies — are
   **outer-ring**: mirrors of governed enums must stay subsets, and adding an
   outer-ring token needs no governance gate. R1-11-09 → **CHANGED** (the
   `metrics_sink_gap` record type had already shipped in the disposition pass
   and is now pinned); R1-11-16 → **CHANGED** (the subset lint shipped:
   `tools/lint_adapter_vocabularies.py`). The two parked mechanical fixes
   landed the same day (R2-30 `NON_FINITE_VALUE` skip token — `dcabcc8`).
2. **Compact-mapping clause cluster (R1-11-02/03/18) — fail-closed clause
   approved; all three DECIDED.** The mapping accepts only the canonical JSON
   value model: any tag or construct that cannot expand back value-identically
   (28/29 included) is refused at decode, and decoders MUST enforce a declared
   expansion bound — the walk's memo makes the expanded node count linear-time
   computable — refusing beyond it with an explicit diagnostic. Implementation
   is its own governed wave in `spec/compact-binary-mapping.md`; the entries go
   CHANGED when it lands. **Landed the same day** (`40be64a`): the normative
   "Value Model, Tags, and Expansion Bound (Fail Closed)" section, enforced
   on both backends and spec-sync-pinned. All three entries are CHANGED.
3. **R1-11-15 `TIME_STATUS.state` — Class B enum approved; DECIDED.**
   Constrain to a declared vocabulary matching the sibling branches at the
   next cut, with fixtures and conformance evidence; goes MINTED when it lands.
   **Landed the same day** (`2a00ef2`): v1.1.0-only enum, bad-event fixture,
   red-first pins, v1.0 byte-identical and pinned so. MINTED.
4. **Round-3 register loss (cold re-read CR-03; a records decision, not a
   doctrine entry) — the loss is recorded as final.** No reconstruction
   round; the findings re-derive from the tree via scoped waves. Recorded in
   the register's Status block.

---

## Cycle H1 — 2026-07-27 (health fix wave)

Tensions surfaced by the wave's fix and attack agents. Same rule as always:
no governed artifact was modified to produce any of them.

| # | Tension | Gates | Status |
|---|---|---|---|
| H1-01 | ADAPTER_VERSION bump discipline is undefined | 5, 7 | OPEN |
| H1-02 | Negative TASK_ACK verdicts default to a restating reason_code | 3 | OPEN |
| H1-03 | Adapter-stricter-than-schema contradiction refusals | 1, 3 | OPEN |
| H1-04 | Vocabulary lint: mandated-gate wiring and schema breadth | 6, 7 | OPEN |
| H1-05 | CoT `how`/pedigree omission vs consumer expectations | 4 | OPEN |
| H1-06 | `_normalized_uses` member-shape tolerance is mirrored in filter_risk | 3 | OPEN |
| H1-07 | Gateway plain-`cbor` envelope ingress still interprets tags on cbor2-only installs | 4, 6 | **CHANGED** |
| H1-08 | Command-evidence refusals ride lineage codes; TASK_ACK cannot name them | 1, 3 | **MINTED 2026-08-09** |

### H1-01 — ADAPTER_VERSION bump discipline · OPEN

The mavlink template's behavior changed materially this wave (new refusals,
new emitted fields) with ADAPTER_VERSION left at 1.2.0. Precedent cuts both
ways: one prior commit bumped for behavior alignment, while three held-range
fix commits to the same file did not. Decide what a version bump MEANS for a
template adapter, then apply it one way.

### H1-02 — Restating reason_code on negative acks · OPEN

For a negative TASK_ACK verdict with no message-carried cause, the adapter
now writes the code that restates the verdict (REJECTED → TASK_REJECTED) —
the SAPIENT sibling's pairing, and a restatement adds no cause the message
did not carry. Logged because it WRITES a field the wire did not: the
alternative (refusing every causeless negative ack) suppresses exactly the
verdicts a commander most needs.

### H1-03 — Adapter-stricter-than-schema refusals · OPEN

The schema permits `metrics.reason_code` on any TASK_ACK state; the adapter
refuses a failure cause under a clean verdict (and keeps the UP twin on
LINK_STATUS) as self-contradictory. Honest in direction, but it is an
adapter inventing a constraint the kernel does not state — if the pattern
recurs, the constraint belongs in the schema (Class B) or nowhere.

### H1-04 — Lint gate wiring and schema breadth · OPEN

Two open knobs on the new vocabulary lint: whether it joins the mandated
kernel gate (a gate-semantics change — maintainer call), and that it holds
mirrors against BOTH published schemas while the mavlink template claims
v1.0 specifically (identical enums today; a future v1.1-only value forces
the question). Known-blind spots, banked as register candidates: rebindings
inside `if`/`try` blocks and tuple-target assignments.

### H1-05 — CoT `how` omission vs consumer expectations · OPEN

`how`, `geopointsrc`, and `altsrc` are now config-asserted and omitted when
unasserted — honest, but some TAK-ecosystem consumers may expect `how` on
every event. Validate against the real display tools at the field exercise;
if a consumer chokes, the answer is a deployment config assertion, never a
restored hardcoded default.

**Evidence, 2026-10-01 (schema text; no field result yet):** a downstream
implementation reported, and this repository confirmed by reading the same
files, two things. A public copy of the MITRE "CoT Base-Event Schema (PUBLIC
RELEASE)", the one vendored in the public `NERVsystems/cotlib` repository,
declares the attribute as `<xs:attribute name="how" use="required">`. TAK
Server's `cotevent.proto` says "All items are required unless otherwise
noted!" and that for a required item missing from the XML "during outbound
conversion to protobuf, the message will be rejected"; it does not mark
`how` optional. The standard profile's default output, which omits `how`, is
therefore not valid against that schema.

What a consumer does with the omission was then read from public source, the
same day, and differs by consumer. TAK Server's streaming conversion logs an
error and passes an empty `how` on (`StreamingProtoBufHelper.java`); its
federation conversion throws (`federation/ProtoBufHelper.java`). ATAK
replaces a missing `how` with `m-g-g` (`CotEvent.java`), which by the
schema's letters reads as machine, GPS-derived. Omission is therefore not
neutral: on ATAK the track carries a GPS-prefixed token that nobody
asserted. No live server or client was tested.

The schema defines the token a relay asserts, `r`, "relayed", as "imported
from another system (gateway)". It sits under "m - machine generated", and
the schema describes `how` as a hint about how the coordinates were
generated, for systems that fuse multiple inputs. `m-r` therefore also
asserts machine-generated coordinates, which the adapter cannot know: the
event model carries positions a person entered upstream.

**Further evidence, 2026-10-01 (source reads; no client was run):** an
independent read of ATAK's public source, made while a downstream hub's
token was being ruled on, reports that the client does not display `how`
and branches on it in three places only: the exact value `m-g`, a leading
`h-`, and `m-g-l`. By that read every other token, `m-r`, `m-c` and `m-s`
among them, leaves a marker movable and its affiliation editable, and
`m-g` changes what the operator can do with it. This repository re-read
only the substitution of `m-g-g` for a missing `how`; the rest is the
reader's report. The CoT base-event schema also has an event-level
simulation marker that the schema text states directly: "The opex
attribute value can begin with 's' to denote a simulation." That bears on
any later projection of a synthetic or replay label into CoT.

The entry stays OPEN, and the question for the maintainer is the default.
Three answers are available: keep omitting `how` and state plainly that the
output is not schema-valid CoT until a deployment asserts it (the adapter
README now says so); assert `m-r` when the config asserts nothing, at the
cost named above; or require the deployment to choose, a token or an
explicit omission, so that no default asserts anything, as the `cds`
profile already requires a token. The earlier disposition, a config
assertion and no hardcoded default, stands until the maintainer rules.

### H1-07 — Plain-`cbor` envelope ingress vs the fail-closed clause · **CHANGED 2026-07-27**

The new value-model clause is enforced at the COMPACT decode seam. The
gateway's plain-`cbor` (non-compact) envelope path falls back to bare
`cbor2.loads` on cbor2-only installs (`gateway/src/gateway.py:~1119`), so a
tagged/shared datagram on that envelope is still interpreted there, while
zmeta_cbor installs now refuse it — a refusal-vs-acceptance divergence one
envelope over from the one just closed. Candidate for the next scoped wave
together with VW-01 (the validators' naive-ts arm).

**CHANGED same day:** `_decode_cbor_envelope` is now the plain-`cbor`
ingress seam — zmeta_cbor when present, else cbor2 with a probed
`max_depth` knob, plus the same fail-closed value-model scan the compact
envelope runs, and a hard refusal when neither scanner is importable.
Both envelopes now refuse tags/sharing/non-finite/over-deep input
identically on both backends; refusals surface as counted SCHEMA_INVALID
diagnostics. Residual siblings banked as VW-15 (the `auto` and `compact`
branch call sites still reach bare `cbor2.loads` pre-decode on
cbor2-only installs; resource-knob parity; the scanner-absent install
combination).

### H1-08 — Command-evidence refusals ride lineage codes · **MINTED 2026-08-09**

The command-evidence check (2026-07-27, maintainer-directed) reuses
LINEAGE_MISMATCH / LINEAGE_PARENT_UNRESOLVED for its two new refusal
conditions rather than minting COMMAND_EVIDENCE_* codes — correct under
gate 1 and the R1-11-01 reuse doctrine, but the same watch applies: if an
operator cannot filter "evidence prohibited for command basis" apart from
generic lineage mismatches in practice, the code wants minting as Class B.
Related seams, same entry: the TASK_ACK reason vocabulary is deliberately
task-limited so evidence refusals ride the documented
force_schema_violation SCHEMA_VIOLATION shape; and risk_dimension reuses
'lineage' pending the R1-11-10 dimension-boundary question. Adjudicate
together with R1-11-01/-10 when the pattern is visible — the multi-UxS
event is the natural evidence window.

**MINTED 2026-08-09, with the R1-11-01 batch.** The two riding conditions
carry their own codes now: `COMMAND_EVIDENCE_UNRESOLVED` for a citation
the gateway cannot resolve, `COMMAND_EVIDENCE_PROHIBITED` for evidence
whose adjudicated use limits prohibit command basis, each with the v1.0
wire fallback and `diagnostic_code` detail recorded in the R1-11-01
closure. Deliberately untouched, so the residue stays legible: evidence
refusals keep riding the documented force_schema_violation
SCHEMA_VIOLATION shape (extending the TASK_ACK vocabulary was outside
the adjudicated batch), and the `risk_dimension: lineage` reuse stays
pending R1-11-10, which this batch does not decide.

### H1-06 — Member-shape tolerance mirrored across two surfaces · OPEN

`_normalized_uses` (sapient egress) deliberately mirrors
`tools/filter_risk.py` `_list_values`, and both coerce garbage members into
never-matching tokens — a member-level tuple/bytes prohibition fails open
(verifier MODERATE, deferred). A fix must move BOTH surfaces together, or
egress and operator tooling adjudicate the same labels differently.


---

## Cycle P2 — 2026-07-27 (downstream consumer report)

Seeded by a fielded consumer's pin-advance review rather than by an internal
audit. Findings in this exchange are numbered `P2-NN`, so doctrine entries take
the `P2-DN` form to keep the two namespaces apart.

| # | Tension | Gates in play | Status |
|---|---|---|---|
| P2-D1 | A verification that cannot fail is recorded as verification | 3, 5, 7 | **CHANGED** |

### P2-D1 — A verification that cannot fail is recorded as verification · **CHANGED 2026-07-27**

**The tension is not that vacuous pins happen. It is that discipline 5 already
forbids them and they kept happening — seven times, across three surfaces,
while the rule was in force and being cited.** A doctrine that is stated,
believed, quoted in commit messages, and still violated at this rate is not a
discipline problem. It is a rule with no mechanism, and that is a governance
defect rather than an execution one.

**The recorded instances.** All are in-repo findings, not recollection:

| # | Instance | Mechanism of vacuity | Where |
|---|---|---|---|
| 1 | A-02 pin: `_assert_clean` satisfied by an empty event list; 7 of 13 parametrized cases pass with the fix reverted | **Post-condition satisfiable by nothing** | `r1_11_fix_pass_findings.md` R1-04 (MAJOR) |
| 2 | `test_risk_mode_lint_survives_a_mangled_block` asserts only "did not raise"; 5 of 15 subtests exercise no touched path | **Asserts non-crash, not the post-condition** | `r1_11_fix_pass_findings.md` R2-18 (introduced by remediation) |
| 3 | First A-14 unhashable-guard pin: `assertFalse(ok)` passes on the reverted tree | **A different gate refuses first** | `r1_11_full_stack_audit.md:1771` |
| 4 | Arm 3 of the *replacement* trigger-polarity pin, same shape | **A different gate refuses first** | Cold re-read CR-16 (MODERATE) |
| 5 | NaN-confidence pin blind by construction — all 15 tests call `process_message` without `timing_state`, skipping the block entirely | **Named path unreachable from the test** | `r1_11_fix_pass_findings.md:172,528` |
| 6 | Adapter harness passes a fixture with rich expectations **all unevaluated** when the adapter returns `[]` | **Shipped tooling; defeats the harness README's own "rather than pass vacuously" promise** | `r1_11_full_stack_audit.md` R11-08 |
| 7 | Live red-first probe run by hand: a `str.replace` whose anchor did not match, so it mutated nothing and "proved" the guard fired | **Mutation never applied** | This session, 2026-07-27 |

Adjacent, same family, worth naming because it shows the class is not
test-specific: jsonschema `minimum`/`maximum` are **no-ops against NaN**
(R11-04), so a schema constraint that reads as a bound enforces nothing on the
one value it most needs to; and an audit finding's own evidence was once a
`git diff` over a **gitignored** directory, which is empty by construction and
therefore proves whatever the author hoped (`r1_11_full_stack_audit.md:1298`).
Instance 4 is the sharpest single fact: it is a vacuous pin **inside the fix
for a vacuous pin**, found only by a later fresh-eyes pass.

**Why the existing rule did not hold.** Discipline 5 says *"proven by
revert-simulation with a specific assertion — watch it fail on the reverted
tree."* Read closely, that is an instruction to perform a **session act** and
then attest to it. Three properties follow, and all three are the failure:

- **Ephemeral.** The reverted tree exists for seconds in one author's working
  copy. Nothing re-runs it. A pin that was genuinely non-vacuous in March can
  become vacuous in July — a new gate lands upstream of it and starts refusing
  first — and no signal fires, because the proof was never a thing that runs.
- **Author-attested.** The evidence a reader inherits is prose in a commit
  message. Discipline 6 (*author is not grader*) is enforced for closure
  probes and not for pin quality, which is the same claim class.
- **Unverified at the mutation step.** Nothing checked that the revert or the
  doctoring actually changed anything — instance 7 exactly.

This is a **gate 5 problem** and naming it that way is what makes it
tractable: *structure is authoritative, free-text is a human projection.* The
repo already applies that to event data and refuses to let load-bearing
meaning live only in `remarks`. A pin's non-vacuity is load-bearing meaning,
and it has been living only in remarks.

**Rejected on measurement, recorded so it is not re-proposed.** A static lint
for "test functions containing no assertion" looks attractive and is not
viable: measured across the suite it flags **39 of 1310** functions, and
spot-checking shows the overwhelming majority delegate to asserting helpers
(`self.check_container(...)` in `test_policy_shape_fail_closed.py` is the
representative shape). At that signal-to-noise it would be ignored within a
cycle, and an ignored lint is worse than none because it launders coverage.
Full mutation testing over 1310 tests was not pursued for the gate 7 reason:
the cost is real, the noise is high, and the failure has a cheaper structural
fix.

**What changed.** `docs/zmeta_audit_playbook.md` discipline 5 now requires the
demonstration to be **an artifact in the repo rather than an act in a
session** — a paired check that constructs the bad state and asserts the guard
reports it, living beside the guard and re-running in CI. That converts an
author-attested past-tense claim into a present-tense structural one, which is
the only form that survives the guard's surroundings changing underneath it.

The supporting primitive is `gateway/tests/vacuity.py`: `mutate()` refuses a
substitution that changes nothing, so instance 7's shape raises instead of
passing quietly. It is deliberately small — one hole, closed mechanically —
and it is itself pinned in both directions, because a helper that exists to
refuse meaningless proofs is the bottom of the stack with no outer guard.

**Deliberately NOT changed, and the honest limit of this.** Nothing here
detects mechanisms 1–5 automatically. A paired demonstration is still written
by the same author who wrote the guard, so instance 4 — a vacuous pin inside
the fix for a vacuous pin — would still be possible; what changes is that the
bad state is now *executable and permanent*, so a later reader or fresh-eyes
pass can interrogate it instead of re-deriving it. The remaining exposure is
the same one the cold re-read named: **~7.8k lines of pre-existing test mass
with under 15% deep-read coverage**, written before any of this applied. Those
pins are not retro-fitted and should not be assumed non-vacuous. That is a
scoped wave, not a sweep, and it is the natural next use of the pin-quality
lens.

**Occurrence count: 7 (threshold is 3).** Reaching a terminal status was
overdue by four instances, which is itself the argument for the change rather
than another cycle of watching.

---

## Cycle A1 — 2026-07-28 (first cooperative-broadcast adapter)

Raised by building the ADS-B ingress adapter against real `dump1090` shapes,
ahead of a live RTL-SDR test. All three are cases where **a real thing cannot
be said in the current alphabet**, so an adapter author's only options are to
fabricate or to discard. None is an ADS-B quirk; each has at least one other
instance, which is what keeps a fix from being an accommodation for one source.

| # | Tension | Gates in play | Status |
|---|---|---|---|
| A1-01 | RF minimum features assume a calibrated receiver | 1, 3 | OPEN — experimental discriminator shipped 2026-08-09 |
| A1-02 | All-or-nothing geo discards good 2-D positions | 1, 2, 3 | **CLOSED 2026-08-03** — shipped end to end: schema, token, coherence arms, contract 21.1/21.8, registry, both adapters, projector |
| A1-03 | Translation provenance is unsayable for an original observation | 3, 5 | OPEN |

### A1-01 — `power_dbm` assumes a calibrated receiver · OPEN

Semantics-contract 7.4 makes `power_dbm` a **required** RF minimum feature.
`dump1090` reports `rssi` in **dBFS** — relative to the receiver's full scale,
dependent on antenna and gain chain, not convertible to absolute dBm without a
calibration the message never carries. So an RF-modality ADS-B observation must
either fabricate the field or refuse every event.

**Second instance, already shipped:** `adapters/ingress/kraken/kraken_to_zmeta.py:160`
writes `"power_dbm": rssi_db`, where its own input documentation
(`:8`, `:93`) calls field 3 "RSSI dB" — an uncalibrated relative value from the
KrakenSDR DoA chain. This is **not** adapter carelessness: the spec leaves no
third option. The gap manifests as a defect in every adapter that meets it.

Maintainer's field observation, recorded because it bounds the severity: the
kraken path translates, fuses and maps correctly in TAK today. Within one
deployment everyone knows the source and treats the number consistently. The
cost appears only when a second sensor's power meets it in the same consumer,
where `-40` from a calibrated receiver and `-40` from kraken are not the same
physical quantity — i.e. it works right up until interoperability happens,
which is the one scenario ZMeta exists for.

**Recommendation:** not a new subtype. `RF_ADSB`/`RF_KRAKEN` per sensor family
is a dictionary, and gate 1 forbids it. The alphabet-shaped fix is a
**declaration of reference** — power says whether it is absolute dBm,
full-scale dBFS, or relative dB — exactly as `bearing.frame` declares
`TRUE_NORTH` and `quality.calibration_state` declares `UNCALIBRATED`. One
optional discriminator covers every SDR ever made. **Constrain the meaning,
not the source.**

The ADS-B adapter ships on v1.0 using `NETWORK` modality to avoid the
fabrication. That is a WORKAROUND, not a design — ADS-B is RF — and it is
recorded as such in the adapter README.

**DECIDED 2026-08-09, maintainer adjudication: the experimental split runs.**
The discriminator this entry recommends is minted on the v1.1.0
experimental branch as `features.power_reference` (`DBM_ABSOLUTE` / `DBFS`
/ `DB_RELATIVE`; registry entry POWER_REFERENCE, experimental), and the
ADS-B adapter emits either form by flag (`rf_power_reference`) under
conditional 1.1.0 stamping, exactly the mechanism the experiment section
below proposed and A1-02 has since proven end to end. Two things stay on
the record. First, the independence caveat from the A1-02 erratum applies
here in full: the experiment section's claim that this entry "already
clears" the promotion bar cites kraken and ADS-B, which share one
codebase, author and organization, so the bar is NOT met under the
registry's independence definition; the discriminator enters as an
experiment gathering consumer evidence, not as a promotion. Second, the
entry stays OPEN: the tension is the formal vocabulary's calibrated-power
assumption, and it closes when field evidence answers the checklist A1-01
question in either direction — promotion on real consumer need, or the
registry's served-in-place disposition if nobody compares power across
sensors. The fielded kraken adapter is deliberately unchanged either way. One
further tension, logged rather than smoothed: the registry's Promotion
Evidence Requirements make independent demonstrated need a necessary
condition for experimental standing, and this entry enters experimental
with that condition unmet, by explicit maintainer adjudication. The
clause was written for promotion from reserved or proposed and did not
anticipate direct-to-experimental creation; whether it should govern
that path too belongs to the registry's next revision, and this
sentence is the record that the pressure existed.

### A1-02 — All-or-nothing geo discards good 2-D positions · CLOSED 2026-08-03

**Shipped end to end in the v1.1.20 waves, and the measured consequence
that opened this entry now measures the other way:** the same schema-valid
AIS observation that projected to zero tracks projects to a
two-dimensional FUSION_EVENT and STATE_EVENT pair, geo_status
VERTICAL_UNAVAILABLE, never a vertical the message never gave. The full
surface: schema/zmeta-event-1.1.0.schema.json ($defs/geo dimensionality
plus three coherence arms), contract sections 21.1 and 21.8, registry
entry GEO_DIMENSIONALITY (adopted, risk_relevant), AIS and
barometric-only ADS-B emitting the form under conditional 1.1.0 stamping,
and the track projector accepting it. The locked v1.0 lane keeps the
demotion this entry documented, which is now the adoption-path story, not
a wall. Original entry as written:

`payload.geo` requires `alt_m` (contract 6.8). A large share of ADS-B targets
report only `alt_baro`, a pressure altitude referenced to 1013.25 hPa, which is
not a height above the ellipsoid and is not convertible without local QNH. The
horizontal fix is good; the standard cannot carry it.

**The sharper instance is AIS:** a vessel has no meaningful altitude *ever*, so
ZMeta cannot canonically carry an AIS position at all. Ground radar and most DF
systems are likewise 2-D. This is a whole class of sensors, not an edge case.

**Recommendation:** again a declaration rather than a subtype — geo declares
its **dimensionality**, the way `geo_status` already declares availability.

**Whether it matters is a field question.** It is entirely possible no consumer
misses the dropped positions, and that is cheaper to discover than to argue.

**Note added 2026-10-02 (the original entry above is left as written):**
"Ground radar ... likewise 2-D" does not hold for every ground radar. A 3D
air-surveillance radar measures elevation. The dimensionality decision this
entry led to is unaffected; the sentence generalises further than the
evidence it had.

**SECOND INDEPENDENT IMPLEMENTATION LANDED 2026-07-31, and it clears the
promotion bar.** `adapters/ingress/ais/` is the AIS instance this entry
predicted. It is not a variation on the ADS-B case, it is the total form: for
ADS-B, barometric-only targets are a subset; for AIS it is every vessel, every
message, always, because a surface vessel has no height above the ellipsoid and
the message has no field for one. Substituting sea level would be wrong by up to
the geoid separation, roughly 100 m, and would assert a measurement nobody made.

**The consequence is measured, not argued.** A schema-valid AIS observation
whose identity resolves cleanly (`mmsi-366123456`) and whose position is exact
as broadcast projects to **zero tracks** through `adapters/projector/track`,
because a track requires canonical geo. The identity works, the position is
right there, the event validates, and nothing reaches a COP. Pinned in
`adapters/ingress/ais/test_ais_ingress.py::TestTrackProjectionConsequence`.

Two implementations now, in this repository, on different sensor classes,
reaching the same wall from opposite directions: ADS-B refuses to substitute an
altitude it cannot convert, AIS has no altitude to convert. The bar this entry
was waiting on is met.

**A third facet, surfaced while writing the second implementation.** When
canonical geo is omitted, the only available status token misdescribes the
result. The contract's `geo_status` vocabulary is `AVAILABLE`, `UNAVAILABLE`,
`ESTIMATED`, `STALE`, `CONFIGURED` (section 21.1), and both adapters set
`UNAVAILABLE` for a position that is known, exact and sitting in the native
features. Read as the status of the canonical geo object it is correct; read as
a statement about our knowledge of position it is false, and a consumer
filtering on `geo_status == UNAVAILABLE` would discard vessels it could have
plotted. The adapters were deliberately kept consistent with each other rather
than diverging, so this needs either a vocabulary token or a contract sentence
saying which reading is normative. It is the cheapest of the three fixes and
independent of the dimensionality question.

**DECIDED 2026-08-02, maintainer adjudication.** The disposition this entry
recommended: canonical geo gains a declared-dimensionality form, plus a
`geo_status` vocabulary token for "horizontally known, vertically absent",
one mechanism for AIS, barometric-only ADS-B, and every future 2-D source.
Per-source carve-outs were considered and rejected as dialect. Two paths
were examined and declined on the record: reusing `geo2d` on state payloads
(two position homes on one payload makes every consumer branch forever) and
rehoming AIS as SYSTEM_EVENT (SystemPayload carries no geo member, and the
system channel is trusted internal telemetry, the wrong authority lane for a
spoofable broadcast). The urgency input was the readiness audit's finding
that maritime tracks cannot reach a COP through the reference pipeline at
all. Lands in the v1.1.20 governed wave, which is already
behaviour-changing under X1-01. Lineage was confirmed a non-issue: the
single-member FUSION path is legal and instant; the wall was geometry only.

**Record correction 2026-08-09 (post-cut erratum).** The promotion-bar
citation above ("SECOND INDEPENDENT IMPLEMENTATION LANDED ... it clears the
promotion bar") does not meet the independence definition in
`spec/extension-registry.md` (Promotion Evidence Requirements, item 1: two
implementations "not derived from the same codebase, vendor, or
organization"). The ADS-B and AIS adapters share one codebase, one author
and one organization; they are two instances of the need, not two
independent implementations. The private planning record that flagged this
asked for the correction before the cut; the cut happened with the citation
intact, so the correction lands here, dated. The decision itself is not
disturbed: the promotion rests on the 2026-08-02 maintainer adjudication
and the readiness audit's finding that maritime tracks could not reach a
COP through the reference pipeline at all, which is the evidence this
record should have led with. The same caveat applies to the experiment
section's claim below that A1-01 "already clears" the bar with kraken and
ADS-B: those are likewise same-origin, and the A1-01 entry now carries the
caveat where its disposition is recorded.

### A1-03 — Translation provenance is unsayable for an original observation · OPEN

`lineage` requires `based_on` with `minItems: 1`, and `transform` lives inside
it. An original observation has no ZMeta parent, so an adapter cannot record
*"this was translated from dump1090 aircraft.json@1.0"* canonically — precisely
where adapters live. Expressible as a native feature, so this is a minor gap
rather than a headline, but it is the same shape as the two above.

### The proposed experiment (maintainer, 2026-07-28)

Use the **canonical / experimental schema split** as it was designed to be
used: leave v1.0 locked, add the candidate discriminators to the v1.1.0
experimental branch and the extension registry, and have the ADS-B adapter emit
either by flag. The same capture, two encodings, decided by what downstream
consumers actually want rather than by argument.

The promotion bar is 2+ independent implementations. **A1-01 already clears it**
(kraken and ADS-B, both in-repo). **A1-02 has one**; AIS on the same RTL-SDR
dongle is the natural second — no extra hardware, genuinely independent sensor
family, and the strongest possible case since altitude is meaningless rather
than merely missing.

**Overtaken 2026-07-31.** The experiment ran: the AIS adapter landed as exactly
this second implementation (`adapters/ingress/ais/`), and the A1-02 entry above
records the promotion bar as met. The paragraph stays as written because it is
the experiment that was proposed. The pre-push cold read flagged the
contradiction between this paragraph and the entry above; this note closes it.

---

## Cycle X1 — 2026-07-28 (cross-repo exchange with the fielded consumer)

Raised while checking whether the Praesens deployment's CoT egress had
inherited this cycle's hardening. It had not, because it never had the defects;
but their note on JSON Schema `format` semantics pointed at our own kernel.
Confirmed independently on both stacks before being written down.

| # | Tension | Gates in play | Status |
|---|---|---|---|
| X1-01 | The kernel does not constrain `event.ts` beyond a trailing `Z` | 3, 5, 6 | **CLOSED 2026-08-03** — v1.1.0 structural shape + gateway plausibility window; locked v1.0 untouched by the lock doctrine |
| X1-02 | A weaker check keeps standing in for a stronger one that exists | 5, 7 | **TERMINAL 2026-08-03 — inventory ran, result recorded on the entry** |
| X1-03 | The retirement rule reads silence as death, which inverts for constitutional rules | 7 | OPEN |

### X1-01 — The kernel does not constrain `event.ts` · CLOSED 2026-08-03

**Closed at both layers the contract allows, and deliberately not at the
one it does not.** The v1.1.0 utcDateTime pattern now enforces structural
calendar shape (the year-0001 and month-88 corruption classes die; a
schema is a shape gate, so February 30 passes and the description says
so), and the gateway carries a config-gated, warn-only plausibility window
(ts_plausibility_horizon_ms, EVENT_TS_IMPLAUSIBLE) per section 5.7's
assignment of cross-event plausibility to the policy and runtime layer.
The locked v1.0 utcDateTime is untouched: after the lock-baseline
adjudication, narrowing it was never on the table, and its hash anchor
would have gone red. The original deferral note below predates that
adjudication; v1.1.20 is behaviour-changing on the v1.1 lane only.
Original entry as written:

`utcDateTime` is `{"type":"string","format":"date-time","pattern":"Z$"}`. Under
JSON Schema 2020-12 `format` is **annotation-only**, so `pattern` is the entire
constraint and it requires only a trailing `Z`.

**Reproduction (with a control, which is the load-bearing part).** Mutate only
the STATE event's `event.ts` in `examples/zmeta-examples-1.0.jsonl`, then run
`python tools/validate.py --file <copy> --profile H --strict`:

| `event.ts` | result |
|---|---|
| unmutated control | exit 0, 4/4 passed, no diagnostics |
| `2025-02-29T00:00:00Z` (non-leap Feb 29) | exit 0, accepted |
| `2026-02-30T00:00:00Z` | exit 0, accepted |
| `2026-13-01T00:00:00Z` | exit 0, accepted |
| `garbageZ` | exit 0, accepted |
| `Z` | exit 0, accepted |

A single letter `Z` is a valid operational timestamp to this kernel. Confirmed
independently by the consumer against their pinned v1.1.18 submodule.

**The documented mitigation is vacuous.** `adapters/egress/cot/README.md` and
`adapters/egress/jreap/README.md` both attribute the looseness to the absence of
"an installed `FormatChecker`", which implies installing one closes it. It does
not: `jsonschema.FormatChecker()` does not register `date-time` unless the
optional `rfc3339-validator` package is present, that package is declared in no
requirements file here, and an unregistered format silently conforms
(`fc.conforms("garbageZ","date-time")` is `True`). Member of the P2-D1 class.

**Why it is a gate-5 tension, not merely a gap.** Contract §6 requires UTC
RFC3339. The requirement therefore lives in prose while the structure permits
anything ending in `Z` — load-bearing meaning in free-text, which is the
inversion gate 5 exists to prevent. The egress adapters do refuse (verified: the
CoT adapter returns `None` for `2026-02-30T00:00:00Z`), so projections are
protected. What is unprotected is any consumer that validates an event, is told
it is valid, and then reads `ts` for freshness, staleness, ordering, or TTL.

**Options, outer rings first.** (1) Add `rfc3339-validator` and enable format
checking in the reference validators — non-governed, but behaviour-changing:
events that pass today would newly fail, so it needs a conformance-impact pass
and must ride a release deliberately. (2) Tighten the `utcDateTime` pattern to a
real RFC3339 regex — governed schema change. (3) A policy-layer semantic check —
governed policy change. (4) Decide the current split is correct and say so in
the contract: the kernel accepts, the egress refuses. Cheapest, and it makes the
prose match the structure.

**Not fixed, deliberately.** Discipline 10: no observed failure. The consumer's
production readback shows zero external producers, so no bad `ts` has ever been
emitted at either end. Sequencing recorded: tag v1.1.19 as-is, which stays a
clean additive cut; handle this in v1.1.20, which is then behaviour-changing
rather than additive — a distinction the consumer's pin-advance review keys on.

### X1-02 — A weaker check keeps standing in for a stronger one · TERMINAL 2026-08-03, the inventory ran and this is its result

**The one-time gate inventory the 2026-08-02 adjudication ordered was
executed in full: 21 cited gates enumerated, the stronger sibling of each
named, and every safe, local, never-run stronger form actually run.** The
enumeration and per-row results live in the v1.1.20 push records; the
outcome in one paragraph: five real defects, two severe, three lesser.
Severe: every published SHA256SUMS carried wrong text-asset checksums back
to v1.1.0 (signer fixed, errata published, sixteen entries across fifteen
tags); and the v1.0 schema's subtype enforcement had drifted from its
baseline, which forced the lock-baseline adjudication recorded as L1-01
below and ended with the lock anchored by hash in
gateway/tests/test_v1_lock_baseline.py. Lesser, queued with owners: the MVP
bundles carry no hash-pinning of bundle-unique content, gateway --self-test
runs the weak base pack and is the only in-bundle check, and the CoT
round-trip laundering the inventory re-demonstrated was fixed in wave 1.
Also run clean: all 20 conformance-class claims re-executed with matching
counts, and the bundles byte-verified against all 84 manifest-pinned
artifacts. **The entry closes with a result, not a shrug: eight instances
taught that the class does not spare fresh, named, guarded-against checks,
and the inventory converted "know what each green means" from an aspiration
into an executed, recorded pass. No standing apparatus was minted, per the
adjudication; recurrence lands on a fresh entry citing this one.**

**Closeout note, 2026-07-30.** The lifecycle rule below says a tension must
reach a terminal status on its third recurrence. This entry is at five instances
across two repositories and is still OPEN, held there by a detection question
its own text calls answerable in an afternoon, which has now gone two days
unstarted. The rule fired and was overridden by judgement. That is recorded
rather than quietly repeated, because a threshold that is passed without comment
is not a threshold.

The honest reading: this entry is not waiting for more evidence, it is waiting
for an afternoon. Two dispositions are available and a third is not. Either the
detection question gets answered, at which point the entry goes terminal with a
result, or it goes terminal without one as HELD-FIRM with the question recorded
as declined. Carrying it open through another cycle should stop being an option.
**Maintainer's call.**

**SIXTH INSTANCE, 2026-07-31, and it is the sharpest available.**
`gateway/tests/test_changelog_keeps_up.py` was written at the previous closeout
to close the records-lag watch-item with a mechanism. It asserted `[Unreleased]`
was non-empty. One day later a session shipped an adapter, corrected a doctrine
entry and renamed a cycle, none of it reached the CHANGELOG, and the check
**passed**, because the previous day's entries were still sitting there.

Not vacuity: it carried a mutation test, the mutation test was honest, and it
would have caught the empty case it was written for. It is exactly this entry's
class — a cheaper sibling of the right check ("is the section non-empty" for "is
the current work described"), passing, and the passing is what stopped anyone
asking. **Written by the author of this entry, one day after writing it.**

That is the strongest evidence available that this class is not an attention
problem. It was fresh, it was named, it was the thing being guarded against, and
it still happened. Strengthened red-first the same session: the newest dated
`[Unreleased]` entry must now be at least as recent as the worklog's
last-updated date, demonstrated failing on the real stale state before the fix.

**Terminal-call input from the 2026-07-31 pre-push cold read, which attacked
the strengthened check by mutation.** Verdict: the strengthening is materially
stronger than what it replaced and it is still a cheaper sibling of the intent,
because it compares hand-maintained dates where the intent is about prose. The
demonstrated residue: it is blind when both record surfaces lag together, which
is the natural way the guarded defect occurs; a dated line with no content
satisfies it; a one-token date bump on yesterday's entry recreates the exact
state it was written against and passes; a future-dated typo satisfies it
permanently; and it skips for the remainder of any release day. The same read
also found the strengthening's red demonstration lived only in a commit
message, the session-act proof the playbook forbids, closed the same day with
an in-tree mutation canary and the residue written into the check's own
docstring as known limits. Deliberately not counted as a seventh instance: it
is the sixth instance's check, examined harder, not a new substitution. What it
adds to the terminal call is evidence that even the corrected form of a check
in this class reverts toward the cheaper sibling, which strengthens the case
for answering the detection question rather than closing HELD-FIRM.

**TERMINAL CALL MADE 2026-08-02, maintainer adjudication: the detection
question gets answered once, inside the v1.1.20 push's validation phase.**
The shape: enumerate every gate the battery, CI and closeouts cite; name the
stronger check each one stands in for; run the stronger forms once; fix what
that finds; close this entry with the result. Deliberately NOT a standing
inventory artifact with a currency check, because that mints permanent
apparatus in exactly the way the v1.1.19 after-action warned against, and
the inventory itself would become one more surface that can rot. The entry
goes terminal when the inventory's result is recorded here. Two further
adjacent instances from the same day the call was made, both the author's
own and both caught by existing guards, are recorded in the after-action
log rather than counted, per the SIM1-02 precedent on count inflation.

**Not counted as an instance: SIM1-02**, the `drops` counter read as a loss
counter. The shapes are adjacent and not the same. X1-02 is a *check* being
substituted by a cheaper sibling that shares its name or neighbourhood. SIM1-02 is
a correctly scoped *counter* being read as though its scope were wider, with no
substitution involved. Counting it here would inflate the number that drives the
lifecycle decision above, which is the one place an inflated count does real
damage. Recorded as its own entry with the relationship stated.

Three instances in a single day, all in this session, each one a case where the
stronger check already existed and something cheaper was being run in its place:

1. `validate_release_package.py --templates-only` ran in the battery, the kernel
   gate and CI, while `--package-dir` — the mode that compares the package's
   recorded hashes against the live manifest — was never run for the cut. A
   stale package acquired a pinned checksum.
2. Release-artifact completeness lived as manual checkboxes in
   `RELEASE_CHECKLIST.md` rather than as a check. The cut sat with only its
   release notes through a validating manifest, a validating package, a green
   battery and green CI.
3. `pattern: "Z$"` stands in for `format: date-time`, which is annotation-only
   under 2020-12 (X1-01 above).

**Two of the three were invisible to every automated gate**, because the gate
was running the weaker mode. The pattern is not "we lack checks" — it is that a
cheaper sibling of the right check is easy to wire up and indistinguishable from
it in a green summary.

Instances 1 and 2 are closed by checks in this cycle. Instance 3 is escalated,
because closing it changes what validates.

**Sharpened by the fielded consumer, 2026-07-28, and the sharpening is the
useful part.** Their §9.1 says an assertion gets treated as evidence. This says
something narrower and more actionable:

> **A check that exists gets substituted by a cheaper one that shares its name
> or its neighbourhood, and the substitution survives precisely because the
> cheaper check passes.**

Two further instances from their estate, taking the count to five across two
repositories: `check_links --offline` validating a single link across the whole
documentation estate while being cited as closeout evidence, and mutation
testing standing in for reading assertions against intent.

**The detection question it implies**, which is answerable in an afternoon and
is the reason to keep this open rather than close it:

> **For each gate we cite, what is the stronger check it is standing in for,
> and when did we last run that one?**

Note the shape of the failure mode: in all five instances the cheaper check was
*green*, and its greenness is what prevented anyone from asking. That is why
this is not simply "run more checks" — it is "know what each green means".

**Deliberately NOT minted as a playbook discipline.** Three instances in one day
is one session's evidence, not recurrence across cycles, and the v1.1.19
after-action already records that the apparatus is large relative to the thing
it governs. A rule proposed on the day its evidence appears is exactly the kind
that should have to earn its place. Logged so that a later instance finds a
record waiting rather than starting the count over — which it now has, twice,
from a second repository.

### X1-03 — The retirement rule reads silence as death · OPEN

The Lifecycle section below says a rule that has **never fired** after several
cycles is a "retirement candidate… documentation pretending to be a guardrail."
The fielded consumer's audit playbook (§9.3) argues that this inverts for one
class of rule, and the argument holds here:

> An after-action log can only measure **procedural** rules. A **constitutional**
> rule — layer discipline, authority boundaries, adapter obligations — succeeds
> by making violations not happen, so it can never generate a "this caught
> something" row. Reading its silence as death is reading the instrument
> backwards.

They flagged it at this repository specifically: **a spec repo is mostly
constitutional rules, and a naive earn-your-place pass would gut exactly the
wrong half.** The live instance is already on the board — the playbook's Status
scoring carries "the one-third introduction cap has NEVER fired" as a
watch-item, and the cap is plausibly working by deterrence rather than sitting
inert. There is no way to tell those apart from firing counts alone.

Not resolved here. The likely shape of a fix is to classify each rule as
procedural or constitutional *before* scoring it, and to score only the
procedural ones on firing count — but that adds a step to the governance
apparatus in order to protect the governance apparatus, which is its own tension
with gate 7. Recorded for the maintainer, since amending the lifecycle rules is
a change to how every other rule is judged.

### The observation that found it, and a candidate rule

This was already recorded **three times** in this repo — both adapter READMEs
and `docs/r1_11_full_stack_audit.md` — each time as the reason that one
component defends itself. Three independent local defences, three write-ups,
and never once a kernel question.

> **A fact known only where it is worked around is not a decision anybody has
> taken.**

The consumer generalised it better than the original, and against their own
earlier heuristic (which counted duplicated *facts*):

> **When the same workaround appears in more than one component, the thing being
> worked around is an undecided question, not a local quirk.**

Two instances so far, from opposite directions: one gap defended in three places
here, one fact maintained in six places there. Both are duplication substituting
for a decision, and in both cases the duplication is what hid the need for one.

**Recorded as a candidate, deliberately NOT minted as a playbook discipline.**
The v1.1.19 after-action already flags that the apparatus grew by three doctrine
entries, a discipline, a standing artifact and two checks in one cycle, and that
gate 7 binds the guiding documents as much as the kernel. "Log freely, change
rarely" applies here: let it earn promotion by recurrence rather than by seeming
good on the day it was written.

---

## Cycle L1 — 2026-08-03 (the v1.1.20 push, lock forensics)

| # | Tension | Gates in play | Status |
|---|---|---|---|
| L1-01 | A lock without a dated birth certificate invites baseline confusion in both directions | 3, 6, 7 | **CLOSED** — provenance note + dual hash anchors shipped with the adjudication |

### L1-01 — The lock needed a birth certificate · CLOSED 2026-08-03

Two adjudications in two days went opposite directions on the same
question because the lock's baseline was undated. The 2026-04-26 stamp
declared the contract locked while it still said any non-empty subtype; the
2026-05-07 lockdown audit rewrote it into the enforceable form with the
closed namespace and built the verification apparatus in the same commit;
and nothing anywhere recorded which of those moments WAS the lock. The
first adjudication (2026-08-02) read the April tag as the baseline and
restored free-form subtypes; the contract scout then surfaced section 7.3,
forensics dated both candidates, and the second adjudication (2026-08-03)
settled it: the lockdown audit is the lock, because it is the baseline
every subsequent verification descends from and the one that predates all
fielded adoption.

Both adjudications were made honestly on the evidence in front of them;
the defect was that the evidence had to be excavated at all. The closure is
structural, not procedural: the contract now opens with a lock provenance
note naming its own hardening date and the audit document that performed
it, and gateway/tests/test_v1_lock_baseline.py anchors both the contract
text and the v1.0 schema by content hash, so every future edit to either
surface arrives with an adjudication or arrives red. The class this closes
is not subtype vocabulary; it is any future argument about what the lock
meant, which is now answerable by reading one paragraph instead of running
two days of forensics.

## Cycle SIM1 — 2026-07-30 (internal simulation reps)

**Named SIM1, not S1, and the reason is worth one line.** This cycle was first
written as `S1-01`..`S1-05` on 2026-07-30. That collides with the historical
`S1-01A`..`S1-19` work-item series from the original build phase, which is
referenced throughout the handoff's Key Docs table and the worklog, and which
includes a completed item literally called S1-05
(`docs/s1_05_encoding_negative_validation_plan.md`). A doctrine log whose whole
value is that entries are citable cannot have two meanings for one identifier.
Renamed on 2026-07-31, one day old and before any external citation. The
historical series was not touched: it is a dated process record, and the rename
was verified to leave every lettered reference unchanged.

Raised while running the shipped deployment path rather than reading it: two
gateway nodes, the containers, the ADS-B adapter on a synthetic snapshot, the
command-evidence loop, and a throughput sweep. The operating rule for the cycle
was that a real break gets fixed and an assumption of behaviour gets recorded
with the live validation that would settle it. Three of the four entries below
are the second kind. The breaks found in the same session were fixed and are
recorded in `docs/zmeta_live_test_checklist.md` rather than here, because they
were defects with a known fix and not tensions between gates.

| # | Tension | Gates in play | Status |
|---|---|---|---|
| SIM1-01 | `confidence` reaches CoT only as free text, with no structured element | 4, 5 | **HELD-FIRM 2026-11-10** |
| SIM1-02 | A counter that can only see what arrived is read as a loss counter | 3 | OPEN (observation) |
| SIM1-03 | The rehearsal corpus exercises a path the real input does not | 5, 7 | OPEN (observation) |
| SIM1-04 | Operational tooling accumulating inside a data standard | 1, 7 | OPEN (maintainer, criterion set) |
| SIM1-05 | A v1.0 deployment cannot carry uncertainty the v1.1.0 branch already can | 2, 3 | **CLOSED 2026-08-09** |

### SIM1-01 — `confidence` reaches CoT only as free text · **HELD-FIRM 2026-11-10 (`<remarks>` stays the whole answer on CoT; a machine consumer reads the ZMeta event)**

`adapters/egress/cot/zmeta_to_cot.py` composes `confidence=<value>` into
`<remarks>` and emits no structured `<detail>` child carrying it. Captured off
the wire on 2026-07-30 from the stock two-node path:

```xml
<detail>
    <contact callsign="Track track-001" />
    <remarks>confidence=0.76</remarks>
</detail>
```

The `labels_on` element present in the same builder is a TAK rendering toggle,
not a quality projection. The error ellipse does have a structured home
(`point@ce`, and `precisionlocation` once the operator asserts pedigree), so
`confidence` is the field with no structured channel at all.

**The tension.** Gate 5 says semantically load-bearing data lives in structured
parseable fields and names CoT `<detail>` sub-elements as the example, never
free text alone. Gate 4 says the canonical ZMeta event is the source of truth
and every egress is a lossy projection, which argues that CoT is the
human-facing rendering and a machine consumer should read the ZMeta event.
Both readings are defensible and they disagree here.

**Why it is not being fixed on the spot.** Adding a `<detail>` child changes
what every existing CoT consumer receives, and the Praesens review already
carries the same observation as its finding #5, so this is the second instance
across two stacks and the shared root is upstream. Changing egress shape to
settle a doctrinal question, with no consumer asking for it, is the failure
mode discipline 10 exists to prevent.

**What would settle it, live:** does any CoT consumer at the event need to read
confidence by machine, or is the remarks string what a human reads while
machine consumers take the ZMeta stream? "Nobody parses it" closes this and
`<remarks>` stays the whole answer.

**Note added 2026-11-10 (the original entry above is left as written):** two
more places have met this tension. On 2026-11-03 a captured run of 809 STATE
events from one fusion producer was projected through this repository's CoT
adapter in a scratch run. Each of the 809 carries a top-level `confidence`,
and the projection writes it into `<remarks>` as `confidence=<value>` and
into no structured child. The session record of that day said the projection
wrote no `<remarks>` for those events. A re-run on 2026-11-10 showed that
statement to be wrong, and it is corrected here, before it reached any
tracked record. The maintainer's selection of 2026-11-03, which booked this
note for the TAK plane's re-pin, was made on that statement. On 2026-11-09
the TAK Protocol Version 1 egress adapter (`adapters/egress/tak_protocol/`)
was merged. It is a wire step over the CoT projection and carries
`<remarks>` in `xmlDetail`, so confidence reaches a TAK Protocol consumer as
the same free text and through no typed field; the adapter README calls the
CoT projection's losses "the CoT adapter's register, unchanged by this
encoding". With the stock path and the second stack that the entry counted,
the tension has now been met in four places, and the lifecycle below
requires a terminal status at the third occurrence.

**Decision (2026-11-10):** taken by the maintainer in the repository's
session on the evidence put to him first: this entry, the two places above
(the first of them as the session record then described it), and the TAK
plane's answers to the settling question, read at the plane's main line on
2026-11-10. No CoT consumer in the plane reads confidence by machine. Its
egress writes confidence only as text in `<remarks>`, and its one machine
read is an offline shape check that matches that text. The plane's live
unit runs the `cds` profile, and under its strict and `cds` profiles its
guard keeps only `contact`, `track`, `remarks` and `precisionlocation` under
`<detail>` and removes any other child without refusing the event, so a new
structured child would not reach a client there. `<remarks>` stays the whole
answer on CoT, and a machine consumer reads the ZMeta event (design gate 4).
The correction in the note above was made after his selection. It removes
the one place where confidence was said to reach CoT nowhere, which had
been the stronger case for a structured child. This repository's session
therefore reads the decision as standing on the corrected facts. It put
the correction to him on the same day, and the decision stands unless he
says otherwise. The entry re-opens only on new evidence, which a consumer
that must read confidence by machine from CoT would be.

**Note added 2026-11-11 (the entry above is left as written):** the
maintainer answered the correction on the evening of 2026-11-10, after the
decision paragraph above was written. Asked in the repository's session
whether the decision stands now that the 809 events are known to carry
`confidence` in `<remarks>`, he confirmed that it stands. The decision
therefore rests on the corrected facts by his word, and no longer on the
reading of the repository's session.

### SIM1-02 — A counter that can only see what arrived is read as a loss counter · OPEN

The gateway's `drops` counter is honest about what the gateway discarded. It
cannot see datagrams the kernel dropped before `recvfrom`, because the process
was never given them. Measured on one x86 host: 100% delivery at 400 events/s,
saturation near 422/s, and at 1000/s offered only 44% arrived while the node
reported `drops=0 violations=0` throughout.

Nothing here is a lie. The operator-facing reading is the problem: `drops=0`
alongside `violations=0` is exactly what a healthy node prints, and it is also
what a node prints while more than half its sensor feed is discarded upstream.
That is the X1-02 family seen from the metrics side, where a green reading stops
the question.

Recorded, not fixed. A receive-buffer overflow count is available per platform
(`SO_RXQ_OVFL` on Linux, nothing portable on Windows), so the fix is
platform-specific code for a condition no deployment has yet reported. The
cheat-sheet row added to the quickstart is the cheap half.

**What would settle it, live:** does any deployment run near capacity? If none
do, this stays a documentation row forever, which is the right outcome.

### SIM1-03 — The rehearsal corpus exercises a path the real input does not · OPEN

The pre-event wire check replays `examples/zmeta-examples-1.0.jsonl`, which
contains one `STATE_EVENT` and therefore produces CoT. An ingress adapter emits
`OBSERVATION_EVENT`, and CoT projects `STATE_EVENT` only, so five clean ADS-B
observations produced zero CoT on the same path minutes later. The rehearsal
passes and the live run shows nothing, which is worse than a rehearsal that
fails, because it converts a missing component into a mystery on the day.

The generalisation worth watching, and the reason this is logged rather than
just fixed in the guide: **a fixture chosen to demonstrate every feature is not
a fixture representative of the input.** The example corpus is deliberately one
of each event type. That makes it a fine conformance sample and a misleading
smoke test. Same shape as the vacuous-verification family, one level out: the
check passed, and it passed for a reason unrelated to what the operator was
about to do.

Not minted. One instance, and the guide correction may be the whole remedy.

**What would settle it, live:** do teams arrive with a fusion or tracking stage?
If most expect the gateway to promote observations to track state, this stops
being a rehearsal-fixture question and becomes a missing-component question.

### SIM1-04 — Operational tooling accumulating inside a data standard · OPEN

Raised by the maintainer on 2026-07-30, when the simulation harnesses from the
rep cycle were committed to `tools/sim/`: *"I just want to make sure we do not
start a habit of overstuffing what is simply meant to be a data standard,
although these tools are invaluable."*

Both halves are true at once, which is what makes it a tension rather than a
decision. The harnesses found two real deployment breaks that reading the code
had not, so their value is demonstrated rather than assumed. And a data standard
whose repository fills with operational tooling stops being a thing you can read
and adopt, which is gate 1 pointed at the repository instead of at the event
model: an alphabet, not a dictionary, applies to what we ship as much as to what
we define.

**Resolved for now by making the boundary structural rather than a promise.**
`gateway/tests/test_sim_boundary.py` asserts that no governed artifact imports
or invokes anything under `tools/sim`. The dependency is allowed to run one
direction only. That test carries its own non-vacuity checks, including one that
proves the detector fires, which caught a real gap in the detector on the day it
was written.

**The criterion for extraction, agreed the same day:** when the harnesses grow
their own configuration surface, their own dependencies, or an audience that is
not "someone integrating a sensor with ZMeta", they are a product and belong in
their own repository. While the boundary test holds, that move is a directory
rename plus a pointer, so deferring the decision costs nothing and keeping the
option open is the whole point.

**What would force the decision:** a third harness, a dependency outside the
standard library, or any request to run these in CI. Any one of those is the
trigger to answer the question rather than re-defer it, and the N=3 lifecycle
rule below applies normally.

Worth stating because it is easy to lose: the surface being protected is not
disk space. It is that a reader can tell, in one look, which parts of this
repository define the standard and which parts merely help you operate it.

### SIM1-05 — A v1.0 deployment cannot carry uncertainty the v1.1.0 branch already can · **CLOSED 2026-08-09**

Found while building `adapters/projector/track`, which is the first component
that has to carry a measured accuracy from an observation onto a track.

Under the locked v1.0 kernel, `$defs/geo` is exactly `lat`, `lon` and `alt_m`
with `additionalProperties: false`, and `TrackStatePayload.geo` is a plain
`$ref` to it. There is no field on a v1.0 `STATE_EVENT` for positional
uncertainty. An `OBSERVATION_EVENT` can carry one, under
`payload.quality.error_ellipse_m`, and the ADS-B adapter populates it with a
real value derived from `nac_p`.

`adapters/egress/cot` reads `geo.error_ellipse_m`, which exists only on the
v1.1.0 experimental geo, and its own comment says so: *"the only schema-valid
uncertainty source on geo (v1.1.0 $defs/geo; v1.0 geo carries none)"*.

**Observed end to end 2026-07-30.** An ADS-B target with `nac_p: 9` produces a
30 m semi-major ellipse on the observation. The projected track reaches TAK as
`ce="9999999.0"`, CoT's unknown-accuracy sentinel. The measurement exists, is
honest, and cannot travel.

Two smaller things fall out of the same look. The key names differ between the
two homes: the observation carries `semi_major_m` under `quality`, and the CoT
reader expects `semi_major` under `geo`. And the repository's own CoT example is
a v1.1.0 event for exactly this reason, so the documented example does not
demonstrate what a v1.0 deployment will see.

**This is not R1-11-08**, which is about zero-filling a *partially* populated
ellipse and overstating precision. This is the opposite direction: a fully
populated, correctly measured ellipse with nowhere to go.

**Gate 2 is what makes it a tension rather than a limitation.** Consumer
sufficiency asks whether a downstream consumer has what it needs to responsibly
act. An operator deciding whether a track is precise enough to act on is the
canonical case, and on a v1.0 track the answer is always "unknown" no matter how
well the sensor characterised itself. Nothing is overstated, which is the half
the honesty gates protect, and the half they do not protect is that a real
measurement is silently unavailable.

**CORRECTED 2026-07-31, and the correction is most of the entry.** The framing
above overstates. Prompted by an external comparative survey making the same
claim from a literature angle, I re-checked the tree instead of accepting the
agreement, and the agreement was wrong in the same direction I was.

`ERROR_ELLIPSE_M` is a **registered, approved extension** in
`spec/extension-registry.yaml`: `status: experimental`, `version_branch: 1.1.0`,
`schema_status: implemented`, `conformance_status: implemented`,
`review_state: approved`, `allowed_event_types: [OBSERVATION_EVENT,
FUSION_EVENT, STATE_EVENT]`, `payload_scope: [payload.geo.error_ellipse_m,
payload.estimated_state.geo.error_ellipse_m]`. Verified directly against both
schemas: v1.1.0 `$defs/geo` carries `error_ellipse_m` referencing a formal
`$defs/error_ellipse` with `semi_major`, `semi_minor`, `orientation_deg` and an
optional `probability` enum (`1_SIGMA`, `CEP`, `CE_90`, `CE_95`). v1.0 does not.

So this is **not** an expressibility gap in ZMeta, and the original heading was
wrong. A v1.1.0 track carries positional uncertainty today, on the branch built
for exactly this, with a probability level attached — which is better than the
scalar most peers manage. What is true is narrower: **a deployment on the locked
v1.0 kernel, which is what every shipped artifact and the gateway default use,
cannot carry it, so a measured accuracy does not reach the display.**

That makes this an adoption-path question, not an alphabet question, and it
belongs with the experimental-split experiment from cycle A1 as a concrete thing
v1.1.0 already buys rather than as a new gap to close.

**The one thing here that is a genuine defect, and it survived the
correction.** The two homes spell the same quantity differently: the v1.0
generic quality object uses `semi_major_m` / `semi_minor_m` (the ADS-B adapter
emits these), and the v1.1.0 formal contract uses `semi_major` / `semi_minor`,
which is what `adapters/egress/cot` reads. A deployment moving from the v1.0
quality object to the v1.1.0 formal block gets silence rather than an error,
because the reader looks for a key the writer never wrote. That is a small,
cheap, real fix and it is independent of the adoption question.

**Corrected 2026-07-31 by the pre-push cold read, before this entry left the
tree, and the paragraph above is wrong in both of its factual claims.** First,
the v1.0 schema defines no ellipse member spellings at all: `semi_major_m` is
the ADS-B adapter's own convention inside the free-form `quality` object, not
a v1.0 definition. Second, the failure mode is not silence. The v1.1.0
`$defs/error_ellipse` requires all three members and forbids unknown ones, so
a validating path refuses the wrong spelling loudly. The non-validating CoT
path emits `point@ce` as the unknown-value convention, which is honest, and
then renders `<remarks>` and `<precisionlocation>` from `.get(key, 0)`
defaults, a fabricated zero-size ellipse claim on an event that asserted no
such thing. The adjacent claim that nothing here is overstated did not survive
this look either. The fabrication itself is a defect in published egress code,
outside the reviewed range, and is queued in the handoff rather than fixed
here.

**PROMOTION DECIDED 2026-08-02, maintainer adjudication.** `error_ellipse_m`
moves from the v1.1.0 experimental branch into the v1.1.20 formal cut, with
the `semi_major_m` spelling divergence reconciled in the same governed wave.
The deciding input: the readiness audit reproduced the fielded
LOB-fusion-to-ellipse retask workflow end to end and confirmed a live user
stands on the experimental branch today, hitting an undocumented wall when
building from the public trunk. The adoption-path question this entry framed
is answered by promotion rather than by documentation.

**Method note worth keeping.** An outside review and an inside rep agreed on
this finding, and the agreement made it feel settled. Two sources reaching the
same wrong conclusion is not corroboration when neither checked the registry.
The rule this earns: **when an external claim matches your own, that is the
moment to verify it, not the moment to stop.**

**What would settle the remaining question, live:** does any operator at the
event act differently on a track with a 30 m ellipse than on one with an unknown
one? If everything is treated as approximate anyway, the v1.0 limit costs
nothing and the adoption question answers itself.

**CLOSED 2026-08-09 (records pass).** The implementing wave landed in
v1.1.20: the promotion decided above shipped with the ADS-B NACp ellipse
moved to `payload.geo.error_ellipse_m` under the formal member spellings,
conditional `zmeta_version: "1.1.0"` stamping on exactly the events that
carry it, and the registry entry adopted (`CHANGELOG.md` `[1.1.20]`
wave-1 entry; `spec/extension-registry.yaml` ERROR_ELLIPSE_M). Under the
lifecycle rule a DECIDED entry goes terminal when its wave lands; the wave
landed in the push that closed the cycle, and this status line is the
bookkeeping catching up. The live operator question the entry ends on
stays open on the field checklist, unmoved by this closure.

---

## Cycle B1 — 2026-08-09

Seeded outside an audit. A 2026-08-03 bespoke-sensor planning session hit
this wall from two independent design lanes, and the 2026-08-09 register
sweep confirmed the silence was recorded nowhere in the repository's open
registers. The evidence table was built by reading every shipped ingress
adapter's emission code, with file and line cited for each. One entry.

| # | Tension | Gates in play | Status |
|---|---|---|---|
| B1-01 | The referent of `payload.geo` on an OBSERVATION_EVENT is unstated | 2, 3, 5 | **DECIDED 2026-08-09** |

### B1-01 — The referent of `payload.geo` on an OBSERVATION_EVENT is unstated · **DECIDED 2026-08-09**

The contract defines `geo`'s datum (6.1), units (6.2), completeness rule
(6.8) and, since v1.1.20, its dimensionality (21.8). It never says whose
position it is. Section 7.4 lists `geo?` on ObservationPayload with no
relationship stated to the observation's subject or to the observing
sensor, and a search of the normative text for any referent statement
returns nothing. Every shipped ingress adapter had to answer the question
anyway, and they split four ways, correlated with sensor class:

| Adapter | Reading of observation `geo` | Evidence |
|---|---|---|
| adsb | subject: the aircraft's broadcast position; receiver position never emitted | `adsb_to_zmeta.py:192-234` |
| ais | subject: the vessel's broadcast position | `ais_to_zmeta.py:165-203` |
| sapient | subject: `DetectionReport.location`; the node's own position is explicitly extension-only ("never canonical geo") | `sapient_to_zmeta.py:872-873, 1243-1246` |
| kraken | the sensor's own position (`sensor_geo` kwarg, "sensor position" in its docstring); the emitter gets only a line of bearing | `kraken_to_zmeta.py:162, 210` |
| moth | the sensor's own position | `moth/README.md:79-83` |
| bladerf | the sensor's own position (`geo.lat: input.sensor_lat` in the mapping pack) | `bladerf_to_zmeta.py:285-287`; `edge-comms-bladerf/mapping.yaml:19-21` |
| signalhunter | neither: `geo` never emitted, `geo_status: UNAVAILABLE` hardcoded, and the sensor position parked in an ad-hoc unregistered key `payload.quality.sensor_position_2d` | `signalhunter_to_zmeta.py:421-425` |
| eo-cv | subject preferred, sensor fallback, and the only adapter that labels which: `claim.geo_source` is `detection` / `fc_fallback` / `unavailable` | `eo_cv_to_zmeta.py:173-214` |
| klv | unqualified: MISB 0601 offers sensor position, frame center and target location, and the template never says which it reads | `klv_to_zmeta_template.py:26-28` |
| example-vendor | unqualified, de facto sensor position — the reference adapter new authors copy is silent on exactly this ambiguity | `example_vendor_to_zmeta.py:115-120` |

**The downstream consequence is what makes this gate 2 and 3 rather than
tidiness.** The one shipped ZMeta-to-ZMeta consumer,
`adapters/projector/track/track_projector.py`, copies observation `geo`
straight into a track's `STATE_EVENT` geo: it reads the subject
convention. Feed it a kraken, moth or bladeRF event and it would place a
track on the sensor. The only thing preventing that today is accidental:
`DEFAULT_IDENTITY_PATHS` is limited to `adsb_icao24` and `ais_mmsi`, so
the sensor-position adapters are refused as `refused_no_identity` before
their geo is ever read. Any deployment that widens `identity_paths`
loses that protection silently.

**The missing sentence is one line of normative text:** on an
OBSERVATION_EVENT, `payload.geo` is the position of the observation's
subject; a sensor's own position is not a subject position, and it
travels under source or extension vocabulary, never canonical geo. The
sapient adapter already implements exactly this reading and the eo-cv
adapter labels its deviation from it, so the sentence ratifies the
strictest existing practice rather than inventing one.

**DECIDED 2026-08-09, maintainer adjudication: this entry now, the
normative sentence in a scheduled governed wave.** Landing the sentence
is wire-compatible but makes kraken, moth, bladeRF and the
example-vendor reference retroactively non-conforming, moves the
contract hash anchor, and needs an agreed home for a sensor's own
position before the old one is closed (signalhunter's unregistered
`sensor_position_2d` is what pressure invents in the absence of one). So
it is a wave with adapter work, not a records edit. Until that wave
lands, this entry is the record a fielding party can find: a
line-of-bearing adapter's `geo` is the sensor, not the emitter, and a
consumer that widens the track projector's identity paths must know
that before it does.

---

## Cycle C1 — 2026-08-10

Seeded by an independent technical review that compared ZMeta against CoT,
MISB ST 0601, STANAG 4676, OGC/ISO OMS, W3C PROV, Sparkplug B, MAVLink,
ASTERIX, C2PA and CloudEvents. The review had no raw-byte access to the
normative files and worked from the README, the professional overview,
CONFORMANCE.md, the CHANGELOG and this log. Every claim it made was then
verified against the tree at `8b24da5` with file and line cited.

The review's own findings were roughly a third accurate: it was correct that
no per-event integrity exists and that covariance and sequence primitives are
absent, wrong about the UUIDv7 version nibble, schema-level laundering guards,
deduplication and deterministic CBOR, and stale on 2-D geo, the `event.ts`
pattern and the v1.1.21 code mint. The entries below are mostly not its
findings. They are what verifying its findings turned up.

| # | Tension | Gates in play | Status |
|---|---|---|---|
| C1-01 | The MAVLink ingress publishes an MSL altitude as canonical HAE | 3, 5 | **MINTED 2026-08-10** |
| C1-02 | A release-notes claim credits a runtime layer that no-ops on the class it names | 3 | **MINTED 2026-08-10** (erratum) |
| C1-03 | The governed corpora carry no malformed-timestamp vectors, while the crosswalk cites them as the evidence | 3, 7 | **MINTED 2026-08-10** |
| C1-04 | Fusion and state uncertainty cannot express a correlated distribution, and the gap is unbooked | 2 | **DECIDED 2026-08-26** |
| C1-05 | Gap detection is booked only under adversarial trust, so a cooperative-link reliability need has no home | 2, 6 | **MINTED 2026-08-10** |
| C1-06 | Per-event signing provably cannot be met in the outer rings, because the event root is closed | 1, 6 | **OPEN** |
| C1-07 | Float width is unspecified, so two conforming CBOR backends emit different bytes for one event | 4, 7 | **OPEN — decision-due** |
| C1-08 | A format checker is installed at a dozen sites and validates nothing | 3 | **DECIDED 2026-08-10** |
| C1-09 | An outside reader treats a published pressure log as the defect list | 5 | **OPEN** |
| C1-10 | An absent altitude refuses while an unusable one degrades to 2-D | 2, 3 | **OPEN** |
| C1-11 | Lineage cycle prevention covers self-reference on one path, not cycles | 3 | **OPEN** |
| C1-12 | A verified fix proves its instance while the class stays unswept | 3, 7 | **OPEN** |

### C1-01 — The MAVLink ingress publishes an MSL altitude as canonical HAE · **MINTED 2026-08-10**

Contract 6.2 is a `SHALL`: canonical altitude is Height Above Ellipsoid, and
MSL "is not permitted in canonical ZMeta v1.0 `geo`", with the remedy stated
in the same sentence, "it must convert them or omit canonical `geo`". The
MAVLink template did neither. Its docstring described its own `alt_m` input as
"metres AMSL" (`mavlink_to_zmeta_template.py:364`), it wrote that value
unconverted into `payload.geo.alt_m` (`:459`), and the decoder derived it from
`GLOBAL_POSITION_INT.alt`, which MAVLink defines as height above mean sea
level (`:600-606`). No conversion utility exists anywhere in the repository.

**This is the third appearance of the altitude-datum class.** The July 2026
audit found it in a fielded stack; the ADS-B ingress was then hardened to
refuse it at the source, and says so on its face: `alt_baro` is a pressure
altitude and "never becomes `alt_m`", with the module docstring naming the
fielded finding as its reason (`adsb_to_zmeta.py:64-69`). MAVLink was the same
class, in the same repository, left unfixed. The occurrence rule therefore
forced a terminal status on sight rather than after further instances.

What makes it worse than an ordinary mapping bug is that the surrounding code
is scrupulous. The same function refuses a missing altitude rather than
zero-filling it, refuses the null-island no-fix signature, refuses an
unreported speed rather than asserting a standstill, and refuses a heading
whose frame is undeclared. Every honesty class this template guards is one
where the *absence* of a value was the hazard. The datum defect is the one
where a present, well-formed, plausible number is wrong, and that shape passed
every guard the file has.

**Fixed this cycle, and the fix is the A1-02 mechanism doing the job it was
built for.** The two datums are now separated at the decode boundary:
`GLOBAL_POSITION_INT.alt` decodes to `alt_msl_m` and can never reach canonical
geo, while `GPS_RAW_INT.alt_ellipsoid`, which MAVLink defines as height above
the WGS-84 ellipsoid, decodes to `alt_hae_m` and is the only value admitted to
`payload.geo.alt_m`. When only MSL is available the horizontal fix is still
real, so the position is emitted as the declared 2-D form, `dimensionality:
"2D"` with `geo_status: VERTICAL_UNAVAILABLE` under a `1.1.0` stamp, and the
reported MSL value is preserved as non-canonical
`quality.mavlink_alt_msl_m`. The legacy `alt_m` input key is read as MSL, so
an existing caller degrades to the honest form instead of continuing to
publish a wrong-datum HAE claim. Nine tests pin the behavior, including the
decode-to-translate composition, because a decoder that mislabels a datum
defeats a translator-only guard.

**The general lesson is worth more than the fix.** Every anti-fabrication
guard in this repository keys on absence: a missing value must not become a
zero. A wrong-datum value is present, finite, in range and plausible, so it
passes all of them. The guard that catches it is naming the datum at the
boundary rather than at the destination, which is what `alt_msl_m` versus
`alt_hae_m` does. The remaining ingress adapters that write canonical
altitude should be read against that standard rather than against the
absence-shaped one.

### C1-02 — A release-notes claim credits a runtime layer that no-ops on the class it names · **MINTED 2026-08-10** (erratum)

`release/RELEASE_NOTES_v1.1.20.md:126-131` states that the X1-01 closure
"lands at both lawful layers", the schema pattern on the v1.1.0 branch and a
gateway plausibility window that counts an implausible `ts` on every
`zmeta_version`. The window is version-agnostic as described. It also returns
before doing anything on precisely the malformed class the locked v1.0 lane
still admits: `gateway.py:992-994` parses `ts` and returns `False` when the
parse fails, so an unparseable value is never compared and never counted.
Verified against the shipped module: `garbageZ` and a bare `Z` produce no
warning, while a well-formed out-of-horizon timestamp produces one.

The consequence is narrow but exact. A v1.0 event carrying `ts="garbageZ"`
passes schema validation clean, because the locked pattern is `Z$`, and then
produces zero runtime diagnostics. The fail-closed behavior the X1-01 entry
credits exists only in the egress adapters, which refuse; anything consuming
the forwarded canonical event is unprotected and unwarned.

This is the vacuous-verification class (P2-D1) appearing inside a published
claim rather than inside a test. Published files are not rewritten, so the
correction lands in `docs/release_notes_errata.md` and the gateway now emits
its existing implausible-timestamp diagnostic for the unparseable case, with a
distinguishing detail so an operator can tell an unreadable timestamp from an
out-of-horizon one. No code was minted for it: the occurrence rule reserves
new vocabulary for the third instance, and an unparseable timestamp is
honestly implausible.

### C1-03 — The governed corpora carry no malformed-timestamp vectors · **MINTED 2026-08-10**

Every record in `conformance/must-fail.jsonl` and
`conformance/bad-events/must-fail.jsonl` was parsed against the v1.1.0
structural pattern. Exactly one row had a non-conforming `event.ts`, the
UTC-offset form that even the weak `Z$` pattern rejects. The entire X1-01
corruption class was covered only by
`gateway/tests/test_x1_01_ts_structural_shape.py`, a unit test outside the
governed corpora, while `docs/zmeta_contract_to_stack_crosswalk.md:93` marked
the trailing-`Z` requirement "Enforced" and cited the corpus as its evidence.

The gap is the one that matters most for an outside implementer: conformance
vectors are what an independent stack runs, and on timestamp shape they said
nothing. Vectors covering a garbage string, a bare `Z`, an impossible month,
an impossible hour and an out-of-range year were added on the v1.1.0 lane,
where the pattern actually rejects them, and the crosswalk row now describes
enforcement by layer instead of citing a corpus that did not carry it. No
v1.0-stamped equivalents were added, because the locked schema deliberately
accepts them and a fixture asserting otherwise would be a lie about the lane.

### C1-04 — Fusion and state uncertainty cannot express a correlated distribution · **DECIDED 2026-08-26**

Covariance appears nowhere in `spec/`, `docs/`, `policy/` or `schema/`; the
only occurrence in the repository is inside a figure-generation script.
`ERROR_ELLIPSE_M` is adopted but horizontal-only, with no vertical and no
velocity term, and `FusionPayload.estimated_state` admits only `geo`,
`bearing`, `heading_deg` and `speed_mps`. A fusion consumer receives a scalar
`confidence` and, at best, a horizontal ellipse. Neither the roadmap's
`rejected_or_deferred` list nor the extension registry records the absence,
so this is the one item in the review that was both correct and genuinely new
information.

It is a real gate 2 question rather than an obvious addition. Consumer
sufficiency argues that a fusion consumer cannot responsibly propagate
uncertainty without correlation structure. The alphabet gate argues the
opposite, that a full covariance matrix is a dictionary entry and belongs in a
namespaced extension. Recorded now, per maintainer adjudication 2026-08-10, as
decision-due rather than field-gated: no deployment has to report a problem
before this can be decided, because the modelling question is answerable from
the contract alone.

**Resolution (2026-08-26, maintainer adjudication): closed with a recorded
rationale, no mint.** The question arrived a second time as a field report
(an analyst could not correlate a space-based RF ellipse against an AIS
track), and the adversarially verified audit of that case corrected the
premise this entry was written on: an `error_ellipse_m` with a declared
`probability` is a 2x2 positional covariance with the same three degrees of
freedom, and `orientation_deg` carries the off-diagonal cross term, so
Mahalanobis gating is client-side arithmetic on values already on the wire.
The field failure traced to the adapter and declaration layer, not the
kernel: the AIS ingress refuses to emit uncertainty while the sibling ADS-B
ingress maps the identical declared threshold into a formal ellipse, and no
ingress adapter in the tree declares `probability`, which breaks the
ellipse-to-covariance conversion even where an ellipse is present. Vertical,
velocity, and position/time covariance remain absent as named fields and
compose into a namespaced extension under contract Section 20.3, which is
where gate 1 puts them. The genuine residue is narrower than this entry's
title: contract Section 4.9 makes explicit geospatial uncertainty a MUST
that nothing enforces, and no token exists for "position present, no error
model," so omission reads as precision. That declaration-floor item, plus
the adapter inconsistency, the missing `probability` declarations, and the
precision-policy gap on the fusion-nested ellipse path, are booked for the
AAR in `docs/zmeta_refinement_handoff.md`. Full basis with citations:
the 2026-08 covariance adjudication record (private evidence store).

### C1-05 — Gap detection is booked only under adversarial trust · **MINTED 2026-08-10**

Sequence counters exist in the record exactly once, as a security concern:
contract 16.3 lists "Source sequence counters or anti-replay windows" under
future mesh trust, the roadmap candidate is `event-signing-anti-replay`, and
the registry reserves `ANTI_REPLAY_NONCE`. That candidate's tripwire fires on
"deployments requiring an adversarial trust boundary rather than the current
cooperative-producer posture".

The need the review actually identified is not adversarial. It is a
cooperative node losing events on a degraded link with no way for the consumer
to know. That tripwire will never fire on it, because no adversary is
involved, so the need had no roadmap home at all. The repository already
measures the consequence and states it plainly:
`docs/zmeta_two_node_quickstart.md:259` records that `drops=0` alongside a
consumer clearly missing events is expected, because "drops counts what the
gateway discarded, not what never reached it", and reports 44% arrival with
`drops=0` at 1000 events/s. Undetected loss is a known, measured property.

A distinct roadmap candidate for cooperative-mesh gap detection was added per
maintainer adjudication 2026-08-10, with its own tripwire keyed to a
deployment losing events undetectably rather than to a trust boundary. The
misfiling, not the absence, was the finding: a booked item under the wrong
heading reads as covered and never comes due.

### C1-06 — Per-event signing cannot be met in the outer rings · **OPEN**

Design Gate 6 directs every need to policy, config, profiles, adapter mappings
and namespaced extensions before schema or core semantics. Per-event signing
is one of the few needs that provably cannot be met there. The event root sets
`additionalProperties: false`, as do `$defs/event`, `$defs/source` and
`$defs/lineage`, so an adopter cannot attach a signature envelope as a
namespaced extension. The schema rejects any unknown top-level member.

The roadmap half-states this. `event-signing-anti-replay` notes that the
"envelope-or-sidecar decision is structural" without saying that schema
closure is what forces the decision. Recorded here so the next reader of Gate
6 does not spend the effort rediscovering that the outer rings are closed on
this one. Two adjacent facts belong with it: the candidate carries
`promotion_evidence: []`, so nothing has been banked toward it, and its
tripwire names the adversarial trust boundary as the trigger, which is
precisely the deployment class most likely to be evaluating ZMeta.

### C1-07 — Float width is unspecified across conforming encoders · **DECIDED 2026-11-02 (binary64; float64 on the wire; the determinism clause a MUST at adoption)**

`spec/compact-binary-mapping.md:66-73` specifies deterministic CBOR as
definite-length containers, no indefinite-length forms, and canonically
ordered map keys. It says nothing about float width. Both shipped backends
satisfy every bullet and disagree: `zmeta_cbor.py:83` always emits float64,
while the documented `cbor2` fallback emits shortest-float. On the repository's
own fixture value `120.0` that is `fb405e000000000000` against `f95780`.

Two conforming nodes therefore emit different bytes for the same event. This
costs nothing today, because the contract defines cross-encoding equality as
object equality with ordering explicitly non-semantic, and no feature in the
tree hashes an event. It is load-bearing for anything that later signs one,
which is why it is recorded next to C1-06 rather than as an encoding footnote.
The determinism section is also SHOULD-level, so tightening it is a governed
decision about strength as well as content.

**Decision (2026-11-02):** taken by the maintainer in the repository's session
on the evidence put to him first (the carried-list pass of 2026-10-29,
refuted with a seeded error on 2026-11-02). The canonical float width is
binary64, float64 on the wire; the determinism clause becomes a MUST in the
version that adopts the `canonical-byte-form` candidate; the value model is
binary64, so digits a binary64 cannot hold are not content (the question
the rebuild ruling's hazard 8 put to him; a producer that needs them
carries them as a string in an explicitly named field). A digest of a
datagram's received bytes, recorded with its encoding and never offered as
the event's identity across a re-encoding, does not fire the candidate's
tripwire; the downstream deployments' shared interim, that they hash
nothing until their canonical-byte-form ask is decided, is theirs to
revisit now that this entry decides the form. The text change in
`spec/compact-binary-mapping.md` rides the `canonical-byte-form` branch,
opened when the first hashing need appears; `zmeta_cbor.py` already writes
float64, and the `cbor2` path, which writes shortest floats, is corrected
on that branch. This reverses the 2026-10-01 recommendation to wait for
signing, because hazard 8, and a downstream boundary's value-comparison
check (its B4) and its choice of what to do with digits a binary64 cannot
hold (its section 18 item 29), waited on it, and the decision changes no
byte today.

### C1-08 — A format checker is installed at a dozen sites and validates nothing · **DECIDED 2026-08-10**

`format_checker=FormatChecker()` was passed at roughly a dozen call sites,
including the gateway's central validator factory. It reads as if format
validation is enabled. It validates nothing for `date-time`, because
`jsonschema` registers no `date-time` checker unless the separate
`rfc3339-validator` package is installed, and that package is not declared.
Confirmed directly: `'date-time' in FormatChecker().checkers` is `False`.

Behavior was never affected, since `pattern` is the real gate on both
branches. The defect is that the presence implies a guarantee it does not
deliver, which is the P2-D1 class exactly. **Maintainer adjudication
2026-08-10: leave the format inert and remove the misleading argument.**
Declaring the dependency was the considered alternative and was rejected for
now: it would make `date-time` genuinely enforce, which would close the v1.0
residual at the validator layer without moving locked bytes, but it would also
start rejecting v1.0 producers whose timestamps are currently tolerated. That
is a fielded behavior change and belongs in a wave that can absorb it. The
question stays available on this entry rather than being lost with the
argument.

### C1-09 — An outside reader treats a published pressure log as the defect list · **OPEN**

This is a finding about the review's method rather than about ZMeta, and it
will recur, so it is recorded rather than remembered. The reviewer had no
raw-byte access and read this log and the CHANGELOG as current state. The
result is systematic: it was stalest on exactly the items most recently
fixed, and reported as live defects the 2-D geo gap closed in v1.1.20, the
`event.ts` pattern closed in the same release, and the violation-code names
superseded by the v1.1.21 mint. Candor about open questions was converted into
an inventory of failures.

That is a real cost of publishing the log, and it is not an argument for
hiding it. It is an argument for two cheap things. The log should carry a
current-state header saying that entries are open questions at the time of
writing and that status lines are authoritative. And the current-facing
documents should carry their own disclosures, because several of the reviewer's
errors were invited by our own summaries rather than invented: the schema
README stated one timestamp rule for both branches without noting that the
v1.0 lane accepts any string ending in `Z`, the README and professional
overview said "identical canonical JSON" without the qualifier the two
normative documents attach, and the field dictionary still described
`error_ellipse_m` as the only canonical geo extension nine days after
`dimensionality` shipped. All three were corrected this cycle. This is the
second external survey in ten days, so the pattern is already n=2.

*Addendum 2026-08-10: the current-state header now exists ("How to read this
log", top of this file), which lands the first of the two remedies named
above. The second, disclosures on the current-facing documents, was corrected
within cycle C1 as the body records. The entry stays open because the finding
concerns a recurring reading pattern rather than a missing sentence, and the
pattern sits at n=2; the next external survey tests whether the header changes
the outcome.*

### C1-10 — An absent altitude refuses while an unusable one degrades to 2-D · **OPEN**

Raised by C1-01's fix rather than by the review. After this cycle the MAVLink
translator refuses to emit when no altitude of any datum was reported, which
is the R1-11 A-06 behavior, but emits the declared 2-D form when an altitude
was reported in a datum it cannot state canonically. Both cases have a real
horizontal fix and no canonical vertical, so the asymmetry needs a reason or
needs removing.

The reason it was left in place this cycle is scope: A-06 is pinned by an
existing test and the adjudicated remedy covered the datum case only. The
argument for keeping it is that a reported MSL value is positive evidence of a
working three-dimensional positioning solution, whereas silence may mean a
degraded telemetry stream, and A1-02's `VERTICAL_UNAVAILABLE` should not
become a way to launder "we never heard an altitude" into "this platform has
no vertical". The argument against is that `dimensionality: "2D"` describes
the geometry rather than the reason, and the horizontal fix is equally real
either way. Left open for the maintainer, with no instance count yet.

### C1-11 — Lineage cycle prevention covers self-reference on one path, not cycles · **OPEN**

`lineage.based_on` is a set of parent identifiers, which makes a lineage graph
a DAG only by convention. What the stack actually enforces is narrower than
that. The reference validator treats an event whose own `event_id` appears in
its lineage as loop risk and forces a reject, and contract 4.5.1 requires a
reflected projection to prove it is not the same semantic event returning
through a lossy adapter path. Both of those guard the external-promotion path
and the one-hop case.

Nothing detects a multi-hop cycle. If A cites B and B cites A, or a longer
ring forms across three or more events, no schema keyword, policy rule or
conformance vector rejects it. JSON Schema cannot express acyclicity, so this
is a policy or runtime question by construction, not a kernel one.

The honest severity is low today and the reason is worth recording, because it
is the reason this stayed open rather than being fixed in this cycle. Building
a cycle requires citing an identifier that did not exist when the parent was
minted, so a cooperative producer using UUIDv7 identity essentially cannot
create one by accident. The realistic sources are a replayed corpus with
rewritten identifiers, a test fixture, or a hostile producer, and the last of
those is the adversarial posture the contract already defers. Recorded so that
the deferral is a decision rather than an assumption, and so a future signing
or trust branch inherits it as a known open edge instead of rediscovering it.

### C1-12 — A verified fix proves its instance while the class stays unswept · **OPEN**

Raised by C1-01's own closing paragraph rather than by the review. After the
MAVLink fix landed, that entry said the remaining adapters "should be read
against that standard". Nothing in the apparatus makes that reading happen.
Every check verifies that a thing was done: the regression test pins the fixed
file, the corpus pins the fixed vector, the release gates verify the fixed
artifact's hash. No check verifies that the thing was done everywhere it
applies. The altitude-datum class needed three appearances (the July 2026
fielded-stack audit, then ADS-B hardened, then MAVLink found carrying the same
defect) before a class-wide sweep ran, and the third appearance sat one
directory away from the second the whole time.

This is the sibling of the cross-repo claims rule in the Praesens playbook:
that rule says the number of places a moving fact is asserted is the future
defect count. This one says the number of sibling surfaces sharing a fixed
defect's shape is the future recurrence count. Both are countable on the day
of the fix, and neither count was being taken.

The first execution ran this cycle: a sweep of the twelve remaining adapter
surfaces (ingress, egress, command, and projector) against the C1-01
standard, one finder per surface, every finding then adversarially verified
through three independent lenses (format-datum fact, code-path reachability,
existing-guard coverage). The result was 21 findings, 20 confirmed by at
least two of three lenses, 1 refuted. The refutation is itself evidence the
class definition holds: the refuting lenses showed the claimed value is
schema-invalid before any datum gate is consulted, which removes it from a
class whose danger is precisely that its values pass schema validation. Of
the confirmed findings: the KLV ingress carried the full defect (MISB ST
0601's dominant altitude tags are MSL, and the generic decoded key reached
canonical `alt_m` unqualified); the JREAP ingress still performed the exact
legacy-key fallback the MAVLink fix names as the laundering class; the CoT
ingress promoted CoT's documented 9999999.0 unknown-altitude convention as a
real nine-million-metre HAE claim; the bladerf adapter mapped a
datum-unverified flight-telemetry altitude to canonical; the eo-cv fallback
laundered a documented flight-controller MSL position; moth and kraken
accepted caller altitudes with no datum obligation anywhere on their
surfaces; and the teaching surfaces (the example-vendor exemplar, the
authoring guide, the template README) taught the unqualified mapping to every
future author. All of it was fixed within the cycle to the C1-01 pattern,
with the boundary named in each adapter's documentation, pinned by
per-surface regression tests, and taught in AUTHORING.md's new
"datum-unlabeled plausible values" residue class.

One coupling the wave surfaced is logged here so it is a record rather than a
session memory: the A1-02 `VERTICAL_UNAVAILABLE` token is bound to
`payload.geo` by the adjudicated schema coherence rule, so the eo-cv
INFERENCE surface, whose geo is claim-scoped, carries its 2-D declaration in
`claim.geo.dimensionality` alone and asserts no `geo_status` token. Lawful,
and the schema said so before any code tried otherwise, but the token's scope
is narrower than the vocabulary's natural reading. Doctrine held; no mint.

The entry stays open because the sweep ran once and nothing makes it recur.
No rule yet requires the next within-class fix to trigger a class sweep, and
where that mechanism should live (an audit-playbook rule, a fix-wave
checklist item, a check with a defined retirement condition) is exactly the
shape of the pending apparatus review, which should adjudicate it deliberately
rather than this wave deciding it inside its own momentum.

## Cycle X2 — 2026-08-12 (second external contribution, PR #8 review)

Seeded by PR #8 (barrettdowns, Torch): four fixes against published
v1.1.22, submitted with field telemetry relayed by text. The telemetry was
the strongest field news the standard has had. The altitude-datum fix held
under a deliberate adversarial test on real ISR sensor logs across four
ingestion paths, the conformance gate drove three fixes inside the
contributor's own codebase, and encoding round-trips on real traffic were
lossless. The review verdicts and asks are on the PR itself (review
4920530322). The entries below record what verifying the PR exposed in
this repository's own records. The PR's governed commit, a metrics-only
code offered registry membership, is under maintainer adjudication and
logs here at disposition, with the merge wave.

| # | Tension | Gates in play | Status |
|---|---|---|---|
| X2-01 | A hash pin was accepted as proof of claim currency, and refuted a true finding | 3 | **CHANGED 2026-08-13** |
| X2-02 | The signing record cites a decision that was never made | 3, 5 | **CHANGED 2026-08-12** |
| X2-03 | The changelog guard skips on a convention an external contributor cannot know | 3 | **CHANGED 2026-08-13** |
| X2-04 | Policy wants to label RF zero-fill, and the locked contract states the prohibition for geo only | 1, 3, 6 | **CHANGED 2026-08-13** |

### X2-01 — A hash pin was accepted as proof of claim currency · **CHANGED 2026-08-13**

Both example conformance claims carry `release_hashes` entries that
disagree with the release manifest beside them: `adapter_conformance_hash`
and `process_governance_hash` are stale in both files at the published
v1.1.22 tag. The drift entered at the first v1.1.22 cut commit
(`f0f5134`), which rebuilt the manifest without refreshing the claims, and
it shipped in every published v1.1.22 bundle. v1.1.21 has no divergence.
`docs/release_claims_errata.md` records the values and the reproduction.

Two prior verifications said this could not happen, and both passed for
reasons other than the ones claimed. The R1-11 audit refuted the finding
"conformance claims' `release_hashes` are never cross-checked against the
manifest" 3/3, partly on the ground that the claim files sit in the
manifest's hash-pinned claims group. The pin is real and certifies the
wrong property: it proves the stale bytes are intact, which is integrity,
while the finding was about currency. The refutation's other ground, that
the only documented command includes `--update-claims`, was falsified by
the v1.1.22 cut itself. This is the vacuous-verification class (P2-D1)
operating at the audit layer: the refutation was a check that could not
fail. A dated correction now sits on the refuted finding in
`docs/r1_11_full_stack_audit.md`.

No gate could catch the class when this entry was written, because nothing
in the repository read `release_hashes` back. Queued for the next fix wave:
a currency check that parses each example claim's `release_hashes` and
asserts equality with the manifest it sits beside. `RELEASE_CHECKLIST.md`
gained the `--update-claims` step this cycle as the interim human control.

Resolution 2026-08-13, hence the CHANGED status: the reader exists.
`gateway/tests/test_claims_release_hashes_currency.py` asserts every claim
hash against the manifest beside it, pins the deliberate
`release_manifest_hash` circularity omission, and demonstrates itself red
on the exact stale-hash state that shipped in v1.1.22. The checklist step
remains as the human control; the gate is the mechanical one.

### X2-02 — The signing record cites a decision that was never made · **CHANGED 2026-08-12**

Sixteen releases, v1.1.5 through v1.1.22, shipped checksums-only while
their records cited "the recorded signing decision". No such decision
exists. v1.1.2 through v1.1.4 shipped seven detached signatures each, made
with a release signing key created 2026-04-28 whose public half is tracked
in `release/` today. Signing stopped at v1.1.5, the first agent-executed
cut, and the maintainer reports having believed that releases were still
being signed.

The "recorded decision" resolves only to restatements of itself. Each
release's notes cited the convention, and the refinement handoff asserted
"no signing key has ever been configured (verified against git config, the
keyring, and every published release's asset list)". That sentence carried
its own verification credentials and was still wrong: the keyring checked
was the shell's, which is empty, while the keyring the signing tooling
resolves held the original key throughout, and the tracked public-key
files contradicted "never configured" from three directory entries away.

Two failure classes compounded. A negative existence claim was verified in
one environment and asserted for all environments, which is the
vacuous-verification class (P2-D1). And an inference was promoted to a
"recorded decision" with no decider and no date, which is the laundering
gate pointed at the project's own process records: an unlabeled inference
travelled as an adjudicated fact.

Resolution this cycle, hence the CHANGED status: `RELEASE_CHECKLIST.md`'s
signing items now require the decision to name the release authority and
the date, forbid carrying a prior release's answer forward, and require
key existence to be re-derived at each cut with the same gpg binary the
signing tooling resolves. The handoff's false passages carry dated
corrections. The key itself was verified end to end on 2026-08-12, so the
next release can ship signed. Queued for the fix wave: a completeness-gate
extension so a release that drops detached signatures relative to its
predecessor fails unless its notes carry the attributed decision.

Addendum 2026-08-13: the extension landed, with a different mechanism than
queued. `gateway/tests/test_release_artifact_completeness.py` requires the
tracked signature trio for the signed regimes (v1.1.2 through v1.1.4, and
v1.1.23 onward); a checksums-only release after the baseline is possible
only through an in-code exemption entry that must name the release
authority and the date, which a dedicated test enforces. The
predecessor-relative comparison was not built: an explicit regime is
simpler to reason about, and the exemption dict is the attributed decision
in artifact form rather than a prose sentence a test would have to parse.

### X2-03 — The changelog guard skips on a convention an external contributor cannot know · **CHANGED 2026-08-13**

PR #8's governed change arrived with no CHANGELOG entry, and
`test_changelog_keeps_up` skipped instead of failing. The guard keys on
the worklog's `- Last updated:` sentinel line; the contributor added a
dated 2026-08-11 entry above a sentinel still reading 2026-08-10, and a
stale sentinel is the guard's documented skip condition. No document
explains the sentinel convention, so an external contributor can satisfy
it only by accident. The apparatus audit already carries this guard's
failure-to-catch record as a maintainer-call item; this instance is the
first at the contributor boundary, where the convention is least knowable,
which raises its weight. Queued recommendation: derive the worked-on date
from the newest dated worklog entry instead of the sentinel, so the guard
keys on what contributors actually write.

A second instance followed on the maintainer side (recorded 2026-08-13):
the 2026-08-12 errata wave landed on develop with no changelog entry and no
sentinel bump, and the guard stayed silent for the same reason. The PR #8
second review's merge probe caught it: merging the contributor's honest
sentinel bump would have turned the guard green over a record missing two
days of maintainer work, so the guard's skip condition converts one side's
omission into a false currency assertion the moment the other side does the
right thing. The record was completed at the merge wave. Occurrence count: 2.

Resolution 2026-08-13, hence the CHANGED status: the queued recommendation
landed in `gateway/tests/test_changelog_keeps_up.py`. The worked-on date
now derives from the newest dated worklog entry heading, which is what
contributors actually write, and a top sentinel that disagrees with the
newest entry is a hard failure whose message teaches the convention at the
moment it matters, instead of a silent skip. The red demonstration is the
exact contributor-boundary state from this entry. The both-surfaces-lag
blind spot from instance two remains and is documented in the guard's
known-limits paragraph: a maintainer wave that writes neither an entry nor
a changelog line is still invisible to date comparison, and closing that
would take git-awareness the guard's own docstring rules out for CI
reasons.

### Disposition — the PR #8 governed commit · 2026-08-13

The contributor withdrew the registration after the review: the force-push
dropped the governed commit entirely, and the three accepted fixes merged
2026-08-13 (`36345fb`) with the withdrawal recorded in the branch's own
changelog and worklog entries. No governed change was minted; `warn` keeps
one meaning across the registry.

The need survives the withdrawal and is harvested per the intake doctrine:
nothing in the registry or its documentation tells a reader that
`EVENT_TS_IMPLAUSIBLE` exists or why it is deliberately absent, and the
origin of the false wiring analogy ("wired exactly like
`warn_datagram_bytes`") is this repository's own test docstring. Queued for
the fix wave, with credit to Barrett Downs: a non-governed documentation
surface for metrics-only diagnostics, and reconciliation of the
`test_ts_plausibility_window.py` docstring so the analogy cannot be read as
a wiring claim again.

### X2-04 — Policy wants to label RF zero-fill, and the locked contract states the prohibition for geo only · **CHANGED 2026-08-13**

The PR #8 field-evidence pass supplied the measurement: a naive
line-of-bearing mapping zero-filled `bandwidth_hz` and `power_dbm` its
source records never carried, and fifteen such events passed reference
validation with only an unrelated bearing-frame warning. The temptation is
structural: the schema requires all three RF feature fields, so a mapping
whose source lacks them either refuses the reading or fabricates zeros,
and nothing labeled the fabrication. Policy has `GEO_ZERO_FILL_SUSPECTED`
for the geospatial form of the same laundering; the RF family had no
analogue.

Three tensions were adjudicated by the maintainer (Justin Carr, 2026-08-13):

1. **Occurrence discipline against fix-the-class.** The field evidence is
   a single external instance, which the occurrence rule would hold at a
   registry proposal. Adjudicated as class completion instead: the
   zero-fill laundering class was adjudicated when the geo code was
   minted, and the datum-sweep precedent treats one evidenced defect as a
   class to close, not an observation to count. `RF_ZERO_FILL_SUSPECTED`
   is minted (registry, semantics allowlist, the 1.1.0 schema lane's
   reason-code enum with the documented v1.0 wire fallback, validator
   heuristic, two corpus warn vectors, unit tests). The v1.0 byte-anchor
   guard rejected a first draft that touched the locked lane and forced
   the post-lock path the R1-11-01 batch established.
2. **The predicate against the declared-sentinel convention.** The first
   adjudication chose bandwidth-alone triggering, on grounding that
   missed the repository's own shipped convention: receiver-class
   sensors that physically cannot measure emitter bandwidth emit the
   documented `bandwidth_hz` 0.0 sentinel beside a measured power
   (AUTHORING.md's declared-sentinel section; kraken, moth, and
   signalhunter document it), and that convention is adjudicated as
   distinct from fabrication. The pre-cut verification pass measured the
   collision (the sentinel became a strict-mode failure on five adapter
   families, adsb's behind its experimental flag), and the maintainer re-adjudicated to the paired signature:
   `bandwidth_hz` and `power_dbm` both exactly 0.0, and only the pair,
   triggers. No shipped adapter emits a power sentinel, so the pair
   collides with nothing sanctioned; it is the exact fabrication shape
   the field evidence measured; and because no other feature family
   carries `power_dbm`, the pair scopes the check to the RF family
   without a modality gate. The walk covers payload, claim, and
   estimated_state feature blocks, the same three containers as the geo
   analogue, per the recorded R1-11 A-16 lesson.
3. **Severity and the v1.0 wire, without a contract anchor.** Contract
   6.8 states the zero-fill prohibition for geospatial data only, and
   the contract is locked. Warn is therefore the ceiling by
   construction, not by analogy: policy must not reject on a rule the
   contract does not state. On the v1.0 wire the code falls back to
   `GEO_ZERO_FILL_SUSPECTED`, a choice that overloads an existing
   locked-lane value with a cross-family sense and is recorded here
   deliberately: it preserves the class (zero-fill suspected) and the
   warn severity, every alternative in the locked enum misstates either
   the severity or the finding outright, and the minted code plus the
   feature-block path travel natively in `metrics.diagnostic_code` and
   `metrics.path` for any consumer that needs the exact family. A
   generalized 6.8 (missing measurements MUST be omitted, never
   zero-filled, across field families, with declared sentinels defined)
   is the durable home for this rule and is recorded here as
   versioned-semantic-branch material, not minted policy.

## Cycle F1 — 2026-08-26 (fielded evidence: the 2026-08 sonar/chat edge deployment)

The first doctrine cycle driven by live field capture rather than by a pull
request or an internal audit. A second edge organization fielded an imaging
sonar with its own fusion pipeline and a bidirectional tactical-chat bridge,
publishing a self-declared dialect onto a live bus that the private field
capture station records. Live packets were measured directly; the raw
specimens, measurement numbers, and the full adjudication records live in the
private evidence store, with pointers in
`docs/zmeta_refinement_handoff.md`. Two audit passes ran with adversarial
verification (thirteen agents each); the rulings below were made by the
maintainer on 2026-08-26 against the verified residue. This cycle also
recorded the second independent-adoption signal for the conformance tooling
as an adoption surface, which bears on F1-04.

Consent of the fielding organization to publish the derived findings of
this cycle: yes, given 2026-09-21, recorded by the maintainer the same day.

### F1-01 — A replay label survived the producer and died at the adaptation boundary · **DECIDED 2026-08-26**

**Observed:** every sonar event in the live window carried two producer-side
liveness markers in its payload, and the consuming display rendered the feed
as undeclared. The replayed data is real retained ISR, and re-stamping was
measured rather than assumed: across 77 distinct tracks, all timestamps sat
in a tight current-wall-clock band with zero tracks spanning the original
capture period, so the replay discards the original observation instant.
That is a present-tense breach of the Section 5.1 locked meaning of `ts`
(time of observation, not receive time) by a fielded producer.

**The tension:** the `replay-synthetic-labels` branch tripwire reads "a
second independent deployment demonstrates synthetic/replay/test traffic
entering canonical events without a surviving label." This feed is a
declared non-canonical dialect, so the letter of "entering canonical events"
was arguable. Substance cut the other way: the adopter preserved honesty
(the markers are present and true) and the standard had no canonical slot to
carry them, which is the failure the branch exists to prevent, in its
stronger form. The prior recorded pattern was adopters shedding the honesty
layer first; this instance inverts it, and an honesty layer that a
well-behaved producer cannot hand to the standard is a sharper defect than
one adopters discard.

**Decision:** the maintainer adjudicated the tripwire fired. The deployment
is recorded as the second independent instance on the branch's promotion
evidence in `spec/future-branch-roadmap.yaml`, with the dialect caveat kept
in the evidence text. A promotion blocker is booked in the same entry: the
four reserved replay registry records explicitly carry
`ignorable_by_default: true`, `risk_relevant: false`, and
`must_preserve_when_used_for_policy: false`, which would make a promoted
replay label droppable in projection; those flags must be corrected as part
of any promotion. The blocker is deliberately not a standalone fix, because
reserved vocabulary is invalid on the wire, so the defect is latent until
promotion and fixing it now would break the field-testing lock for
something that cannot yet bite.

### F1-02 — Producer-authored conversation asked to enter an ISR charter · **DECIDED 2026-08-26**

**Observed:** the deployment's operators built bidirectional validating chat
adapters unprompted, so a radio-relay chat user can converse with a
phone-messenger user across the bus, and the live feed already carries a
mesh-radio chat lane whose message content ships as a raw string holding a
programming-language object dump, design gate 5 inverted. This is the second
independent field signal for chat, after the 2026-08-15 first-contact gap
list.

**The tension:** chat is producer-authored conversation, not sensing, and
the charter is ISR event semantics. Ruling it in risks scope growth toward a
messaging platform; ruling it out manufactures fork pressure, because
adopters demonstrably build it anyway and the strategic record names fork
pressure, not non-adoption, as the existential risk.

**Decision:** in scope, evidence-gated. Tactical messaging is part of the
interoperability problem the standard exists to solve, bounded to message
envelope semantics with honest labels; the standard does not become a
messaging platform. Nothing is minted by this ruling: chat enters the
registry and roadmap machinery under the normal two-independent-
implementation evidence bar, and the incoming adapter is received as field
telemetry to harvest under the contribution-intake doctrine. Name
reservation waits for the adapter artifact.

### F1-03 — A second zero-fill field pair presses on a one-predicate code · **OPEN — booked for the AAR**

The mesh-radio chat lane carries records with `rssi: 0` and `snr: 0`
together, the same fabricated-sentinel pathology `RF_ZERO_FILL_SUSPECTED`
(minted v1.1.25, X2-04) detects, on a field pair its bandwidth-plus-power
predicate does not cover. Second occurrence of the class in the field.
Decision: recorded as evidence, examined at the AAR as a predicate
generalization question rather than changed now. The X2-04 record is the
caution: the first draft predicate collided with a sanctioned receiver-class
sentinel across five adapter families and had to be re-adjudicated, so
predicate edits earn a verification pass, not a hotfix. A third distinct
field pair forces the generalization question to a terminal status under
this log's recurrence rule.

### F1-04 — The alphabet was generatively complete and the adopter still failed · **DECIDED 2026-08-26**

**Observed:** the audit found the sonar dialect's central defect was not a
missing letter but a wrong one. The content is tracker output, and modelled
as fusion and state the detector score has a mandatory legal home, the track
identity becomes a required field, and the acoustic feature contract no
longer applies; the adopter instead published observations and routed
around each wall (a score hidden one level below the confidence
prohibition, track identity inside features where it is forbidden). Every
downstream symptom then read, from inside their code, as the standard being
restrictive. Separately measured: of the 61 violation codes, 10 carry any
message, and the code that names this exact failure never fires because the
schema rejects first with a raw internal message.

**The tension:** the design gates rigorously answer "does this belong in the
kernel?" and nothing in the estate answers "why did a competent adopter fail
to find what was already there?" The kernel stayed clean and the adopter
still shipped a dialect, which is the outcome the gates exist to prevent,
arrived at through delivery rather than vocabulary.

**Decision:** diagnostics carry the fix. Remediation guidance graduates into
the repository during the lock as tooling plus advisory text, the same
change class as the ontology reference: a separate advisory file read by the
tooling, outside `policy/`, never a compliance surface, so a wrong hint is a
documentation bug fixable without ceremony while compliance stays defined
solely by the contract and schema. Coverage scales to all 61 codes, each
hint drafted against primary sources and adversarially refuted before
acceptance, ordered by what actually trips adopters. This completes the
principle already stated in `tools/validate.py` (the diagnostic that
explains the wall should reach the first step that hits it) rather than
introducing a new one.

### F1-05 — Five mint candidates from a novel sensor domain, zero minted · **HELD-FIRM 2026-08-26**

The deployment put five candidate additions in front of the gates at once: a
subsurface domain marker, a depth field, a sonar modality, a chat event
type, and a first-class correlation identity; a sixth arrived days later as
a kernel-level covariance proposal. Adversarially verified audits refuted
every mint: subsurface identity, depth, and uncertainty are expressible
today (payload class, the 2-D-plus-vertical-status pattern, measurement
error with a declared metric, the ellipse with a declared probability);
correlation is the documented advisory convention with its own tripwire;
sonar is acoustic sensing and the reserved modality list deliberately omits
it; chat is a scope ruling, not a vocabulary need, at current evidence; and
the covariance case closed C1-04. The gates held under real field pressure
from a domain the kernel had never met, and the canonical templates built
from the live data validate strict, which is the constructive proof. The
alphabet-not-dictionary doctrine is upheld as final for this evidence
class; re-open only on genuinely new evidence, never on another instance of
the same shape.

### F1-06 — The record-of-authority doctrine assumed a pull cadence that did not exist · **OPEN — apparatus**

Found while preserving this cycle's evidence, and it is an apparatus
finding about our own capture station, not about the standard. The station's
documented model binds the record of authority to a periodic pull from a
bounded buffer, and the buffer's default mode retains a rolling window,
discarding the oldest material with a manifest record per pruned file. Both
halves worked as designed. What failed was operational: no pull ran for a
stretch of the active deployment window, the mode was never switched to
retain-all for that window, and the window is shorter than the stretch was,
so the deployment's raw feed before the final captured window was discarded
by design while nobody was pulling. Discarding was not silent (the prune
manifest records every lost file with its hash and count), but the
authority copy never existed because the pull that would have created it
never ran. The surviving evidence, the retention figures, the dates, and
the inventory are in the private evidence record. Open question for the
apparatus: a pull cadence bound tighter than the retention window during
any active deployment, or retain-all mode plus disk monitoring for the
deployment's duration, and which of those becomes a written rule in the
capture station's own doctrine.

## Cycle F2 — 2026-09-10 (fielded evidence: an Orcasound hydrophone through the downstream COP)

The second doctrine cycle driven by field capture, and the first of those
driven by a consumer's questions rather than a producer's dialect. The downstream COP session
brought seven spec questions before building an Orcasound hydrophone producer
and an environmental-station status feed, stating that it would pin whatever
this repo answered. A first answer was drafted, then adversarially refuted
before it was sent (three independent refuters, one per judgment call; all
three corrected the draft), and the acoustic questions were then worked
against a live hydrophone segment rather than from the sonar dialect alone.
The maintainer ruled on every open point the same day and directed that the
acoustic modality be worked now on the experimental 1.1.0 branch. Evidence,
templates, verdicts, and the Class D plan live in the private session store;
this cycle records the reasoning.

### F2-01 — A level field whose reference cannot travel with it · **MINTED 2026-09-10 (experimental)**

**Observed:** the ACOUSTIC feature contract requires `spl_db`, described as
"dB SPL re 20 uPa", the airborne reference. A hydrophone states levels re
1 uPa, about 26 dB apart, and an internet-relayed hydrophone with unpublished
sensitivity and gain-adjusted compressed audio cannot state a sound pressure
at all, only a full-scale level. Proven on the wire from a real segment: a
dBFS number in `spl_db` with an unregistered marker validates against the
1.1.0 schema and passes every gate, and nothing on the stack can tell it
from calibrated SPL. The first drafted answer recommended exactly that shape
with an `UNCALIBRATED` flag; the refuter showed it is the form contract
section 6.5 names and prohibits ("Alternate internal units, such as dBFS
or vendor-specific RF quality scores, must be converted before canonical
emission or placed in explicitly named payload-scoped extension fields
that cannot be confused with canonical units"), that sections 4.11 and
20.3 forbid an extension redefining a unit, and that `calibration_state` is every adapter's default posture and
carries no unit claim.

**The tension:** RF already solved this exact problem with
`features.power_reference` (doctrine A1-01, experimental), and ACOUSTIC never
inherited it. The same need arriving in a second modality from an
independent organization is the first outside instance of the mechanism
A1-01 recorded as lacking one, but it arrives under a different field name
in a different contract, so it does not by itself meet the promotion bar
for either entry.

**Decision:** a separate experimental registry entry,
ACOUSTIC_LEVEL_REFERENCE, `features.level_reference` with values
SPL_RE_20UPA, SPL_RE_1UPA, DBFS and DB_RELATIVE on the ACOUSTIC arm, absent
meaning the re 20 uPa status quo so no shipped event changes meaning, and
the `spl_db` description corrected to say the reference is declared. The
entry cross-references POWER_REFERENCE as the same mechanism and records
that the two together are independent instances of one need; the
single-concept generalization is booked for the AAR. Created direct to
experimental by maintainer adjudication, the same path A1-01 took and the
same logged tension with the promotion clause. Recorded tension: the adopted
form keeps the value in the canonical field rather than converting it or
moving it to an extension field, so it satisfies the purpose of 6.5 (the
reference cannot be confused) but not its literal text; a 6.5 sentence
joins the 21.4 sentence in the post-lock contract pass. Until the branch is
published, the producer emits Form A: a v1.0-lane observation carrying the
level under its own name (`level_dbfs`) with no `spl_db`, the form the
ADS-B adapter already ships (`rssi_dbfs`, never `power_dbm`) and whose
refusal half SAPIENT ships by leaving an unconvertible amplitude in its
extension block rather than in `power_dbm`; of the two templates built
against the evidence, it is the only one the reference gateway accepted as
configured, because its default lane is the locked v1.0 schema.

### F2-02 — A required error bound with no honest value · **MINTED 2026-09-10 (experimental)**

**Observed:** `timing_quality.est_error_ms` is required and defined as a
worst-case upper bound. A hydrophone relayed over HLS has a per-segment
manifest timestamp and nothing that evidences the node's clock discipline.
The honest Form A template failed on that one field rather than fabricate a
bound. This is the live instance R1-11-04 (open since July) was waiting for:
the repo's interim is the reference adapters' shared unknown-clock
convention (`adapters/ingress/time_utils.py`): `UNKNOWN`, `UNSYNCED`,
`est_error_ms` widened to 60000 ms, which overstates uncertainty in the
safe direction and cannot say why the bound is what it is.

**The tension:** R1-11-04 preferred a gateway-attached reason code over
touching the locked structure, because `$defs/timing_quality` is closed. The
1.1.0 copy is experimental; adding an optional member there leaves the v1.0
structure byte-identical, which refuses the key by its own closure.

**Decision:** an optional `timing_quality.est_error_basis` on the 1.1.0
branch only (registry TIMING_ERROR_BASIS, experimental): MEASURED,
DECLARED_BOUND, CONVENTION_DEFAULT or UNRESOLVED, absent meaning no basis
stated. The declaration-floor pattern again: the honest label travels with
the value, and a consumer can tell a measured 60 s from a conventional one.
Form A adopts the convention now, documented in guidance as the sanctioned
unknown-clock form and never as a measurement. R1-11-04 stays open for the
v1.0 lane; this entry gives it a closing path on the branch built for it.

### F2-03 — A blocker premise that was false, and the wall behind it · **DECIDED 2026-09-10**

**Observed:** the COP reported that thousands of public environmental
stations could not appear on its map even as bare status points because
SENSOR_STATUS had no ENVIRONMENTAL modality. The refuter built a buoy status
with `sensor_type` and no modality and it passed the strict validator:
`metrics.modality` is optional. The wall the COP would actually hit is
producer authority, which has no pattern that honestly names an
environmental station. A separate refuter found the drafted three-way split
of the slot ran against the repo's own documentation of the slot as
deliberately coarse and against F1-05, and that the drafted version target
conflated the `zmeta_version` lane with the repo release tag.

**Decision:** no modality token; `sensor_type` carries the station kind and
the strings become promotion evidence if a second deployment diverges; a
producer-authority pattern for environmental stations is booked (Class B,
policy). This is another instance of "ZMeta is missing X" resolving to
"ZMeta has X and it could not be found", after the subsurface, depth,
uncertainty, correlation and sonar-modality cases enumerated in F1-05, and
it is the F1-04 discoverability finding continuing to accumulate.

### F2-04 — A status event with nowhere canonical to stand · **DECIDED 2026-09-10 (booked)**

**Observed (the COP's own finding, confirmed):** `SystemPayload` defines no
position, the envelope has none, and contract 21.5 neither requires nor
forbids one, so `payload.geo` on a SENSOR_STATUS validates only because the
payload is open, ungoverned and precision-unprotected. A modality token
alone would never have placed a buoy on a map. Observation `geo` is the
subject's position under B1-01, so a hydrophone with no bearing omits it,
and the sensor's own position has no governed home anywhere.

**Decision:** book a governed optional `geo` on the SENSOR_STATUS arm only,
with profile-precision coverage, for the AAR wave. The scope is ruling R3;
note that 21.6 bars PLATFORM_STATUS from implying track position and is
silent on a platform's own position, so the platform arm is a separate
question rather than a settled prohibition. Interim: consumers read the open key as a
declared convention or place sensors from their own catalogue.

### F2-05 — The promotion bar and status-only tokens · **DECIDED 2026-09-10**

Ruled: the two-leg promotion bar governs status-only enum values exactly as
it governs observation modalities, and D11-01 (six reserved names
schema-valid on the status path because the leak guard probes only the
observation path) is resolved with that ruling rather than widened. Change
class is B for the schema and policy surfaces, with Class D ceremony
attached when a registry entry moves off `reserved`. Vocabulary on the
1.1.0 branch is amended in place under the next repo tag, as v1.1.17 and
v1.1.25 did; no new `zmeta_version` lane.

### F2-06 — The documented launcher could not select the lane it documents · **CHANGED 2026-09-10**

The reference gateway accepted `--schema-path`; the launcher the README
recommends did not expose it, so the documented ten-minute path could only
run the locked v1.0 lane and refused every 1.1.0 event (review finding
D1-01). Fixed with a passthrough and a red/green test; the README now says
how to run the 1.1.0 lane or select by version. The default stays the
locked lane pending a maintainer call.

### F2-07 — A structural hint that fired on the wrong lane · **CHANGED 2026-09-10**

The acoustic structural guidance rule fired on a v1.0 event, where no
ACOUSTIC feature contract exists, and the remediation it offered was wrong
for that lane. The detect grammar gained lane gates (an exact-lane key and
an exclusion key, so a rule about 1.1.0 vocabulary still fires on dialect
input that declares no version), the two acoustic rules are gated off the
locked v1.0 lane, and three rules were added from the live failure:
`acoustic-level-without-reference`, `acoustic-level-on-locked-lane`, which
keeps the reference advice for v1.0 producers, and
`timing-quality-incomplete`. The structural rules gained their first fixture
in the same change; before it, nothing tested them at all.
Advisory class; a wrong hint is a documentation bug, and this one was found
by the evidence build fifteen days after the guidance landed in the tree.

### F2-08 — A required decibel where a domain publishes linear pressure · **MINTED 2026-09-12 (experimental)**

**Observed:** the downstream COP investigated two further acoustic sources after
the Orcasound producer and reported that neither could emit under the
ACOUSTIC contract: a research hydrophone with a traceable calibration chain
whose level is stated re 1 uPa, and an atmospheric infrasound array whose
calibration is in pascals and whose field publishes no decibel figure at
all, only pressure as RMS, peak and peak-to-peak with none privileged. The
note asked for a governed linear-pressure feature and a ruling on which
statistic a level reports.

**What verification found:** the refusal is one schema line. On the
experimental branch the ACOUSTIC arm is open and a named pascals feature
already validates beside `spl_db`; the only refusal is that `spl_db` is
required. That requiredness is a schema choice on the 1.1.0 branch, not
contract text: the contract never names `spl_db`, section 21.4 says only
"measured signal facts", and section 20.2 requires the schema and the
feature contract together to define required fields while 21.4 names none
for ACOUSTIC, so today the required list lives only in the 1.1.0 schema,
whereas the RF triple including `power_dbm` is locked 7.4 text. On the
locked v1.0 lane, which has no ACOUSTIC feature arm, the named-feature form
validates today. Three framings in the note did not survive: that the
contract "mandates a decibel scalar" (the requirement is the experimental
schema); "category error rather than a units offset" for re 1 uPa against re
20 uPa (the offset is a fixed 20 log10(20) = 26.02 dB; the honest objection
is laundering, which ACOUSTIC_LEVEL_REFERENCE already cites); and "three
independent instances" (one running producer plus two research passes by the
same program, so the implementation count is one for the reference marker
and zero for a pascals value). The genuinely unserved half was the
statistic: no amplitude-statistic vocabulary exists, so two honest producers
reporting different statistics diverge silently, a section 2.6 condition
that already bites the shipped example. Section 5.4 is the precedent for
saying what a scalar is not (`est_error_ms` "is not 1-sigma, RMS, or a
statistical mean").

**The tension:** gate 1 says every part of the asked-for field composes
(unit in the name per 6.5, `center_freq_hz` and `bandwidth_hz` for the band,
`payload.t_start` and `t_end` for the window per section 5.6) and gate 6
says the outer ring already carries it on the locked lane. Gate 2 says a
consumer pinned to 1.1.0 cannot read a level emitted on 1.0, and the v1.0
form has now been directed three times, which makes a workaround the design.

**Decision (maintainer adjudication 2026-09-12; change class B on the F2-05
precedent, the nearest ruling, with the Class D tension noted at the end):**
the 1.1.0 ACOUSTIC arm now requires `center_freq_hz` and a level in at least
one of two forms, `spl_db` or `pressure_pa` with `pressure_statistic` (RMS,
PEAK, PEAK_TO_PEAK), the pair present together or not at all and
`pressure_pa` greater than zero, so a linear-pressure domain emits on the
lane consumers pin while the guarantee that a level is present survives; a
bare relaxation that would drop the guarantee was refused, and the choice is
expressed so that a missing level names the pressure pair on the wire. This
is the one item on the branch that is not purely additive: the required list
is relaxed, producer-compatible and consumer-visible, with v1.0
byte-identical. The `spl_db` description now states that the level applies
over `t_start` to `t_end` when present and otherwise at `event.ts`, that it
declares no amplitude statistic and that a producer needing one emits the
pressure pair, and that `duration_ms` is event extent, not a window; the
`center_freq_hz` description now says it asserts a dominant frequency, not a
band, which answers the note's inference that a required frequency implies a
banded level. Shipped 1.1.0 acoustic events keep their validity; the one
example with a duration and no window now reads as a level at `event.ts`,
which the description makes explicit rather than undefined. A
`level_statistic` marker for `spl_db` is held behind a real second
implementation with no registry name reserved for it, and the pair binding
keeps it from leaking in through `pressure_statistic`; the roadmap carries
the tripwire. A governed pressure contract of its own was refused on gates 1
and 6 and on the evidence bar; the pair is registered as
ACOUSTIC_PRESSURE_LEVEL, experimental on the 1.1.0 branch with the bar
stated as not met, after a first draft registered the name as reserved while
the same change made the fields valid, which the pre-cut verification
refused and the reserved-leak check now catches. The
ACOUSTIC_FEATURE_CONTRACT definition names both carriers. Booked: the
unsettled redistribution status of the EarthScope infrasound holdings the
note cites. Landed on `exp/acoustic-pressure`, stacked on
`exp/acoustic-1.1.0`. Class note: `pressure_statistic` is conditionally
required, and the governance doc lists a new required field under Class D,
whose reserved-before-implementation step is the shape the leak check now
refuses; the class for this change is B on the F2-05 precedent and is open
to re-adjudication at the cut.

Orphan note (2026-09-12, from the three-branch merge review): the relaxation
lets `level_reference` be present on an event with no `spl_db`. Zero
instances exist, so under playbook discipline 10 the schema is left alone,
the question is recorded in the live-test checklist as F2-Q1, and the
description and the registry now state that the marker qualifies `spl_db`
only and is inert without it. The pair binding above does not transfer to
it: that binding was the condition on which the relaxation shipped and a
leak guard for the held marker, and an orphaned reference guards nothing.

### F2-09 — Attribution trailers on three unpushed commits · **CHANGED 2026-09-21**

**Observed:** three unpushed local commits carry `Co-Authored-By: Claude
Fable 5.1`: `9814f2b` on `develop` (the branching rule), `8930fb8` and
`c7819bb` on `exp/acoustic-pressure`. `CLAUDE.md` forbids the trailer
("Commit attribution is human-only ... Do not add `Co-Authored-By` trailers
naming Claude"). The sessions that wrote them ran under an instruction from
outside the repository that directed the trailer; one commit body flagged
the conflict for the maintainer instead of declining it. The 319 commits on
`main` carry none.

**Documentation test** (maintainer direction 2026-09-12: rule where the
documents already guide): `CLAUDE.md` decides the forward half. The nearest
recorded ruling on the same class, `docs/v1_1_21_precut_panel_register.md`
item 11 (two commit subjects breaching the voice standard on unpushed
history: banked, "the maintainer may reword before push"), guides the
disposition of the existing commits; the Branching section stops an agent at
creating and committing on local branches; the protocol above places
adjudication in a separate pass. Nothing forbids a maintainer rewrite of
unpushed history and nothing requires it.

**Decision:** the three commits stand as written; no commit from this point
carries the trailer; the rewrite is the maintainer's election before push,
`9814f2b` first because both experimental branches would be rebased onto it.
Instance two of the class after v1.1.21 item 11. Documentation defects
booked from the test: the rule lives only in the advisory working guide and
sits outside the authority stack (an attribution line belongs in the
governance Commit And Handoff Standard and in `AGENTS.md`); the authority
order says nothing about an instruction from outside the repository
(repository conventions bind repository artifacts, and a conflicting outside
instruction is escalated, not executed); no guard checks trailers;
`CONTRIBUTING.md` is silent on attribution.

**Changed 2026-09-21:** the maintainer elected the rewrite before the
push. The three commits were reworded without the trailer in the pre-push
history rewrite recorded in the worklog entry of 2026-09-21, which maps
every unpushed commit's old identifier to its new one, so the identifiers
named above are the pre-rewrite ones. The forward half of the decision
stands: no commit carries the trailer, and `main` still carries none.

---

The value of this log is the pattern over time. But a log that only ever grows
is a swamp: questions go in and never come out. So both the tensions here and
the rules in `docs/zmeta_audit_playbook.md` carry a defined end state, and reach
it on a trigger rather than by endless re-review.

### Tensions (the entries above)

Each entry carries an **occurrence count across cycles**. A tension may sit OPEN
while it is rare — one instance is noise. But recurrence forces a decision:

- **On the Nth recurrence [working value: N = 3], the entry MUST reach a
  terminal status** — it can no longer stay OPEN, and it is no longer re-reviewed
  from scratch each cycle. Terminal statuses: **CHANGED** (a guiding document was
  amended), **HELD-FIRM** (doctrine upheld as final — re-open only on genuinely
  new evidence, never on another instance of the same shape), **MINTED** (a
  governed change was made), **DROPPED** (recommendation withdrawn).
- **N = 3 is not arbitrary.** The fabricate-a-sentinel class already took
  pressure across three cycles (R1-10, then twice in R1-11) before anyone forced
  the question. Three recurrences is where "noise" has demonstrably become
  "signal." Tune it after observing a few, like the other thresholds.
- **A terminal entry is summarized to one line and moved to the Archive** below,
  out of the active list. The active list stays short by construction — that is
  the whole point.

### Rules (the playbook's disciplines and budgets)

A rule is not sacred because it is written down. Each is **scored, and the score
is reviewed on the cadence** — reconstructed from the record (git history, the
after-action log) at review time, *not* maintained as live per-event
bookkeeping, which would be its own bureaucracy:

| Dimension | Question |
|---|---|
| **Age** | How long has it been in force? |
| **Fired** | How many times has it actually caught something? |
| **Outcome** | When it fired, did it prevent harm — or misfire? |

- **Never fired** after several cycles → **retirement candidate.** It is
  documentation pretending to be a guardrail.
- **Fires but misfires** → **revision candidate.**
- **Fires and prevents harm** → **validated; leave it alone.**

Retiring a stale rule is "prefer a known-good over a tangled knot" applied to
governance: a rule that no longer earns its place is removed, not grandfathered.
The discipline to *add* a rule is matched by the discipline to *retire* one.

## Cycle U1 — 2026-09-28 (upstream asks from a downstream ecosystem's research pass)

This cycle is driven by upstream asks from a downstream ecosystem's research
pass; the asks are held by the maintainer. P2, X1 and F2 were earlier cycles
seeded by a downstream consumer. On 2026-09-28 the maintainer gave the go to
open five of the asks as candidates through this repository's own process and
evidence bar.

### U1-01 — The go to open five upstream asks as candidates · **DECIDED 2026-09-28**

**Observed:** the go named five asks: canonical byte form and float width,
the event-signing tripwire, a position on SENSOR_STATUS, a dialect label for
admitted events, and a video kind for `data_ref`.

**Decision:** the maintainer's go of 2026-09-28 opens the five asks as
candidates through this repository's own process and evidence bar, and
promotes nothing. How each ask was routed is recorded in U1-02 as this
session's disposition, pending the maintainer's word on the merge.

### U1-02 — How the five asks were routed, and what routing them surfaced · **DECIDED 2026-11-02 (ratified; the delegated decision of 2026-10-01: merged as routed)**

**Observed:** the disposition, pending the maintainer. Two asks open as new
candidates. The dialect label opens as registry entry DIALECT_LABEL,
`proposed`, with roadmap candidate `dialect-label`, and canonical byte form
opens as roadmap candidate `canonical-byte-form` with no registry name, as
`cooperative-stream-gap-detection` opened from C1-05. Three asks are recorded
on existing records. The event-signing tripwire was already open, because
EVENT_SIGNATURE and KEY_IDENTITY are proposed, ANTI_REPLAY_NONCE is reserved
and `event-signing-anti-replay` is proposed. The position on SENSOR_STATUS is
the member F2-04 booked on that arm, so SENSOR_STATUS's record carries the
booking in its notes and keeps the member out of `payload_scope` until it
lands. The video kind belongs to DATA_REF_MEDIA_METADATA, already proposed,
whose definition already carried reference expiry as `valid_until`, and its
notes now record the live-versus-recording question. No entry becomes valid
vocabulary.

Routing the asks surfaced five questions for the maintainer.

1. Whether the dialect label is needed at all. The kernel already records a
   source dialect where translation happens: every shipped ingress adapter
   stamps `lineage.transform` as `translate:<schema_id>@<adapter_version>`
   (Section 3.4 and `adapters/AUTHORING.md`). Section 4.5.1 adds
   external-promotion metadata and a `promote:<adapter>:<policy>` transform,
   and Section 9.2 lets payload-scoped provenance carry adapter transform
   names. A same-stream diagnostic keyed by `original_event_id` is available,
   and for a warn, degrade or quarantine decision Section 3.3 requires a
   compact self-label in a policy-scoped extension on the accepted event when
   the event may travel without its diagnostic. The gap is that egress
   projections can drop lineage, as the JREAP and SAPIENT egress adapters do.
   Promotion has to show that none of these carriers brings the dialect to the
   consumer honestly before new vocabulary is justified.
2. The label's scope. Schema-invalid traffic is not admitted as ZMeta,
   because policy must not make invalid semantics valid (Section 3.2), so the
   label covers only events translated from a dialect into schema-valid ZMeta.
   A consumer whose need concerns traffic that is invalid as sent is served
   only after an adapter translates that traffic.
3. Independence. The promotion bar excludes implementations "derived from the
   same codebase, vendor, or organization", and the label's known consumers
   appear to belong to one organization. Whether they count as one instance
   is the maintainer's reading to confirm.
4. Live streams in `data_ref`. Contract Section 9.3 requires a data reference
   to point to retained artifacts or derived vectors, which a live stream is
   not, so a live-versus-recording discriminator needs the branch either to
   amend 9.3 or to carry live streams outside `data_ref`. The disposition
   proposes that a video kind needs no new `data_ref.kind` value, because the
   entry's RFC-6838 content type and the existing `format` field serve it.
5. Order. The recommended order puts `canonical-byte-form` before
   `event-signing-anti-replay`, because a signature over an undefined byte
   form proves nothing; `depends_on` on the signing candidate is left
   unchanged pending the maintainer. Whether the signing tripwire has fired
   remains the maintainer's call, as handoff Tier 2 item 6 records.

**Recommendation:** merge the disposition as routed; keep DIALECT_LABEL at
`proposed` with its carrier open and weigh the `translate:` lineage transform
first; treat the live-versus-recording discriminator as a question for a
`data_ref` branch; and decide C1-07 before any signing work.

**What verification found:** two counts in the ontology reference had drifted.
Its present-tense prose had stated 19 roadmap candidates since the roadmap
reached 20, and it now states 22. Its section 13 is headed as of v1.1.25, and
its registry row had shown develop's 66 entries under that heading; it now
shows v1.1.25's 63, and the heading now says that earlier sections describe
the current tree. The section's figure, `docs/img/d3-true-today.svg`, already
matched v1.1.25 and is left for regeneration at the next release. An earlier
draft of this change regenerated it, which would have credited v1.1.25 with
entries it does not contain.

**Decision (2026-10-01):** the maintainer's go of 2026-09-30 handed the
open questions in this cycle to this repository's own recommendation, as
revertible decisions. Each was taken as the five questions and the
Recommendation above propose it. (1)
DIALECT_LABEL stays `proposed` with its carrier open. Promotion first
weighs the `translate:` lineage transform and the other existing
carriers, and new vocabulary is justified only by an egress projection
that drops lineage where no existing carrier brings the dialect to the
consumer. (2) The label's scope is events translated from a dialect into
schema-valid ZMeta. (3) Implementations from one organization count as
one instance under the promotion bar. (4) The live-versus-recording
discriminator is a question for a `data_ref` branch, and a video kind
needs no new `data_ref.kind` value. (5) `canonical-byte-form` precedes
`event-signing-anti-replay`, which now lists it in `depends_on`, and
C1-07 is decided before any signing work. Whether the signing tripwire
has fired is not decided here; it stays with the maintainer (handoff
Tier 2 item 6). The wave merges into `develop`.

**Correction (2026-10-01):** question 1 above says every shipped ingress
adapter stamps `lineage.transform` as `translate:<schema_id>@<adapter_version>`.
That overstates it, and two refutation passes on this wave did not catch it;
a downstream question about a parentless observation did. The spelling is
the convention in `adapters/AUTHORING.md`, which says to set it "when
translating with real parents" and that an original reading with no ZMeta
parent "omits `lineage` entirely"; the schema requires `lineage.based_on`
to hold at least one parent. Of the thirteen shipped ingress adapters, the
ADS-B and AIS adapters stamp no transform; the CoT and JREAP templates
stamp `promote:`; nine stamp `translate:` on events that have parents, and
two of those, MAVLink and SAPIENT, also stamp `promote:` on their
state-promotion paths. The template under `adapters/ingress/template/`
documents the convention and stamps nothing. The consequence bears on the
decision in (1): for a translated observation with no parent, no governed
carrier on the event names its source dialect, so promotion weighs that
case as well as lineage dropped at egress. The registry entry and the
roadmap candidate are corrected.

**Ratification (2026-11-02):** the maintainer ratified the four delegated
decisions of 2026-10-01 (this entry, F3-03, F3-04 and F3-05) on 2026-11-02
in the repository's session, on the evidence put to him first (a records
pass over each entry's texts, refuted with a seeded error). Their status
moves from DECIDED (delegated) to DECIDED; nothing in the decisions
changes. The one error this entry's own correction records stands
corrected.

## Cycle F3 — 2026-09-29 (fielded evidence: a partner's cross-domain guard passed the CoT projection)

A downstream deployment's two producers, its operational TAK server, one
outbound federation group, the partner's federation hub, the partner's
cross-domain guard, the higher enclave. The deployment reported that under
an earlier shape it had named strict the partner saw tracks on the hub on
2026-09-24 and the guard passed nothing, and that after two changes went
live together at 20:01 UTC on 2026-09-29 the guard passed everything. The
shape is captured in this repository as the `cds` profile of the reference
CoT egress adapter (Class C), on the maintainer's direction of the same day
to capture the validated formatting as an adapter and ship it. The evidence
is one deployment, one partner's guard, one day. The tensions it raises are
logged here whether doctrine wins or not, per the protocol above. Section
18 of the contract describes itself as future semantic direction and policy
guidance, so where it is cited below it guides.

### F3-01 — A redaction performed by an adapter · **HELD-FIRM 2026-09-29 (named profile; the adapter invents no audit fields)**

**Observed:** the guard-passing shape removes detail children, the
deployment's provenance element, every link, and the producer's free text
(the source summary and the ellipse text, replaced by a template). Contract
section 18.2 calls that a redaction projection and lists what it must not
do. Section 18.3 says export audit metadata "should be enforced by policy
and conformance tests, not by adapters inventing one-off redaction
semantics", and section 14 says CoT display conveniences are adapter
behavior.

**The tension:** the redaction happens in the adapter, selected by config,
and the packet carries no audit metadata, because the guard's format has no
place for it.

**Decision:** the maintainer's direction places the shape in the adapter as
a named, documented, tested profile rather than one-off semantics. Five of
the six 18.2 prohibitions are tests: no meaning, unit, identity or
confidence changes, and the original event is not mutated; the sixth, that
the redaction is not hidden from a consumer who needs that fact, is the
README's statement of the profile and the words `affiliation not asserted`
in every packet. The audit metadata of 18.3 stays booked to the
coalition-export candidate, and the deployment keeps its audit beside the
packet. The placement of audit fields in policy and conformance, per 18.3,
is unchanged.

### F3-02 — The structured 2-D marker cannot cross the guard · **HELD-FIRM 2026-09-29 (A1-02 as words; gate 5 not met at the boundary)**

**Observed:** design gate 5 puts load-bearing data in structured fields, with
free text as the projection. The guard passes four detail children, and the
`<geo_dimensionality>` marker adopted under doctrine A1-02 is not among them.

**The tension:** without the marker, a declared horizontal-only fix and an
unmeasured altitude look the same on the far side, which is the laundering
A1-02 was adjudicated to prevent.

**Decision:** the declaration travels as the words `2-D fix, altitude not
asserted` in `remarks`, so the honesty survives in the only channel that
passes. The marker stays in the standard profile. Recorded as a case where
the advisory gate cannot be met and the locked honesty rule is kept in the
channel that remains. It sets no precedent for moving structure into text
where structure can pass.

### F3-03 — `stale` as a fixed window, `how` as a deployment claim · **DECIDED 2026-11-02 (ratified; the delegated decision of 2026-10-01: the window caps the claim)**

**Observed:** contract section 14 says CoT and the other display formats
"must preserve" a list that includes "`payload.valid_for_ms` as
freshness/stale behavior", and that display conveniences are adapter
behavior. The shape that passed sets `stale` to arrival plus 120 s on every
source, whatever the event claimed, and the deployment reported that this
change and the link removal went live together, neither tested alone. The
event model carries no position-source claim (R1-11 CR-11), so the adapter
never fills `how`; the shape carried `how` asserted per source.

**The tension:** a track valid for one second and one valid for an hour
leave with the same `stale`. That is a display window standing where the
contract puts the producer's validity claim. Carrying `valid_for_ms` when it
is shorter than the window would keep section 14 and change the validated
shape, which no evidence yet covers.

**Decision:** the profile ships the validated shape: the window is
configuration, the event's claim is untouched, an event older than the
maximum age (which may not exceed the window) is refused, and replay-display
mode is refused because a re-stamped event would pass the age rule at any
age; the README states the cost. `how` is a required input asserted by the
deployment, never defaulted. **OPEN** with the maintainer: whether the
profile should carry `valid_for_ms` into `stale` when shorter than the
window, and whether the window should announce itself in `remarks`.

**Decision (2026-10-01):** taken on the maintainer's go of 2026-09-30,
which handed this repository's open questions to its own recommendation
as revertible decisions, after a top-tier review of the question. The
contract decides it: Section 14 requires a display projection to preserve
`valid_for_ms` as stale behaviour, Section 4.2 lets a projection lower a
validity and never raise it, and the reference fixture showed the cost
concretely, a track valid for 5 s and 30 s old at projection leaving with
a stale 120 s ahead. `stale` is now the earlier of the event's own `ts` +
`valid_for_ms` and the projection time plus the window, so the window is
a cap and never an extension. An earlier stale cannot breach a guard's
stale ceiling. An event whose claim has lapsed at projection is refused by
default and counted as `VALIDITY_LAPSED`; a deployment whose far side
shows a past-stale packet as stale may set `lapsed_validity` to
`send_stale` (contract Section 13.3, "remains explicitly stale"; see the
correction below). No
option keeps the window over the claim, because that is the increase
Section 4.2 forbids. The window does not announce itself in `remarks`: the
attribute carries it, a second statement of the same number could disagree
with the first, and the validated template stays unchanged. The cost is
that packets whose claim is shorter than the window leave with an earlier
stale than the validated packets did; a deployment confirms the shape with
the far side before relying on it, and a guard that refused a short stale
would be the first documented failure condition under F3-04.

**Correction (2026-10-01, scope check):** the 13.3 citation above is cut
short. The clause bounds explicit-stale emission at TTL expiry, and a lapsed
event is past its TTL, so the contract does not address projecting it.
`send_stale` rests on design gate 3 instead: the packet reads as stale. The
decisions in this entry were made in the same pass as the code, under the
delegated go, and stand until the maintainer's review.

**Ratification (2026-11-02):** the maintainer ratified this decision on
2026-11-02 and it stands as DECIDED. The cap shipped first in v1.1.27 (the
merge of 2026-10-01 postdates
the v1.1.26 cut). One deployment's own `cds` egress keeps a 120 s ceiling
from arrival over a shorter claim, which is the increase in TTL this
entry's decision says Section 4.2 forbids; it stands by the maintainer's
answer of 2026-10-13 ("Cap, but keep cds as is") as his held choice,
recorded as such, until that deployment's partner guard is re-checked at
its re-pin. The ratification does not wait on that re-check, which gates
the re-pin and leaves the doctrine untouched.

### F3-04 — The evidence bar · **DECIDED 2026-11-02 (ratified; the delegated decision of 2026-10-01: recorded as evidence, n=1)**

**Observed:** one deployment, one partner's guard, one day, two changes
applied together and neither tested alone. The registry's promotion bar for
vocabulary is "At least two independent implementations or deployments, not
derived from the same codebase, vendor, or organization" and "At least one
documented failure condition". This cycle moves no vocabulary, so the bar
did not apply to the profile; it is cited here as the standard of evidence
the repository uses.

**Decision:** no vocabulary moves and no class changes status;
ZMETA-COALITION-EXPORT stays future. Booked: whether the roadmap candidate
`coalition-release-export` records this as evidence, which is a governed
edit outside this branch. Open until a second guard or a controlled test of
each change alone.

**Decision (2026-10-01):** on the same go, roadmap candidate
`coalition-release-export` records the 2026-09-29 validation in
`promotion_evidence`, with its limits stated: one deployment, one guard,
one day, two changes applied together. Its status does not change. A
controlled comparison is now available without a switch in this
repository, because the deployment still runs the window-only shape and
this profile now carries the claim.

**Ratification (2026-11-02):** the maintainer ratified this decision on
2026-11-02 and it stands as DECIDED.

### F3-05 — An asserted affiliation at the boundary · **HELD-FIRM 2026-09-29 (refuse, never retype); opt-in DECIDED 2026-11-02 (ratified; the delegated decision of 2026-10-01: none)**

**Observed:** the validated packets asserted no affiliation. Nothing in the
contract decides whether an asserted affiliation may cross a guard.

**The tension:** retyping a hostile or friendly track to the unknown branch
hides a claim the event made (18.2: a redaction must not "Hide that
redaction occurred when the consumer needs that fact"); passing it asserts
a claim the far side may act on, and the release profiles of 18.1 that
would govern who may receive what are future.

**Decision:** the profile refuses such an event, counted as a `cot_skipped`
record under the gateway's generic `UNCONVERTIBLE` reason. **OPEN:** whether
a deployment may opt in; not offered.

**Decision (2026-10-01):** on the same go, no opt-in. Section 17 says
ZMeta must not imply absolute friend or foe authority without
deployment-specific policy and versioned semantics, and that an
affiliation travels with its confidence, lineage, evidence type and trust
context. This profile's shape carries none of those but a bare confidence,
so a passed affiliation would be the unpaired claim Section 17 forbids, and
a configuration flag deciding who may receive one would be an adapter
inventing release semantics, which Section 18.3 rules out. The refusal is
now counted as `AFFILIATION_ASSERTED`, so a hostile or friendly track that
did not cross is visible on the sending side as that. The route to passing
an affiliation is a release profile under `coalition-release-export`,
whose notes now say so.

**Ratification (2026-11-02):** the maintainer ratified the opt-in decision of
2026-10-01 on 2026-11-02; the HELD-FIRM refusal of 2026-09-29 is unchanged.

## Cycle E1 — 2026-10-01 (a deployment's command posture, evidence model and tasking ask)

On 2026-09-30 the maintainer decided the command posture a downstream
deployment runs: every COMMAND_EVENT cites its evidence, and an
automation may originate only a closed set of non-movement commands while
platform movement stays with a human-origin producer. The maintainer
directed that the posture be delivered through this repository's process.
Both are outer-ring choices and ask nothing of the kernel. The same
deployment decided to crypto-shred stored content with a surviving
destruction receipt, and raised a tasking need for search patterns; both
reach this repository as registry work. The tensions they raise are logged
here.

### E1-01 — Every command cites its evidence, a human's included · **DECIDED 2026-10-01 (a variant; the reference unchanged)**

**Observed:** the reference policy keeps `require_evidence` off because "a
human operator's direct tasking has no fused parent, and refusing it by
default would break every fielded display loop" (`gateway/src/validators.py`,
the command-evidence commentary). The posture decided for that deployment
requires evidence for every COMMAND_EVENT.

**The tension:** an operator who repositions a platform has no inference
behind the move. One design offered for that case is an explicit recorded
basis meaning "human-originated, no parent evidence". No member says that,
and a label asserting that no evidence exists gives a consumer nothing to
audit.

**Decision:** the posture ships as
`configs/policy-variants/command-evidence.strict.yaml`, which sets
`require_evidence: true` for every task type and `unresolved_parent_mode:
reject`, and nothing else. The reference stays permissive as the reference's
own posture. Under the variant the operator cites the event the command acts
on, the STATE_EVENT for the platform or the track, or the INFERENCE_EVENT or
FUSION_EVENT behind it; a deployment with nothing to cite cannot issue the
command. No "no evidence" basis is minted. A deployment that needs one
brings it as a registry candidate with its own evidence.

### E1-02 — Which commands a machine may originate · **DECIDED 2026-10-01 (a routing variant; origin declared by name)**

**Observed:** the routing policy gates command origin as a name allowlist:
`sensorops`, `retasking-engine`, `comms-deconfliction-*`. The shipped 1.1.0
examples have `retasking-engine` issuing ORBIT and RETURN_TO_BASE. The
decision: SCAN_RF and CHANGE_SENSOR_MODE may be machine-originated, and
platform movement stays human-originated. An autonomy stack that re-plans
within a human-issued intent does so on its own side; the decision governs
only what enters the mesh as a command.

**The tension:** the gateway cannot tell a person from a machine. Origin is
the producer name the event declares. A per-producer subtype list also
covers every event the producer emits, not only its commands.

**Decision:** `configs/policy-variants/routing.command-origin.yaml` gives the
two automation producers the closed set plus every SYSTEM_EVENT subtype, and
leaves `sensorops` every task type. A refused command reads
EVENT_TYPE_NOT_ALLOWED_FOR_ROLE. On the v1.0 lane all four command subtypes
move a platform, so an automation originates no command there. A producer
name only declares who issued a command; attested producer identity
belongs to `event-signing-anti-replay`. The tests pin the lists to the
schema lanes: a new SYSTEM_EVENT subtype fails them until it is listed, and
a command subtype added later stays refused to the automations by
construction. The shipped examples stay as they are, because they
illustrate the reference posture.

### E1-03 — Destroyed with a receipt is not "not retained" · **OPEN (routed to the registry 2026-10-01; candidate state, status unchanged)**

**Observed:** the deployment's destruction model crypto-shreds stored
content and keeps a receipt and the audit ledger. A `data_ref` to shredded
content no longer resolves. Contract Section 9.4 lists eight future
evidence states, and none of them says the data existed and was destroyed
under an authorized procedure.

**The tension:** reading the reference as "not retained" hides that the
data once existed; reading it as unresolved makes a lawful destruction look
like a broken producer. Two consumers would read one unresolved reference
two ways, the interpretation gap Section 2.6 names. A destruction announced
as its own event would
need a SYSTEM_EVENT subtype that does not exist.

**Decision:** on the maintainer's go of 2026-09-30, the need is recorded
through the registry and promotes nothing. `RAW_DATA_ABSENT_STATUS`
(`proposed`) gains destroyed-with-receipt as a candidate ninth state, with a
reference to the receipt; roadmap candidate
`raw-data-absent-evidence-status` records the deployment's need as its
first evidence, one organization and short of the bar. Whether a
destruction is also announced as an event stays open; until a branch
decides, the receipt is a record in the destroying deployment's own store
and no event claims it.

### E1-04 — A search pattern inside a drawn area · **OPEN (routed to the registry 2026-10-01; proposed, not adopted)**

**Observed:** the deployment tasks platforms by drawing a shape and
choosing a behaviour, and asked for search patterns beyond the box and the
orbit: an expanding square, a ladder, a sector. The 1.1.0 SEARCH_BOX
geometry already accepts a bounding box or a polygon, so a drawn area needs
nothing new. ORBIT and LOITER carry pattern enumerations; nothing names a
search pattern inside an area. The geometry object is closed, and the
command subtypes are a closed enumeration in a locked kernel.

**The tension:** a new subtype per pattern would grow the event vocabulary
for what is a parameter of an existing command (design gate 1). A pattern
carried in a deployment's own extension key is legal today under contract
Section 20.3, and two front ends would each invent one.

**Decision:** on the same go, registry entry `SEARCH_PATTERN` is
`proposed`: an optional `payload.extensions.search_pattern` object on a
SEARCH_BOX command, safe to ignore because the area remains the command,
with no altitude and no control beyond the command's own. The registry
has no command-extension category, so the entry sits under
`command_task_type` and says it is not a task type. Member names and the
pattern list are settled at promotion, which needs a second, independent
implementation.

**Revised (2026-10-01, scope check):** the entry is risk-relevant, because
a pattern steers the path a platform flies, so its projection behavior is
decided in the branch and its carrier is left to promotion with
`payload_scope` empty; a deployment carries a pattern today under its own
namespace, never the bare `payload.extensions.search_pattern` key.

### E1-05 — Shipped configs enabled failure modes the gateway never read · **CHANGED 2026-10-01 (configs and documents corrected; a startup warning added)**

**Observed:** found while a downstream deployment mapped its plans against
this repository's documents. Both shipped edge configs set
`observation_timeout`, `deconfliction_offline` (a command queue with a
backpressure event) and `fusion_instability` (hold until stable) to enabled,
and `configs/README.md` said `failure_modes` controls all four. The
reference gateway reads only `timing_loss.enabled` and
`timing_loss.confidence_reduction_factor`.

**The tension:** a control that reads as enabled and does nothing is worse
than none: a deployment plans around command queueing it does not have, which
is design gate 3's laundering in configuration form and the vacuous-control
class the R1-11 residuals fixed for policy blocks.

**Decision:** the shipped configs carry only the implemented members; both
READMEs say only `timing_loss` is implemented; the gateway warns at startup
for any other mode or member and keeps running, so a deployment that copied
an old config learns it without an outage; a test pins the shipped configs
to the implemented set and kills both mutants (warning removed, an unread
member restored). Whether an unread failure mode should instead stop the
gateway at startup, as a mistyped `cot` block does since v1.1.26, is left to
the maintainer.

### E1-06 — The reference gateway forwarded a duplicate command after 300 s · **OPEN (the fix on `exp/command-dedupe-validity`, revised after each of five independent reviews, the fifth finding no defect in the code, is merged on the maintainer's selection of 2026-11-16; questions 1, 2 and 6 below stay the maintainer's, the selection does not answer 3 and 5, and contract 7.8 answered 4 on 2026-11-02)**

**Observed:** found on 2026-10-01 by an audit of this repository's own
answers to a downstream implementation, which had been told the reference
dedupe window covers a command's validity. It does not. `ttl_ms_from_payload`
capped the hold at 300 s, commands are excluded from `event_id` dedupe, and
the gateway checks no command validity. With the shipped example command,
valid for 600 s, `process_message` forwarded it at 0 s, refused the duplicate
at 10 s and forwarded it again at 301 s. Five of the eight shipped example
commands are valid for 600 s. The behaviour is in every release to v1.1.26.

**The tension:** contract Section 13.2 says "Duplicate COMMAND_EVENTs MUST
NOT be forwarded for execution a second time", with no time bound. The cap
existed to bound memory, since `valid_for_ms` has no upper bound and a sender
controls how many ids are held. Bounding memory by time breaks the MUST;
bounding it by count needs an answer for a full cache, and forgetting an id
breaks the MUST again.

**Proposed, on the branch:** hold each `task_id` for `valid_for_ms` plus any
lead time to `valid_from_ts`; bound the cache by count; when it is full,
refuse the new command with TASK_ACK REJECTED and reason TASK_REJECTED, both
existing vocabulary. Left open for the maintainer with the merge: whether
held ids must survive a restart, and whether the gateway should refuse a
command whose validity has already ended (TASK_ACK EXPIRED exists), which
would compare event time to the gateway clock and so refuse replayed or
old-dated command traffic unless a setting allowed it. A command-path change
is escalated before it is treated as ready (design gate 6), so the branch is
not merged on this repository's own word.

**Independent review, 2026-10-01:** three reviewers read the first proposal
against the contract, the code and the tests before a merge was asked for.
All three returned "merge after fixes". What they showed by running it:

- The first proposal held a very long-lived command until the gateway
  stopped and bounded the cache by count. About 4,096 commands with an
  enormous `valid_for_ms`, or a `valid_from_ts` years ahead, therefore filled
  the cache for good, and every later command from every producer was
  refused until a restart. Before the change the same flood cleared itself
  in 300 s. The proposal had traded a forwarded duplicate for a standing
  refusal of all commands.
- The hold was measured from receipt and ignored a future `event.ts`, which
  contract Section 5.1 calls "the command issue time or validity anchor". A
  duplicate was forwarded inside the validity a consumer anchored there. A
  gateway clock running fast had the same effect on the lead time to
  `valid_from_ts`.
- The proposal released a `task_id` when the validity ended, and a test
  asserted the release. Section 13.2 sets no time bound, and
  `validate_deduplication`, which `tools/validate.py` runs over a recorded
  stream, reports a later command with a new `event_id` and an already-seen
  `task_id`, with no expiry. The gateway and the checker held different
  readings of the same sentence, and the entry had not said so.
- The `check_and_set` method kept for older callers answered only "duplicate
  or not". A caller using it forwarded a command that a full cache had
  refused to hold.
- No test reached the wiring of the setting in `main()`, the threshold at
  which a hold became permanent, or what a later copy does to the hold.

**Revised proposal, on the branch:** every hold is finite. A command whose
hold would exceed `command_max_hold_ms` (default one day) is refused with
TASK_ACK REJECTED, reason TASK_REJECTED, so a full cache clears within that
time without a restart. The hold runs to `valid_for_ms` after the latest of
receipt, `event.ts` and `valid_from_ts`, plus a 60 s margin for clock
disagreement. A later copy of a held command never shortens the hold and
lengthens it when its own validity ends later, so a producer that repeats
one task under one `task_id` stays deduplicated while it keeps repeating.
`check_and_set` is removed and `admit()` is the one entry. Both limits are
strict settings with flags, and three tests drive the real `main()` receive
loop to prove the wiring. Thirty-two tests; 56 mutants, all killed.

**Second independent review, 2026-10-01:** three reviewers read the revised
proposal the same day. Four defects the first review had shown in the code
(the permanent holds, the ignored `event.ts`, the `check_and_set` method and
the coerced settings) were confirmed closed by execution; the first
review's remaining point, the release of a `task_id`, is question 1 below.
All three reviewers again asked for fixes. The first two findings below
were defects in the revision itself:

- A later copy lengthened the hold. A sender that re-sent held ids before
  they expired kept them held and kept the cache full for as long as the
  copies kept coming, at a cost of one datagram per id per day. The
  reviewer ran it for 72 hours of gateway time. The revision's own claim,
  that a full cache clears within the maximum hold, was false for that
  sender, and the test named for the claim never sent a copy.
- A validity anchor that was present and unreadable added nothing to the
  hold. Both schema lanes admit such a value (September 31), and the 1.0
  lane also admits a leap second and any string ending in `Z`. The command
  was forwarded with
  the narrowest hold and forwarded again when that hold ended, while a
  consumer that reads the value leniently still held it valid.
- An id stayed held when its command never left the gateway (replaced by a
  diagnostic at the outgoing check, not encodable, or not sent), so a
  corrected copy was answered as a duplicate.
- Four tests passed for a reason other than the one they named. The test
  on the shipped 600 s command passed with the original 300 s cap put back,
  because it received the command about 23 minutes before its `event.ts`
  and each probe renewed the hold. Fifteen mutants survived the 32 tests, among
  them the production clock path (`main()` passes no `now`), a producer
  added to the dedupe key, and a duplicate swallowed without an
  acknowledgement when a metrics sink is present.

**Second revision, on the branch:** the hold belongs to the copy that was
forwarded, and a later copy changes nothing. A command with an unreadable
anchor is refused. An admitted command that does not leave the gateway
gives its `task_id` back. The two settings have ceilings. Lead time is
rounded up, never down, and a caller's naive clock is read as UTC. The
tests were rewritten so that no probe can renew what it probes, and each
survivor the review named has a test that kills it. Fifty-six tests, nine
through the real `main()` receive loop; 85 mutants, all killed.

**Third independent review, 2026-10-01:** two reviewers read the second
revision. The code reviewer found no path that forwards a duplicate or
releases a delivered command's id, and three smaller things. An encoder
that raised (CBOR refusing an integer of 2 to the 64th) sent the datagram
to the receive loop's last-resort handler, which released nothing, so the
undelivered command's id stayed held. A caller's naive clock still raised
in the timestamp plausibility check, ahead of the dedupe. Four mutants
survived the 56 tests; two of them forwarded a duplicate with every test
green: one read a `payload.task_id` on a system event as a command's, and
one took the admitted id from the first event of a datagram, so the
warning that rides behind a command released that command's id. The
documentation reviewer found the leap-second statement wrong for the 1.1.0
lane and four smaller overstatements.

**Third revision, on the branch:** an admitted command that is still
undelivered when an error ends its datagram gives its `task_id` back, in
`process_message` and in the receive loop; an error after the send
releases nothing. A naive clock is read as UTC once, for every check. The
encode-failure tests now drive the real encoders. Sixty-four tests,
fourteen through the real `main()` receive loop; 94 mutants, all killed,
the four survivors among them.

**Fourth independent review, 2026-10-01:** one reviewer read the third
revision's delta, ran 17 mutants and 18 probes, and found no defect of the
kind the earlier rounds found: no duplicate forwarded, no delivered
command's id released, no undelivered command's id held on the paths
through `main()`. It found two small things in the code. A caller's own
cache that has `admit` and no `release` replaced the failure being
propagated with an AttributeError. A clock object whose time zone reports
no offset was still treated as aware. Six mutants inside the delta survived
the 64 tests, all in the new guard and the clock handling: the guard
narrowed to ordinary errors, the guard narrowed to its first statement, an
aware clock re-labelled as UTC, a naive clock read in another zone, the
pending id set too late in the receive loop, and one uninitialised name.

**After the fourth review, on the branch:** the two small code changes, and
a test for each of the six survivors. Seventy tests, fifteen through the
real `main()` receive loop; 102 mutants, all killed.

**Fifth independent review, 2026-10-01:** one reviewer read that last change
and then the whole branch cold, against the README and the contract. Its
verdict was that the branch is ready to merge and that nothing remaining
should hold a command-path merge. It found no defect in the code. Through
the real `main()` loop, in all 24 combinations of profile L, M and H, JSON
and CBOR output, CoT egress on and off and strict validation on and off, a
copy of a delivered command was never forwarded, and a corrected copy of
an undelivered one always was. It left three small things: the `release`
docstring listed three of its five callers, the README said "forwarded"
where the code comment said "admitted", and two tests of the naive-clock
handling could not fail on a machine whose local zone is UTC, which is
what continuous integration runs. All three are corrected on the branch,
with a test for a clock whose zone reports no offset. Seventy-one tests,
fifteen through the real `main()` receive loop; 104 mutants, all killed.

A reader deciding on the merge should know that the first four reviews
each found something, and that what they found fell from a standing
refusal of all commands, in the first, to error-path and test-coverage
points, in the fourth. What was changed after the fifth is a docstring,
one word of the README and tests.

**Left to the maintainer, with the merge:**

1. Whether the duty in Section 13.2 expires. The branch releases a `task_id`
   at the end of its hold and then admits the same id as a new command, so a
   producer that re-issues one task under one `task_id` after that hold has
   it forwarded again. The other reading holds an id for as long as the
   gateway can remember it. Section 13.2 sets no time bound, and Section
   4.10 calls a command "TTL-bound, idempotent" without saying which governs
   after the TTL; the text does not decide between the readings, and the
   answer may belong in the contract's guidance. A middle course,
   lengthening the hold whenever a later copy arrives, was built in the
   first revision and withdrawn in the second, because it let any sender of
   copies keep ids held without limit.
2. Whether refusing a command because of the length of its validity is
   acceptable, and whether one day is the right default. The alternative
   accepts any validity and accepts that a full cache refuses every command
   until a restart.
3. Whether refusing a command because a validity anchor is unreadable is
   acceptable. The alternative forwards a command whose validity the
   gateway cannot bound.
4. Whether the documents should say how `valid_from_ts` relates to
   `event.ts` and `valid_for_ms`. The field has no rule today; the branch
   holds for every reading.
   Noted 2026-11-17: contract 7.8 answered this on 2026-11-02 (ead775e).
   The window begins at `valid_from_ts` when present, otherwise at
   `event.ts`, and ends `valid_for_ms` after that start.
5. Whether held ids must survive a restart.
6. Whether the gateway should refuse a command whose validity has already
   ended, as described above. `docs/zmeta_mqtt_binding_guidance.md` says
   "expired commands are rejected, not executed late" and names no actor;
   the reference gateway does not reject them.

## Cycle G1 — 2026-10-02 (the reference gateway's memory)

A candidate left open by the pre-cut review of 2026-07-27: the gateway's
validation state keeps every forwarded event for as long as the process
runs. It was deferred then because bounding it is behavior-visible. It was
measured on 2026-10-01 and built on a branch on 2026-10-02.

### G1-01 — A memory bound changes which lineage parents resolve · **OPEN (built on `exp/gateway-state-bound`; the merge and twelve questions are the maintainer's)**

**Observed:** the lineage check resolves a parent by looking it up among
the events this gateway has accepted. With no bound, every parent the
process ever accepted resolves, and the process grows without limit: 488
MB after 100,000 copies of a 781-byte example event. With a bound, the
state stays between 16 and 19 MB at 65,536 entries, with a peak of 23 MB
while its tables are rebuilt, and a parent older than the index no longer
resolves.

**The tension:** design gate 3 on both sides, and the bound loses one
refusal. The lineage check says two things about a parent it finds: it
resolves, or its type is not allowed, which is a refusal. About a parent it
does not find it can only say unresolved, which the shipped policy ignores
at profile L and warns on at M and H. A bound therefore turns one refusal
into a pass, except under `strict_validation` at M and H, where the
unresolved warning refuses the event. An event citing a parent of the wrong
type is refused while that parent is in the index, and once the parent has
left it is forwarded, with a warning at M and H and with nothing at L. A
producer can force that by sending as many events as the index holds, and
ordinary traffic does it with no intent: about 27 minutes at the default
size and 40 events a second. The first draft of this entry said the bound
"launders nothing"; an independent review showed the sequence, and the
sentence was wrong. The same refusal could already be avoided by a cheaper
route that the bound does not change: an event that reuses a forwarded
command's `event_id` replaces the type the store holds for that id
(handoff, current gaps, item 10). That lowers the weight of what the bound
gives up and does not remove it. Against the loss: the refusal never held
for a parent sent before a restart or through another gateway, the
command-evidence index made the same trade on 2026-07-27 and says so in its
policy file, and the unbounded store bought the refusal at a cost no
deployment was told about, a gateway that has to be restarted, at which
point every parent is forgotten at once. A correct producer whose parent
has aged out also looks the same as one citing an id that never existed,
and under `strict_validation` at profiles M and H its event is refused.

**Built, pending the maintainer's review:** a bounded index of `event_type`
and `event_subtype`, oldest dropped first; an id longer than 64 characters
kept as a 16-byte digest, so the bound is on bytes as well as entries; the
size is a gateway setting with a default of 65,536, a ceiling of 1,048,576,
and no value that removes the bound; a dropped parent is
`LINEAGE_PARENT_UNRESOLVED` under the existing policy mode; the offline
tools keep the unbounded state. No policy file, schema or reason code
changed. Two tests pin the lost refusal so that it cannot be forgotten.

**Questions that go with the merge:**

1. Is 65,536 the right default? At 40 events a second it covers about 27
   minutes. A slow track whose STATE_EVENT cites the previous one after a
   longer gap draws the warning.
2. Is the lost refusal acceptable as built? `policy/lineage.yaml` could
   carry the note `policy/command-evidence.yaml` carries, recommending
   `reject` for an unresolved parent where the type check has to hold. That
   is a policy-file change and was not made here.
3. Should the diagnostic tell a parent that left the index from one never
   seen? A second store of dropped ids would be the growth this change
   removes. Two options need no growing store: event ids are UUIDv7, so a
   cited id's embedded time could be compared with the oldest entry (that
   time is the producer's claim, and the diagnostic would have to say so);
   or a fixed-size filter of dropped ids, which can answer wrongly at a
   known rate.
4. Is a setting the right home? The command-evidence index is sized in the
   policy pack, where the value is hash-pinned and travels with the
   contract hash. This one is sized in the gateway config, as an operating
   limit of one process.
5. Should a gateway be able to run without the bound? As built it cannot.
6. Should `ValidationState()` be bounded unless a caller opts out? As
   built only the reference gateway's `main()` passes the cap. A program
   that imports `process_message` and builds its own state is unbounded
   until it passes one.
7. Should the two index sizes be tied? At the shipped defaults a command
   citing a parent 5,000 events old is resolved by the lineage check and
   unresolved by the command-evidence check, whose index holds 4,096. With
   the event index set below 4,096 the reverse happens. The second
   reviewer ran both.
8. Should the gateway fill the two task-id sets at all? It never reads
   them. They are bounded and digested here so that a caller of
   `validate_deduplication` on a bounded state still gets an answer.
9. Should the per-source timing stores be bounded, and by what rule? A
   quiet source's last TIME_STATUS has to outlive the events around it, so
   the event index's rule does not fit. `timing_sources` is written and
   never read.
10. Should the metrics report how full the index is and how many entries
    it has dropped? An operator could then tell parents that aged out from
    ids that never existed without any change to the diagnostic.
11. Under `strict_validation` the bound refuses correct events that the
    unbounded store forwarded. Is that acceptable at the default size, or
    should a strict deployment get a larger default or a startup note?
12. Should a refused size say whether it came from the flag or the config
    file, and should the config wizard and the launcher offer the setting?

## Cycle F4 — 2026-10-12 (fielded evidence: a downstream COP's boundary pass and a partner's tactical-network stream)

Four tensions booked at the records pass of 2026-10-12 from the answers
this repository's session gave downstream between 2026-10-05 and
2026-10-12 (a COP's UI/UX rework and its boundary pass; a partner's JREAP
PLI stream, found on 2026-10-12 to be Link 16 J-series words in a vendor
wrapper). Each is recorded as a tension for the maintainer; none changes a
document. The private session records carry the full readings and their
refutations, and, for F4-02, the recommendation that step 3 of the protocol
asks for; F4-01, F4-03 and F4-04 are booked for the maintainer without one.

### F4-01 — A deterministic detection has no named class between measured fact and inference · **OPEN — for the maintainer**

**Observed:** on 2026-10-05 a downstream COP asked how a satellite
fire-detection product (described downstream as a deterministic radiometric
threshold; its algorithm basis is to be verified before a producer is built)
enters ZMeta. The contract defines the layers by method:
"Inferences are algorithmic or analytic claims derived from observations."
(section 1, the operating model), and 7.4's raw-data distinction says "AI detections or
classifications derived from raw observations are INFERENCE_EVENTs." The
advisory crosswalk routes the deterministic `geofence_alert` to
INFERENCE_EVENT as "an analytic claim derived from observations (contract
7.5)". The maintainer's recorded example of 2026-09-01, held in the COP's
provenance record, draws the line at AI or ML. The first answer sent
downstream dropped the word "AI" from 7.4 and reversed that example; it was
withdrawn and corrected the same day.

**The tension:** the contract's definition is "algorithmic or analytic",
wider than AI or ML, and no text names a deterministic, non-learned
detection as a class of its own; contract 11.1 reads with that definition,
placing an analytic process inside the inference layer
("`payload.model.name` identifies the model or analytic process."); the
crosswalk's `eo_detection` row says "A "detection" bundles two ZMeta
letters." while its `rf_detection` and `sonar_detection` rows route those
detections to `OBSERVATION_EVENT`. The
reading given, recorded as a reading:
the product splits into an IR observation candidate (the radiometry) and an
INFERENCE_EVENT (the fire call with its confidence); 7.4's observation rules
and the gateway's payload denylist bar confidence on the observation
("Top-level `confidence` is prohibited."; 11.2: model confidence
"is not truth. It is also not observation quality"; the reference gateway's
observation denylist in `policy/semantics.yaml` lists `confidence`).

**Decision:** none here. The AI-or-ML line against "algorithmic or analytic
claims" is the maintainer's to settle. Guidance gap (af) is booked in the
handoff.

### F4-02 — A cooperative broadcast received by relay: the routing table, the crosswalk and contract 24.4 pull apart · **OPEN — for the maintainer (guidance gap (z))**

**Observed:** on 2026-10-09 a partner offered a tactical-network PLI
stream for an adapter. The routing table in `adapters/AUTHORING.md` sends
"Cooperative-broadcast decoded telemetry (ADS-B, AIS, rtl_433-class
decoders)" to `OBSERVATION_EVENT` (NETWORK) and "External tactical tracks"
to `STATE_EVENT` + promotion; the shipped ADS-B and AIS adapters emit
observations, and the track projector uses their identifiers as its stock
identity paths. The advisory crosswalk's row for `ais_track`, `adsb_track`,
`external_track` and external C2 or COP track feeds routes them to
`STATE_EVENT` "via the contract 4.5.1 external-promotion path" and says
"AIS, ADS-B, CoT, JREAP, and vendor COP tracks are external reports or lossy
projections, not measurements your sensor made."; the correlation pattern
says "AIS, ADS-B, Link-16-style feeds, CoT/TAK tracks, and vendor COP
reports are lossy external reports, not sensor observations." and admits
such reports "never as a fusion identity source without that evidence".
Contract 24.4 lists "OBSERVATION_EVENT/NETWORK_REPORT or equivalent
external-report evidence subtype." among what stays future until a version
branch, schema, policy and conformance tests are approved, and 4.5.1
anticipates an external report with no ZMeta parent.

**The tension:** the advisory documents call AIS, ADS-B, JREAP and
Link-16-style feeds external reports, "not sensor observations" and "not
measurements your sensor made", while the routing table and the shipped
ADS-B and AIS adapters emit cooperative broadcasts as observations; no
governed text gives a test that separates a receiver's own decode from a
relayed self-report; and the parentless case 4.5.1 provides for cannot be
emitted by the shipped promotion paths without a parent (guidance gap (z),
booked 2026-10-02). The reading given on 2026-10-09, as a reading: the
documents put the partner's stream on the promotion side.

**Decision:** none here. The maintainer chose on 2026-10-09 to decide gap
(z); the options are drafted in the private session record and go to him
after their refutation. Until then the adapter emits nothing as ZMeta.

### F4-03 — A shipped adapter stamps a source's send time as `event.ts` · **OPEN — for the maintainer**

**Observed:** contract 5.1 (locked): "`event.ts` represents time of
observation, capture, or validity. It does not represent publish time,
transmit time, or receive time." The SAPIENT ingress adapter's README says
its `event.ts` "inherits the unmeasured capture→send gap" and labels it:
"`coerce_timing_quality()` supplies the deliberately degraded
`UNKNOWN`/`UNSYNCED` fallback, then `est_error_ms` is widened by the
registration-declared `maximum_latency`". The partner's
stream of 2026-10-12 carries one transmit-clock value per message in its
vendor wrapper, stamped by the sender's replayer; whether the Link 16 words
inside carry a per-track time is the controlled standard's to say.

**The tension:** a shipped practice sits in tension with a locked clause,
and a format whose only defined time is a transmit clock would make it
decisive: the reading given on 2026-10-09 takes the report's own time of
position when the format carries a full, defined one and otherwise refuses
the record, which would refuse that whole stream if the words carry none.

**Decision:** none here. Whether an adapter may stamp a source's send time,
and under what timing-quality label, is the maintainer's; for the partner's
adapter, on 2026-10-09 he chose to decide it when the data is seen, the
refuse default holding until then. A reading, not a ruling: the answer
depends on gap (z), because 5.1
reads `event.ts` by event type.

### F4-04 — In-place caps on an admitted event against the locked replacement rule · **DECIDED 2026-11-02 (a projection that keeps the `event_id`, provided the record names the mode and carries the replaced values)**

**Observed:** at its pinned release, v1.1.25, a downstream COP's design
reads events that a reference gateway forwards when a deployment selects the
quarantine mode for external promotion (the reference policy's mode is
`reject`) in the gateway's default non-strict validation (under
`--strict-validation` the event is refused): confidence capped at 0.25 and
`valid_for_ms` at 1000 inside the forwarded event, beside a
`payload.extensions.risk_adjudication` record that
names the mode and the caps.
Section 4.2 (locked) counts "replacement of source-authored fields" among
the changes that require "a new event with a new `event_id` and lineage";
3.4 says adapters and gateways "Preserve source-authored semantic fields
when projecting or forwarding."; 4.5.1 requires that "Degrade/quarantine
modes MUST reduce confidence, shorten TTL, cap usable trust, or otherwise
make the accepted state visibly lower authority than a clean promoted
state."; 4.2's own projection list lets a profile export ("Profile exports
MAY be represented as projections of the same event when they only:")
"Conservatively lower `confidence` or `valid_for_ms` to reflect export-path
degradation." while keeping its `event_id`, and 3.3's `degrade` action is
"forward the event with reduced/capped confidence, shortened/capped
`payload.valid_for_ms`, route/display limits, or equivalent visible
effects".

**The tension:** 4.2 both counts replacement of a source-authored field as a
new event and allows a profile export projected from the same event to lower
`confidence` or `valid_for_ms` conservatively to reflect export-path
degradation; 4.5.1 requires that the accepted state be made "visibly lower
authority" under degrade and quarantine modes, by a reduction, a cap on
usable trust "or otherwise"; 3.3 names `degrade` as a policy action, and 3.4
requires preservation. The caps such an event carries, 0.25 and 1000, are
the reference policy's quarantine values
(`policy/producer-authority.yaml`, `confidence_cap` and `valid_for_ms_cap`)
applied at admission. Whether a cap applied at admission is the "export-path
degradation" 4.2 allows on the same event, and whether the source-authored
value travels with the capped one, no text says; the `risk_adjudication`
record names the cap, not the source's value, and the COP's design prints
the capped values as the gateway's.

**Decision (2026-11-02):** taken by the maintainer in the repository's
session on the evidence put to him first (the carried-list pass of
2026-10-29, refuted with a seeded error on 2026-11-02; the texts were read
as silent on admission caps, so the sentence is his choice and the texts
carried no reading of their own). Section 4.5.1 gains one bullet: a reduction of
`confidence` or `valid_for_ms` applied at admission under a declared
degrade or quarantine mode is a projection of the same event under
Section 4.2 and keeps its `event_id`, provided the policy-scoped record on
the accepted event names the mode and carries the values it replaced; a
reduction whose record lacks either is a replacement and requires a new
event (the second sentence read "carries neither" until the branch's
seeded refuter showed that a record naming the mode without the values,
the shape of every timing record then shipped, fell between the two
sentences; "lacks either" is his selection of 2026-11-02). A contract 2.1
patch, the maintainer concurring on 2026-11-02: it decides a case the text
left open without redefining a field, and the condition it adds is the one
gate 3 (no laundering) needs, the producer's own figure visible beside the
cap. The reference gateway's `risk_adjudication` record carries
`confidence_claimed` and `valid_for_ms_claimed` under `effects` for the
values a cap or reduction changed, on the promotion paths and on both
timing-degrade paths (the validators' and the gateway's failure mode),
each with a test seen failing first; a reduction factor below 1, which
would raise a value, is declined on every path and the promotion record
says so under `reduction_declined` rather than report a reduction that
did not run. The records chain: each carries the value its own step
replaced, so the producer's figure for a member is the claimed value in
the first record that carries that member, and the event's own value when
no record does. Three things are booked, not built here: a validator
check that flags an accepted event whose record lacks the mode or the
replaced values (the sentence's replacement case), with a governed code
through the registry route and its must-fail and must-pass vectors; a
configuration lint that refuses a reduction factor below 1 at load; and a
clause in 4.2 pointing to this bullet, for the maintainer's word. A
downstream boundary's check 4 may now admit an in-place cap
that carries the claimed values (its lane, at its re-pin). The
lock-baseline contract anchor moves with a dated note; no schema or policy
byte changes.

Dated 2026-11-11: the clause in 4.2 pointing to this bullet landed on the
maintainer's selection of that day (branch
`wave/contract-4-2-clause-2026-11`), as three lines after "Such projections
preserve the original `event_id`.": a clarification under 2.1 that changes
no rule. The validator check and the configuration lint above stay booked.

Dated 2026-11-12: the seeded review of that branch noted a tension the
clause inherits. The list in 4.2 of what a projection of the same event
may add holds "Add non-semantic export metadata, such as `profile`." and
the gateway's receipt and publish stamps, while 4.5.1 requires "the
policy-scoped record on the accepted event" and says that external
promotion metadata "is not same-event profile projection metadata". The
clause in 4.2 reaches that record only through "on the condition stated
there"; it adds no requirement of its own. No change is asked here; the
tension is logged so that the pattern on 4.2's list stays visible.

## Cycle F5 — 2026-10-23 (fielded evidence: a consumer's federation path read on 2026-10-19)

One tension, found while reading what a consumer's federation path would
send through this adapter's released projection, and resolved on the
maintainer's go of 2026-10-19 as adapter hardening. The private session
records carry the read and its corrections; no partner, host or position
appears here.

### F5-01 — The projection trusts a position and a name it never validated · **CHANGED 2026-10-23 (two refusals added; the third case already closed 2026-10-01)**

**Observed:** the CoT egress projection's contract is that it projects
validated events, and every path through the reference gateway validates
first. A consumer that translates a dialect itself and imports the
projection at its pin (v1.1.25) never meets the validator. Read against
that path on 2026-10-19: a position outside the schema's bounds (a maritime
"position not available" sentinel of 91/181 among them) left as well-formed
CoT at an impossible place; a callsign or uid of any length left as given;
and a character XML 1.0 forbids in an identity attribute left as a document
no parser reads. The consumer's own counts over about four hours of its
stream that day found no position out of range and, among callsigns, no
character outside XML 1.0's set and none near the bound; uids were not
counted. On what was counted the gaps are latent.

**The tension:** design gate 3 (no laundering) and gate 4 (egress is a
projection of a validated event) both assume the event was validated, and
an adapter that renders whatever it is handed launders by omission when it
is called outside that assumption. The honest fix is refusal, the
projection's documented signal, never a repaired value: a position moved
into range is a position the event never claimed, a cut uid is a different
identity, and a cut callsign is a repaired display claim.

**Decision:** the projection refuses a `lat` beyond ±90 or a `lon` beyond
±180, and a callsign or uid longer than `max_name_chars` (default 256, the
adapter's deployment default; no CoT or TAK document states a limit), the
derived `Track <uid>` callsign counted as written. The third case was found
already closed on `develop` by the 2026-10-01 standard-profile hardening
(the output is parsed and refused when it does not read; `cds` has refused
it since v1.1.26), so the branch adds no code for it and records the per-tag
state: open at v1.1.25, which has no `cds` profile, and at v1.1.26 on the
standard path until the next cut. Twelve of the fourteen guard tests fail
on `develop` with only the name constant defined there, and the two
boundary cases pass as the positive control; every example `STATE_EVENT`
projects byte for byte as before under both profiles.
The branch changes no live path until a cut and a consumer's re-pin; the
consumer's own range check and the producers' ingress guards stay theirs.
Left to the maintainer with the branch: whether a display string past the
bound should instead be cut with a stated marker; and three behaviours that
predate the branch, whether a `track_id` that is not text (which raises out
of `_esc` at every tag), a present null callsign (written as `None`) and an
integer beyond float range (which raises in the point-value check) should
refuse instead, and whether the `cds` profile should stop rewriting an
in-range Decimal through a float (`_plain_decimal`).

## Cycle F6 — 2026-11-02 (a consumer's question of 2026-10-19: is `heading_deg` the course or the body heading)

One tension, raised by a downstream COP reading the reference projector's
and the MAVLink template's events side by side, and resolved by the
maintainer's selections of 2026-10-28 and 2026-11-02. The private session
records (a ruling in five revisions, three of them refuted with a seeded
error, and the branch's preparation record) carry the evidence; no partner,
host or position appears here.

### F6-01 — `heading_deg` had a frame and a range, and no text said which angle it is · **DECIDED 2026-11-02 (the course over ground; the MAVLink template made conformant)**

**Observed:** contract 7.6 lists `estimated_state.heading_deg` and 7.7
`payload.heading_deg`, each beside `speed_mps`, and 6.4 gives bearings and
headings their frame and range, but no text said whether the member is the
course over ground or the direction the body points. The shipped sources
disagreed. The reference track projector fills it from the ADS-B `track`
(a ground track), the CoT egress writes it to `<track course>` and the
SAPIENT egress decomposes it with `speed_mps` into a ground velocity: a
course in all three (the JREAP egress drops the member). The MAVLink
template filled it from `GLOBAL_POSITION_INT.hdg`, the autopilot's yaw,
when a caller asserted a true-north frame: a body angle, and for its own
README example's inputs (nose at 135 degrees while moving north, lineage
supplied) a course claim the telemetry contradicts. A consumer asked which
one the member is on 2026-10-19.

**The tension:** two compliant implementations could read one event
differently, the threshold contract 2.6 names for a change to the core
text, and design gate 3 (no laundering) is breached while the text stays
silent: a consumer that steers by a yaw, or a display that draws a course
arrow from a body angle, shows a direction the object does not move in.
Contract 2.1 lets a patch tighten conformance around already-defined
semantics and forbids redefining an existing field. The maintainer's
reading, accepted on the record: the member's frame and range were already
defined, and the sentence narrows which true-north angle it is, as the
`last_seen_ts` definition of 2026-10-27 tightened a listed member; 2.1's
prohibitions do not name the making of a previously valid mapping invalid,
and the one shipped mapping the sentence makes non-conformant is an
adapter's choice made under the text's silence, outer-ring under 2.6,
corrected in the same branch. The texts carry the reading as his, not as
their own entailment.

**Decision:** the maintainer selected the course over ground on 2026-10-28
and its wording on 2026-11-02, accepting the 2.1 reading on the record.
Section 6.4 gains one paragraph: `heading_deg` on a `TrackStatePayload` and
in a `FusionPayload.estimated_state` is the course over ground, the
direction of the object's motion over the earth's surface, in the frame and
range above; it is not the direction the body points; a producer that knows
a body heading or yaw and no course omits `heading_deg` and MAY carry the
body value in an explicitly named payload-scoped field such as
`quality.yaw_deg`. The field dictionary says the same. The lock-baseline
contract anchor moves with a dated note; no schema, policy or validator
byte changes. The MAVLink template now derives the course from the ground
velocity at or above a minimum ground speed (a deployment claim, 1.0 m/s by
default) and keeps `hdg` and yaw in `quality` whatever frame the caller
asserts, at adapter version 1.3.0 so the lineage transform tells the two
behaviours apart. The projector and the egress adapters stand as the
defined mapping. A governed discriminator member for the two meanings was
considered and not chosen: the definition makes it unnecessary. Consumers
see the definition at the next cut and their re-pin; until then the
lineage transform is the discriminator.

## Cycle F7 — 2026-11-02 (the rebuild ruling's hazards 1 and 3: a decode that chooses)

One tension, booked by the boundary-rebuild ruling of 2026-10-13 for the
maintainer and decided by his selection of 2026-11-02. The private session
records (the ruling's eleven revisions, the carried-list evidence pass of
2026-10-29 and its seeded refutation) carry the evidence; no partner, host or
position appears here.

### F7-01 — The reference decoders chose silently between two readings of one datagram · **DECIDED 2026-11-02 (refuse under `DECODE_AMBIGUOUS`)**

**Observed:** `json.loads` resolves a duplicate key to its last value, so an
object carrying any key twice, an identity member among them, decoded to one
value with no trace of the other. The reference protobuf decoder skipped a
field number the schema does not define at a message level and a known field
carrying a wire type the schema does not use for it, so the member the
producer sent was dropped, and it kept the last of a repeated field, so a
second `source` block replaced the first; the message decoded clean. The
gateway then validated and forwarded the result. A downstream boundary's
ratified design (2026-10-12, amended 2026-10-13; not yet built as code, by
its own record) refuses the JSON case to quarantine under its interim and
applies the same interim to a protobuf lane it does not enable; the one
duplicate-key refusal in that repository's code today is its state sender's
own `refused_json`, itself marked proposed and not deployed.

**The tension:** a decode that chose between two values, or dropped a
member, produced an event the producer did not send, and forwarding it
made every consumer behind the gateway agree on the gateway's choice. The
compact mapping's value-model clause reads against fabricating canonical
content on its lane (its refusal there is guidance the ruling left to the
maintainer); the JSON documents are silent on duplicates; design gate 3 (no
laundering) and contract 3.4 (preserve source-authored fields; schema
acceptance is not semantic authorization) read against forwarding
fabricated content with a label. The JSON documents' silence left a gap the
reference filled by choosing; it granted no permission to choose.

**Decision:** the maintainer selected refusal with a governed code, and on
the branch's seeded refutation three further words: the post-lock route for
the code, protobuf repeated fields in scope, the rule stated in the protobuf
encoding specification. The reference decoders refuse a duplicate JSON key,
and an unknown, mistyped or repeated (non-repeatable) protobuf field at
every message level, and the gateway reports the refusal under the new
diagnostic code `DECODE_AMBIGUOUS` (severity fail), minted through the
registry route on the post-lock path of 2026-08-09: `policy/violation-codes.yaml`,
`policy/semantics.yaml` (the allowlist and the `schema_violation_v1_0_wire_fallback`
row to SCHEMA_INVALID, the decode-stage legacy code), the 1.1.0 schema's
reason-code enum only (the locked v1.0 enum does not grow; its anchors
returned to 1d2d8416 in the branch's second commit), the guidance entry,
`spec/protobuf-encoding.md`'s decoder bounds (the rule and its chosen costs: a
later schema revision's fields are refused by a decoder on this one until the
decoder is revised; a generated parser accepts a repeated field this decoder
refuses), and three
encoding-negative fixtures. Malformed bytes are reported as malformed, field
by field, before the ambiguity check; a caller that must read an ambiguous
message for forensics asks `zmeta_proto.loads` for `unknown_fields="skip"`
by name (last-wins throughout, payload JSON included), and the gateway never
does. The producer-side validator, the explainer and the two sender tools
read JSON the same way (the senders refuse to re-encode a duplicate key into
a binary lane; the JSON lane sends the bytes verbatim and the gateway
decides). The rule binds the reference decoders; a consumer that parses the
bytes itself is its own decoder, and native vendor input read by the ingress
adapters under `adapters/ingress/` by the vendor's grammar is outside it. The
downstream boundary's interim and the reference's rule now agree for JSON; it
may map its own code to this one at its re-pin. Left open, booked in the
handoff: a contract sentence for the JSON duplicate-key rule (his word; the
JSON documents are silent); duplicate map keys on the CBOR and compact lanes,
which this repository's `zmeta_cbor` (the reference CBOR path) and the cbor2
fallback both resolve last-wins (a change to `zmeta_cbor` here; cbor2 offers
no hook); trailing CBOR bytes, which `zmeta_cbor` already refuses and only
the cbor2 fallback ignores. Hazard 8 of the
same ruling (digits a binary64 cannot hold) was decided with C1-07 on
2026-11-02.

**Note added 2026-11-10 (the entry above is left as written):** the
contract sentence this entry left open has landed, on the maintainer's
selection of 2026-11-10. Contract 3.5 now says that a JSON text in which
one object repeats a member name, at any depth, does not decode to one
canonical event and is not a valid encoded event. The entry says the rule
"binds the reference decoders; a consumer that parses the bytes itself is
its own decoder". For a duplicate JSON key that no longer holds: a
contract sentence binds every implementation, so a consumer whose own
parser keeps the last value is non-conforming on such a text. That reaches
a member repeated inside a protobuf message's `payload_json`, which is a
JSON text. The protobuf field cases (an unknown field, a mistyped one, a
repeated non-repeatable one) stay as the entry describes them, a rule of
the reference decoders. Four more reference tools read JSON through the
refusing reader in the same change (`tools/check_compat.py`,
`tools/validate_examples.py`, `tools/validate_bad_events.py`,
`tools/validate_conformance.py`). Eight other tools, the gateway's
self-test reader and three development harnesses still read event or
fixture JSON to its last value and are booked. Duplicate map keys on the
CBOR and compact lanes, and trailing CBOR bytes on the cbor2 fallback, stay
booked as the entry left them.

**Note added 2026-11-16 (the entry above is left as written):** the `auto`
input lane's refusal follows the maintainer's selection of 2026-11-16 on
finding S2 of the pre-cut range review of 2026-11-14. After the strict
protobuf decode refuses a datagram as ambiguous, the `auto` lane reports
`DECODE_AMBIGUOUS` only when the datagram is one whole protobuf message,
every key valid and every field complete to its last byte, whose top-level
field numbers include 2, 3 and 4, whatever their wire types, and any other
datagram reads `SCHEMA_INVALID`. A message the strict decoder
refuses as ambiguous that is also cut short or malformed at its top level
after the refused field, or lacks field 2, 3 or 4, reads `SCHEMA_INVALID` on
the `auto` lane and `DECODE_AMBIGUOUS` on the `proto` lane. A complete event
with a stray, mistyped or repeated field reads `DECODE_AMBIGUOUS` on both.

## Cycle F8 — 2026-11-09 (a wire form whose typed fields hold less than the projection writes)

Two tensions met while building the TAK Protocol Version 1 egress adapter
(`adapters/egress/tak_protocol/`), a wire step over the CoT projection, on
the maintainer's selection of 2026-11-09. In both the build implemented what
the documents already permit (protocol step 1) and the entries are OPEN for
the separate adjudication pass (step 4); they are recorded because the same
pressure will return with every binary wire form the egress set grows into.

Both entries were adjudicated on 2026-11-10 and are HELD-FIRM. The paragraph
above stands as it was written on 2026-11-09.

### F8-01 — The typed `PrecisionLocation` message cannot carry the ellipse the CoT projection writes · **HELD-FIRM 2026-11-10 (the element travels whole in `xmlDetail`; no typed election)**

**Observed:** TAK Protocol Version 1 types six detail children. Its
`PrecisionLocation` message has two fields, `geopointsrc` and `altsrc`. The
CoT projection's `<precisionlocation>` also carries `ellipse_major`,
`ellipse_minor` and `ellipse_angle` (it writes the element only when a
position source is configured and the event carries an ellipse with a
`semi_major`): the one
structured place the projection carries the uncertainty's shape rather than
its circular bound, the standard profile's `remarks` carrying it as text. The
`takproto` package, the common Python encoder, types the
element and drops the other attributes without a word. A reader of the typed
field alone would see a position source and no ellipse; nothing would say an
ellipse had been written.

**The tension:** a typed consumer reads the typed field, and design gate 5
(structure is authoritative) names CoT's `<detail>` sub-elements as the
structured form, which an element in `xmlDetail` still is; design gate 3 (no
laundering) and contract 3.4 (preserve source-authored fields) forbid
dropping the attributes in silence. The wire form offers no carrier that is
both typed and whole.

**The build's reading, for adjudication:** the documents permit the whole
element in `xmlDetail`, so that is what the build does. A typed child goes to
its typed field only when the typed message carries the element whole (every
attribute has a field, none is empty, every numeric field present, no text,
no children); otherwise the element travels whole in `xmlDetail`, where a
reader that rebuilds `<detail>` sees it as it was written. The cost is named
in the adapter README: a consumer that reads only the typed field sees
nothing for such an event. The same rule sends a `<contact>` with a `phone`
attribute, an empty attribute (proto3 cannot tell an empty string from an
absent one), or a `<track>` with one of its two numbers (an absent number
would read back as 0) whole into `xmlDetail`. A typed element whose numeric
attribute is not a number, and two elements of one typed kind that both
qualify for the typed field, refuse the event rather than choose. The
question for the pass is whether a deployment may elect the typed field and
the ellipse's loss by name, as the `cds` profile elects other losses. The
pattern to watch is a binary standard whose typed vocabulary is narrower
than CoT's attribute space; MISB ST 0601 and ASTERIX will meet it next with
no `xmlDetail` to fall back on, and there the answer is the loss register.

**Note added 2026-11-10 (the entry above is left as written):** two
behaviours it describes changed on 2026-11-10, after a review read the
adapter against the published `.proto` files. The published sender rule
keeps an element in the XML, and leaves its message field unpopulated, when
the element appears more times than the field holds or when mapping it
fails. So two elements of one typed kind, and a typed element whose numeric
attribute is not a number, now travel in `xmlDetail` and the event is sent,
where both refused the event before. The published messages also mark every
item required unless noted, and note only the contact's `endpoint` as
optional, so a typed child with any other item left out travels whole in
`xmlDetail`. The tension this entry records, a typed field that cannot
carry the ellipse, is unchanged, and so is the entry's status.

**Decision (2026-11-10):** taken by the maintainer in the repository's
session on the evidence put to him first (this entry and the adapter
README's statement of the cost). The note above was written with the
adapter change, before this decision was recorded. The build's reading
stands: a typed child goes to its typed field only when the typed message
carries the element whole, and otherwise the element travels whole in
`xmlDetail`. No election key is added. The entry re-opens only on new
evidence, which a consumer that needs the typed field would be. The pattern
stays on watch for MISB ST 0601 and ASTERIX, which have no `xmlDetail` to
fall back on; there the answer is the loss register.

### F8-02 — Millisecond times on a wire for a projection that writes microseconds · **HELD-FIRM 2026-11-10 (the validity end floors, never rounds; the guide rule is written with the next coarser-time wire)**

**Observed:** the protobuf times are unsigned milliseconds since the epoch;
the CoT projection writes `time`, `start` and `stale` to the microsecond.
Rounding to the nearest millisecond would move `stale` later than the
event's own claim, by up to half a millisecond, whenever the dropped
microseconds reach five hundred (times built from a whole-millisecond `ts`
and `valid_for_ms` carry none; a producer's own microseconds may).

**The tension:** contract 4.2 lets a projection lower a validity and never
raise it; contract 14 requires a display projection to preserve
`valid_for_ms` as stale behaviour. A sub-millisecond lengthening is
immaterial to any display and would be the simplest code.

**The build's reading, for adjudication:** the documents permit the floor at
no cost, so the adapter floors every time: `stale` is never later than the
claim and `time` and `start` never move forward. A mutant that rounds fails
the suite (the time test). A time before 1970 has no unsigned representation
and refuses rather than wraps. The question for the pass is only whether the
rule is stated once for every wire form with coarser time (ASTERIX's 1/128 s
next), so each adapter applies it and says so.

**Decision (2026-11-10):** taken by the maintainer in the repository's
session on the evidence put to him first (this entry, the time test and its
rounding mutant, and the second occurrence below). The floor stands in the
TAK Protocol adapter. Contract 4.2 lets a projection lower `valid_for_ms`
and requires a new event for an increase in TTL, so the end of a validity
never moves later. The guide rule is written with the next wire form that
carries a validity in coarser time, and is scoped to that requirement. The
entry re-opens only on new evidence, which a wire form on which the floor
itself misstates a validity would be.

**Second occurrence, recorded 2026-11-10:** the SAPIENT egress writes the
event's own time into the timestamp part of its report identifier in
milliseconds and rounds it
(`adapters/egress/sapient/zmeta_state_to_sapient_detection.py`). That
carrier is an event time and not a validity, so the validity rule of
contract 4.2 is not broken and the adapter is unchanged. The same section
lets a projection reduce numeric precision and names no direction for the
reduction, so the two adapters differ on an event time and neither breaks
it.

## Cycle F9 — 2026-11-10 (rulings of 2026-11-08 on a consumer's design for looking up an observed identifier in outside sources)

One tension met on 2026-11-08 while ruling on a consumer's design for looking
up an observed identifier in information sources outside its own sensors.
Nothing was built in this repository. The same rulings led to two registry
entries on 2026-11-10 (`OSINT`, rejected, and `COLLECT_EXTERNAL_RECORDS`,
reserved) and to the advisory note `docs/zmeta_enrichment_results_note.md`,
each on the maintainer's selection of that day. The entry is OPEN for the
separate adjudication pass (step 4) and is recorded so that the next
deployment to meet the same pressure is counted.

### F9-01 — A summary over several lookup results is fusion-shaped without a track · **OPEN 2026-11-10 (ruled to an INFERENCE_EVENT that cites observations; adjudication at the next pass)**

**Observed:** a lookup yields one INFERENCE_EVENT with `inference_type`
ASSOCIATION per source per query. The design then wants one summary claim
about the entity, composed from several of those results. FUSION_EVENT is
bound to a track: its payload carries a required `track_id` and `members`
(contract 7.6). An INFERENCE_EVENT "MUST reference upstream observations
through lineage" (contract 7.5), and the reference `policy/lineage.yaml`
admits OBSERVATION_EVENT as the only parent type of an INFERENCE_EVENT, so a
summary cannot name the results it was composed from as lineage parents.

**The tension:** the summary combines several derived claims, which is what
fusion does, and it concerns an entity that has no track. Design gate 3 (no
laundering) wants the summary's dependence on the per-source results to stay
explicit and filterable. Design gate 1 (alphabet, not dictionary) and the
promotion bar argue against a new event kind, a new subtype or a wider
lineage policy on one deployment's design.

**The ruling's reading, for adjudication:** the documents permit the summary
as an INFERENCE_EVENT whose `lineage.based_on` cites observations. The
result events it was composed from cannot ride in `payload.based_on`: the
lineage check reads that member and, in reject mode, refuses any identifier
that is not in envelope lineage (`policy/lineage.yaml`,
`payload_based_on_subset_mode: reject`), and envelope lineage for an
INFERENCE_EVENT admits observations only. Their identifiers can ride in
another payload-scoped provenance member (contract 9.2), which must not
override envelope lineage and which no lineage check reads. The cost is
that the path from the summary to the per-source inferences is then visible
only in that member. The question for the pass is whether an inference may
cite inferences as parents, or whether a combination without a track needs
a form of its own. The recommendation is that no vocabulary and no lineage
policy moves until a second deployment needs the summary as an event. The
pattern to watch is an analytics producer that composes other producers'
inferences.

## Cycle F10 — 2026-11-10 (a track placed at its sensor, and a wire standard's own fallback rule)

Four tensions met on 2026-11-10: three while ruling on a downstream stack's
camera tracks for a second consumer, and one while fitting the TAK Protocol
Version 1 egress adapter to the published protocol documents. Nothing in the
kernel changed. The first three are OPEN for the separate adjudication pass
(step 4). The fourth was resolved inside the adapter and is recorded as
CHANGED. The four are logged on the maintainer's selection of 2026-11-10.

### F10-01 — A track placed at its sensor's own site · **OPEN 2026-11-10 (ruled for one consumer route from contract 20.3 and 8.3; adjudication at the next pass)**

**Observed:** a camera processor in a downstream stack, in its code as read
on 2026-11-10, builds a STATE_EVENT / TRACK_STATE for every detection. With a
calibration loaded the track's `geo` is the detection's projected ground
position. Without one the `geo` is the camera's own configured site, marked
only by a private payload key that carries the token `CONFIGURED`, with no
uncertainty and the same `confidence`. The stack's own display reads the
key. No file of the stack's STATE events was read. The reference validator
accepts any coordinates on a STATE, so it cannot tell such a track from one
placed on its object. The same stack's EO OBSERVATION_EVENT file holds one
position across all 60,887 of its events, which is what a sensor's own site
looks like; by the stack's own note those observations do not leave it.

**The tension:** B1-01 decided on 2026-08-09 that on an OBSERVATION_EVENT
`payload.geo` is the position of the observation's subject, with the
normative sentence deferred to a governed wave. That entry speaks of
observations. For a track, contract 14 has a display preserve `payload.geo`
"as WGS-84/HAE position" and does not say whose position it is. A
TRACK_STATE requires `geo`, so a producer that has no position for the
object either emits no track or fills the member with something. Design
gate 3 (no laundering) is against a track that looks placed when it is not.
Contract 20.3 ("Extensions must be safe to ignore") is against a private
key that a consumer has to read to place the track correctly.

**The ruling's reading, for adjudication:** the documents guide rather than
decide. A TRACK_STATE's `geo` is where the producer believes the tracked
object is. A fallback to the sensor's site that only a private key marks
does not conform once the event leaves its own stack: the key is not safe to
ignore, and state confidence "MUST account for" a list of inputs that
includes "Observation quality" (contract 8.3). The ruling names two forms.
The first, which it recommends, is that the producer emits no track where it
has no position. The second, under `zmeta_version` 1.1.0, states the area
the sensor covers as `geo.error_ellipse_m` with a lowered `confidence`; it
rests on a condition of the ruling's own (an ellipse that contains the
covered area), it leaves the consumer to draw the area, and the ruling does
not recommend it. The question for the pass is whether the governed wave
that lands B1-01's sentence should also state the referent of a STATE's
`geo`. The EO observation file above is one more row for B1-01's table of
adapters that put the sensor's own position in an observation's `geo`.

### F10-02 — `payload.quality` on a STATE is an open key · **OPEN 2026-11-10 (an enforcement gap; adjudication at the next pass)**

**Observed:** the 1.1.0 schema declares `quality` on `ObservationPayload`
alone, and `TrackStatePayload` admits additional properties. A STATE that
carries `payload.quality.geo_status` with a token outside the vocabulary
passes the reference check, while the coherence arm that refuses a 2D geo
beside `AVAILABLE` does apply to a STATE. The registry allows the quality
block on OBSERVATION_EVENT only. `policy/profile-precision.yaml` lists
`payload.quality.geo_status` as an immutable path with no event-type scope.
Fielded STATE events carry the member: on 2026-11-11 a downstream
consumer's window held 5,152 of 5,295 STATE events with
`quality.geo_status` `VERTICAL_UNAVAILABLE`.

**The tension:** contract 21.1 says the block is for "observations and other
payloads that need machine-readable quality metadata". Contract 21.8 holds a
2D geo and `quality.geo_status` to one coherence rule on any event that
carries both, and the registry's dimensionality entry allows STATE_EVENT. A
STATE may therefore carry the token under that rule, and nothing checks the
token's vocabulary there.

**The reading, for adjudication:** this is a gap in enforcement and not in
vocabulary. The question for the pass is whether the 1.1.0 schema should
declare `quality` on the STATE and FUSION payloads (Class B), or whether the
documents should say that the token is checked on observations only.

### F10-03 — The 2D form's stated purpose against a 2D geo for an estimated position · **OPEN 2026-11-10 (lawful under the rules; adjudication at the next pass)**

**Observed:** contract 21.8 says of the 2D form: "The declaration exists for
sources whose horizontal fix is real and exact while a geometric vertical
does not exist to assert". The rules beneath that sentence do not ask for
exactness, and "`geo.error_ellipse_m` attaches to either form unchanged".
Fielded events use the form for estimates: an EO producer's tracks carry a
2D geo with an error ellipse for positions projected onto the ground from an
image (809 of 809 STATE events of one recorded run), and a downstream
consumer's window held several thousand STATE events with a 2D geo and an
ellipse on 2026-11-10.

**The tension:** the rule text permits a 2D position with an ellipse. The
purpose sentence, and the definition of `VERTICAL_UNAVAILABLE` in 21.1 ("the
horizontal fix is real and exact"), describe a narrower case. A producer of
a ground-projected position has no vertical to assert and a horizontal that
is not exact, and `geo_status` holds one token, so it cannot say both that
the vertical is unavailable and that the horizontal is an estimate.

**The reading, for adjudication:** the form is lawful for an estimate, and
the purpose sentence describes the case that introduced it. The question for
the pass is whether 21.1 and 21.8 should say that a 2D position may be an
estimate with an ellipse, and which token such a position carries.

### F10-04 — A wire standard's own fallback rule against the adapter's refusal · **CHANGED 2026-11-10 (the adapter follows the published rule; nothing is dropped)**

**Observed:** the TAK Protocol Version 1 egress adapter refused a whole
event when a typed detail element carried a numeric attribute that was not a
number, or when two elements of one typed kind both qualified for the typed
field. Where only one of two qualified it typed that one and sent the other
as XML. The published sender rule for the protocol keeps such elements in
the XML and leaves the message field unpopulated, and the published
receiver rule ignores a typed field whose element is also in the XML.

**The tension:** the adapter's rule is to refuse rather than drop or choose.
The target standard defines a carrier that drops nothing, the element as it
was written, and a receiver that follows the standard would have ignored
the one element the adapter did type.

**Changed 2026-11-10** on the maintainer's selection of that day: the
adapter follows the published rule. The elements travel whole in
`xmlDetail` and the event is sent. A refusal remains where the published
schema has no carrier, or requires a value the event lacks. The pattern to
watch for the next wire form: where the target standard defines a lossless
fallback, an adapter uses it. The note under F8-01 records which of that
entry's sentences this changed.

## Cycle F11 — 2026-11-14 (a display format with no validity item)

Three entries from building the ASTERIX CAT062 egress adapter
(`adapters/egress/asterix/`), on the maintainer's selection of 2026-11-14:
two tensions and one finding about the sibling egress adapters. The build
implemented what the documents permit and what ZMeta ruled for it the same
day (protocol step 1), and the entries are OPEN for the separate
adjudication pass (step 4).

### F11-01 — A display format with no item for `valid_for_ms` · **OPEN 2026-11-14 (a registered loss; adjudication at the next pass)**

**Observed:** CAT062 edition 1.21 carries the time of the track state vector
(I062/070) and the ages of the updates behind it (I062/290, I062/295), and no
item for how long the state stays valid. A receiver ages a track by I062/070
under its own rules. `payload.valid_for_ms` therefore has no carrier in the
adapter's record.

**The tension:** contract 14 lists `payload.valid_for_ms` among what
CoT/TAK, JREAP-style tactical track JSON, dashboards and "other display
formats must preserve", as freshness and stale behaviour. A CAT062 record is
such a format and cannot preserve it. The SAPIENT egress meets the same gap,
since its DetectionReport has no TTL or stale field, and registers the loss.

**The build's reading, for adjudication:** the documents guide rather than
decide. Contract 14's sentence on omission names confidence and lineage
("the original ZMeta event remains authoritative"), not validity. The
adapter registers the loss, as the SAPIENT adapter does, and takes no clock
argument, so the encoder stays a pure function; its README says that the
sending deployment must stop sending a track when its validity ends, since
the encoder has no clock, and that the receiver ages a track by I062/070
under its own rules. The question for the pass is
whether contract 14's "must preserve" admits a named loss for a format with
no validity item, or whether such a format needs a sender rule stated in the
contract.

### F11-02 — A mandatory UTC time on a wire with no carrier for timing quality · **DECIDED 2026-11-16 (the allowance stays, split in two declarations of the adapter's configuration)**

**Observed:** CAT062 edition 1.21 has no item for the quality of the time
source, and its I062/070 is mandatory and states the time of the track as
UTC (§5.2.5). Every event of the two corpora the build ran carries
`timing_quality.sync_state` `UNSYNCED`: 809 STATE events of a downstream
producer's recorded run, and 1,680 STATE events projected from live ADS-B
observations.

**The tension:** contract 4.9 says "ZMeta never implies certainty by
omission", and names timing uncertainty among what "must be explicit when
they are relevant to downstream use"; design gate 3 forbids making degraded
data look clean. Contract 14 accepts a projection that omits what its format
cannot carry, and design gate 4 calls projections out lossy. Exported as it
is, a record from an unsynchronized clock reads like one from a disciplined
clock.

**The ruling's reading, for adjudication:** ZMeta ruled for this adapter on
2026-11-14 that an event whose timing is not locked (a `sync_state` other
than exactly `LOCKED`, or no `timing_quality`) is refused, each case with its
own reason, unless the caller passes `allow_degraded_timing=True`, a name
taken from the adapter harness, whose allowance there covers `UNSYNCED`
only. A malformed `timing_quality` is refused whatever the allowance says,
from the seeded review of 2026-11-14. The allowance is the deployment's
choice, made in the open (contract 3.3), and it never opens the risk gate.
The adapter reads no `est_error_ms`, since a timing threshold is a tunable
rule of deployment policy (contract 3.3). The question for the pass is
whether the allowance stays, or the rule tightens to a refusal with none.

**Decision (2026-11-16):** on the maintainer's selection of that day,
the allowance stays, split as ZMeta booked it from the seeded review of
2026-11-14, and the split is built on 2026-11-17. The keyword
`allow_degraded_timing` is removed. The adapter's configuration declares,
beside SAC and SIC, `sync_state_when_absent`, the sync state the
deployment states for events that carry no timing quality (contract 5.3:
a node may expose its timing quality through TIME_STATUS instead of per
event), and `allow_holdover_or_unsynced`, a required boolean that allows a
stated `HOLDOVER` or `UNSYNCED` only. An event with no timing quality and
nothing declared is refused whatever the allowance says. The statement
never applies to an event that states its own timing quality at any
per-event path the reference policy reads; the adapter reads only
`payload.timing_quality`, so an event with no `payload.timing_quality`
whose timing quality sits at another of those paths is refused as absent.
The tension above is why the gate exists, and a record still carries no
mark of the clock's state.

### F11-03 — The egress adapters treat timing quality four ways · **OPEN 2026-11-14 (findings; no change on this branch)**

**Observed:** the JREAP projection drops `payload.timing_quality` and names
the loss in its register. The TAK Protocol Version 1 README names timing
quality absent among the CoT projection's losses. The CoT projection itself
drops it with no mention in its README or its module. None of the three
gates on it. The SAPIENT egress labels a state whose `sync_state` is not
`LOCKED` with a `zmeta.timing_quality` self-label, and exports an event that
carries no per-event `timing_quality` with no label. The ASTERIX CAT062
adapter refuses both unless the caller allows them (F11-02).

**The tension:** one unsynchronized STATE leaves the reference projections
gated, labelled, registered as lost, or dropped with no word, by projection.
Contract 5.3 says a consumer with no current timing status "SHOULD treat
timing quality as unknown or stale", which the SAPIENT behaviour for an event
with no per-event `timing_quality` does not do at the egress.

**For the pass:** whether the sibling projections should state their timing
behaviour in one place, and whether the CoT projection's README should
register the loss as the JREAP and SAPIENT registers do.

**Note added 2026-11-17 (the entry above is left as written):** the ASTERIX
CAT062 adapter's single allowance is split on the maintainer's selection
of 2026-11-16 (F11-02). It refuses an event whose stated `sync_state` is
`HOLDOVER` or `UNSYNCED` unless its configuration allows it; an event that
carries no per-event timing quality unless its configuration states the
sync state for such events, which it then gates as if the event had stated
it; and an event with no `payload.timing_quality` whose timing quality sits
at another per-event path, which it does not read. The sibling projections
are unchanged.

## Cycle F12 — 2026-11-24 (what a receiving consumer validates against, and a cached claim on an observation)

Three entries from two rulings of 2026-11-18 and their refutations of
2026-11-24: Profile L events at a consumer configured for Profile H (the
COP lane's question), and AIS static and voyage data merged into position
reports (the producers' question). The rulings and refutations are the
lane's records; these entries are the tensions they left. All are OPEN
for the adjudication pass, and the decisions that need a governed
sentence are the maintainer's.

### F12-01 — No text says which profile a receiving consumer validates against · **OPEN 2026-11-24 (ruled for one consumer by judgement; a governed sentence is the maintainer's)**

**Observed:** a consumer validated every received event with
`tools/validate.py --profile H --strict` and read FAIL `PROFILE_MISMATCH`
on every event its hub stamped `profile: "L"`. The same events pass at
`--profile L`. The contract says what `profile` records ("reflects the
export profile applied at emission time", contract 7.1), that
schema validation enforces event-type compatibility when `profile` is
present, and that "If `profile` is omitted, runtime gateway/policy profile
still governs export behavior" (contract 10.4). It says that consumers
select the schema and policy interpretation from the exact
`zmeta_version` (contract 2.4). No sentence says which profile a
receiving, non-exporting consumer validates an event against.

**The tension:** the reference stack's only receiver model is a gateway,
which validates inbound at its configured profile so that "an upstream
event carrying the wrong `profile` still fails"
(`tools/validation_guidance.yaml`, the `PROFILE_MISMATCH` entry). A
terminal consumer that validates the same way reports a conformant L
event as broken, with knock-on failures (`TIMING_STATUS_MISSING`, an
unresolved parent at H's `warn`). A consumer that validates at the
event's declared profile applies the declared profile's rule set, which
F12-02 shows the stamp alone selects.

**As ruled for the one consumer, for adjudication:** a terminal consumer
validates each event at its declared profile, an event with no `profile`
at the link's or deployment's profile when known and at H otherwise; a
hop that forwards events keeps the configured-profile check at its
ingress; a consumer that acts on verdicts may keep its own timing,
lineage and promotion thresholds under contract 3.3's tunable rules
("They MAY vary by ... consumer"). The documents GUIDE to this and are
SILENT on the decisive sentence. The question for the pass, and the
maintainer's to decide: whether a contract or guidance sentence should
say it, and whether `tools/validate.py` needs a per-event profile mode.

**Also an occurrence of R1-11-14.** Dropping `--strict` at a display
consumer is the same tension as the corpus case: `--strict` turns a
tolerated warn into a failure, so a display under `--strict` shows less
than the validator produced. And without `--strict`, `tools/validate.py`
prints an undecodable line as `WARN SCHEMA_INVALID` although the code's
policy severity is `fail`, so a consumer maps severity-fail codes to FAIL
whatever the printed prefix. R1-11-14's occurrence count becomes 4.

### F12-02 — The `profile` stamp selects the rule set and nothing authenticates it · **OPEN 2026-11-24 (gate 3; a trust assumption stated, no change)**

**Observed:** Profile L's reference policy is more tolerant than H's in
four places: unresolved parents `ignore` (`policy/lineage.yaml`), timing
status age 60000 ms against 10000 and negative age 5000 ms against 1000
(`policy/timing-freshness.yaml`), and external promotion's
`UNRESOLVED_PROFILED` lineage status and shorter required-field list
(`policy/producer-authority.yaml`). `profile` is non-semantic export
metadata that "Gateways MAY add" (contract 3.4), and no mechanism
authenticates it (ZMETA-MESH-TRUST is a future class). Measured by the
refuter of 2026-11-24 on the repository's own L examples: an L stamp turns
a STATE whose timing status is 40 s old from FAIL `TIMING_STATUS_STALE`
into PASS, and drops the COMMAND_BASIS and AUTONOMY_TASKING prohibitions
an unresolved parent carries at H.

**The tension:** gate 3 forbids making degraded data look clean, and a
consumer that validates at the declared profile trusts a stamp that
selects a more tolerant rule set. The ruling's answer is the trust
assumption every emitter field carries (the stamping hop "MUST NOT
rewrite meaning to make an event appear valid", contract 3.4) plus a
display duty: the profile validated at, the per-event lineage state, the
timing age and the upstream self-labels, with a flag where a feed's
declared profile is below the one the consumer expects. The question for
the pass: whether that display duty belongs in a governed consumer
sentence, and whether the stamp's trust is a mesh-trust matter.

### F12-03 — A static claim heard earlier, carried on an observation · **OPEN 2026-11-24 (ruled to a conditioned route; the route survives)**

**Observed:** AIS static and voyage data (messages 5 and 24) carry a
vessel's declared name, dimensions, draught, destination and ETA but no
position, so they produce no event. The AIS ingress adapter says a decoder
that merges them into a position report "is welcome to, and the merged
fields are carried natively". A producer merges the last static report per
MMSI into later position reports. Contract 4.4 names the OBSERVATION as
"What a sensor measured", and contract 7.4 says "Raw observations are
measured facts".

**The tension:** a merged field is a claim heard earlier, in another
message, joined on a key the vessel declares about itself, and it rides on
an observation whose `event.ts` dates the position report. The adapter's
sentence settles the route only where the contract is silent (it sits at
authority level 6). As ruled and refuted, the route stands on conditions:
an exact MMSI join, never forward in time, a newer report of the same
kind replacing the cached one whole, the class-matching static kind only,
one clock channel, and the static receipt time carried as
`ais_static_rx_ts` whenever a merged field rides. The reference adapter's
own fixture carries a merged name and call sign with no receipt time,
which the conditions refuse (maintainer item M5 of the ruling's adoption).
The question for the pass: whether the contract should say how a
cooperative broadcast's earlier, positionless claims may ride on an
observation, beside F4-02 (whether a cooperative broadcast is an
observation or an external report).

## Archive

Terminal tension entries and retired rules, one line each. Full bodies live in
git history; the one-liner plus its commit is what a later reader needs.

**Swept 2026-07-27** (the deferral above was anchored to the cut review; both
v1.1.17 and v1.1.18 have shipped, so it is spent). Eight terminal entries:

- **R1-11-02 — CHANGED** (`40be64a`): CBOR value-sharing tags 28/29 were
  undefined and the two reference backends disagreed about the same datagram;
  the fail-closed value-model clause refuses all tags by name, closing the
  cross-backend divergence and the receive-loop hang class with it.
- **R1-11-03 — CHANGED** (`40be64a`): the compact mapping declared no maximum
  nesting depth; it now declares 64, enforced identically on both backends
  (and, after the post-release hotfix `8175aa7`, before any backend encoder
  runs).
- **R1-11-05 — HELD-FIRM**: `TASK_ACK` has no `UNKNOWN` state, and does not
  need one — an ack whose verdict is unknown is an ack that has not happened.
  Upheld at first pass; nothing since has pressed it.
- **R1-11-09 — CHANGED** (adjudication 2026-07-27): a new `metrics_sink_gap`
  JSONL record type was parked on "is this governed vocabulary?"; the boundary
  decision (governed = the event model only) made it outer-ring, and it shipped
  with pin coverage.
- **R1-11-15 — MINTED** (`2a00ef2`): `TIME_STATUS.state` was the only
  SystemPayload branch without an enum — which is why B-04 was invisible. Class
  B enum added to v1.1.0 with fixtures; v1.0 untouched and pinned byte-identical.
- **R1-11-16 — CHANGED** (`dcabcc8`): adapter-declared vocabularies mirrored
  governed enums by hand with no lint; `tools/lint_adapter_vocabularies.py` now
  holds every registered mirror to its schema enum. It would have caught
  CR-05/06 mechanically.
- **R1-11-18 — CHANGED** (`40be64a`): the compact mapping declared no size or
  expansion bound; it now declares 2^20 expanded nodes, refused before the
  expansion is materialized.
- **H1-07 — CHANGED** (`b6af2ff`): the plain-`cbor` envelope still interpreted
  tags on cbor2-only installs, one envelope over from the clause that closed the
  compact path; both envelopes now refuse identically, with a probed pre-decode
  depth bound.

Retired rules: none yet. No playbook discipline has scored out (see the
playbook's Status scoring blocks).
