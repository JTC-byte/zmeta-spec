# MAVLink Ingress Adapter

Translates decoded MAVLink v2 telemetry into ZMeta events.

## Event types produced

| MAVLink message | ZMeta event | Function |
|----------------|-------------|----------|
| GLOBAL_POSITION_INT + GPS_RAW_INT + ATTITUDE | `STATE_EVENT` / `TRACK_STATE` | `translate_platform_state()` |
| SYS_STATUS / BATTERY_STATUS | `SYSTEM_EVENT` / `LINK_STATUS` | `translate_link_status()` |
| SYSTEM_TIME / TIMESYNC | `SYSTEM_EVENT` / `TIME_STATUS` | `translate_time_status()` |
| COMMAND_ACK / MISSION_ACK | `SYSTEM_EVENT` / `TASK_ACK` | `mavlink_decoded_to_zmeta_system_events()` |

## Platform state translation

The `translate_platform_state()` function converts accumulated MAVLink telemetry
into a `STATE_EVENT` with `TRACK_STATE` subtype. It accepts either a dict
or an object with the fields its docstring lists under "Expected fields"
(`mavlink_to_zmeta_template.py`).

MAVLink platform telemetry can contribute to a ZMeta `STATE_EVENT` only after it
is projected into state-safe fields. `STATE_EVENT` payloads must not contain
`payload.features.*`, raw telemetry measurements, observation modality fields,
observation time windows, or raw data references. Traceability belongs in
`lineage.based_on` and `lineage.transform`, and it must be real: the caller
supplies `state["based_on"]` (parent ZMeta event ids, UUIDv7) or
`state["source_zmeta_event_id"]`. Without one of those the translator refuses
to emit; a lineage parent is never fabricated. The SYSTEM_EVENT builders
(`translate_link_status`, `translate_time_status`) omit lineage unless the
caller passes `based_on` (SYSTEM_EVENT lineage is optional).

State-safe fields used by this adapter include:

- `payload.track_id`
- `payload.geo`
- `payload.heading_deg`, the course over ground from `GLOBAL_POSITION_INT`
  `vx`/`vy` at or above the minimum ground speed (contract 6.4)
- `payload.speed_mps`
- `payload.valid_for_ms`
- `payload.timing_quality`
- `payload.quality` for state quality/status metadata such as GPS fix quality;
  when the telemetry carries them, `translate_platform_state()` also copies
  `vx`, `vy`, `vz`, `battery_voltage`, `battery_remaining_pct` (when not
  negative) and `custom_mode` into it as context
- top-level `confidence`
- `lineage`

`payload.extensions` must not be used as a loophole for raw measurements. The
MAVLink state template uses `payload.extensions.external_promotion` only as
policy-scoped boundary evidence for the promotion decision; it does not carry
raw telemetry or reinterpret state. `loop_status` must arrive in the decoded
telemetry dict: the reflection check is a verification the template never
performs, so its verdict is never self-asserted, and a message without it
refuses the promotion (returns None; contract 4.5.1, same rule as the
SAPIENT ingress).

