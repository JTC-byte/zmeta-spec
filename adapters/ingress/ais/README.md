# AIS ingress (Reference)

Decoded AIS position reports into ZMeta `OBSERVATION_EVENT`s. AIS is a
cooperative broadcast on VHF: a vessel transmits its own identity, position and
motion, and a receiver decodes it. Almost nothing here is our measurement, and
that shapes every decision in the adapter.

## Input

A decoded message dict in the shape AIS-catcher's JSON output produces.
AIS-catcher is the common RTL-SDR decoder, so this runs on the same dongle as
the ADS-B adapter. Raw NMEA `!AIVDM` sentences are out of scope: decode first,
with AIS-catcher, `pyais`, `gpsd` or equivalent.

```python
from adapters.ingress.ais.ais_to_zmeta import translate_stream

events = translate_stream(messages, platform_id="ais-node-01",
                          receiver_id="rtlsdr-01")
```

Only position reports are consumed: types 1, 2, 3 (Class A), 18 and 19
(Class B), and 27 (long range). Static and voyage data (5, 24) carry a name and
dimensions but no position, so they produce no event on their own. A decoder
that merges static fields into a position report is welcome to; the merged
fields are carried natively.

A record source that publishes decoded position reports with the message
type removed and the transceiver class kept can pass each record with
`transceiver_class` (`"A"` or `"B"`) in place of `type`. That one field is
not part of AIS-catcher's output. The next section says how such a record is
read.

A merging step that places static and voyage fields into a position report
passes the static message's own `rxtime` under `static_rxtime`. That field
is not part of AIS-catcher's output either. The section "Static and voyage
data merged into a position report" says how the merged fields are read.

## Records with no message type

Some record sources keep a decoded position report's content and the
transmitting transceiver's class (Class A or Class B) but drop the AIS
message type. Such a record does not say which position report it was, and
inferring a type from the class (1 for Class A, 18 for Class B) would make
an inference look read. The adapter infers no type. It reads a record whose
`type` is absent, the key missing or `None`, only on two statements the
record makes itself:

- **A shipborne transceiver class.** `transceiver_class` is `"A"` or `"B"`,
  folded for whitespace and case. A position alone does not show a vessel's
  report: base stations (message 4), aids to navigation (21) and SAR
  aircraft (9) report positions too, and the adapter consumes none of them.
- **A usable position.** Static and voyage data (5, 24) come from the
  same transceivers and carry none.

The two statements rule out what the record itself can rule out, and no
more. A Class A station's UTC and date response (message 11) also carries a
position, and a record source could attach a last-known position to a static
record, which would show a stale position with a fresh time. The rest rests
on the record source's word that it publishes position reports, so pass
records this way only from such a source.

The event omits `ais_message_type` and carries `ais_transceiver_class`, so
it says which of the two statements the source made: a type, or a class.
Everything else is built as for a typed message: the declared 2-D geo, the
`1.1.0` stamp, `protocol: "AIS"`, and the field bounds and sentinels.

**The position's resolution is unknown.** The record does not say which
report it was, so it does not say whether its position has message 27's
coarser resolution: a tenth of a minute of arc, against a ten-thousandth in
the other position reports. On a typed message, `ais_message_type: 27` is
what tells a consumer that. On this record, `ais_transceiver_class` in place
of `ais_message_type` tells it the type, and with it the resolution, is
unknown. Contract 4.9 asks that geospatial uncertainty be explicit where it
is relevant downstream, and this is where the event makes it so.

A message that carries a `type` is translated exactly as before, and
`transceiver_class` is not read on it. A `type` that is present but is not
an integer still refuses the message, and so does an integer type outside
the position reports, whether or not a class is declared.

