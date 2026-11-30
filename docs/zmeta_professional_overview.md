# ZMeta Professional Overview

Status: advisory overview for engineers, operators, and leadership.
Current release context: ZMeta v1.1.27.

This document explains what ZMeta is, why it exists, how the reference stack
works, and what operational workflows it enables. It also shows what source
data looks like before and after translation, how an adapter is built, and
what a node needs to run ZMeta at the edge; every byte count and compute
figure on this page is measured from this repository. It is not the
normative contract. When implementation details conflict, use the authority
order in `docs/zmeta_change_governance.md`, starting with
`spec/semantics-contract.md`, the canonical schemas under `schema/`, and the
policy pack under `policy/`. For a concept-by-concept map of the standard,
with each rule's definition site and enforcement status, see
[`docs/zmeta_ontology_reference.md`](zmeta_ontology_reference.md).

![ZMeta at a glance: sensors collect, an edge adapter translates to OBSERVATION events, which become INFERENCE, FUSION, STATE, and COMMAND events, with a retask loop back to collection and SYSTEM events across every stage.](img/c1-zmeta-at-a-glance.svg)

## Contents

| Part | Sections |
| --- | --- |
| What ZMeta is | [Executive Summary](#executive-summary) · [The Problem ZMeta Solves](#the-problem-zmeta-solves) · [Why ZMeta Is The Right Solution](#why-zmeta-is-the-right-solution) · [What ZMeta Is](#what-zmeta-is) · [Core Semantic Pipeline](#core-semantic-pipeline) · [Event Shape And Schema](#event-shape-and-schema) · [Semantic Boundaries](#semantic-boundaries) |
| The data on the wire | [What The Data Looks Like: Raw Versus ZMeta](#what-the-data-looks-like-raw-versus-zmeta) · [Bandwidth Efficiency Profiles](#bandwidth-efficiency-profiles) · [Encodings](#encodings-json-cbor-compact-cbor-and-protobuf) |
| Building and running it | [Adapters](#adapters) · [Building An Adapter](#building-an-adapter) · [Gateway And Containerized Deployment](#gateway-and-containerized-deployment) · [Running ZMeta At The Edge](#running-zmeta-at-the-edge) · [Edge Footprint: Storage And Compute](#edge-footprint-storage-and-compute) · [Transport, Security, And Versioning At The Edge](#transport-security-and-versioning-at-the-edge) |
| Trust and governance | [Data Governance](#data-governance) · [Risk Adjudication](#risk-adjudication-and-accepted-risk-filtering) · [AI Provenance](#ai-provenance) |
| Putting it to work | [Operational Scenario](#operational-scenario-rf-detection-to-automated-retasking-workflow) · [Additional Example Workflows](#additional-example-workflows) · [What ZMeta Enables](#what-zmeta-enables) · [Why Engineers Need It](#why-engineers-need-it) · [Why Operators Need It](#why-operators-need-it) · [Why Leadership Needs It](#why-leadership-needs-it) · [Adoption Pattern](#adoption-pattern) · [Key Implementation Surfaces](#key-implementation-surfaces) · [Current Limits And Future Work](#current-limits-and-future-work) · [Bottom Line](#bottom-line) |

## Executive Summary

ZMeta is a transport-agnostic semantic metadata standard for resilient ISR,
edge sensing, tactical interoperability, and bandwidth-aware dissemination. It
does not replace CoT, MAVLink, JREAP, MISB, vendor sensor formats, or command
and control systems. Instead, it gives heterogeneous systems a shared language
for describing what was observed, what was inferred, what was fused into a
track, what state should be shown to an operator, and what mission intent is
being requested.

The core idea is simple: keep semantic truth explicit at every boundary.

An RF sensor line of bearing is not the same thing as a classified emitter. A
classifier result is not the same thing as a fused track. A fused track is not
the same thing as an operator display projection. A display projection is not
an unrestricted command basis. ZMeta makes those distinctions machine-checkable
so data can move across edge nodes, gateways, analytics, GCS software, TAK
clients, and downstream mission systems without silently changing meaning.

For leadership, ZMeta reduces integration risk. It lets teams add sensors,
adapters, AI models, gateways, and tactical views without creating a custom
data dialect for every mission thread.

For operators, ZMeta improves trust. It preserves lineage, timing quality,
confidence, accepted-risk labels, and command-safety boundaries so degraded or
externally promoted data does not look cleaner than it is.

For engineers, ZMeta provides a governed contract. The schema, policy pack,
adapters, gateway, encodings, conformance fixtures, release manifest, and tests
work together to keep implementations interoperable.

For people running it at the edge, ZMeta is small. The reference gateway is
Python with four direct package requirements and starts in under a second on a
desktop core. Held at 150 Profile H observations per second for eight minutes,
it settled at 3.3 ms of CPU per event, half of one desktop core, and about 54
MiB of memory; a Profile L track state crosses the link in 150 bytes of
compact CBOR. The measurements and the commands behind them are in
[Edge Footprint: Storage And Compute](#edge-footprint-storage-and-compute).

## The Problem ZMeta Solves

Modern ISR and edge autonomy stacks are built from systems that speak different
languages:

- SDRs report spectra, bearings, power levels, and capture files.
- EO/IR systems report frames, regions of interest, detections, and
  classifications.
- AI models report claims with model-specific confidence and provenance.
- Fusion engines create track identity and state estimates.
- GCS and TAK systems need compact operator-facing tracks.
- MAVLink and other platform interfaces execute tasking through their own
  safety and deconfliction layers.
- Bandwidth-constrained links need very small packets.
- Audit and after-action review need high-fidelity history.

Without a governed semantic layer, integration teams tend to collapse these
stages into whatever downstream interface is available. Common failure modes
include:

- raw observations being promoted directly into state;
- inferred labels being treated as measured facts;
- lossy external tracks re-entering the system as authoritative state;
- stale or degraded data being forwarded without visible risk labels;
- profile thinning removing lineage, confidence, TTL, or use limits;
- schema-valid messages bypassing producer authority, timing, or command
  safety policy;
- every adapter creating a private vocabulary that cannot interoperate.

ZMeta solves this by separating the semantic pipeline from the transport. It
defines stable event families, exact version dispatch, validation rules,
policy-enforced authority boundaries, profile projection rules, and adapter
obligations.

![Two panels: without a shared model, every native source needs a bespoke bridge to every tactical output; through ZMeta, each source and each output needs one adapter, meeting at a canonical model.](img/e1-adapt-once.svg)

*Figure: the integration arithmetic, counted from this repository's own
adapter estate at generation time. Every bespoke bridge re-decides units,
timestamps, identity, and confidence on its own; the canonical model decides
once, and a new source costs one adapter instead of one bridge per consumer.*

## Why ZMeta Is The Right Solution

ZMeta is intentionally strict where meaning matters and flexible where mission
configuration matters.

It is strict about:

- event identity and version dispatch;
- event-family separation;
- units, geodesy, and timing quality;
- confidence and uncertainty semantics;
- lineage for derived events;
- profile thinning without reinterpretation;
- producer authority and command safety;
- external promotion evidence;
- accepted-risk labels and use limits.

It is flexible through:

- deployment policy;
- profile selection;
- adapter mappings;
- namespaced extensions;
- gateway configuration;
- conformance classes;
- release-pinned baselines.

That split is the central design decision. ZMeta does not need to become a
complete mission ontology to be useful. It defines the load-bearing kernel that
prevents semantic corruption, then lets teams adapt the implementation through
policy, profiles, adapters, and extensions.

## What ZMeta Is

ZMeta is four things working together:

1. A semantic contract that defines what events mean.
2. A versioned schema that validates event structure.
3. A policy-driven enforcement model that handles runtime authority, timing,
   lineage, routing, risk, and command constraints.
4. A reference stack with gateways, adapters, encodings, examples, validators,
   conformance tests, and release tooling.

ZMeta is not:

- a transport;
- a raw data container;
- a replacement for TAK, CoT, MAVLink, JREAP, MISB, or vendor formats;
- a mutable object database;
- a safety-critical actuator protocol;
- a general C2 system.

The practical role of ZMeta is to normalize mission-relevant metadata so that
heterogeneous tools can exchange it without losing operational meaning.

ZMeta is a layer, not an application. Anything built with it (a COP, an
adapter, a fusion service) is a product, and every product in a ZMeta
deployment is replaceable. ZMeta itself is the layer those products agree
through, a thin waist between producers and consumers, the way
independently built systems agree through a shared interface specification
or text systems agree through a character standard. Its peers are interface
standards and semantic contracts.

![Hourglass diagram: producer products above and consumer products below are replaceable; the narrow waist between them is the locked contract every party agrees on.](img/f1-thin-waist.svg)

*Figure: the thin waist, with producer and projection counts read from this
repository's adapter estate and the family count read from the locked
schema at generation time. Products do not have to agree with each other;
each agrees with the contract at the waist, which is why swapping one
leaves the rest working.*

## Core Semantic Pipeline

ZMeta models ISR information as events. Each event says what happened, who
produced it, when it happened, what it means, and how it relates to prior
events.

```mermaid
flowchart LR
  Obs["OBSERVATION_EVENT<br/>measured facts"]
  Inf["INFERENCE_EVENT<br/>AI / analytic claim"]
  Fus["FUSION_EVENT<br/>track identity"]
  St["STATE_EVENT<br/>operator-facing track"]
  Cmd["COMMAND_EVENT<br/>bounded mission intent"]
  Sys["SYSTEM_EVENT<br/>health, timing, link, TASK_ACK"]

  Obs -->|"derive (+ lineage)"| Inf
  Inf -->|"contribute to"| Fus
  Fus -->|"project"| St
  St -->|"justify"| Cmd
  Sys -.->|"status across every stage"| St
```

Each transition is a deliberate, evidence-bearing promotion: data only moves
to a higher-authority lane when lineage, timing, and confidence support it.

The primary event families are:

| Event family | Meaning | Typical producer |
| --- | --- | --- |
| `OBSERVATION_EVENT` | Measured facts from a sensor, such as RF bearing, power, EO metadata, acoustic facts, or network facts. | Edge sensor adapter |
| `INFERENCE_EVENT` | Analytic or AI claim derived from observations, such as classification, anomaly, association, or behavior. | Model or analytics node |
| `FUSION_EVENT` | Track association, track creation, identity continuity, or multi-source fusion. | Fusion service |
| `STATE_EVENT` | Current operator-facing track projection suitable for display or tactical export. | Gateway, fusion node, or authorized projection service |
| `COMMAND_EVENT` | Bounded mission intent that must pass command policy and out-of-band deconfliction before actuation. | Authorized command producer |
| `SYSTEM_EVENT` | Health, timing, link, task acknowledgement, validation, or diagnostic status. | Gateway, platform, adapter, validator |

The whole vocabulary fits in one table. These are the only event types and
subtypes the locked v1.0 schema accepts
(`schema/zmeta-event-1.0.schema.json`); the experimental v1.1.0 branch adds
the subtypes in the last column, which are valid only under
`zmeta_version: "1.1.0"` (`schema/zmeta-event-1.1.0.schema.json`, contract
sections 7.2, 7.3 and 21).

| Event type | v1.0 subtypes | Added by the v1.1.0 branch |
| --- | --- | --- |
| `OBSERVATION_EVENT` | `RF`, `EO`, `IR`, `ACOUSTIC`, `NETWORK` | none |
| `INFERENCE_EVENT` | `CLASSIFICATION`, `ASSOCIATION`, `ANOMALY`, `BEHAVIOR` | none |
| `FUSION_EVENT` | `TRACK_FUSION` | none |
| `STATE_EVENT` | `TRACK_STATE` | none |
| `COMMAND_EVENT` | `GOTO`, `ORBIT`, `HOLD`, `SEARCH_BOX` | `CHANGE_SENSOR_MODE`, `LAND`, `LOITER`, `RETURN_TO_BASE`, `SCAN_RF`, `TRACK_TARGET` |
| `SYSTEM_EVENT` | `LINK_STATUS`, `TIME_STATUS`, `SCHEMA_VIOLATION`, `TASK_ACK` | `PLATFORM_STATUS`, `SENSOR_STATUS` |

This separation matters because each layer has different authority. A raw RF
line of bearing can support a future track estimate, but it is not itself a
track. A classifier can say "this looks like emitter class X," but it cannot
assign authoritative track identity. A track displayed in TAK is useful to an
operator, but it may still be prohibited from serving as an autonomy tasking
basis if timing, confidence, lineage, or promotion evidence is weak.

## Event Shape And Schema

The canonical validation entry point is:

```text
schema/zmeta-event.schema.json
```

That schema dispatches strictly by `zmeta_version`. A v1.0 event is validated
as v1.0. A v1.1.0 event is validated as the experimental v1.1.0 branch. Future
or v1.1.0-only vocabulary is not valid under `zmeta_version: "1.0"`.

A ZMeta event has a stable envelope:

```json
{
  "zmeta_version": "1.0",
  "event": {
    "event_id": "uuidv7",
    "event_type": "OBSERVATION_EVENT",
    "event_subtype": "RF",
    "ts": "2025-01-17T14:30:00Z"
  },
  "source": {
    "platform_id": "edge-node-1",
    "node_role": "EDGE",
    "producer": "rf-sensor-1",
    "sensor_id": "kraken-1"
  },
  "payload": {},
  "lineage": {
    "based_on": [],
    "transform": "translate:kraken@1.0.0"
  },
  "profile": "H"
}
```

An observation carries no top-level `confidence`; inference, fusion, and state
events must carry one (contract section 7.1).

![Annotated anatomy of a ZMeta event: zmeta_version, event, source, payload, confidence, lineage, and profile, each labeled with what it guarantees.](img/b1-event-anatomy.svg)

*Figure: identity, origin, meaning, trust, and lineage travel together in every
event. Rendered from the repo's own example events; see
`docs/diagrams/generate_figures.py`.*

The schema enforces structural and cross-field rules, including:

- exact version selection;
- UUIDv7 event identity shape;
- required envelope fields;
- event type and subtype vocabulary;
- subtype and payload discriminator matching;
- timestamp formatting with UTC trailing `Z`;
- confidence presence or prohibition by event type;
- profile/event-type compatibility when `profile` is present;
- required lineage for derived events;
- command payload restrictions;
- state payload restrictions.

Schema validation is necessary, but not sufficient. ZMeta also needs policy and
conformance because schema alone cannot prove producer authority, actual time
source quality, parent-event availability, command deconfliction, or whether a
lossy external track should be promoted into authoritative state.

## Semantic Boundaries

ZMeta is strict about what each event type may contain.

Observation events contain measured facts. RF observations can carry fields such
as center frequency, bandwidth, power, bearing, bearing uncertainty, and sensor
position. They do not assign track identity.

Inference events contain model or analytic claims. They carry confidence and
lineage to observations. They do not own track state.

Fusion events create or update track association and identity. They should make
clear which observations or inferences contributed to the fused result.

State events are compact operator-facing track projections. They may contain
track ID, geo, class, source summary, heading, speed, confidence, validity
window, and lineage. They must not contain raw observation features, raw
measurements, data references, or modality fields.

Command events carry bounded mission intent. They do not carry arbitrary
actuator controls and do not bypass platform deconfliction. In the reference
MAVLink egress path, a ZMeta command becomes a mission-intent object that a
separate deconfliction/control node can translate into MAVLink or another
platform API.

System events carry operational status, timing, link state, task acknowledgments,
policy diagnostics, schema violations, and health reports.

## What The Data Looks Like: Raw Versus ZMeta

An adapter turns one source record into one or more ZMeta events. Each event
is larger than a terse source record, because it states what the record
leaves implicit, and much smaller than raw signal data, which stays on the
node that recorded it. This section shows every event family next to the
source it came from, with the bytes of each. The next section shows what each
bandwidth profile does to those events.

**About the example data.** Every example in this section is made up. The
inputs have the shapes the reference adapters consume, and their values were
chosen for this page: no identifier, position, or time in them comes from a
recorded vessel, aircraft, or sensor, and the AIS MMSI and the ADS-B address
are placeholders. The ZMeta events are the reference adapters' actual output
for those inputs, and each one passes the schema its `zmeta_version` names.
The inputs live in
[`docs/diagrams/raw_inputs.json`](diagrams/raw_inputs.json), and
`python docs/diagrams/generate_figures.py` re-runs the adapters and
re-measures every byte count. Adapters mint a fresh UUIDv7 `event_id` on every
run, so the identifiers below differ from run to run while every byte count
stays the same.

```mermaid
flowchart LR
  K["KrakenSDR DOA CSV row"] --> O["OBSERVATION_EVENT"]
  A["AIS-catcher JSON message"] --> O
  D["dump1090 aircraft.json entry"] --> O
  P["SignalHunter PSD capture"] --> O
  V["CV detector JSON"] --> I["INFERENCE_EVENT"]
  O -->|"track projector"| F["FUSION_EVENT"]
  F --> S["STATE_EVENT"]
  M["decoded MAVLink link and clock figures"] --> Y["SYSTEM_EVENT"]
  C["COMMAND_EVENT"] -->|"MAVLink egress"| MI["MissionIntent JSON"]
```

![Bar chart: for five sources, the bytes of one source record next to the bytes of the ZMeta event the reference adapter makes from it, as JSON and as compact CBOR or CBOR.](img/g1-raw-vs-zmeta.svg)

*Figure: bytes in and bytes out for five sources, measured when the figure is
generated. The AIS and ADS-B events use fields of the experimental v1.1.0
branch: AIS reports no altitude, so its position is declared two-dimensional,
and the ADS-B position carries the error ellipse its NACp value declares. The
compact encoding covers v1.0 events only and refuses both
(`spec/compact-binary-mapping.md`), so they travel as CBOR, JSON, or
protobuf. The SignalHunter bar is cut: the capture is 17,500 bytes.*

### Byte counts for every example

JSON sizes are for the event written without whitespace. Compact CBOR is
specified for v1.0 events; "v1.0 only" marks a v1.1.0 event it refuses.

| Source record | Source bytes | ZMeta event | `zmeta_version` | JSON | CBOR | Compact | Protobuf |
| --- | ---: | --- | --- | ---: | ---: | ---: | ---: |
| KrakenSDR DOA CSV row | 39 | `OBSERVATION_EVENT` / `RF` | 1.0 | 930 | 805 | 640 | 785 |
| AIS-catcher JSON message | 178 | `OBSERVATION_EVENT` / `NETWORK` | 1.1.0 | 907 | 788 | v1.0 only | 775 |
| (the AIS observation, through the track projector) | | `FUSION_EVENT` / `TRACK_FUSION` | 1.1.0 | 780 | 694 | v1.0 only | 603 |
| (the fusion event, through the track projector) | | `STATE_EVENT` / `TRACK_STATE` | 1.1.0 | 681 | 594 | v1.0 only | 504 |
| dump1090 aircraft.json entry | 184 | `OBSERVATION_EVENT` / `NETWORK` | 1.1.0 | 886 | 796 | v1.0 only | 754 |
| Decoded KLV tag set | 61 | `OBSERVATION_EVENT` / `EO` | 1.0 | 553 | 480 | 320 | 408 |
| CV detector JSON | 191 | `INFERENCE_EVENT` / `CLASSIFICATION` | 1.0 | 856 | 748 | 512 | 665 |
| SignalHunter PSD capture (5 frames) | 17,500 | `OBSERVATION_EVENT` / `RF` | 1.0 | 945 | 822 | 657 | 800 |
| Decoded MAVLink link figures | 155 | `SYSTEM_EVENT` / `LINK_STATUS` | 1.0 | 464 | 396 | 154 | 332 |
| Decoded MAVLink clock figures | 154 | `SYSTEM_EVENT` / `TIME_STATUS` | 1.0 | 418 | 352 | 92 | 286 |
| MissionIntent JSON, made from the command (egress) | 140 | `COMMAND_EVENT` / `GOTO` | 1.0 | 534 | 447 | 217 | 391 |

### Observation: a KrakenSDR bearing

A KrakenSDR direction-finding array reports each bearing as one CSV row:
epoch seconds, azimuth relative to the array, a 0 to 99 confidence, RSSI, and
centre frequency (`adapters/ingress/kraken/README.md`).

```text
1767268800.250,212.4,78,-61.5,433920000
```

The reference adapter (`translate_csv_row`) makes a 930-byte
`OBSERVATION_EVENT` / `RF` from those 39 bytes. What it adds is what the row
leaves implicit:

- **Time:** the epoch seconds become `2026-01-01T12:00:00.250Z`, UTC with a
  trailing `Z`, and the event states how good that clock is. The row does not
  say, so `timing_quality` reads `UNSYNCED` with a 60,000 ms worst case
  instead of a quality nobody measured.
- **Frame:** the bearing is rotated from the array to true north with the
  platform heading supplied by the deployment (212.4 degrees on the array
  plus a 90 degree heading is 302.4 degrees true), and the event names the
  frame and the heading source. The array-relative value is kept beside it.
- **Uncertainty:** the 0 to 99 confidence becomes a one-sigma angular error
  in degrees, and `calibration_state` stays `UNCALIBRATED` until the
  deployment states otherwise.
- **Units and position:** frequency in hertz, the array's RSSI reading under
  `features.power_dbm` as the adapter's README maps it, and the sensor's
  surveyed WGS-84 position with a height above the ellipsoid.
- **Identity:** a UUIDv7 `event_id`, the platform, the producer, and the
  sensor.

<details>
<summary>The ZMeta event made from that row (930 bytes as JSON, 640 as compact CBOR)</summary>

```json
{
  "zmeta_version": "1.0",
  "event": {
    "event_id": "01a22c85-b881-715e-b45c-359d5d32698a",
    "event_type": "OBSERVATION_EVENT",
    "event_subtype": "RF",
    "ts": "2026-01-01T12:00:00.250Z"
  },
  "source": {
    "platform_id": "rf-node-01",
    "node_role": "EDGE",
    "producer": "krakensdr-adapter",
    "sensor_id": "krakensdr_rf"
  },
  "payload": {
    "modality": "RF",
    "features": {
      "center_freq_hz": 433920000.0,
      "bandwidth_hz": 0.0,
      "power_dbm": -61.5,
      "angular_error_deg": 9.545454545454547,
      "kraken_confidence_0_99": 78.0,
      "sensor_hw": "krakensdr",
      "doa_array_relative_deg": 212.4
    },
    "quality": {
      "measurement_error": {
        "value": 9.545454545454547,
        "unit": "deg",
        "metric": "1_SIGMA"
      },
      "calibration_state": "UNCALIBRATED",
      "bearing_frame": "TRUE_NORTH",
      "heading_source": "AHRS_TRUE",
      "geo_status": "AVAILABLE"
    },
    "timing_quality": {
      "time_source": "UNKNOWN",
      "sync_state": "UNSYNCED",
      "est_error_ms": 60000,
      "last_sync_ts": "2026-01-01T12:00:00.250000Z"
    },
    "bearing": {
      "az_deg": 302.4
    },
    "geo": {
      "lat": 34.0,
      "lon": -118.0,
      "alt_m": 100.0
    }
  }
}
```

`bandwidth_hz: 0.0` is the adapter's declared sentinel for "emitter
bandwidth not measured" (`adapters/ingress/kraken/README.md`,
`adapters/AUTHORING.md` section 3).

</details>

### Observation: an AIS position report

AIS-catcher decodes the VHF broadcasts a vessel makes about itself and writes
each one as JSON; the AIS adapter reads that JSON and leaves raw NMEA
`!AIVDM` sentences to the decoder (`adapters/ingress/ais/README.md`).

```json
{"type":1,"mmsi":123456789,"lat":33.5,"lon":-118.5,"speed":11.2,"course":284.0,"heading":283,"status":0,"accuracy":true,"second":15,"signalpower":-28.9,"rxtime":"20260101120015"}
```

The 178-byte record becomes a 907-byte `OBSERVATION_EVENT` / `NETWORK`. AIS
reports no altitude, so the event declares a two-dimensional position
(`dimensionality: "2D"`, `geo_status: VERTICAL_UNAVAILABLE`) instead of
inventing a height, and that declaration is v1.1.0 vocabulary. The vessel's
own claims (identity, speed in knots, course and heading in degrees true)
travel as named native fields, because the receiver only heard them.

<details>
<summary>The ZMeta event made from that message (907 bytes as JSON, 788 as CBOR)</summary>

```json
{
  "zmeta_version": "1.1.0",
  "event": {
    "event_id": "01a22c85-b8e6-7752-a7f3-e45d86f1b7ac",
    "event_type": "OBSERVATION_EVENT",
    "event_subtype": "NETWORK",
    "ts": "2026-01-01T12:00:15.000Z"
  },
  "source": {
    "platform_id": "ais-node-01",
    "node_role": "EDGE",
    "producer": "rf-sensor-ais-01"
  },
  "payload": {
    "modality": "NETWORK",
    "features": {
      "ais_mmsi": 123456789,
      "ais_channel_a_hz": 161975000,
      "ais_channel_b_hz": 162025000,
      "ais_receiver_id": "rtlsdr-01",
      "ais_message_type": 1,
      "ais_lat_deg": 33.5,
      "ais_lon_deg": -118.5,
      "ais_sog_kt": 11.2,
      "ais_cog_deg_true": 284.0,
      "ais_heading_deg_true": 283,
      "ais_nav_status_code": 0,
      "ais_position_accuracy_high": true,
      "ais_second_of_minute": 15,
      "ais_signal_power_db": -28.9,
      "protocol": "AIS"
    },
    "timing_quality": {
      "time_source": "UNKNOWN",
      "sync_state": "UNSYNCED",
      "est_error_ms": 60000,
      "last_sync_ts": "2026-01-01T12:00:15Z"
    },
    "quality": {
      "geo_status": "VERTICAL_UNAVAILABLE"
    },
    "geo": {
      "lat": 33.5,
      "lon": -118.5,
      "dimensionality": "2D"
    }
  }
}
```

</details>

The ADS-B adapter reads a dump1090 or readsb `aircraft.json` entry the same
way: 184 bytes in, an 886-byte `OBSERVATION_EVENT` / `NETWORK` out, with a
three-dimensional position from the geometric altitude and the containment
radius its NACp value declares as an error ellipse, a v1.1.0 field
(`adapters/ingress/adsb/README.md`). The SignalHunter adapter shows the opposite
direction: a 17,500-byte capture of four power-spectral-density sweeps and a
GPS fix becomes one 945-byte line-of-bearing observation, and the sweeps stay
on the node (`adapters/ingress/signalhunter/`).

### Inference: a detector's classification

A computer-vision detector reports what it saw as JSON. The detection names
the `OBSERVATION_EVENT` / `EO` it was made from, here an observation the KLV
adapter built from decoded video metadata.

```json
{"class_name":"vehicle","confidence":0.82,"gps":[34.0004,-118.0003],"altitude_hae_m":96.0,"timestamp":"2026-01-01T12:00:00.400+00:00","source_event_id":"01a22c85-b8f1-772b-8047-2de193f591ec"}
```

The EO-CV adapter turns the 191 bytes into an 856-byte `INFERENCE_EVENT` /
`CLASSIFICATION`: the label becomes a claim, the detector's 0.82 becomes the
event's confidence, the timestamp is normalized to the `Z` form, and lineage
points at the parent observation, so the claim can always be traced to the
evidence it rests on. The claim also names the model that made it; this
detection carries no `model_name` or `model_version`, so the adapter's own
name and version stand in.

<details>
<summary>The ZMeta event made from that detection (856 bytes as JSON, 512 as compact CBOR)</summary>

```json
{
  "zmeta_version": "1.0",
  "event": {
    "event_id": "01a22c85-b8f3-707d-9876-ff725d64a768",
    "event_type": "INFERENCE_EVENT",
    "event_subtype": "CLASSIFICATION",
    "ts": "2026-01-01T12:00:00.400000Z"
  },
  "source": {
    "platform_id": "eo-node-01",
    "node_role": "GATEWAY",
    "producer": "eo-cv-adapter",
    "sensor_id": "eo_camera"
  },
  "payload": {
    "inference_type": "CLASSIFICATION",
    "claim": {
      "label": "vehicle",
      "geo_source": "detection",
      "geo": {
        "lat": 34.0004,
        "lon": -118.0003,
        "alt_m": 96.0
      },
      "source_event_id": "01a22c85-b8f1-772b-8047-2de193f591ec"
    },
    "model": {
      "name": "eo-cv",
      "version": "1.1.0"
    },
    "based_on": [
      "01a22c85-b8f1-772b-8047-2de193f591ec"
    ],
    "timing_quality": {
      "time_source": "UNKNOWN",
      "sync_state": "UNSYNCED",
      "est_error_ms": 60000,
      "last_sync_ts": "2026-01-01T12:00:00.400000Z"
    }
  },
  "confidence": 0.82,
  "lineage": {
    "based_on": [
      "01a22c85-b8f1-772b-8047-2de193f591ec"
    ],
    "transform": "translate:eo-cv-detection@1.1.0"
  }
}
```

</details>

### Fusion and state: the track one AIS report starts

A vessel that broadcasts its own identity needs no association algorithm: the
reference track projector (`adapters/projector/track/`) takes the AIS
observation above and emits a `FUSION_EVENT` that opens track
`mmsi-123456789` with the observation as its member, then a `STATE_EVENT`
that an operator display can render. The state carries what a display needs
(track, position, validity window, confidence) and cites the fusion event; the
fusion event cites the observation. Both are v1.1.0 because the position is
two-dimensional. The confidence of 0.9 is a deployment setting: a broadcast
carries no probability that it is true, so the projector refuses to start
without the operator's stated trust in decoded broadcasts from this receiver
(`adapters/projector/track/README.md`).

<details>
<summary>The FUSION_EVENT (780 bytes as JSON) and the STATE_EVENT (681 bytes as JSON)</summary>

```json
{
  "zmeta_version": "1.1.0",
  "event": {
    "event_id": "01a22c85-b8ea-73b6-860f-7dd4067299e6",
    "event_type": "FUSION_EVENT",
    "event_subtype": "TRACK_FUSION",
    "ts": "2026-01-01T12:00:15.000Z"
  },
  "source": {
    "platform_id": "ais-node-01",
    "node_role": "GATEWAY",
    "producer": "fusion-track-projector"
  },
  "payload": {
    "track_id": "mmsi-123456789",
    "members": [
      "01a22c85-b8e6-7752-a7f3-e45d86f1b7ac"
    ],
    "stability": 0.2,
    "last_seen_ts": "2026-01-01T12:00:15.000Z",
    "timing_quality": {
      "time_source": "UNKNOWN",
      "sync_state": "UNSYNCED",
      "est_error_ms": 60000,
      "last_sync_ts": "2026-01-01T12:00:15Z"
    },
    "geo": {
      "lat": 33.5,
      "lon": -118.5,
      "dimensionality": "2D"
    },
    "quality": {
      "geo_status": "VERTICAL_UNAVAILABLE"
    }
  },
  "confidence": 0.9,
  "lineage": {
    "based_on": [
      "01a22c85-b8e6-7752-a7f3-e45d86f1b7ac"
    ],
    "transform": "associate:broadcast-identity@1.0.0"
  }
}
```

```json
{
  "zmeta_version": "1.1.0",
  "event": {
    "event_id": "01a22c85-b8ea-73b6-860f-7dd512889c6b",
    "event_type": "STATE_EVENT",
    "event_subtype": "TRACK_STATE",
    "ts": "2026-01-01T12:00:15.000Z"
  },
  "source": {
    "platform_id": "ais-node-01",
    "node_role": "GATEWAY",
    "producer": "fusion-track-projector"
  },
  "payload": {
    "track_id": "mmsi-123456789",
    "geo": {
      "lat": 33.5,
      "lon": -118.5,
      "dimensionality": "2D"
    },
    "valid_for_ms": 30000,
    "quality": {
      "geo_status": "VERTICAL_UNAVAILABLE"
    },
    "timing_quality": {
      "time_source": "UNKNOWN",
      "sync_state": "UNSYNCED",
      "est_error_ms": 60000,
      "last_sync_ts": "2026-01-01T12:00:15Z"
    }
  },
  "confidence": 0.9,
  "lineage": {
    "based_on": [
      "01a22c85-b8ea-73b6-860f-7dd4067299e6"
    ],
    "transform": "project:track-state@1.0.0"
  }
}
```

</details>

### Command: a GOTO and the mission intent it becomes

Commands start inside a ZMeta deployment, from an operator workflow or mission
logic, and leave it through an egress adapter. The MAVLink egress
(`adapters/egress/mavlink/`) turns the shipped Profile H `GOTO` example
(`examples/zmeta-profile-H-examples.jsonl`) into the MissionIntent JSON a
separate deconfliction node translates into MAVLink:

```json
{"task_id":"task-h-0001","task_type":"GOTO","valid_for_ms":600000,"requires_deconfliction":true,"target_lat":36.0006,"target_lon":-117.8004}
```

The 534-byte command becomes a 140-byte intent. The intent keeps the task, its
validity window, the deconfliction requirement, and the target; the command's
identity, source, and timing stay in the ZMeta stream for audit. A command
carries no altitude (contract section 7.8), and the MissionIntent adapter
refuses one that does (`adapters/egress/mavlink/README.md`).

<details>
<summary>The ZMeta COMMAND_EVENT (534 bytes as JSON, 217 as compact CBOR)</summary>

```json
{
  "zmeta_version": "1.0",
  "event": {
    "event_id": "019c2b5c-c046-70e1-b6aa-34c4abebdbab",
    "event_type": "COMMAND_EVENT",
    "event_subtype": "GOTO",
    "ts": "2025-01-17T14:50:08Z"
  },
  "source": {
    "platform_id": "comms-node-1",
    "node_role": "GATEWAY",
    "producer": "sensorops"
  },
  "profile": "H",
  "payload": {
    "task_id": "task-h-0001",
    "task_type": "GOTO",
    "target_geo": {
      "lat": 36.0006,
      "lon": -117.8004
    },
    "valid_for_ms": 600000,
    "requires_deconfliction": true,
    "timing_quality": {
      "time_source": "GPS_PPS",
      "sync_state": "LOCKED",
      "est_error_ms": 1,
      "last_sync_ts": "2025-01-17T14:29:59Z"
    }
  }
}
```

</details>

### System: link and clock status

A MAVLink bridge decodes link figures from the autopilot's status messages and
hands them to the MAVLink adapter, which emits `SYSTEM_EVENT` / `LINK_STATUS`
(464 bytes as JSON, 154 as compact CBOR) and, from the system time it reports,
`SYSTEM_EVENT` / `TIME_STATUS` (418 and 92 bytes). The adapter's inputs:

```json
{"platform_id":"uav-01","latency_ms":180,"packet_loss_pct":2.5,"throughput_bps":57600,"battery_pct":71,"active_link":"radio-1","ts":"2026-01-01T12:00:01Z"}
{"platform_id":"uav-01","time_source":"GPS_NMEA","sync_state":"LOCKED","est_error_ms":5,"last_sync_ts":"2026-01-01T11:59:58Z","ts":"2026-01-01T12:00:00Z"}
```

No link state was supplied, so `LINK_STATUS` reports its state as `UNKNOWN`
instead of guessing. `TIME_STATUS` lets a node state its clock periodically
instead of in every event, which is how a Profile L link may carry timing
quality when bandwidth is critical (contract section 5.9).

<details>
<summary>The LINK_STATUS and TIME_STATUS events</summary>

```json
{
  "zmeta_version": "1.0",
  "event": {
    "event_id": "01a22c85-b8f9-71a0-ae78-17243c8f41c4",
    "event_type": "SYSTEM_EVENT",
    "event_subtype": "LINK_STATUS",
    "ts": "2026-01-01T12:00:01Z"
  },
  "source": {
    "platform_id": "uav-01",
    "node_role": "EDGE",
    "producer": "mavlink-adapter"
  },
  "payload": {
    "system_type": "LINK_STATUS",
    "state": "UNKNOWN",
    "metrics": {
      "link_id": "edge-comms-uav-01",
      "active_link": "radio-1",
      "latency_ms": 180,
      "packet_loss_pct": 2.5,
      "throughput_bps": 57600,
      "battery_remaining_pct": 71
    }
  }
}
```

```json
{
  "zmeta_version": "1.0",
  "event": {
    "event_id": "01a22c85-b8fa-745f-af69-41bc7ad36470",
    "event_type": "SYSTEM_EVENT",
    "event_subtype": "TIME_STATUS",
    "ts": "2026-01-01T12:00:00Z"
  },
  "source": {
    "platform_id": "uav-01",
    "node_role": "EDGE",
    "producer": "mavlink-adapter"
  },
  "payload": {
    "system_type": "TIME_STATUS",
    "state": "UP",
    "metrics": {
      "time_source": "GPS_NMEA",
      "sync_state": "LOCKED",
      "est_error_ms": 5,
      "last_sync_ts": "2026-01-01T11:59:58Z"
    }
  }
}
```

</details>

## Bandwidth Efficiency Profiles

ZMeta supports three export profiles:

| Profile | Intended use | Allowed event types |
| --- | --- | --- |
| H | High-fidelity local, gateway, analytic, audit, or service links. | All event families |
| M | Moderate-bandwidth links that can carry observations, fusion, state, commands, and system events. | No inference export by default |
| L | Bandwidth-constrained tactical links. | State, system, and command events |

![Matrix of export profiles H, M, and L against the six event families, showing which families each profile may carry.](img/b4-profile-matrix.svg)

*Figure: which event families each profile may export, generated directly from
`policy/profiles.yaml`. Allowed families are still carried in full.*

Profiles thin data for export. They do not change meaning.

### One event at three profiles

![Three cards showing one STATE_EVENT at Profile H, M, and L: M drops two optional source fields and the source summary and keeps four decimal places of position; L also drops class, heading, and speed, keeps three decimal places, and floors confidence to one decimal; bytes per encoding under each card.](img/g2-profile-ladder.svg)

*Figure: one track state exported at each profile. The values are made up
(`docs/diagrams/raw_inputs.json`); when the figure is generated, each pair
(H to M, M to L, H to L) is run through `tools/validate_projection.py` and
`tools/validate_precision_policy.py`, and the figure refuses to draw if
either validator rejects it.*

The event shrinks from 719 bytes of JSON at Profile H to 638 at M and 585 at
L, and from 302 to 271 to 256 bytes of compact CBOR. Profile thinning removes
cataloged optional fields and precision; the encoding removes field names and
text. Together they take this track from 719 bytes to 256. The repository's
own Profile L track example goes further, to 150 bytes, because it omits the
per-event timing block and relies on periodic `TIME_STATUS` events, which the
projection catalog allows (`conformance/profile_projection_field_catalog.yaml`,
`payload.timing_quality`).

### Every family at every profile

![Grid of six event families by three profiles: each legal cell shows the shipped example's subtype with its JSON and compact CBOR byte counts; cells a profile does not export are dashed.](img/g3-profile-bytes.svg)

*Figure: the shipped example for every legal family and profile, encoded with
the repository encoders when the figure is generated.*

The same measurements, in bytes, from
`python tools/measure_packet_size.py --file examples/zmeta-profile-<P>-examples.jsonl --validate`
(JSON / CBOR / compact CBOR / protobuf):

| Event family | Profile H | Profile M | Profile L |
| --- | --- | --- | --- |
| `OBSERVATION_EVENT` | `RF`: 542 / 454 / 295 / 399 | `RF`: 539 / 454 / 295 / 396 | not exported |
| `INFERENCE_EVENT` | `CLASSIFICATION`: 650 / 557 / 339 / 474 | not exported | not exported |
| `FUSION_EVENT` | `TRACK_FUSION`: 650 / 573 / 339 / 473 | `TRACK_FUSION`: 611 / 535 / 322 / 436 | not exported |
| `STATE_EVENT` | `TRACK_STATE`: 575 / 495 / 250 / 400 | `TRACK_STATE`: 575 / 495 / 250 / 399 | `TRACK_STATE`: 458 / 395 / 150 / 281 |
| `COMMAND_EVENT` | `GOTO`: 534 / 447 / 217 / 391 | `GOTO`: 534 / 447 / 217 / 391 | `GOTO`: 414 / 345 / 115 / 271 |
| `SYSTEM_EVENT` | `TIME_STATUS`: 433 / 363 / 96 / 290 | `LINK_STATUS`: 463 / 401 / 124 / 320 | `TIME_STATUS`: 444 / 373 / 101 / 301 |

### What fits a link

![Grid of five example events by four link payload rates, giving the events per second each rate carries, plus whether each event fits a 236-byte packet: only the Profile L compact events do.](img/g4-link-budget.svg)

*Figure: arithmetic on the measured example sizes. Payload bits only: link
framing, IP and UDP headers, and retransmission reduce every number.*

A 9.6 kbit/s link carries about two Profile H observations per second as
JSON, or eight Profile L track states per second as compact CBOR. The
repository's reference packet budget for constrained links is 236 bytes.
Compact SYSTEM and COMMAND events fit it at every profile (96 to 217 bytes in
the table above). A compact track state fits when it is as lean as the
Profile L example, which leaves its timing to `TIME_STATUS` (150 bytes); the
ladder's Profile L state keeps its timing block and needs 256. Observation,
inference, and fusion events fit it in no encoding.
`make measure-packets` (`Makefile`) holds the Profile L examples to it:

```text
python tools/measure_packet_size.py --file examples/zmeta-profile-L-examples.jsonl --encodings compact,proto --max-bytes 236 --max-bytes-encoding compact --summary-only --validate
```

Profile projection must preserve:

- event identity;
- event time;
- source identity;
- semantic layer;
- track identity;
- lineage;
- units;
- timing semantics;
- confidence monotonicity;
- TTL monotonicity;
- required risk/use labels;
- external promotion evidence needed by policy.

Profile L may omit selected optional fields and reduce precision under policy,
but it must not strip required semantics or make degraded data look clean.

## Encodings: JSON, CBOR, Compact CBOR, And Protobuf

ZMeta separates event meaning from wire format.

| Encoding | Role | Best use |
| --- | --- | --- |
| JSON / JSONL | Canonical human-readable representation. | Debug, audit, examples, broad tooling |
| CBOR | Deterministic binary projection of the same event shape. | General binary transport |
| Compact CBOR | Integer-key Profile L mapping. | Low-bandwidth tactical links |
| Protobuf | Experimental typed envelope projection. | Service links, queues, gateway pipelines |

![Bar chart comparing the byte size of one Profile L STATE_EVENT encoded as JSON, CBOR, compact CBOR, and protobuf.](img/b3-encoding-sizes.svg)

*Figure: the same Profile L `STATE_EVENT` across four wire formats. Byte counts
are measured with the repo encoders (`zmeta_cbor`, `zmeta_compact`,
`zmeta_proto`); every format decodes back to the same canonical JSON event,
field for field and value for value. Ordering is not semantic, so map order,
wire field order, compact integer keys, and protobuf field order may differ
between them (semantic contract section 3.5).*

All encodings must decode to canonical ZMeta JSON before validation. Encoding
does not create authority. A compact or protobuf packet is valid only if the
decoded event passes the same schema, policy, and conformance expectations as a
JSON event.

The compact mapping reduces size by using integer keys, binary UUIDs, epoch
millisecond timestamps, and small enum codes. It is designed for Profile L
links where state, command, and system events need to fit inside tight packet
budgets.

![Measured wire sizes across four encodings for the shipped Profile H observation, Profile H track state, and Profile L track state examples.](img/e3-wire-matrix.svg)

*Figure: measured with the repo encoders at generation time, on the shipped
example events (they are different tracks, one per profile). Profile
allowlists govern which event families travel, producers omit optional
fields under the profile's policy, and encoding selection shrinks how the
surviving fields are written. The Profile L example carries no per-event
timing block and relies on periodic TIME_STATUS packets not shown here.
Every packet still decodes to a canonical event that passes the same schema
and policy validation, and the compact mapping, specified for Profile L
links, encodes any v1.0 event it can round-trip value-identically, which is
what the Profile H rows measure.*

Protobuf is experimental in the current release. It is useful for typed service
integration, but it does not replace the JSON schema or policy pack.

## Adapters

Adapters translate between native systems and ZMeta. They are semantic
boundaries, not just field mappers.

```mermaid
flowchart LR
  K["KrakenSDR DOA"]
  M["Moth peaks"]
  S["SignalHunter PSD"]
  E["EO / CV detections"]
  V["MAVLink telemetry"]
  X["CoT / JREAP / KLV"]

  K --> A
  M --> A
  S --> A
  E --> A
  V --> A
  X --> A

  subgraph boundary [Ingress adapter - semantic boundary]
    A["Normalize:<br/>UTC time, explicit units,<br/>UUIDv7 identity, lineage transform,<br/>timing-quality fallback,<br/>external promotion evidence"]
  end

  A --> RFO["RF OBSERVATION_EVENT"]
  A --> INF["INFERENCE_EVENT"]
  A --> STT["Promoted STATE_EVENT"]
```

Ingress adapters convert native inputs into ZMeta:

| Native source | ZMeta output | Purpose |
| --- | --- | --- |
| KrakenSDR DOA output | RF `OBSERVATION_EVENT` | Line of bearing, frequency, power, quality metadata |
| Moth RF sensor output | RF `OBSERVATION_EVENT` | Peak frequency, power, optional bearing or wide uncertainty |
| SignalHunter PSD captures | RF `OBSERVATION_EVENT` | Power-gradient derived LOBs from spectrum sweeps |
| EO/CV detections | `INFERENCE_EVENT` | Classification or detection claims with model lineage |
| Decoded MISB KLV metadata | `OBSERVATION_EVENT` | EO/FMV sensor metadata from decoded KLV tags (not a STANAG 4609 parser) |
| MAVLink telemetry | `STATE_EVENT` and `SYSTEM_EVENT` | Platform state and status after safe projection |
| SAPIENT (BSI Flex 335 v2.0) messages | `OBSERVATION_EVENT`, `INFERENCE_EVENT`, promoted `STATE_EVENT`, `SYSTEM_EVENT` | Counter-UAS sensor interoperability, with promotion evidence on the state path |
| bladeRF / ROS2 EW detections | RF `OBSERVATION_EVENT` | EW RF detections through the edge-comms mapping pack |
| ADS-B decoder output | `OBSERVATION_EVENT` (NETWORK, or RF when the power path is enabled) | Cooperative aircraft broadcasts from dump1090/readsb-class decoders |
| AIS position reports | `OBSERVATION_EVENT` (NETWORK) | Cooperative vessel broadcasts from AIS-catcher-class decoders |
| Example-vendor RF JSON | RF `OBSERVATION_EVENT` | Worked teaching adapter paired with the authoring guide |
| CoT, JREAP, vendor COP tracks | Promoted `STATE_EVENT` only with policy evidence | External tactical track promotion |

Egress adapters project ZMeta into external systems:

| ZMeta input | External output | Purpose |
| --- | --- | --- |
| `STATE_EVENT` | CoT XML | TAK/ATAK/WinTAK display interoperability |
| `STATE_EVENT` | TAK Protocol Version 1 (protobuf, mesh or stream framed) | The CoT projection in TAK's binary wire form; encodes and frames only, opens no connections |
| `STATE_EVENT` | JREAP-style track JSON | Program-of-record tactical gateway handoff |
| `STATE_EVENT` | ASTERIX CAT062 system track records | Surveillance data exchange with ASTERIX consumers |
| `OBSERVATION_EVENT` | KLV-style tag dictionary | Sensor-metadata projection for external video pipelines (not a STANAG 4609 binary encoder) |
| `STATE_EVENT` | SAPIENT DetectionReport | Counter-UAS interoperability with BSI Flex 335 v2.0 consumers |
| `COMMAND_EVENT` | SAPIENT Task | Bounded tasking projection toward SAPIENT nodes, under the same command-safety gates |
| `COMMAND_EVENT` | MissionIntent JSON | Deconfliction node input before MAVLink or swarm API translation |

The TAK Protocol Version 1 and ASTERIX CAT062 egress adapters are on
`develop` and are not yet in a published release
(`adapters/egress/tak_protocol/`, `adapters/egress/asterix/`).

A third adapter category sits between ingress and consumers: projectors take
ZMeta in and emit ZMeta out. The reference track projector promotes
observations whose subject broadcasts its own identity (ADS-B `icao24`, AIS
`mmsi`) into `FUSION_EVENT` and `STATE_EVENT` pairs, and declines subjects
with no broadcast identity, because an unnamed subject is not a track.

![The normalization and translation pipeline: native inputs pass through the adapter boundary obligations into one canonical event, which projects out to CoT, JREAP, KLV, MissionIntent, and SAPIENT.](img/e2-translation-pipeline.svg)

*Figure: normalize once at the boundary, project everywhere. The boundary
obligations are the adapter contract from this section; the external
projections are lossy by declaration and one-directional in authority, while
wire encodings are a separate control plane and decode value-identically.
The wire sizes shown are measured from a real repo example at generation
time.*

Adapters must preserve:

- event-family separation;
- UTC timestamp normalization;
- explicit units;
- ZMeta UUIDv7 event identity;
- lineage transforms;
- fallback timing quality when stronger source timing is unavailable;
- external promotion evidence when lossy tactical tracks become ZMeta state.

Native IDs, vendor quirks, and sensor-specific metadata belong in adapter-local
code, mapping packs, or safe namespaced extensions. They must not redefine core
ZMeta semantics.

## Building An Adapter

The authoring guide, [`adapters/AUTHORING.md`](../adapters/AUTHORING.md), is
written for a human developer or an AI coding agent building a new adapter
against a pinned release. It adds no rules of its own and defers to the
contract, the schemas, and the policy pack. Its path, in the guide's order:

```mermaid
flowchart TD
  O["Orient<br/>pin a release tag, read the mapping rules"]
  F["Know the input floor<br/>decoded output in, raw signal stays upstream"]
  L["Choose the layer<br/>emit what the input is"]
  P["Start from a mapping pack<br/>or the nearest reference adapter"]
  B["Build the translate entry points<br/>UTC Z time, units, lineage, fail closed"]
  V{"Validation ladder<br/>green?"}
  N["Rename the producer<br/>to match the policy allowlist"]
  D["Definition of done<br/>fixtures pin semantics; claims cite tag and hashes"]
  O --> F --> L --> P --> B --> V
  V -->|"no: fix the adapter"| B
  V -->|"no: PRODUCER_NOT_ALLOWED"| N
  N --> V
  V -->|"yes"| D
```

1. **Orient and pin.** Check out a release tag, read `adapters/README.md` and
   `adapters/ingress/template/README.md`, then the contract sections for the
   event family you will emit. Install with
   `python -m pip install -r requirements.txt` and run everything from the
   repository root (AUTHORING section 0).
2. **Know the input floor.** Adapters consume decoded output: detections,
   bearing solutions, PSD sweeps, decoded telemetry, parsed track reports.
   Raw IQ, SigMF, pcap, CoT XML, MISB 4609, and Link 16 decoding stay
   upstream, and raw captures are referenced, never carried in an event
   (section 1). The first external replay of archived producer traffic was
   rejected almost entirely on two checks, so make them first:
   `event_subtype` must be a schema token, and `event.ts` must end in `Z`
   (First Contact).
3. **Choose the layer.** Emit the family that describes what the input is.
   A bearing is an RF observation (copy `ingress/kraken/`); a cooperative
   broadcast is a NETWORK observation (`ingress/adsb/`, `ingress/ais/`); a
   classifier claim is an inference (`ingress/eo-cv/`); platform telemetry
   and external tracks are promoted state (`ingress/mavlink/`,
   `ingress/cot/`, `ingress/jreap/`); health and timing are system events
   (section 2).
4. **Start from a mapping pack.** `adapters/mapping-packs/` holds declarative
   mappings with a `tests/` corpus of input and expected output:
   `example-vendor-pack` is the teaching pair, `edge-comms-bladerf` ships
   real flight-recorder RF detections, and `sapient-bsi-flex-335` is
   validated against the official Dstl Apex tooling; the guide calls
   building against a pack the field-proven lane. Nothing executes
   `mapping.yaml` at runtime;
   `python tools/install_mapping_pack.py --pack <dir-or-zip>` installs a new
   one.
5. **Build.** Copy `adapters/ingress/template/adapter_template.py` or the
   nearest reference, implement `translate_<subject>` entry points that
   return events or refuse with `[]` or `None`, declare `ADAPTER_VERSION`,
   stamp `lineage.transform` as `translate:<schema_id>@<adapter_version>`
   when real parents exist, normalize time with
   `adapters/ingress/time_utils.py`, and state timing quality. An adapter
   never invents a measurement: where the schema requires a field the
   source cannot supply, it uses a documented, declared sentinel such as
   `bandwidth_hz: 0.0`, or refuses (sections 3 and 4).
6. **Climb the validation ladder,** narrowest first (section 5):

   ```text
   python -m pytest adapters/ingress/<your-adapter> -q
   python tools/validate.py --file <your-events>.jsonl --profile H --strict
   python tools/check_compat.py <your-events>.jsonl --target <pinned-release>
   python tools/validate_adapter_conformance.py --fixtures <your-fixtures>.jsonl
   python tools/validate_conformance.py --kernel-gate
   ```

   `python tools/check_adapter.py --events <your-events>.jsonl --fixtures <your-fixtures>.jsonl`
   runs the middle three in one command and prints each underlying command;
   `--kernel-gate` adds the last.
7. **Name the producer for the policy.** `source.producer` must match a
   reference allowlist pattern such as `rf-sensor-*`, `eo-cv-*`,
   `classifier-*`, `fusion-*`, or `mavlink-*`; otherwise ladder steps 2 to 4
   fail with `PRODUCER_NOT_ALLOWED` before any semantic check runs. Rename
   the producer; the policy pack is governed and hash-pinned (section 7).
8. **Done** means the ladder is green including the kernel gate, the
   fixtures pin the semantics that matter (frame math, omitted fields, one
   refusal per required input field), and any conformance claim cites the
   pinned tag and the contract hashes from
   `python tools/compute_contract_hash.py` (section 8).

The shared harness (`tools/validate_adapter_conformance.py`) calls the
adapter with each fixture's arguments and checks what comes back: schema and
policy validity, layer separation (no confidence or track identity on an
observation, no raw features or data references on a state), a lineage
transform on derived events, no undeclared degraded timing, the pinned
values and paths, and the exact number of events, so a refusal is pinned as
firmly as an emission (AUTHORING section 6). The worked
example, `adapters/ingress/example-vendor/`, passes every step: its 14 unit
tests, schema and policy validation, the compatibility pre-check (one
warning, for the fallback timing quality its input does not state), and its
six harness fixtures. An adapter whose subject broadcasts its own identity
reaches a display through the track projector; AUTHORING's identity-gate
section explains when that applies.

## Gateway And Containerized Deployment

The reference gateway validates, policy-checks, profiles, encodes, forwards,
and optionally projects events to CoT. It is a role rather than a mandatory
network hop. The lightweight part - schema validation, profile projection, and
encoding - is cheap enough to run on the edge node itself, so a node can
normalize and emit validated ZMeta straight to fusion. The fuller policy pack
(producer authority, timing freshness, command safety, external promotion, and
contract-hash gates) is the gateway role; it can run co-located on that same
node or as a separate hop.

```mermaid
flowchart LR
  subgraph edgeNode ["Edge node"]
    Sensors["Native sensors<br/>SDR / EO-IR / MAVLink / KLV"]
    Ingress["Ingress adapters<br/>(semantic boundary)"]
    Val["Schema validation<br/>+ profile + encode"]
    Sensors --> Ingress
    Ingress -->|"canonical ZMeta"| Val
  end
  Val -->|"validated ZMeta<br/>JSON / CBOR / compact"| Policy["Gateway policy role<br/>authority, timing,<br/>command safety,<br/>promotion, hash gates<br/>(co-located or separate hop)"]
  Policy --> Fusion["Fusion / analytics"]
  Fusion -->|"STATE_EVENT"| Egress["Egress adapters"]
  Policy -.->|"valid STATE_EVENT"| Egress
  Egress --> CoT["CoT to TAK / ATAK / WinTAK"]
  Egress --> JREAP["JREAP-style track JSON"]
  Egress --> MI["MissionIntent to deconfliction to MAVLink"]
  Policy -.->|"SYSTEM_EVENT diagnostics"| AAR["Audit / AAR store"]
```

Typical gateway responsibilities are:

- accept UDP input in JSON, CBOR, compact CBOR, protobuf, or auto-detected
  formats;
- decode binary inputs back to canonical ZMeta JSON;
- validate the schema;
- enforce policy for roles, profiles, routing, producer authority, timing
  freshness, lineage, command safety, and external promotion;
- stamp non-semantic gateway timing fields where configured;
- enforce profile export behavior;
- deduplicate commands by task ID and emit `TASK_ACK` diagnostics;
- emit risk and validation diagnostics as `SYSTEM_EVENT` records;
- forward valid events to downstream systems;
- optionally emit CoT for valid `STATE_EVENT` tracks;
- enforce contract hash gates at startup when configured.

The reference deployment includes edge and gateway configuration files plus
Docker Compose helpers:

```text
configs/edge-config.json
configs/gateway-config.json
deploy/edge/docker-compose.yml
deploy/gateway/docker-compose.yml
```

In a fielded architecture, the gateway is a role, not necessarily a separate
hop. An edge node can run ingress adapters together with schema validation,
profile projection, and the gateway policy checks, then emit validated ZMeta
straight to fusion and analytics. The same enforcement can also be split across
a constrained link:
an edge container normalizes local sensors into ZMeta, applies a Profile L or M
export policy, and sends compact packets, while a downstream gateway container
decodes, validates, routes, forwards to analytics or tactical displays, and
emits CoT tracks for operator consumption. Either way, schema validation and
policy enforcement run before fusion; the topology only changes where they run,
not whether they happen.

The gateway is not the semantic authority. The semantic contract, schemas, and
policy pack define compliance. The gateway is the reference implementation that
shows how to enforce those rules.

## Running ZMeta At The Edge

An edge node needs Python 3.11 or newer (`README.md`,
`spec/installation-guide.md`) and the four packages in
`gateway/requirements.txt`: `jsonschema`, `referencing`, `pyyaml`, and
`cbor2`, which is optional because the repository's own `zmeta_cbor` module
encodes CBOR without it. The reference gateway speaks UDP. Adapters are
Python functions, so a node runs a short bridge program that reads its
sensor's output, calls the adapter, and sends each event to the gateway.

The gateway validates against the locked v1.0 schema unless told otherwise,
and so do the shipped configurations (`configs/edge-config.json`,
`configs/gateway-config.json`). The AIS and ADS-B adapters and the track
projector emit v1.1.0 events, which that lane refuses with a
`SCHEMA_VIOLATION` diagnostic. A node that carries them runs the gateway with
`--schema-path schema/zmeta-event.schema.json` (or sets `schema_path` to it
in the configuration), which validates each event against the schema its
`zmeta_version` names (`gateway/README.md`, Schema lanes).

```mermaid
flowchart LR
  subgraph edgeHost ["Edge node"]
    S["Sensor and its decoder<br/>KrakenSDR, AIS-catcher, dump1090, CV model"]
    B["Bridge program<br/>calls the reference adapter"]
    G["Reference gateway<br/>schema, policy, profile, encoding"]
    S --> B
    B -->|"UDP 5555<br/>one JSON event per datagram"| G
  end
  G -->|"UDP forward, JSON or compact CBOR<br/>5556 for a local consumer,<br/>the next node's 5555 across a link"| L["Listener, fusion service,<br/>or the next gateway"]
  G -.->|"CoT XML over UDP<br/>when CoT emission is on"| T["TAK / ATAK / WinTAK"]
```

The commands below run from the repository root. On Windows, enable long
paths before cloning (`git config --global core.longpaths true`, `README.md`).

### 1. Install and pin

```text
git clone --branch <release-tag> https://github.com/JTC-byte/zmeta-spec.git
cd zmeta-spec
python -m pip install -r requirements.txt
```

`<release-tag>` is the release named in the release-context line at the top of
this page. Pin a tag, not a branch (`spec/versioning.md`).

### 2. Start a gateway and watch what it forwards

```text
# terminal 1: the reference gateway, Profile H, on UDP 5555
python tools/run_gateway.py --profile H

# terminal 2: print what the gateway forwards to UDP 5556
python tools/udp_receiver.py --host 127.0.0.1 --port 5556

# terminal 3: replay an OBSERVATION -> INFERENCE -> FUSION -> STATE chain
python tools/replay.py --file examples/zmeta-examples-1.0.jsonl --host 127.0.0.1 --port 5555
```

The gateway prints where it listens and forwards, then the hashes of the
schema, policy pack, and semantic contract it loaded. Two nodes that print the
same four hashes enforce the same contract
(`docs/zmeta_two_node_quickstart.md`).

```text
gateway listening on 0.0.0.0:5555 (profile H, in=json out=json)
forwarding to 127.0.0.1:5556
schema_hash=...
policy_hash=...
semantics_hash=...
contract_hash=...
```

For a node that carries v1.1.0 events (AIS, ADS-B, the track projector),
start the gateway on the dispatching schema instead:

```text
python tools/run_gateway.py --profile H --schema-path schema/zmeta-event.schema.json
```

`tools/run_gateway.py` passes on a subset of the gateway's flags; for the
listen, forward, and CoT addresses and the encodings, run
`gateway/src/gateway.py` itself, for example
`python gateway/src/gateway.py --profile H --output-encoding compact`
(`gateway/README.md`).

### 3. Feed it from a sensor

This bridge reads KrakenSDR DOA CSV rows on standard input and sends one event
per row. Save it in the repository root as `kraken_bridge.py`:

```python
"""Send KrakenSDR DOA CSV rows from stdin to a ZMeta gateway as events."""
import json
import socket
import sys

from adapters.ingress.kraken.kraken_to_zmeta import translate_csv_row

GATEWAY = ("127.0.0.1", 5555)
SENSOR = {"lat": 34.0, "lon": -118.0, "alt_hae_m": 100.0}  # surveyed WGS-84 position

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
for line in sys.stdin:
    event = translate_csv_row(
        line.strip().split(","),
        platform_id="rf-node-01",
        sensor_geo=SENSOR,
        platform_heading_deg=90.0,  # from the platform's AHRS, degrees true north
        heading_source="AHRS_TRUE",
    )
    if event is None:  # the adapter refuses a row it cannot read honestly
        continue
    sock.sendto(json.dumps(event, separators=(",", ":")).encode("utf-8"), GATEWAY)
```

Pipe the array's DOA output into it, or try one row stamped with the current
time:

```text
printf '%s,212.4,78,-61.5,433920000\n' "$(date +%s)" | python kraken_bridge.py
```

The other reference adapters plug into the same loop. Each takes the decoded
form shown in [What The Data Looks Like](#what-the-data-looks-like-raw-versus-zmeta);
the AIS, ADS-B, and projector rows need the dispatching schema from step 2:

| Source | Call | Adapter README |
| --- | --- | --- |
| KrakenSDR DOA CSV or JSON replay | `translate_csv_row(fields, ...)`, `translate_json(obj, ...)` | `adapters/ingress/kraken/` |
| AIS-catcher JSON | `translate_stream(messages, platform_id=..., receiver_id=...)` | `adapters/ingress/ais/` |
| dump1090 or readsb `aircraft.json` | `translate_snapshot(snapshot, platform_id=...)` | `adapters/ingress/adsb/` |
| CV detector JSON | `translate(detection, platform_id=...)` | `adapters/ingress/eo-cv/` |
| Decoded MAVLink messages | `translate_platform_state`, `translate_link_status`, `translate_time_status` | `adapters/ingress/mavlink/` |
| ADS-B or AIS observations, to tracks | `TrackProjector(platform_id=..., confidence=...).observe(observation)`; the confidence is the deployment's stated trust in decoded broadcasts and has no default | `adapters/projector/track/` |

### 4. Listen

A consumer needs no ZMeta library to read JSON output, and one import to read
compact CBOR. This listener prints each event the gateway forwards; save it in
the repository root as `zmeta_listener.py`:

```python
"""Print each ZMeta event a gateway forwards, in JSON or compact encoding."""
import json
import socket

import zmeta_compact

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind(("127.0.0.1", 5556))
while True:
    data, _ = sock.recvfrom(65535)
    event = json.loads(data) if data[:1] == b"{" else zmeta_compact.loads(data)
    head, payload = event["event"], event.get("payload", {})
    print(head["ts"], head["event_type"], head["event_subtype"],
          event["source"]["producer"], payload.get("track_id", ""), flush=True)
```

It binds UDP 5556 like the receiver in step 2, so stop that receiver first.
The gateway drops an `event_id` it has already accepted in the last 300
seconds as a duplicate, so restart the gateway before replaying the same file
again (`deploy/README.md`; the window is `EventDedupeCache` in
`gateway/src/gateway.py`). Replaying the example chain then prints one line
per event:

```text
2025-01-17T14:30:00Z OBSERVATION_EVENT RF rf-sensor
2025-01-17T14:30:02Z INFERENCE_EVENT CLASSIFICATION torch
2025-01-17T14:30:04Z FUSION_EVENT TRACK_FUSION torch track-001
2025-01-17T14:30:05Z STATE_EVENT TRACK_STATE torch track-001
```

### 5. Check and size your own events

```text
python tools/validate.py --file <your-events>.jsonl --profile H --strict
python tools/measure_packet_size.py --file <your-events>.jsonl --validate
python tools/convert_encoding.py --from json --to compact --input event.json --output event.bin
python tools/sim/footprint.py --events 72000 --rate 150
python tools/sim/throughput.py --events 2000 --rate 200
```

`validate.py` applies the schema and the policy pack, `measure_packet_size.py`
reports bytes per encoding, `convert_encoding.py` converts one event between
encodings, `footprint.py` measures the gateway's CPU and memory on this
machine (the command shown runs for eight minutes and reports the steady
state), and `throughput.py` measures how much load one gateway sustains and
where anything missing went (`tools/README.md`, `tools/sim/README.md`). The
`tools/sim/` harnesses run from a repository clone and are not in the release
bundles; `footprint.py` is on `develop` and not yet in a published release.

### 6. Run it in a container

`deploy/edge/docker-compose.yml` and `deploy/gateway/docker-compose.yml` run the
same gateway in the multi-architecture `python:3.13-slim` image with the
repository mounted read-only. `docs/zmeta_two_node_quickstart.md` walks
through a sensor edge node and a GCS node; after setting the edge node's
forward address as it describes:

```text
cd deploy/edge
docker compose up -d
docker compose logs -f
```

The compose files run `pip install -r` on the requirements each time the
container starts (`deploy/edge/docker-compose.yml`), so a node needs
package-index access when it starts, and a node that runs disconnected needs
an image with the requirements already installed. Both shipped
configurations load the v1.0 schema; a containerized node that carries
v1.1.0 events sets `schema_path` to `../schema/zmeta-event.schema.json`.

## Edge Footprint: Storage And Compute

The CPU and memory figures in this section are measured with
`tools/sim/footprint.py`, which starts one reference gateway, offers it Profile
H RF observations as JSON at a fixed rate, and reads the gateway process's own
CPU time and memory from the operating system every 30 seconds. A gateway that
has just started costs less than one that has run for a while: it keeps every
accepted `event_id` for 300 seconds and scans that table on each event, and its
lineage index grows to 65,536 entries (`gateway/README.md`). The runs below last
480 seconds, past the dedupe window and, at 150 events per second, past a full
index, and their steady-state figures cover the samples from 330 seconds on.
The runs, their samples, and their conditions are recorded in
[`docs/diagrams/edge_footprint.json`](diagrams/edge_footprint.json). They ran
in a Linux container on a desktop x86-64 CPU with Python 3.12, limited with
`docker run --cpus` and `--memory`.

![Three panels: CPU per event by stage on one core, where schema validation and the full gateway path dominate, the adapter is negligible, and the full path costs more at steady state than in its first events; the gateway's memory rising from 38 to 54 MiB over a 480-second run at 150 events per second; and a quarter of one core delivering every event at 60 per second and 82 of 90 per second at steady state.](img/g5-edge-footprint.svg)

*Figure: drawn from `docs/diagrams/edge_footprint.json` when the figures are
generated.*

### Measured

| Measure | One core, 256 MiB limit, 150 events/s | Quarter core, 128 MiB limit, 60 events/s | Quarter core, 128 MiB limit, 90 events/s offered |
| --- | ---: | ---: | ---: |
| Events delivered over 480 s | 72,000 of 72,000 | 28,800 of 28,800 | 41,131 of 43,200 |
| Delivered per second in steady state | 150 | 60 | 82 |
| CPU per event in steady state | 3,320 µs | 2,928 µs | 2,918 µs |
| Share of the CPU limit in use over the run | 47% | 69% | 96% |
| Gateway memory after start-up | 38.0 MiB | 38.7 MiB | 38.3 MiB |
| Gateway memory at its peak | 53.8 MiB | 44.1 MiB | 47.5 MiB |
| Bare Python interpreter, for comparison | 8.3 MiB | 8.3 MiB | 8.0 MiB |
| Start-up to listening | 0.4 s | 0.7 s | 0.7 s |

At 150 events per second one core was half busy at steady state. A quarter of
the same core kept up with 60 per second and saturated near 82 per second,
where the kernel dropped the rest before the gateway saw them;
`tools/sim/throughput.py` reports where such loss happens. Memory rose from 38
MiB at start-up to 53.8 MiB at the end of the 150-per-second run, when the
lineage index had just filled. Once full, the index's state moves within about
3 MB and peaks up to 7 MB above its first-full size (`gateway/README.md`), so
the gateway process needs about 60 MiB at that rate. A gateway that has just
started costs less: over its first 3,000 events at 150 per second it used
2,693 µs per event and stayed under 39 MiB, which is what a short run of
`footprint.py` reports.

CPU per event by stage, one core (Linux), from `footprint.py --stages`:

| Stage | CPU per event | Events per second on one core |
| --- | ---: | ---: |
| Adapter: KrakenSDR CSV row to event | 8.1 µs | about 123,000 |
| Compact CBOR encode | 87 µs | about 11,500 |
| Compact CBOR decode | 34.6 µs | about 28,900 |
| Schema validation, v1.0 | 1,006 µs | about 990 |
| Full gateway path, first 3,000 events | 2,693 µs | 371 |
| Full gateway path, steady state at 150 events/s | 3,320 µs | 301 |

The adapter is 0.2 to 0.3 percent of the full path. Schema validation and the
policy pack are most of the cost, which is why the policy role can run on a
separate node: an edge node that runs only the adapter, schema validation,
and compact encoding spends about 1.1 ms of CPU per event on the same core and
keeps no dedupe table or index, as
[Gateway And Containerized Deployment](#gateway-and-containerized-deployment)
describes.

### Sizing a node

- **CPU.** A node needs its event rate times the CPU per event at that rate.
  The cost per event rises with the rate, because the dedupe table holds 300
  seconds of events: 2.9 ms at 60 per second and 3.3 ms at 150 per second on
  the measured core. At 20 events per second each event costs less than the
  3.3 ms measured at 150, so the node needs at most 66 ms of CPU each second:
  6.6 percent of the measured core.
  Throughput is CPU-bound, so a slower core sustains proportionally fewer
  events. Measure the target board for at least eight minutes at the rate it
  will carry:
  `python tools/sim/footprint.py --events <rate x 480> --rate <rate>`.
- **Memory.** About 60 MiB for the gateway process at 150 events per second,
  and 44 to 48 MiB at the quarter-core rates above.
- **Disk.** About 7 MB: the files the gateway loads (gateway, schemas, policy
  pack, codecs, and semantic contract: 22 files, 749,708 bytes as checked
  out), one adapter (the KrakenSDR adapter with its helpers, 23,965 bytes),
  and the installed Python packages (6.3 MiB for `jsonschema`, `referencing`,
  their dependencies, and `pyyaml`, without `cbor2`, on Debian slim). The
  method for each figure is recorded with the runs. The edge bundle attached
  to each release, `zmeta-edge-<release>.zip`, is about 1.3 MB and also
  carries the tests, conformance corpora, and documentation.
- **Storage.** The gateway forwards events and stores none; its optional
  metrics log rotates at 5 MB with 3 backups (`configs/README.md`). What a
  node keeps is what it chooses to record, at the sizes measured above:

| Recorded stream | Bytes per event | Per day at 1 event/s | Per day at 10 events/s |
| --- | ---: | ---: | ---: |
| KrakenSDR RF observations, JSON | 930 | 80.4 MB | 804 MB |
| Profile H RF observation example, JSON | 542 | 46.8 MB | 468 MB |
| Profile H RF observation example, compact CBOR | 295 | 25.5 MB | 255 MB |
| Profile L track state example, compact CBOR | 150 | 13.0 MB | 130 MB |

  (1 MB is 1,000,000 bytes; JSONL adds one newline byte per event.)

### The minimum device

Any machine that runs Python 3.11 or newer with about 64 MiB of memory for the
gateway and a few megabytes of disk runs the reference gateway; CPU speed sets
how many events per second it validates. The compose files run unchanged on
64-bit ARM, which the repository has verified under emulation: the
dependencies install, the gateway processes the example corpus, and it prints
the same contract hashes as on x86 (`docs/zmeta_two_node_quickstart.md`).
Throughput on real board hardware is the one open hardware item in
`docs/zmeta_live_test_checklist.md`; one long run of `tools/sim/footprint.py`
on the board measures it. A node with less compute emits less, never a
stronger layer than it can support: thin compute may emit observations and
status, or locally projected state where it holds fusion authority, and
microcontroller-class nodes are a future emergency-mode candidate (contract
section 12.1).

## Transport, Security, And Versioning At The Edge

### Transport

| Path | What carries it | Where it is defined |
| --- | --- | --- |
| Sensor bridge to gateway, gateway to consumer | UDP, one event per datagram; JSON, CBOR, compact CBOR, protobuf, or auto-detected in; JSON, CBOR, compact CBOR, or protobuf out | `gateway/README.md` |
| Default ports | 5555 in, 5556 forward, 6969 CoT | `configs/gateway-config.json` |
| Operator display | CoT XML over UDP when CoT emission is on; TAK Protocol Version 1 bytes from the TAK Protocol egress adapter | `adapters/egress/cot/`, `adapters/egress/tak_protocol/` |
| Publish and subscribe | MQTT binding guidance: topics `<event_type_root>/<event_subtype>/<entity-scoped-id>`, retained `STATE_EVENT`, never-retained `COMMAND_EVENT`, QoS 1 for state, fusion, inference, command, and system traffic, QoS 0 acceptable for high-rate observations; no MQTT client ships in this repository | `docs/zmeta_mqtt_binding_guidance.md` |
| Constrained radio | Profile L compact CBOR inside the 236-byte reference packet budget | `Makefile` (`measure-packets`) |
| Files and replay | JSONL, one event per line; `tools/replay.py` | `tools/README.md` |

Transport carries no meaning (contract section 4.6): an event read from a
file, a datagram, or a broker topic is validated the same way.

### Security posture

What the reference stack does:

- validates schema and policy before it forwards anything, and refuses
  duplicate JSON keys and ambiguous protobuf as `DECODE_AMBIGUOUS`
  (`gateway/README.md`);
- bounds its decoders: 1 MiB per CBOR or protobuf message and nesting depth 64
  (`zmeta_cbor.py`, `zmeta_proto.py`), and at most 2^20 expanded nodes per
  compact packet (`zmeta_compact.py`);
- checks every producer name and node role against the policy allowlists and
  every command against command-safety policy (`policy/`);
- refuses to start on a different contract when `require_schema_hash`,
  `require_policy_hash`, or `require_contract_hash` is set (`gateway/README.md`);
- rate-limits per gateway and per producer when configured (off by default);
- publishes release assets with SHA-256 checksums and detached signatures
  (`release/README.md`).

What it does not do:

- encrypt or authenticate the link: the gateway sends and receives plain UDP.
  Transport security (TLS, DTLS, a WireGuard tunnel) authenticates a link and
  is deployment configuration (`docs/zmeta_event_signing_design_note.md`,
  section 5);
- prove who sent an event: producer names and allowlists are not
  cryptographic identity (contract section 16.1), and event signing is a
  design note with proposed registry entries, not current vocabulary;
- refuse duplicate keys in CBOR or compact input yet (`gateway/README.md`).

A deployment that needs confidentiality or sender authentication adds it below
ZMeta, at the link, and opens each node's UDP listen port only to the hosts
that feed it (`deploy/README.md` names which port each host must reach).

### Versioning and pins

- **Event versions.** `zmeta_version: "1.0"` is locked; `"1.1.0"` is the
  experimental branch. `schema/zmeta-event.schema.json` validates each event
  by its own stamp, so a gateway started on it accepts both in one stream;
  the gateway's default lane and the shipped configurations load the v1.0
  schema and refuse v1.1.0 events.
- **Releases.** Patch releases clarify and fix, minor releases add
  backward-compatible extensions, and a major release is the only place a
  breaking change goes (`spec/versioning.md`). The current release is named at
  the top of this page.
- **Pinning.** Deploy from a release tag, not a branch, and check the release
  assets with `sha256sum -c SHA256SUMS_<version>.txt`
  (`docs/zmeta_live_test_checklist.md`).
- **Drift lock.** `python tools/compute_contract_hash.py` prints the schema,
  policy, and semantic-contract hashes; setting `require_contract_hash` makes a
  gateway refuse to start on any other contract.
- **Compact encoding.** The compact mapping carries its own version; when it
  changes, update gateways before producers (`spec/versioning.md`).
- **Branches.** `main` carries published releases and `develop` integrates
  ahead of the next one (`docs/zmeta_change_governance.md`, Branching). Field
  nodes pin release tags.

## Data Governance

ZMeta includes governance because interoperability is a lifecycle problem, not
only a schema problem.

The governance stack includes:

- the semantic contract;
- canonical schemas;
- policy YAML;
- extension registry;
- conformance class manifest;
- projection field catalog;
- conformance fixtures;
- validators and tests;
- release manifest hashes;
- release package validation;
- change governance for humans and AI agents.

The governance model protects several boundaries:

- v1.0 stays locked;
- v1.1.0 remains experimental and version-selected;
- future vocabulary is reserved or proposed until a versioned branch adopts it;
- registry entries alone do not make terms valid;
- conformance classes organize evidence but do not create semantics;
- downstream clone users can integrate locally, but local schema or semantic
  rewrites become private dialects unless governed and versioned.

Release manifests record hashes for governed artifact groups, including schema,
policy, extension registry, profile projection, conformance classes, encoding
negative suites, bad-event corpus, adapter harnesses, release tooling, and
process governance. Gateways can enforce contract hash gates so deployments do
not silently drift.

### Conformance is the adoption surface

Conformance is the part of ZMeta an integrator can verify directly. The same
commands this repository runs in CI run anywhere: a vendor validates their
own stream against the schema and policy pack, replays the must-fail corpus
through the reference validators to see exactly what ZMeta refuses and pins
the same refusals in their own pipeline, runs the shared adapter harness
against their mappings, and records a claim naming exactly which classes
they support at which release. The claim model is an attestation the
validator enforces: it refuses claims against non-claimable classes and
incomplete dependency closures. The validator does not execute the tests, so
a claim is a statement anyone can independently re-run, not a captured
execution record.

The negative corpus also grows from field exchanges. Refusal fixtures
contributed through real integrations ship in the pack alongside the vectors
the contract's own design produced, so a later integrator inherits the
refusals an earlier integration surfaced. A program can procure
interoperability by requiring three things of a vendor: support the
contract, state the class, attach the evidence.

![The conformance proof surface: counts of must-fail vectors, must-pass fixtures, conformance classes, and kernel-gate checks, read from the fixture suites.](img/e4-proof-surface.svg)

*Figure: the proof surface, counted from the fixture files and the gate
definition at generation time. The claims validator checks structure,
claimability, and closure; it does not execute the tests, so a claim is a
statement anyone can independently re-run.*

## Risk Adjudication And Accepted-Risk Filtering

ZMeta recognizes that operational deployments often accept imperfect data. A
stale timing source, unresolved parent event, lossy external promotion, or
degraded link may still be useful for display or AAR. It may not be safe for
fusion, command basis, autonomy, or coalition export.

The policy model supports bounded responses:

- `reject`
- `warn`
- `degrade`
- `quarantine`
- limited `ignore` for non-material checks only

```mermaid
flowchart TD
  Ev["Incoming event"] --> Chk{"Policy checks:<br/>authority, timing,<br/>lineage, promotion"}
  Chk -->|"pass"| Fwd["Forward unchanged"]
  Chk -->|"reject"| Drop["Drop + SYSTEM_EVENT diagnostic"]
  Chk -->|"warn / degrade / quarantine"| Lbl["Attach risk labels:<br/>dimension, decision, reason,<br/>allowed/prohibited uses, TTL effect"]
  Chk -->|"ignore (non-material)"| Fwd
  Lbl --> Fwd
  Fwd --> Filt{"Consumer posture<br/>tools/filter_risk.py"}
  Filt -->|"display / AAR"| Show["Show with caveats"]
  Filt -->|"fusion / command / autonomy"| Block["Drop if prohibited for that use"]
```

Soft acceptance must be explicit, auditable, and filterable. If a degraded or
quarantined event is forwarded, downstream consumers need labels such as:

- risk dimension;
- policy decision;
- reason code;
- allowed uses;
- prohibited uses;
- confidence or TTL effects;
- policy reference.

The `tools/filter_risk.py` utility lets consumers apply posture presets for
display, fusion, state update, command, autonomy, AAR, and audit intake. The
filter passes accepted events unchanged or drops them based on labels. It does
not rewrite risky data into clean data.

### Where these primitives are enforced

`payload.extensions.risk_adjudication` and
`payload.extensions.external_promotion` live in the extensions layer *above*
the locked v1.0 schema kernel, and that placement is deliberate, not an
oversight. Their enforcement home is the policy packs (`policy/*.yaml`), the
reference validators, the profile-projection preservation catalog, and the
kernel-conformance gates, not JSON Schema. This keeps the locked kernel
small and stable while the honesty semantics stay normative in the contract
(Sections 4.5.1 and 2.5) and machine-checked in conformance. The practical
consequence: a producer can emit a schema-valid event that omits or corrupts
these blocks, and it is *policy validation and conformance evidence*, not
schema rejection, that catches it. Deployments that need the guarantee must
therefore run policy validation, not schema validation alone. Promoting these
primitives into schema-level vocabulary is tracked as an evidence-gated
future-branch candidate in `spec/future-branch-roadmap.yaml`; it is not
planned absent field evidence that the policy-layer home is insufficient.

## AI Provenance

ZMeta gives edge AI output a disciplined place in the pipeline.

AI or analytic models should emit `INFERENCE_EVENT` records, not state. An
inference can include model name, model version, confidence, claim content, and
lineage back to observations. This lets operators and downstream systems see
which model produced a claim and what evidence it used.

Important boundaries:

- model confidence is not ground truth;
- model output does not create track identity by itself;
- track identity belongs to fusion;
- operator-facing state belongs to state projection;
- full model-runtime assurance, drift monitoring, and richer model status are
  future versioned work, not current v1.0 event vocabulary.

This is enough to support practical AI provenance today while keeping future
assurance concepts governed.

## Operational Scenario: RF Detection To Automated Retasking Workflow

The following scenario shows why ZMeta matters in a real mission thread.
It is one example, not the only use case.

ZMeta does not literally retask a drone by itself. It enables a larger
automation process because the systems in that process can exchange normalized,
validated, policy-labeled metadata and bounded mission intent. The GCS,
autonomy stack, deconfliction node, operator workflow, or platform control
system remains responsible for actual retasking and actuation.

```mermaid
sequenceDiagram
  participant S as Sensor / edge adapter
  participant G as Validation (edge or gateway)
  participant F as Fusion / analytics
  participant O as Operator (TAK)
  participant C as C2 / deconfliction
  participant P as Platform

  S->>G: OBSERVATION_EVENT (RF)
  G->>F: validated event
  F->>F: INFERENCE_EVENT, FUSION_EVENT, STATE_EVENT
  F->>O: STATE_EVENT projected to CoT
  F->>F: detect collection gap, build COMMAND_EVENT (GOTO / ORBIT)
  opt manual-approval mode
    F->>O: hold COMMAND_EVENT for approval
    O-->>F: approve or deny
  end
  F->>C: COMMAND_EVENT (policy, dedupe, TTL)
  C->>P: MissionIntent then MAVLink (out-of-band)
  C-->>F: SYSTEM_EVENT TASK_ACK: RECEIVED
  C-->>F: TASK_ACK: ACCEPTED / EXECUTING / COMPLETED
  F->>F: match task_id, update lifecycle
  P->>S: new collection geometry
  Note over S,F: new observations feed stronger fusion (loop)
```

### 1. SDR or RF sensor captures emissions

A KrakenSDR, Moth sensor, SignalHunter, or other SDR-derived sensor detects an
emission. Native data may include center frequency, power, bearing, bearing
uncertainty, spectrum peaks, PSD sweeps, GPS position, or local capture
references.

The ingress adapter emits one or more RF `OBSERVATION_EVENT` records. The event
contains measured facts and timing quality. It does not claim target identity or
state by itself.

### 2. Analytics infer emitter behavior or class

An edge model or analytic service consumes RF observations. It may classify the
signal, detect anomaly patterns, correlate repeated peaks, or infer likely
emitter behavior.

That output becomes an `INFERENCE_EVENT` with model provenance and lineage back
to the source observations.

### 3. Fusion estimates track state

A fusion service combines multiple LOBs, power gradients, heat-map evidence,
prior observations, platform positions, and model outputs. It creates a
`FUSION_EVENT` for track association and a `STATE_EVENT` for the current
operator-facing track estimate.

The state event can carry geo, error ellipse, confidence, validity window,
source summary, and lineage. It should not carry raw PSD bins, raw IQ, or
observation feature blocks. Large captures stay in local stores or object
stores and are referenced where the versioned payload contract permits.

### 4. Gateway projects state to CoT

The gateway validates the ZMeta state and projects it to CoT. TAK, ATAK,
WinTAK, or a TAK Server can display the track with uncertainty, labels, remarks,
heading, speed, and stale time.

The operator or GCS sees a tactical track, but the ZMeta lineage still records
the chain from sensor observations through inference and fusion.

### 5. GCS, operator workflow, or mission logic requests retasking

If operators or mission logic want more collection, they should create a
bounded ZMeta `COMMAND_EVENT`, such as a GOTO, ORBIT, SEARCH_BOX, or future
version-selected RF scan task where supported. That command must satisfy
producer authority, routing, TTL, command safety, and deconfliction policy.

The reference MAVLink egress adapter converts a valid command event into a
MissionIntent object. A separate deconfliction and control node translates that
intent into MAVLink or another platform API out-of-band.

ZMeta does not directly fly the aircraft. It provides auditable mission intent
and preserves the reason the retasking was requested. That makes automation
practical because the metadata handoffs are consistent: RF observation,
inference, fusion, state projection, operator display, command intent, and
platform tasking can each remain in the right semantic lane.

### 6. Drone collects additional modality data

The retasked platform may collect more RF from a better geometry, perform a yaw
scan, capture EO/IR imagery, or cue another sensor. Those new observations enter
the same ZMeta pipeline.

The result is a closed evidence loop:

```text
RF observation -> inference -> fusion -> state -> CoT display
                -> command intent -> deconflicted platform tasking
                -> new RF/EO/IR observation -> stronger fusion
```

Each loop can increase confidence when evidence supports it. If evidence is
weak, stale, externally promoted, or degraded, ZMeta keeps that risk explicit.

## Additional Example Workflows

The SDR-to-retasking loop is only one pattern. The same semantic spine supports
many other interoperability workflows.

### Multi-Node RF Geolocation

Several RF sensors observe the same emitter from different positions. KrakenSDR
may provide high-quality DOA bearings, Moth may provide lower-fidelity peak
frequency and power, and SignalHunter may provide power-gradient bearings from
operator movement. Each adapter emits RF `OBSERVATION_EVENT` records with
explicit uncertainty and timing quality.

A fusion service can combine those observations into a track estimate and emit
`FUSION_EVENT` and `STATE_EVENT` outputs. Profile H consumers can retain the
full evidence chain, while Profile L consumers can receive compact state over a
constrained link without losing lineage or risk labels.

![Triangulation comparison: two lines of bearing produce a large, elongated error ellipse; adding a third bearing after retasking produces a much smaller ellipse.](img/b5-triangulation.svg)

*Figure: geometry drives the fix. Two LOBs from a short baseline leave an
elongated error ellipse; retasking a platform to add a third bearing with a
stronger crossing angle shrinks the ellipse and lowers GDOP. This is the
fusion-plus-retasking loop the operational scenario describes.*

### RF-Cued EO Or IR Collection

An RF track may be good enough to cue additional collection but not good enough
for high-confidence identification. ZMeta can carry the RF evidence, fusion
estimate, and operator-facing state. A mission workflow can then request EO or
IR collection against the estimated area.

The follow-on EO/IR sensor produces new `OBSERVATION_EVENT` records. A detector
or classifier emits `INFERENCE_EVENT` records with model provenance. Fusion can
combine RF and EO/IR evidence into a stronger state estimate. The operator sees
whether confidence improved because the lineage and modality mix are explicit.

### Edge AI Triage To Operator Display

An edge model detects activity in video or image metadata. Instead of sending a
raw model-specific JSON blob directly to a COP, the adapter emits an
`INFERENCE_EVENT` with model name, version, confidence, claim content, and
lineage to observations.

A fusion or gateway service decides whether that inference contributes to a
track. Only the resulting `STATE_EVENT` is projected to CoT for TAK display.
This keeps AI claims visible and auditable without allowing a model output to
silently become authoritative state.

### GPS-Denied Or Timing-Degraded Operations

An edge node may operate with weak GPS, intermittent NTP, or stale timing
status. ZMeta requires timing quality metadata and policy can warn, degrade,
quarantine, or reject events depending on profile and mission posture.

That means a display consumer may still show degraded local awareness, while a
fusion or command-basis consumer can reject the same data. The event does not
need to be rewritten. Consumers choose posture from explicit labels.

### External Tactical Track Intake

A partner system may provide CoT, JREAP-style, MAVLink, or vendor COP state.
Those external tracks can be useful, but they are lossy projections and should
not automatically become authoritative ZMeta state.

ZMeta handles this with external promotion evidence. The adapter can emit a
`STATE_EVENT` only when policy-scoped promotion metadata and lineage transforms
make the boundary visible. Policy can reject, warn, degrade, or quarantine the
state. This prevents tactical tracks from laundering uncertainty as clean
native state.

### Low-Bandwidth Edge Dissemination

An edge node may collect high-fidelity observations locally but only have a
small radio link to the gateway. The node can keep Profile H data locally for
audit and send Profile L compact state, command, or system events across the
link.

The compact CBOR mapping reduces packet size, but the receiving gateway still
expands the event to canonical JSON and validates schema, policy, projection,
and risk behavior. Bandwidth efficiency does not weaken the semantic contract.

### Fleet Health, Timing, And Task Acknowledgement

ZMeta is not only for sensor detections. `SYSTEM_EVENT` records can report link
status, timing status, validation failures, and task acknowledgements. A
gateway can deduplicate commands and emit `TASK_ACK` events such as received,
accepted, rejected, executing, completed, failed, expired, or duplicate
ignored.

This gives operators and automation logic a common status stream that explains
what happened to a command or why an event was rejected.

### After-Action Review And Replay

Because ZMeta events are append-only and lineage-aware, the same stream can
support AAR and replay. Analysts can inspect which observations led to an
inference, which inferences contributed to fusion, what state was displayed,
what risk labels were present, and what command intent was generated.

![Lineage chain of four linked events: an observation feeds an inference, which feeds a fusion event, which feeds an operator-facing state event, each carrying based_on identifiers.](img/b2-lineage-chain.svg)

*Figure: a real `based_on` chain across the pipeline. Because lineage is
explicit, replay can reconstruct exactly which evidence justified each track and
command.*

Replay can preserve event time while gateways add receive/publish timestamps
for latency and workflow analysis.

### Vendor And Program Integration

A vendor can integrate by writing one ZMeta adapter instead of a custom adapter
for every downstream consumer. A program can evaluate that adapter against
conformance fixtures, bad-event tests, profile projection checks, and release
hashes.

The result is a cleaner acquisition and integration boundary: support the
contract, state the conformance class, provide evidence, and keep mission-
specific behavior in policy or namespaced extensions.

## What ZMeta Enables

ZMeta enables capabilities that are hard to build safely with point-to-point
adapters alone:

- SDR emissions can be normalized into a common RF observation format.
- Multiple RF sensors can contribute LOBs to a fusion engine without agreeing
  on a vendor-native message format.
- EO, IR, RF, acoustic, and network evidence can contribute to the same track
  pipeline while preserving modality-specific truth.
- Edge AI detections can be audited through model provenance and lineage.
- TAK users can receive CoT tracks without raw observation data being collapsed
  into state.
- GCS workflows can consume mission intent without treating ZMeta as an
  actuator protocol.
- Bandwidth-constrained nodes can send Profile L compact state while gateways
  preserve full validation semantics.
- Higher-bandwidth links can use JSON, CBOR, or protobuf depending on audit and
  service-integration needs.
- Gateways can enforce producer authority, timing quality, command dedupe, and
  contract hash gates.
- Operators can filter accepted-risk data differently for display, fusion,
  command, autonomy, and AAR.
- Release-pinned conformance gives vendors and integrators a repeatable target.

## Why Engineers Need It

Engineers need ZMeta because it replaces brittle one-off integrations with a
governed semantic contract.

Instead of writing every adapter directly to every consumer, teams write native
adapters into ZMeta and egress projections out of ZMeta. The center of the
system becomes stable:

```text
Native sensor -> ZMeta ingress -> validation/policy -> gateway/fusion
                                      -> ZMeta egress -> CoT/MAVLink/JREAP/etc.
```

That pattern improves testability. Engineers can validate examples, run
conformance suites, test bad-event rejection, measure packet size, convert
encodings, and prove profile projection behavior.

It also improves maintainability. New sensors usually require an adapter, not a
new ecosystem-wide data model.

## Why Operators Need It

Operators need ZMeta because it keeps data honest.

An operator should know whether a track is based on fresh RF bearings, stale
external CoT state, unresolved lineage, low-confidence AI inference, or
high-quality multi-source fusion. ZMeta does not force one display or one risk
posture. It makes the facts and policy decisions available so the mission can
choose an appropriate posture.

![One track icon on a map decomposed into the four real events that carried it: an EO observation, a classification with model provenance, a fusion event minting the track, and the state event the display renders.](img/f2-behind-the-icon.svg)

*Figure: one icon, decomposed. The chain is built from the repository's own
EO example events with their genuine lineage ids. The display renders the
top of the chain, and the state event carries the identifier of its
immediate parent, so a consumer holding the retained events can walk the
chain back to the source clip. Profile allowlists govern which families
travel, and Profile L consumers must tolerate lineage references to events
they never received (semantic contract section 4.8).*

For example, a degraded track might be acceptable for local awareness but
blocked from autonomous tasking. A quarantined external report might be useful
for AAR but prohibited as a command basis. ZMeta preserves those distinctions.

## Why Leadership Needs It

Leadership needs ZMeta because it reduces integration, interoperability, and
audit risk.

ZMeta creates a repeatable contract that vendors, internal teams, and mission
integrators can target. It supports incremental adoption: start with a sensor
adapter and gateway, add profile-aware links, add CoT projection, add fusion,
then add command-intent workflows under policy.

The value is not only technical. It gives leadership a way to ask concrete
questions:

- Which conformance classes does this implementation claim?
- Which release is it pinned to?
- Which policies authorize producer and command behavior?
- What happens when timing is stale?
- Can accepted-risk data reach autonomy or command basis?
- Which fields are preserved under Profile L?
- Which adapters have shared harness evidence?
- Which future concepts are still non-claimable?

That is the difference between an integration demo and an interoperable,
governed capability.

## Adoption Pattern

A practical adoption path is:

1. Pin to the current formal release (the release context at the top of
   this document; also `release/zmeta-release-manifest.yaml` `release_id`).
2. Validate existing examples and conformance locally.
3. Add one ingress adapter for the first sensor or data source.
4. Run schema and policy validation at the gateway boundary.
5. Measure the node with `tools/sim/footprint.py` and the events with
   `tools/measure_packet_size.py`.
6. Select Profile H, M, or L based on link and consumer needs.
7. Choose JSON, CBOR, compact CBOR, or protobuf as the wire projection.
8. Add CoT, JREAP, or mission-intent egress as needed.
9. Configure producer authority, routing, timing, and risk policies.
10. Add focused tests and shared adapter-harness fixtures for new mappings.
11. Use conformance classes and release hashes to prove what is supported.

## Key Implementation Surfaces

| Surface | Path | Role |
| --- | --- | --- |
| Semantic contract | `spec/semantics-contract.md` | Normative meaning |
| Canonical schema | `schema/zmeta-event.schema.json` | Version-dispatched validation |
| v1.0 schema | `schema/zmeta-event-1.0.schema.json` | Locked v1.0 validation |
| v1.1.0 schema | `schema/zmeta-event-1.1.0.schema.json` | Experimental, version-selected validation |
| Policy pack | `policy/` | Runtime enforcement |
| Gateway | `gateway/src/gateway.py` | Reference validation and forwarding |
| Ingress adapters | `adapters/ingress/` | Native to ZMeta |
| Egress adapters | `adapters/egress/` | ZMeta to external systems |
| Adapter authoring guide | `adapters/AUTHORING.md` | Build and validation path for a new adapter |
| Adapter check | `tools/check_adapter.py` | The validation ladder in one command |
| Profiles | `policy/profiles.yaml` | Export/event legality |
| Compact mapping | `spec/compact-binary-mapping.md` | Profile L packet efficiency |
| Protobuf mapping | `spec/protobuf-encoding.md` | Experimental service projection |
| Packet sizing | `tools/measure_packet_size.py` | Bytes per event and encoding |
| Edge footprint | `tools/sim/footprint.py` | Gateway CPU and memory on the target node (on `develop`, not yet released) |
| Conformance fixtures | `conformance/` | Regression and interoperability evidence |
| Release manifest | `release/zmeta-release-manifest.yaml` | Governed artifact hashes |
| Change governance | `docs/zmeta_change_governance.md` | Maintainer and agent process |

## Current Limits And Future Work

ZMeta intentionally does not claim everything.

Current limits include:

- v1.0 is locked and normative;
- v1.1.0 remains experimental and version-selected;
- protobuf remains an experimental encoding projection;
- literal raw IQ support remains future work pending representative sensor
  data and a versioned adapter contract;
- broader native sensor-adapter certification remains future harness breadth;
- throughput on real board hardware is unmeasured in the repository; ARM64
  builds and semantics are verified under emulation;
- the reference gateway carries plain UDP, and transport security and MQTT
  bindings are deployment work;
- detached release signatures require an approved release-authority signing
  process;
- future trust, event signing, PNT integrity, UAS identity, coalition export,
  model assurance, projection-origin metadata, and data nutrition labels remain
  future versioned work unless and until adopted through governance.

Those limits are strengths. They keep the current baseline honest and prevent
future concepts from becoming accidental current vocabulary.

## Bottom Line

ZMeta is the semantic spine for resilient ISR integration. It lets teams move
from sensor data to AI claims, fused tracks, tactical display, and bounded
mission intent while preserving meaning, lineage, timing, confidence, risk, and
authority.

It gives engineers a stable contract, operators a trustworthy data posture, and
leadership a governed path from prototype integration to repeatable capability.