| MAVLink input concept | Incorrect mapping to avoid | Correct ZMeta treatment | Notes |
|---|---|---|---|
| Global position / GPS fix | `payload.features.position` or raw GPS fields | `STATE_EVENT` `payload.geo` after state projection; GPS quality goes to `payload.quality` or status metadata | Do not expose native GPS packet fields as state features. |
| Heading | `payload.features.heading` | `STATE_EVENT` `payload.heading_deg` as the course over ground from `GLOBAL_POSITION_INT` `vx`/`vy`; `hdg` goes to `payload.quality.mavlink_hdg_frame_unknown_deg`, or to `payload.quality.mavlink_hdg_true_north_deg` when the deployment asserts `heading_frame="TRUE_NORTH"` | Contract 6.4 defines `heading_deg` as the course over ground, never the body heading; the course is asserted only at or above `min_course_speed_mps` (default 1.0 m/s) and omitted (never defaulted to 0) below it or without both velocity components. `hdg` is a body angle and stays in `quality`; unknown `hdg` (`UINT16_MAX`) is omitted. |
| Ground speed | `payload.features.speed` | `STATE_EVENT` `payload.speed_mps` | Computed from velocity components as state, not raw telemetry. |
| GPS fix type / satellite count | `payload.features.gps_fix_type`, `payload.features.satellites_visible` | `payload.quality.gps_fix_type`, `payload.quality.satellites_visible`, and conservative top-level `confidence` | Quality metadata describes state reliability; it is not an observation feature block. |
| Attitude roll/pitch/yaw | `payload.features.*` | `payload.quality.roll_deg`, `payload.quality.pitch_deg`, `payload.quality.yaw_deg` when retained | These are platform-state quality/context fields, not raw observation features. |
| Battery / power state | `STATE_EVENT` `payload.features.battery` | `SYSTEM_EVENT` `LINK_STATUS` in v1.0, or `PLATFORM_STATUS` when using the v1.1.0 branch | Power and platform health are system/status concepts. |
| GPS quality / HDOP / fix status | Raw `STATE_EVENT` feature | `payload.quality`, `payload.timing_quality`, `SYSTEM_EVENT` status, or a future PNT integrity branch | Do not create informal PNT fields in state. |
| Raw sensor measurements | `STATE_EVENT` raw feature, `payload.modality`, `payload.measurement`, `payload.data_ref` | `OBSERVATION_EVENT` only when it is a true supported observation modality; otherwise omit or use a future versioned extension | Do not collapse observation telemetry into state. |
| Native MAVLink message ID | Reuse as `event.event_id` | Keep ZMeta `event.event_id` as UUIDv7; preserve native IDs only as allowed payload-scoped provenance or test metadata | Native IDs must not replace ZMeta event identity. |

Helper functions `decode_global_position_int()`, `decode_attitude()`,
`decode_gps_raw_int()`, and `decode_sys_status()` parse raw MAVLink message
dicts (int-encoded) into the float-valued state dict expected by the translator.

If a native MAVLink field cannot be represented without violating `STATE_EVENT`
semantics, omit it, map it to allowed quality/status metadata, or emit a
separate appropriate ZMeta event with lineage. Raw sensor-style telemetry should
be modeled as `OBSERVATION_EVENT` only when it is truly a sensor observation and
the modality contract applies. Platform health/status telemetry should be
modeled as `SYSTEM_EVENT` where appropriate, especially `PLATFORM_STATUS` when
the v1.1.0 branch is selected.

## Usage

```python
from adapters.ingress.mavlink.mavlink_to_zmeta_template import (
    translate_platform_state,
    decode_global_position_int,
    decode_gps_raw_int,
)

# Accumulate state from individual MAVLink messages
state = {}
state.update(decode_global_position_int({"lat": 434900000, "lon": -1120400000, "alt": 1500000, "hdg": 13500, "vx": 500, "vy": 0, "vz": 0}))
state.update(decode_gps_raw_int({"fix_type": 3, "satellites_visible": 12}))
# STATE_EVENT lineage is mandatory (contract 4.8): name the parent ZMeta event
# id(s); without real lineage translate_platform_state returns None.
state["based_on"] = ["019c2b5c-c053-70e1-b6aa-340000000001"]
# The reflection check's verdict arrives with the telemetry; this line stands
# in for the bridge that ran the check. The template never asserts it, and
# without it translate_platform_state returns None (contract 4.5.1). The
# reference producer-authority policy accepts only CHECKED_NOT_REFLECTION.
state["loop_status"] = "CHECKED_NOT_REFLECTION"

event = translate_platform_state(
    state,
    platform_id="uav-01",
    heading_frame="TRUE_NORTH",
    heading_source="AHRS_TRUE",
)
# This vehicle moves due north at 5 m/s with its nose at 135 degrees:
# event["payload"]["heading_deg"] is 0.0, the course over ground;
# event["payload"]["quality"]["mavlink_hdg_true_north_deg"] is 135.0, the
# body angle, with quality.mavlink_hdg_frame "TRUE_NORTH" and
# quality.mavlink_hdg_source "AHRS_TRUE" recorded beside it as given.
```