**Message 27's sentinels apply.** With no type, the record may be a message
27, so message 27's not-available encodings apply to it as well as every
other type's (`adapters/AUTHORING.md`: read the table of each message type
the code path accepts). A speed of exactly 63 kt is dropped, although a
Class A or Class B report of another type would mean a real 63 kt by it: the
adapter loses that reading rather than show a vessel making a speed it never
reported. Message 27's
course sentinel, 511, is outside every type's course range and is dropped
either way. A speed above 62 kt cannot come out of message 27's field, so it
is read with the general bound.

## Static and voyage data merged into a position report

Messages 5 and 24 carry a vessel's declared IMO number, name, call sign,
ship type, dimensions, draught, destination and ETA, and no position. A
merging step before this adapter, a decoder or a producer that keeps the last
static report per MMSI, may place those fields into a later position report
of the same MMSI, under the names AIS-catcher's JSON output gives them. The
merged claim was heard earlier than the report it rides on, so `event.ts`
does not date it, and the event carries its receipt time as
`ais_static_rx_ts`.

### Input keys

| Input key | Source | Native key |
|---|---|---|
| `imo` | AIS-catcher, message 5 | `ais_imo` |
| `to_bow`, `to_stern`, `to_port`, `to_starboard` | AIS-catcher, message 5 and message 24 part B, metres | `ais_to_bow_m`, `ais_to_stern_m`, `ais_to_port_m`, `ais_to_starboard_m` |
| `draught` | AIS-catcher, message 5, metres (the decoder scales the tenths field by 0.1) | `ais_draught_m` |
| `destination` | AIS-catcher, message 5 | `ais_destination` |
| `month`, `day`, `hour`, `minute` | AIS-catcher, message 5, the ETA in UTC | `ais_eta_utc_month`, `ais_eta_utc_day`, `ais_eta_utc_hour`, `ais_eta_utc_minute` |
| `shipname`, `callsign`, `shiptype` | AIS-catcher, messages 5, 19 and 24 | `ais_shipname`, `ais_callsign`, `ais_shiptype_code` |
| `static_rxtime` | the merging step: the static message's own `rxtime`, `YYYYMMDDHHMMSS` in UTC | `ais_static_rx_ts`, UTC with a trailing `Z` |

The AIS-catcher names are the ones its JSON writer emits for message 5 and
message 24. `static_rxtime` is the merging step's record of when it heard
the static message; no decoder emits it, and it is not part of
AIS-catcher's output.

### The receipt time

The IMO number, dimensions, draught, destination and ETA ride only with a
usable `static_rxtime`. It is usable when it has AIS-catcher's fourteen-digit
`rxtime` shape, parses as a calendar moment, is no later than the report's
own `rxtime`, and the report is dated by its own `rxtime`, so that the two
times come from one clock channel and can be subtracted. A `static_rxtime`
that is present and fails any of these is a merge of unknown age: no merged
field rides on that event, the name, call sign and ship type included, and
the position report itself is still translated. A `static_rxtime` of `None`
is treated as absent.

`ais_static_rx_ts` rides whenever a static field rides with a usable
`static_rxtime`, and on no other event. Its presence follows what rides on
the output: a merged name of all padding is dropped, and if nothing static
is left, no receipt time rides either. On a message 19, whose name and ship
type are its own, the receipt time dates them as older than they are, which
overstates their age and never understates it.

**With no `static_rxtime`, a name, call sign or ship type rides only where
the report carries that field of its own.** Message 19 carries a name and a
ship type of its own, so on a message 19 those two ride, dated by the event
like the rest of the report, and a call sign does not. Types 1, 2, 3, 18 and
27, and a record with no message type, carry none of the three of their own:
there any of them can only have been merged in, its age is unknown, and it
is dropped. A record with no message type may be a message 19, and its name
and ship type are dropped all the same, because the adapter does not infer
a type. This is the fail-safe direction: the adapter drops a claim it cannot
date and never invents an age for it (the maintainer's answer of 2026-11-25
to item M5 of the AIS static ruling, as adopted on 2026-11-24). Adapter
version 1.3.0. On the output, a name, call sign or ship type without
`ais_static_rx_ts` is therefore either a message 19's own field or absent.

