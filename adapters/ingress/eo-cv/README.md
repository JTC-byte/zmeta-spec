## EO (Computer Vision) Ingress Adapter

Translates CV inference service detections into ZMeta `INFERENCE_EVENT`
classification events. EO/IR detections are semantic claims, not raw
observations.

### Input format

JSON messages from a computer vision inference service. Two envelope styles
are supported:

```json
{"type": "detection", "payload": {"class_name": "person", "confidence": 0.92, "gps": [43.49, -112.04], ...}}
```

```json
{"class_name": "vehicle", "confidence": 0.85, "bbox": [100, 200, 300, 400], ...}
```

### Output

`INFERENCE_EVENT` with `event_subtype: CLASSIFICATION` and
`payload.inference_type: CLASSIFICATION`. Detection boxes are emitted as
`payload.claim.bbox`; EO `OBSERVATION_EVENT` uses `features.roi_px` only for
raw image region/crop metadata.

### GPS resolution logic

The adapter implements a multi-tier GPS fallback:

1. **Detection GPS**: Use `gps: [lat, lon]` from the detection if present
   and not the (0, 0) sentinel.
2. **Plausibility check**: If detection GPS is >10km from the platform/sensor
   GPS, discard it and fall back to sensor GPS.
3. **FC fallback**: If detection GPS is missing or (0, 0), use the
   platform/flight-controller position.
4. **Unavailable**: If no GPS is available from any source, omit
   `payload.claim.geo` entirely and mark `geo_source: "unavailable"`.
   Geo is never zero-filled.

The `payload.claim.geo_source` field records which tier was used:
`"detection"`, `"fc_fallback"`, or `"unavailable"`.

Altitude datum (contract 6.2): only a vertical the caller declared WGS-84
HAE reaches canonical `claim.geo.alt_m`. The datum-qualified keys are
`altitude_hae_m` on the detection and `alt_hae_m` in `sensor_geo`. The
legacy keys carry no HAE claim: the detection's `altitude` declares no
datum, and `sensor_geo`'s `alt_m` is a flight controller GPS altitude,
which MAVLink defines as MSL. A legacy-only vertical degrades the position
to the declared 2-D form (`dimensionality: "2D"`, 1.1.0 stamp) with the
value preserved as `quality.eo_cv_alt_unspecified_datum_m` or
`quality.eo_cv_sensor_alt_msl_m`.

Canonical geo is all-or-nothing (contract 6.8): a resolved position missing
`lat`, `lon`, or every vertical is omitted entirely rather than
zero-filled, with `geo_source: "unavailable"`.

### Key mappings

| CV field | ZMeta field | Notes |
|----------|-------------|-------|
| class_name | `payload.claim.label` | Semantic classification |
| confidence | top-level `confidence` | Required; refused when absent, null, or non-numeric; numeric values subject to `confidence_floor` filter |
| gps | `payload.claim.geo` | Destructured from [lat, lon] array |
| altitude_hae_m | `payload.claim.geo.alt_m` | WGS-84 HAE only (contract 6.2); the legacy `altitude` key never reaches `alt_m` |
| bbox | `payload.claim.bbox` | Detected object box; not an EO observation `roi_px` |
| track_id | `payload.claim.source_object_id` | Source tracker/object ID, not ZMeta `track_id` |
| stream_id | `source.sensor_id` | Camera/stream identifier |

### Usage

The directory name has a hyphen, so the module is loaded by its dotted path
with `importlib` (the colocated test loads it by file path). A detection is
an inference over the frame it was made on (contract 4.8), so `translate`
returns `None` unless `parent_event_ids` or the detection's
`source_event_id` names a UUIDv7 parent event.

```python
import importlib

translate = importlib.import_module("adapters.ingress.eo-cv.eo_cv_to_zmeta").translate

event = translate(
    {"class_name": "person", "confidence": 0.92, "gps": [43.49, -112.04]},
    platform_id="uav-01",
    sensor_geo={"lat": 43.50, "lon": -112.05, "alt_hae_m": 1433.0},
    confidence_floor=0.5,
    parent_event_ids=["019c2b5c-c047-73ea-8f1a-302fc3049333"],
)
```

### Source

Extracted from Z-ISR `edge/edge/sensors/eo_consumer.py` and
`edge/edge/zmeta_builder.py`.