## Notes

- Input is a decoded MAVLink message dict (no MAVLink parsing library required).
- Ingress is telemetry/status only; do not emit `COMMAND_EVENT` from MAVLink.
- GPS fix type maps to confidence: 3D+ = 0.8, 2D = 0.5, lower = 0.2.
- When `gps_fix_type < 3`, `payload.quality.geo_status` is set to `STALE`.
- Altitude datum is load-bearing and the two datums are kept apart. Semantic
  contract 6.2 is a `SHALL`: canonical altitude is Height Above Ellipsoid, and
  "MSL, AGL, terrain-relative, pressure altitude, or local-frame altitude are
  not permitted in canonical ZMeta v1.0 `geo`". MAVLink defines
  `GLOBAL_POSITION_INT.alt` as height above mean sea level, so it decodes to
  `alt_msl_m` and never reaches `payload.geo.alt_m`. HAE comes from
  `GPS_RAW_INT.alt_ellipsoid`, decoded as `alt_hae_m`, and only that value
  becomes canonical `alt_m`. When a bridge supplies both, HAE wins.
- When only MSL is available, the horizontal fix is real and the vertical is
  not expressible, so the position is published as the declared 2-D form
  (`geo.dimensionality: "2D"`, no `alt_m`, `quality.geo_status:
  VERTICAL_UNAVAILABLE`, doctrine A1-02) rather than withheld or given an
  invented vertical. That branch stamps `zmeta_version: "1.1.0"`, because
  `dimensionality` is 1.1.0 vocabulary and the locked v1.0 `geo` definition
  admits only `lat`/`lon`/`alt_m`. A full 3-D position keeps the `1.0` stamp.
  The reported MSL value is preserved as non-canonical
  `quality.mavlink_alt_msl_m`, the same treatment a heading with no declared
  frame receives, so a consumer holding its own geoid model can still use it
  and nothing downstream can mistake it for HAE. The legacy `alt_m` input key
  is read as MSL and takes this path: it was previously documented as AMSL and
  written straight into canonical `geo.alt_m`, which published a wrong-datum
  value as though it were ellipsoidal.