The receipt time is part of the claim it dates. A filter or projection that
keeps any merged static field keeps `ais_static_rx_ts` with it.

### What the merging step does

The adapter sees one report and one receipt time. These rules are the
merging step's, because only it sees the stream:

- a static message merges only into position reports of the same MMSI;
- a field the position report carries itself is never replaced by a cached
  one (message 19 carries a name, a ship type and dimensions);
- a newer static message of the same kind (message 5, or the same part of
  message 24) replaces the cached one whole, its not-available fields
  included, so a field the newest copy does not declare does not ride from
  an older one;
- a message 5 and a message 24 for one MMSI never meet on one event: the
  kind that matches the report's class rides (message 5 for types 1 to 3,
  message 24 for types 18 and 19, either for type 27), or neither;
- the static message's receipt time and the report's come from the same
  clock channel; the adapter checks this for the `rxtime` channel, the only
  one `static_rxtime` speaks;
- when fields from more than one static message ride (message 24 parts A
  and B), `static_rxtime` is the oldest of their receipt times, so it never
  understates an age.

ZMeta requires no expiry of a cached static report. A merging step may set
one, and should consider it: MMSIs are reassigned and shared.

### Rules for each field

| Native key | Carried when | Left out when |
|---|---|---|
| `ais_imo` | an integer from 1000000 to 9999999 | 0 (not available); any other value, since the field holds official flag-state numbers above seven digits; a boolean or a non-integer |
| the four dimension keys, as a group | all four are integers in their fields (bow and stern 0 to 511, port and starboard 0 to 63), and none of the cases on the right holds; zeros then ride as declared | any member missing, out of its field or not an integer; all four 0 (not available); bow and port both 0, which declares no reference point; bow plus stern 0 or port plus starboard 0, a hull of no length or no beam |
| `ais_draught_m` | a finite number above 0 and at most 25.5 | 0 (not available), out of range, non-finite, a boolean |
| `ais_destination` | non-empty after the `@` padding and spaces are stripped | empty or all padding, or not text |
| `ais_eta_utc_month` with `ais_eta_utc_day` | both integers, month 1 to 12 and day 1 to 31 | either is missing, out of range, or its not-available value (month 0, day 0): the pair rides not at all |
| `ais_eta_utc_hour` with `ais_eta_utc_minute` | both integers, hour 0 to 23 and minute 0 to 59 | either is missing, out of range, or its not-available value (hour 24, minute 60) |
| `ais_shiptype_code` | an integer from 1 to 255 | 0 (not available), above the eight-bit field, a boolean or a non-integer; this bound holds on every report |

The dimensions are distances from the vessel's declared position reference
point and mean something only together, so they ride as a group or not at
all. No overall length or beam is derived from them, and no length or beam
key is carried.

The ETA rides as two pairs of integers, never as a timestamp string. No year
is declared, so none is added, and no calendar check is made across the
parts: day 31 in month 2 is carried as the vessel declared it. A consumer
that shows a full date says which year it assumed.

The destination is free text entered by the crew, carried as broadcast after
padding is stripped and never parsed into a place or port code. The AIS
six-bit character set includes `<`, `>`, `&` and `"`; a consumer escapes the
destination, the name and the call sign where it renders them.

**The draught unit.** AIS-catcher reports draught in metres. A decoder that
passes the raw field, which counts tenths of a metre, gives values ten times
too large. Raw values above 255 cannot occur and raw values from 26 to 255
fall outside the metres range and are dropped, but raw values from 1 to 25
pass the range check and would read as 1 to 25 m. Pass draught in metres.

### Top values are lower bounds

Four field maxima mean "this value or more", and the adapter carries them as
declared. A consumer reads each as a lower bound:

- `ais_to_bow_m` and `ais_to_stern_m` of 511: 511 m or more;
- `ais_to_port_m` and `ais_to_starboard_m` of 63: 63 m or more;
- `ais_draught_m` of 25.5: 25.5 m or more;
- `ais_sog_kt` of 102.2: 102.2 kt or more.