- `translate_platform_state()` refuses to fabricate a position (returns
  `None`, no event) when `lat` or `lon` is absent, when no altitude of any
  datum was reported, or when
  `gps_fix_type < 2` with `lat == 0.0` and `lon == 0.0` (the ArduPilot
  pre-lock "null island" signature). Canonical `geo` is all-or-nothing
  (semantics contract 6.8: "If any of `lat`, `lon`, or `alt_m` is missing,
  omit `geo` entirely. Missing values MUST be omitted, not zero-filled"), and
  the v1.0 schema requires `payload.geo` on `TRACK_STATE`, so a state without
  a complete usable position must not be emitted rather than defaulted to
  `(0, 0, 0)`. A fabricated `alt_m: 0.0` is not harmless padding: CoT egress
  re-projects it as a concrete `hae="0.0"` altitude claim, and deconfliction,
  terrain masking and 3D fusion all consume it. The 2-D form above is not a
  way around this refusal: it applies only when an altitude was reported in a
  datum that cannot be stated canonically, never when none was reported at all.
  `decode_global_position_int()`
  likewise decodes absent `lat`/`lon`/`alt` to `None` instead of `0.0`.
  Stale-but-real coordinates without a current fix are still emitted with
  `geo_status: STALE` and floor confidence. This follows the kraken/moth
  anti-fabrication pattern (convert or refuse, never invent).
- The same rule applies to every other never-reported value, not only to
  `geo` and not only to numbers. Every scalar this adapter emits is either a
  value the telemetry carried or a constant declared, with its reason, in
  the provenance sweeps in `test_mavlink_ingress.py`, which are path-scoped
  (a constant is authorised at one path, not as a literal everywhere) and
  cover strings and categorical verdicts, not only numerics:
  - an unreported `speed_mps` omits `payload.speed_mps` rather than asserting
    a stationary platform;
  - an unreported `gps_fix_type` / `satellites_visible` omits
    `payload.quality.gps_fix_type` / `.satellites_visible` rather than
    restating "no GPS / 0 satellites", while still driving the conservative
    confidence floor, `geo_status: STALE` and the null-island refusal, so the
    omission only ever degrades the event;
  - `decode_attitude()` decodes an unreported axis to explicit `None`, not to
    0.0° (a measured level attitude) and not to an omitted key. An omitted key
    would leave the *previous* message's roll in the accumulating state dict
    below, and the translator would then publish it as a current reading with
    no per-field staleness marker. Stale-presented-as-current is the same
    class as fabricated-as-measured. `decode_global_position_int()` already
    clobbers for the same reason;
  - `decode_gps_raw_int()` omits unreported fix quality and drops the MAVLink
    `satellites_visible = UINT8_MAX` (255) "count unknown" sentinel so it never
    becomes a 255-satellite reading; and `decode_sys_status()` omits both
    SYS_STATUS "not sent" sentinels (`voltage_battery = UINT16_MAX`,
    `battery_remaining = -1`) so neither becomes a 0 V flat battery nor a
    65.535 V reading;
  - every one of those sentinels is guarded on the **translator** side as well,
    because a state dict, and every `translate_link_status()` keyword, can be
    assembled by any bridge, so a decoder-only guard covers half the paths. The full
    family, enumerated from the emitted fields rather than from the decoders:
    `satellites_visible` / `rc_rssi` / RADIO_STATUS `rssi` all carry MAVLink's
    uint8 "Values: [0-254], UINT8_MAX: invalid/unknown" convention and drop
    255 (255 on a 0–254 scale reads downstream as the strongest signal ever
    observed); `battery_voltage` drops the UINT16_MAX sentinel in volts
    (`65.535`, what a bridge that divides before handing over produces) as well
    as a non-positive value; `battery_remaining_pct` drops `-1`; and a heading
    outside 0–360, commonly `655.35`, which is the `hdg = UINT16_MAX` sentinel
    divided by 100, is dropped rather than clamped. A known `hdg` never reaches
    the schema-bounded `payload.heading_deg`, and the two keys it can reach, the
    non-canonical `quality.mavlink_hdg_frame_unknown_deg` and
    `quality.mavlink_hdg_true_north_deg`, are unbounded. Nothing is clamped: a clamp
    would invent a measurement at the top of the scale;
  - `translate_link_status()` requires caller-supplied `latency_ms`,
    `packet_loss_pct` and `throughput_bps` (the three measurements the v1.0
    schema requires on a LINK_STATUS payload) and raises `ValueError` without
    them, rather than reporting a perfect link the node never measured;
    `battery_voltage`, `battery_pct` and `rc_rssi` are omitted when
    unreported;
  - `payload.state`, the field a consumer reads before any metric, is never
    hard-coded either. `translate_link_status()` takes a caller-supplied
    `state` and defaults to the schema's own `UNKNOWN`, not `UP`: measuring
    latency is not the same as adjudicating link health, and every measured
    metric still travels so the consumer adjudicates. `DEGRADED`/`DOWN`
    additionally require `reason_code`, and an out-of-vocabulary state is
    refused rather than emitted schema-invalid. `reason_code` gets the same
    treatment as `state` and not merely a presence check: an out-of-vocabulary
    code is refused, and a code supplied under `state="UP"` is refused too, because a
    healthy link with a cause of degradation contradicts itself in the field
    the operator reads first, and which half the caller meant is not
    adjudicable here. `UNKNOWN` may still carry a cause, because "I measured
    this and I am not adjudicating health" is an honest pair;
  - `translate_time_status()` requires caller-supplied `est_error_ms` and
    `last_sync_ts` and raises `ValueError` without them. A `0.0` timing
    error asserts a perfect clock in the very field consumers read to decide
    how far to trust the timeline, and a defaulted `last_sync_ts` asserts a
    sync that just happened;
  - both TIME_STATUS emitters derive `payload.state` from the sync verdict
    the message carried, through one shared derivation, so identical
    telemetry can never yield two opposite verdicts and an `UNSYNCED` metrics
    block can never sit under a `SYNCED` state. The decoded-dict path passes
    the message's `state` to that derivation; `translate_time_status()`
    takes no carried verdict and derives the state alone. A carried verdict is honoured
    only when it is *more* conservative than the derived one, compared on a
    declared severity ordering (`UP` < `DEGRADED` < `DOWN`, with `SYNCED` as a
    spelling of `UP`) and after whitespace/case normalisation, since `"UP "` renders
    as `UP` in every UI, so it must not escape the comparison. A carried value
    outside that ordering (`LOCKED`, `NOMINAL`, a raw numeric code) is
    **refused**, not published and not silently replaced by the derived
    verdict: an unrankable label may be *more* degraded than the derivation,
    and quietly emitting the derived verdict over it would launder in the
    other direction. An absent or blank verdict is not an unrankable one. It
    means the message said nothing about clock health, and takes the derived
    verdict;
  - `mavlink_decoded_to_zmeta_system_events()` refuses a TASK_ACK whose
    message carries no acknowledgement verdict rather than reporting
    `RECEIVED`, which a commander reads as the vehicle having taken the task,
    and the v1.0 TASK_ACK state vocabulary offers no "unknown" member to
    degrade into. Presence is tested by carrier key (`state` / `mission_state`
    / `ack`), never by truthiness: `MAV_MISSION_ACCEPTED` and
    `MAV_RESULT_ACCEPTED` are both the integer `0`, so a falsy test would
    destroy precisely the successful acknowledgements and report a false
    cause. A carrier that is present but carries something outside the v1.0
    TASK_ACK vocabulary gets its own, different refusal. Raw MAVLink result
    codes are refused rather than mapped: `0` means ACCEPTED under
    `MISSION_ACK.type` and `COMMAND_ACK.result` but UNKNOWN under
    `MISSION_CURRENT.mission_state`, and the decoded dict does not say which
    enum it came from. The bridge holds the message type, so the bridge maps
    the code; an acceptance must never be guessed;
  - the five negative TASK_ACK verdicts (`REJECTED` / `FAILED` / `CANCELLED`
    / `EXPIRED` / `DUPLICATE_IGNORED`) carry the `metrics.reason_code` the
    v1.0 schema requires on exactly those states: the message's own when it
    carried a member of the schema's 12-value TASK_ACK reason vocabulary,
    else the code that restates the verdict itself (`TASK_REJECTED`,
    `TASK_FAILED`, `TASK_CANCELLED`, `TASK_EXPIRED`, `TASK_DUPLICATE`), the
    same pairing the SAPIENT ingress makes. That is a restatement rather than a diagnosis: it adds no cause the message
    did not carry. A message-carried
    `reason_code` is never silently dropped: an out-of-vocabulary one is
    refused, and one carried under a clean verdict (`RECEIVED` / `ACCEPTED` /
    `EXECUTING` / `COMPLETED`) is refused as self-contradictory, since the
    v1.0 reason vocabulary is causes of non-execution;
  - the decoded LINK_STATUS branch of the same function holds itself to the
    schema shape it emits, instead of leaving the whole advertised message
    family to be refused at the gateway: `latency_ms`, `packet_loss_pct` and
    `throughput_bps` are message-carried and refused when absent (never
    fabricated, the same rule as `translate_link_status()`); `link_id` is the
    message's own or the declared `edge-comms-<platform_id>` default (an
    identifier the adapter assigns, not a measurement it invents); a carried
    `state` / `link_state` is normalised onto the v1.0
    `UP`/`DEGRADED`/`DOWN`/`UNKNOWN` vocabulary and refused when
    uninterpretable rather than forwarded verbatim, while an absent or blank
    verdict stays the honest `UNKNOWN`; and `reason_code` follows the same
    vocabulary / required-under-`DEGRADED`-`DOWN` / no-cause-under-`UP` rules
    as `translate_link_status()`.