Message 27's six-bit speed field has no such value: its top, 62 kt, is a
speed.

## The altitude problem, which was the whole story under v1.0

Canonical `payload.geo` under the locked v1.0 kernel requires `lat`, `lon` and
`alt_m` together (contract 6.8). **A vessel has no altitude.** Not missing, not
unreported: a surface vessel has no meaningful height above the ellipsoid, and
AIS has no field for one.

Substituting zero would be the worst option available. `alt_m` is height above
the WGS-84 ellipsoid, and the geoid departs from the ellipsoid by up to about
100 m, so sea level is not ellipsoid zero anywhere on Earth. Writing `0.0` would
assert a geometric height nobody measured, in a field a consumer may read as
measured.

That was doctrine **A1-02**'s wall, and this adapter was its independent second
implementation: **every AIS observation with a usable position omitted
canonical geo entirely** and demoted the real position to `ais_lat_deg` and
`ais_lon_deg`. It was not an edge case the way barometric-only ADS-B is an edge
case. It was every vessel, every message, always.

`schema/zmeta-event-1.1.0.schema.json` removed the wall. `geo.dimensionality`
declares a position `"2D"` (absent means 3D), which prohibits `alt_m` outright
and pairs with `quality.geo_status = "VERTICAL_UNAVAILABLE"`. A vessel's
position is exactly that shape, a real, exact horizontal fix with no geometric
vertical to assert, ever, and a message with a usable position now gets a
canonical home for it: `payload.geo` as the declared 2-D form, with the event
stamped `zmeta_version "1.1.0"`. A message with no usable position still omits
`geo` entirely and stays on the locked v1.0 branch, because nothing 1.1.0-only
is being asserted. A deployment validating strictly against the locked v1.0
kernel rather than the 1.1.0 schema never sees the 2-D form and keeps the full
demotion this section used to describe unconditionally.

`ais_lat_deg` and `ais_lon_deg` are still carried on every positioned message,
on both branches: they are the exact as-broadcast record independent of what
canonical geo says, and existing consumers already read them there.

**The measured consequence**, from the colocated test and reproducible in one
command: a schema-valid AIS observation whose identity resolves cleanly
(`mmsi-366123456`) and whose position is exact now projects to a **two-dimensional
track** through `adapters/projector/track`, a `FUSION_EVENT` and `STATE_EVENT`
pair carrying `geo.dimensionality = "2D"` and `geo_status =
"VERTICAL_UNAVAILABLE"`, never a vertical the message never gave. Before
doctrine A1-02's 2-D form existed, the same observation projected to zero
tracks, because a track needs canonical geo and none was ever built. A
positionless observation still projects to zero tracks: there is still no
honest position to build one from. The command is
`python -m pytest -q adapters/ingress/ais/test_ais_ingress.py -k TestTrackProjectionConsequence`.

A second consequence, unlike the first, is unresolved by the 2-D form. The
position accuracy AIS declares is a real, standard-defined statement (better or
worse than 10 m), but it is one bit, not a radius category, and
`quality.error_ellipse_m` requires a formal radius this adapter is not willing
to invent from a boolean. The declared accuracy stays in
`ais_position_accuracy_high`, native, whether or not the position next to it is
now canonical.

## On `geo_status`

When canonical geo is omitted this sets `quality.geo_status = "UNAVAILABLE"`:
there is no canonical geo object to describe, matching the ADS-B adapter's
positionless case. When a usable position is present this sets
`quality.geo_status = "VERTICAL_UNAVAILABLE"` (doctrine A1-02, coherence arm 1,
`schema/zmeta-event-1.1.0.schema.json`): the horizontal fix is real, canonical
and two-dimensional, and the vertical component genuinely does not exist for a
surface vessel rather than being merely unmeasured. `AVAILABLE` is never used
here: a vessel's canonical geo is never three-dimensional, so the token that
pairs with a full 3-D position never applies.