### Heading and attitude frame provenance

ZMeta `payload.heading_deg` is the course over ground, degrees true north
(semantics contract section 6.4): the direction the object moves over the
earth, never the direction its body points. MAVLink carries the two
separately:

- `GLOBAL_POSITION_INT.vx` and `vy` are the ground velocity, north-positive
  and east-positive in cm/s. Their direction, `atan2(vy, vx)` from true north
  clockwise, is the course over ground. On a GNSS-aided estimate it is
  true-north-referenced by construction (a GNSS velocity in the NED frame);
  an estimator without GNSS aiding rotates body velocity by its own yaw, and
  the course then inherits the yaw's declination dependence, which a
  deployment knows about its vehicle as it knows its receiver's velocity
  accuracy. This adapter emits it as
  `payload.heading_deg` with `quality.heading_source =
  "MAVLINK_GLOBAL_POSITION_INT_GROUND_COURSE"`, and only when both
  components are reported and their magnitude is at or above
  `min_course_speed_mps` (default `MIN_COURSE_SPEED_MPS`, 1.0 m/s; a keyword
  of `translate_platform_state()`). Below that speed the direction of a GPS
  velocity is noise, so no course is asserted; the minimum is a deployment
  claim, set from the receiver's velocity accuracy.
- `GLOBAL_POSITION_INT.hdg` is defined only as "vehicle heading (yaw angle)"
  in centidegrees: a body angle, with no declared true-vs-magnetic reference.
  It is never the course (a vehicle crabbing in wind, or hovering while
  turning, points one way and moves another), so it never becomes
  `payload.heading_deg`. A known `hdg` is preserved under one of two keys so
  consumers can audit the native value:
  `payload.quality.mavlink_hdg_frame_unknown_deg` when no frame is asserted,
  and `payload.quality.mavlink_hdg_true_north_deg` when the deployment
  asserts one (below). An unknown heading (`hdg = UINT16_MAX`) is omitted
  rather than fabricated as `0.0`. Mapping it into the canonical field
  because the names resemble each other is the error `adapters/AUTHORING.md`
  names ("never map by name similarity").