## Not-available sentinels

ITU-R M.1371 encodes "not reporting" as explicit field values. Each is refused
rather than carried:

| Field | Sentinel | Carried as |
|---|---|---|
| `lat` / `lon` | 91.0 / 181.0 | no position at all |
| `speed` | 102.3 | omitted |
| `speed` (message 27, or no message type) | 63 | omitted |
| `course` | 360.0 | omitted |
| `course` (message 27, or no message type) | 511 | omitted |
| `heading` | 511 | omitted |
| `second` | 60 to 63 | `ais_second_status`, never a second-of-minute |
| `shiptype` | 0 | omitted |
| `imo` | 0 | omitted |
| `to_bow`, `to_stern`, `to_port`, `to_starboard` | all four 0 | none of the four |
| `draught` | 0 | omitted |
| `month` / `day` | 0 / 0 | the month and day pair omitted |
| `hour` / `minute` | 24 / 60 | the hour and minute pair omitted |

AIS-catcher itself leaves out the IMO number, the draught and the four ETA
parts when they hold their not-available values; the adapter refuses them by
value as well, for a decoder that passes them through. The ETA and dimension
rules, and the bounds of the merged fields, are in "Static and voyage data
merged into a position report".

Carrying them would put a stopped vessel at the north pole on a due-north
heading. Message 27 packs speed and course into smaller fields with their own
not-available encodings, and 63 kt is a real speed in other reports, so
those two are checked only for message 27 and for a record with no message
type, which may be a message 27.

Beyond the sentinels, the fields bound what a real report can say: speed 0 to
102.2 kt, course from 0 up to but not including 360 degrees, heading 0 to 359, ship type 1 to 255. A
decoded value outside those bounds is corruption, not an AIS claim, and the
field is dropped. A speed of 102.2 kt means 102.2 kt or more, and a consumer
reads it as a lower bound.

### Conditional `zmeta_version`

The locked v1.0 `geo` definition is `additionalProperties: false` with only
`lat`/`lon`/`alt_m`; it has no room for `dimensionality`. A message with a
usable position therefore stamps `zmeta_version: "1.1.0"` instead of the
adapter's usual `"1.0"`, because that is the schema branch that defines the
2-D form. A positionless message keeps the `"1.0"` stamp, and its output is
otherwise byte-for-byte identical to what this adapter has always produced:
the promotion adds nothing to the branch that never populates canonical geo
at all.

The v1.1.0 `NETWORK` observation payload also requires a `features.protocol`
string that the locked v1.0 payload does not. This adapter supplies `"AIS"`
there, and only on the 1.1.0-stamped branch, so the field never leaks onto a
v1.0 event.

## Native features

| Key | Source |
|---|---|
| `ais_mmsi` | the subject; a message without one is refused |
| `ais_message_type` | AIS message type; absent on a record with no message type |
| `ais_transceiver_class` | the declared transceiver class, `A` or `B`, carried only on a record with no message type |
| `ais_lat_deg` / `ais_lon_deg` | the broadcast position, carried natively on both branches regardless of what canonical geo says |
| `ais_sog_kt` / `ais_cog_deg_true` / `ais_heading_deg_true` | motion, sentinels removed |
| `ais_nav_status_code` | declared navigation status, as a code |
| `ais_shiptype_code` | declared ship type, as a code, 1 to 255; a message 19's own, or merged with a usable `static_rxtime` |
| `ais_position_accuracy_high` | the one-bit accuracy declaration; still has no canonical home |
| `ais_second_of_minute` / `ais_second_status` | the `second` field, split by meaning |
| `ais_signal_power_db` | receiver-relative power, never `power_dbm` |
| `ais_shipname` / `ais_callsign` | text, `@` padding stripped; a message 19's own name, or merged with a usable `static_rxtime` |
| `ais_imo` | declared IMO number, merged static data, seven digits |
| `ais_to_bow_m` / `ais_to_stern_m` / `ais_to_port_m` / `ais_to_starboard_m` | declared dimensions from the reference point, merged static data, all four or none; top values are lower bounds |
| `ais_draught_m` | declared draught in metres, merged static data; 25.5 is a lower bound |
| `ais_destination` | declared destination, merged static data, padding stripped, never parsed |
| `ais_eta_utc_month` / `ais_eta_utc_day` | declared ETA date, merged static data, as a pair; no year |
| `ais_eta_utc_hour` / `ais_eta_utc_minute` | declared ETA time, merged static data, as a pair |
| `ais_static_rx_ts` | receipt time of the merged static data, UTC `Z`; rides whenever a static field rides with a usable `static_rxtime` |
| `ais_channel_a_hz` / `ais_channel_b_hz` | band context |
| `ais_receiver_id` | supplied by the caller |

## What is never inferred

MMSI encodes country and service in its leading digits, `shiptype` is a declared
code, and navigation status is a declared enum. None becomes a ZMeta
classification or identity here. An `OBSERVATION_EVENT` carrying identity or
classification is an authority-boundary violation the kernel refuses, and these
are the vessel's own claims for an inference stage to adjudicate, not facts the
receiver established. On a record with no message type, `ais_transceiver_class`
is the record source's statement of the transmitting equipment's category,
not a classification of the vessel, and nothing is inferred from it: neither
a message type nor a kind of vessel.

## Modality is `NETWORK`, and it is a judgement

Same reasoning as the ADS-B adapter. Contract 7.4 gives RF a normative minimum
feature set including `power_dbm`, and a decoder reports signal power in
uncalibrated dB relative to its own chain. Emitting that as `power_dbm` is
laundering, so the observation is modelled as the decoded message and power is
carried natively. A deployment with a calibrated receiver could honestly emit
RF; that is a later refinement, not something to fake here.

## Refusals

| Input | Result |
|---|---|
| Not a position report type | no event |
| A message type that is present but is not an integer | no event, with or without a declared class |
| No message type and no shipborne transceiver class | no event; a position alone does not show a vessel's report |
| No message type and no usable position | no event; nothing shows the record is a position report |
| No MMSI, or an unusable one | no event; there is no subject |
| No usable reception time | no event |
| A present but impossible `rxtime` or `timestamp` | no event; a corrupt time channel is a decoder fault, not a reason to borrow another clock |
| Position sentinels on a typed message | event without a position; the emitter was still decoded |
| Non-finite number in any field | that field dropped |
| A speed or course the field cannot encode | that field dropped |
| Merged static fields with no `static_rxtime` | the IMO number, dimensions, draught, destination and ETA dropped; the name, call sign and ship type dropped too, except a message 19's own name and ship type |
| A `static_rxtime` that is present but not AIS-catcher's `rxtime` shape, not a calendar moment, later than the report's `rxtime`, or on a report not dated by its own `rxtime` | every merged static field dropped, the name, call sign and ship type included; the report is still translated |

Reception time is trusted only when it can be a moment: `rxtime` must parse as
a calendar date (the channel is recognised by its fourteen-digit AIS-catcher
shape; any other shape under that key is treated as absent), and an epoch
`timestamp` below 2000-01-01 is read as some other quantity that leaked in
under that name, not as epoch seconds.

`translate_stream` takes any iterable of message dicts, a generator included.
It raises for a non-iterable, and for the two iterables that read as an
accidental empty sea, a single message dict and a string, rather than
returning an empty list: zero events from a miswired call must not look
identical to zero events from an empty sea. One refused message never stops
the batch.

Beyond the shared sentinels, message 27's speed bound is its own field's: 0 to
62 kt, not the Class A 102.2.

Refusals are dropped, not patched. The count is the caller's to observe: an
adapter that invents a position to keep its yield up is the failure mode this
whole file exists to avoid.