- `ATTITUDE.yaw` (retained as `payload.quality.yaw_deg`) is the same body
  angle from the attitude message; it is platform-state context, not a heading.

Deployments may still pass `heading_frame="TRUE_NORTH"` (and a
`heading_source` label) to `translate_platform_state()` when upstream
configuration guarantees the frame of `hdg`. The assertion labels the
retained body angle only and promotes nothing into `payload.heading_deg`.
A known `hdg` is written under exactly one key:
`quality.mavlink_hdg_true_north_deg` when the frame is asserted, always with
`quality.mavlink_hdg_frame` set to `"TRUE_NORTH"` beside it, and
`quality.mavlink_hdg_frame_unknown_deg` only when no frame is asserted. The
key under an asserted frame names that frame, as contract 6.4 asks of a raw
sensor-native angle; a frame value other than `TRUE_NORTH`, if one is ever
admitted, gets its own key. The number is the same body angle under either
key, so a consumer that wants the angle whatever its frame reads both keys.
The frame is the deployment's assertion, which this adapter does not
verify: it checks the token and nothing about the vehicle. A
`heading_source` label is recorded, as `quality.mavlink_hdg_source`, only
beside an asserted frame; with no frame asserted it is dropped.

Before adapter version 1.3.0 the same assertion emitted `hdg` as the
canonical heading, and the earliest versions emitted it unconditionally; a
consumer tells the behaviours apart by the lineage transform
(`promote:mavlink-telemetry@` any version before 1.3.0 a body angle,
`@1.3.0` and later a course). Adapter version 1.3.0 was never released; on
develop it wrote the retained `hdg` as
`quality.mavlink_hdg_frame_unknown_deg` also when a frame was asserted.
From 1.3.1 an asserted frame writes it under
`quality.mavlink_hdg_true_north_deg`. The version applies to every
transform this template writes, the SYSTEM_EVENT `translate:` strings
included, whose behaviour did not change.

## Source

Platform state translation extracted from Z-ISR `edge/edge/zmeta_builder.py`
and `edge/edge/mavlink/bridge.py`.
