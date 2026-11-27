import json
import math
import struct
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

from adapters.ingress.moth.moth_to_zmeta import (
    translate_custom_mavlink,
    translate_json_replay,
    translate_serial_line,
    translate_tunnel_payload,
)


ROOT = Path(__file__).resolve().parents[3]
SCHEMA_PATH = ROOT / "schema" / "zmeta-event-1.0.schema.json"
SCHEMA = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
# No format_checker: `date-time` is annotation-only without an RFC 3339 checker.
VALIDATOR = Draft202012Validator(SCHEMA)
VALIDATOR_1_1_0 = Draft202012Validator(
    json.loads((ROOT / "schema" / "zmeta-event-1.1.0.schema.json").read_text(encoding="utf-8"))
)

TS_MS = 1737127200123
# The datum-qualified caller position: only a declared-HAE vertical reaches
# canonical geo.alt_m (contract 6.2, doctrine C1-01). The legacy alt_m key is
# exercised by the degrade tests below.
GEO = {"lat": 34.0, "lon": -118.0, "alt_hae_m": 120.0}
GEO_CANONICAL = {"lat": 34.0, "lon": -118.0, "alt_m": 120.0}

# bearing_deg, bearing_err_deg, freq_hz, bw_hz, power_dbm, snr_db, el_deg, confidence
TUNNEL_BYTES = struct.pack(
    "<8f", 123.4, 5.0, 2437000000.0, 1000000.0, -45.2, 12.0, 2.0, 0.9
)

# MAVLink v2 frame: 10-byte header (byte 1 = payload length), 6-byte payload, 2-byte CRC
_CUSTOM_PAYLOAD = struct.pack("<fh", 2437.0, -45)
CUSTOM_FRAME = bytes([0xFD, len(_CUSTOM_PAYLOAD), 0, 0, 0, 1, 1, 0xFA, 0x3C, 0x00]) + _CUSTOM_PAYLOAD + b"\x00\x00"

REPLAY_WITH_BEARING = {
    "timestamp_ms": TS_MS,
    "bearing": {"az_deg": 123.4, "el_deg": 2.0},
    "frequency": {"center_hz": 2437000000.0, "bandwidth_hz": 1000000.0},
    "power": {"rssi_dbm": -45.2},
    "bearing_error_deg": 7.5,
}

REPLAY_WITHOUT_BEARING = {
    "timestamp_ms": TS_MS,
    "frequency": {"center_hz": 2437000000.0},
    "power": {"rssi_dbm": -45.2},
}


def _serial_event(line="2437.0,-45.2", **kwargs):
    kwargs.setdefault("timestamp_ms", TS_MS)
    return translate_serial_line(line, platform_id="uav-01", **kwargs)


def test_serial_csv_omits_fabricated_bearing():
    event = _serial_event()

    assert "bearing" not in event["payload"]
    assert "angular_error_deg" not in event["payload"]["features"]


def test_serial_json_omits_fabricated_bearing():
    event = _serial_event('{"peakDbm": -45.2, "peakFreqMhz": 2437.0}')

    assert "bearing" not in event["payload"]
    assert "angular_error_deg" not in event["payload"]["features"]


def test_serial_features_and_geo_intact():
    event = _serial_event(sensor_geo=GEO)

    features = event["payload"]["features"]
    assert features["center_freq_hz"] == pytest.approx(2437000000.0)
    assert features["power_dbm"] == pytest.approx(-45.2)
    assert features["peak_freq_mhz"] == pytest.approx(2437.0)
    assert features["sensor_hw"] == "moth"
    assert features["source_format"] == "serial"
    assert event["payload"]["geo"] == GEO_CANONICAL
    assert event["payload"]["quality"]["geo_status"] == "AVAILABLE"


def test_serial_without_geo_marks_unavailable():
    event = _serial_event()

    assert "geo" not in event["payload"]
    assert event["payload"]["quality"]["geo_status"] == "UNAVAILABLE"


def test_legacy_sensor_geo_alt_m_never_reaches_canonical_alt_m():
    # The legacy alt_m key asserts no datum, and this adapter's documented
    # UAS origin makes autopilot MSL the natural source: the position
    # degrades to the declared 2-D form with the value preserved, mirroring
    # the discipline the bearing axis gets from the TRUE_NORTH gate.
    event = _serial_event(sensor_geo={"lat": 34.0, "lon": -118.0, "alt_m": 120.0})

    geo = event["payload"]["geo"]
    assert geo == {"lat": 34.0, "lon": -118.0, "dimensionality": "2D"}
    assert "alt_m" not in geo
    quality = event["payload"]["quality"]
    assert quality["moth_sensor_alt_unspecified_datum_m"] == 120.0
    assert quality["geo_status"] == "VERTICAL_UNAVAILABLE"
    assert event["zmeta_version"] == "1.1.0"
    VALIDATOR_1_1_0.validate(event)


# --- Non-finite readings (R1-11 sibling-parity with adsb/ais/bladerf) -------
# power_dbm and center_freq_hz are the measured RF fields: a NaN reading in
# either is not a measurement, and neither the presence check
# (`is None`) nor a numeric bound (`<= 0`, `> 10000`) catches it, because
# every comparison against NaN is False. Both formats must refuse instead of
# emitting a NaN feature.


def test_serial_json_nan_peak_power_is_refused():
    assert _serial_event('{"peakDbm": NaN, "peakFreqMhz": 2437.0}') is None


def test_serial_json_nan_peak_freq_is_refused():
    assert _serial_event('{"peakDbm": -45.2, "peakFreqMhz": NaN}') is None


def test_serial_csv_nan_peak_power_is_refused():
    assert _serial_event("2437.0,nan") is None


def test_serial_csv_nan_peak_freq_is_refused():
    assert _serial_event("nan,-45.2") is None


def test_custom_mavlink_nan_freq_bit_pattern_is_refused():
    """A NaN bit pattern satisfies neither side of the sanity bound

    (`freq_mhz <= 0` and `freq_mhz > 10000` are both False for NaN), so the
    bound check alone lets it through. isfinite must run first. (power_dbm is
    wire-encoded as int16, so it cannot itself carry a NaN bit pattern.)
    """
    payload = struct.pack("<fh", math.nan, -45)
    frame = bytes([0xFD, len(payload), 0, 0, 0, 1, 1, 0xFA, 0x3C, 0x00]) + payload + b"\x00\x00"

    assert translate_custom_mavlink(frame, platform_id="uav-01", timestamp_ms=TS_MS) is None


def test_custom_mavlink_omits_fabricated_bearing():
    event = translate_custom_mavlink(
        CUSTOM_FRAME, platform_id="uav-01", timestamp_ms=TS_MS
    )

    assert "bearing" not in event["payload"]
    assert "angular_error_deg" not in event["payload"]["features"]
    assert event["payload"]["features"]["center_freq_hz"] == pytest.approx(2437000000.0)
    assert event["payload"]["features"]["power_dbm"] == pytest.approx(-45.0)


def test_tunnel_unknown_frame_omits_canonical_bearing_and_preserves_raw():
    event = translate_tunnel_payload(
        TUNNEL_BYTES, platform_id="uav-01", timestamp_ms=TS_MS
    )

    features = event["payload"]["features"]
    assert "bearing" not in event["payload"]
    assert "angular_error_deg" not in features
    assert "measurement_error" not in event["payload"]["quality"]
    assert features["bearing_frame_unknown_deg"] == pytest.approx(123.4)
    assert features["bearing_frame_unknown_el_deg"] == pytest.approx(2.0)
    assert features["bearing_frame_unknown_error_deg"] == pytest.approx(5.0)


def test_json_replay_unknown_frame_omits_canonical_bearing_and_preserves_raw():
    event = translate_json_replay(dict(REPLAY_WITH_BEARING), platform_id="uav-01")

    features = event["payload"]["features"]
    assert "bearing" not in event["payload"]
    assert "angular_error_deg" not in features
    assert "measurement_error" not in event["payload"]["quality"]
    assert features["bearing_frame_unknown_deg"] == pytest.approx(123.4)
    assert features["bearing_frame_unknown_el_deg"] == pytest.approx(2.0)
    assert features["bearing_frame_unknown_error_deg"] == pytest.approx(7.5)


def test_tunnel_bearing_carries_no_frame_assertion():
    # The Moth tunnel ICD does not declare a reference frame for bearing_deg,
    # so the adapter must not fabricate quality.bearing_frame/heading_source
    # provenance (semantics contract section 6.4 convert-or-omit).
    event = translate_tunnel_payload(
        TUNNEL_BYTES, platform_id="uav-01", timestamp_ms=TS_MS
    )

    assert "bearing_frame" not in event["payload"]["quality"]
    assert "heading_source" not in event["payload"]["quality"]


def test_json_replay_bearing_carries_no_frame_assertion():
    event = translate_json_replay(dict(REPLAY_WITH_BEARING), platform_id="uav-01")

    assert "bearing_frame" not in event["payload"]["quality"]
    assert "heading_source" not in event["payload"]["quality"]


def test_tunnel_true_north_frame_emits_canonical_bearing():
    event = translate_tunnel_payload(
        TUNNEL_BYTES,
        platform_id="uav-01",
        timestamp_ms=TS_MS,
        bearing_frame="TRUE_NORTH",
    )

    assert event["payload"]["bearing"]["az_deg"] == pytest.approx(123.4)
    assert event["payload"]["bearing"]["el_deg"] == pytest.approx(2.0)
    assert event["payload"]["features"]["angular_error_deg"] == pytest.approx(5.0)
    assert event["payload"]["quality"]["measurement_error"]["value"] == pytest.approx(5.0)
    assert event["payload"]["quality"]["bearing_frame"] == "TRUE_NORTH"
    assert "bearing_frame_unknown_deg" not in event["payload"]["features"]


def test_json_replay_true_north_frame_emits_canonical_bearing():
    event = translate_json_replay(
        dict(REPLAY_WITH_BEARING),
        platform_id="uav-01",
        bearing_frame="TRUE_NORTH",
    )

    assert event["payload"]["bearing"]["az_deg"] == pytest.approx(123.4)
    assert event["payload"]["bearing"]["el_deg"] == pytest.approx(2.0)
    assert event["payload"]["features"]["angular_error_deg"] == pytest.approx(7.5)
    assert event["payload"]["quality"]["measurement_error"]["value"] == pytest.approx(7.5)
    assert event["payload"]["quality"]["bearing_frame"] == "TRUE_NORTH"
    assert "bearing_frame_unknown_deg" not in event["payload"]["features"]


def test_moth_invalid_bearing_frame_rejected():
    with pytest.raises(ValueError, match="bearing_frame"):
        translate_tunnel_payload(
            TUNNEL_BYTES,
            platform_id="uav-01",
            timestamp_ms=TS_MS,
            bearing_frame="MAGNETIC_NORTH",
        )


def test_json_replay_without_bearing_omits_bearing_and_error():
    event = translate_json_replay(dict(REPLAY_WITHOUT_BEARING), platform_id="uav-01")

    assert "bearing" not in event["payload"]
    assert "angular_error_deg" not in event["payload"]["features"]
    assert "measurement_error" not in event["payload"]["quality"]
    assert event["payload"]["features"]["center_freq_hz"] == pytest.approx(2437000000.0)
    assert event["payload"]["features"]["power_dbm"] == pytest.approx(-45.2)


def test_json_replay_true_north_missing_bearing_error_omits_error_fields():
    # A missing bearing_error_deg omits features.angular_error_deg and
    # quality.measurement_error entirely -- an error bound is never
    # invented (AUTHORING non-negotiable 3).
    replay = dict(REPLAY_WITH_BEARING)
    del replay["bearing_error_deg"]
    event = translate_json_replay(
        replay, platform_id="uav-01", bearing_frame="TRUE_NORTH"
    )

    assert event["payload"]["bearing"]["az_deg"] == pytest.approx(123.4)
    assert "angular_error_deg" not in event["payload"]["features"]
    assert "measurement_error" not in event["payload"]["quality"]
    assert event["payload"]["quality"]["bearing_frame"] == "TRUE_NORTH"
    VALIDATOR.validate(event)


def test_json_replay_missing_center_freq_refused():
    replay = {
        "timestamp_ms": TS_MS,
        "frequency": {"bandwidth_hz": 1000000.0},
        "power": {"rssi_dbm": -45.2},
    }

    assert translate_json_replay(replay, platform_id="uav-01") is None


def test_json_replay_missing_power_refused():
    replay = {
        "timestamp_ms": TS_MS,
        "frequency": {"center_hz": 2437000000.0},
    }

    assert translate_json_replay(replay, platform_id="uav-01") is None


def test_json_replay_missing_bandwidth_keeps_documented_sentinel():
    # REPLAY_WITHOUT_BEARING carries no frequency.bandwidth_hz; 0.0 is the
    # documented "no emitter bandwidth measured" sentinel (see README).
    event = translate_json_replay(dict(REPLAY_WITHOUT_BEARING), platform_id="uav-01")

    assert event["payload"]["features"]["bandwidth_hz"] == 0.0
    assert event["payload"]["features"]["center_freq_hz"] == pytest.approx(2437000000.0)
    assert event["payload"]["features"]["power_dbm"] == pytest.approx(-45.2)


def test_json_replay_partial_sensor_position_omits_geo():
    # Canonical geo is all-or-nothing (semantics contract section 6.8):
    # any missing component omits geo entirely -- never zero-filled.
    for sensor_position in (
        {"lat": 34.0, "lon": -118.0},   # missing alt_m
        {"lat": 34.0, "alt_m": 120.0},  # missing lon
        {},                             # empty
    ):
        replay = dict(REPLAY_WITHOUT_BEARING)
        replay["sensor_position"] = sensor_position
        event = translate_json_replay(replay, platform_id="uav-01")

        assert "geo" not in event["payload"]
        assert event["payload"]["quality"]["geo_status"] == "UNAVAILABLE"
        VALIDATOR.validate(event)


def test_json_replay_declared_hae_sensor_position_maps_geo():
    replay = dict(REPLAY_WITHOUT_BEARING)
    replay["sensor_position"] = {"lat": 34.0, "lon": -118.0, "alt_hae_m": 120.0}
    event = translate_json_replay(replay, platform_id="uav-01")

    assert event["payload"]["geo"] == {"lat": 34.0, "lon": -118.0, "alt_m": 120.0}
    assert event["payload"]["quality"]["geo_status"] == "AVAILABLE"
    assert event["zmeta_version"] == "1.0"


def test_json_replay_undeclared_datum_sensor_position_degrades_to_2d():
    # The replay format never declares an altitude datum; the adapter demands
    # frame evidence for the same format's bearing, and the vertical now gets
    # the same rule: no evidence, no canonical claim.
    replay = dict(REPLAY_WITHOUT_BEARING)
    replay["sensor_position"] = {"lat": 34.0, "lon": -118.0, "alt_m": 120.0}
    event = translate_json_replay(replay, platform_id="uav-01")

    geo = event["payload"]["geo"]
    assert geo == {"lat": 34.0, "lon": -118.0, "dimensionality": "2D"}
    assert "alt_m" not in geo
    quality = event["payload"]["quality"]
    assert quality["moth_sensor_alt_unspecified_datum_m"] == 120.0
    assert quality["geo_status"] == "VERTICAL_UNAVAILABLE"
    assert event["zmeta_version"] == "1.1.0"
    VALIDATOR_1_1_0.validate(event)


def test_events_validate_against_v1_0_schema():
    for event in (
        _serial_event(sensor_geo=GEO),
        _serial_event('{"peakDbm": -45.2, "peakFreqMhz": 2437.0}'),
        translate_custom_mavlink(CUSTOM_FRAME, platform_id="uav-01", timestamp_ms=TS_MS),
        translate_tunnel_payload(TUNNEL_BYTES, platform_id="uav-01", timestamp_ms=TS_MS),
        translate_tunnel_payload(
            TUNNEL_BYTES,
            platform_id="uav-01",
            timestamp_ms=TS_MS,
            bearing_frame="TRUE_NORTH",
        ),
        translate_json_replay(dict(REPLAY_WITH_BEARING), platform_id="uav-01"),
        translate_json_replay(
            dict(REPLAY_WITH_BEARING),
            platform_id="uav-01",
            bearing_frame="TRUE_NORTH",
        ),
        translate_json_replay(dict(REPLAY_WITHOUT_BEARING), platform_id="uav-01"),
    ):
        VALIDATOR.validate(event)


# --------------------------------------------------------------------------
# Time channels: the replay timestamp is required; a supplied live time is
# validated (adapters/AUTHORING.md epoch floor and Fail closed)
# --------------------------------------------------------------------------
# translate_json_replay stamped the adapter's clock for a missing
# timestamp_ms, and the three live paths read a supplied 0 as absent; null,
# non-finite and non-numeric values raised, and booleans, negatives and
# seconds-scale values dated the event near 1970.

_ABSENT = object()
_BAD_TIMES = [
    None,
    float("nan"),
    float("inf"),
    True,
    False,
    "abc",
    "1737127200123",
    [TS_MS],
    0,
    -5,
    1737127200,  # epoch seconds under a millisecond key
    946_684_799_999,  # one millisecond before the floor
    1e20,
]


def _replay(value, **extra):
    raw = dict(REPLAY_WITHOUT_BEARING)
    if value is _ABSENT:
        del raw["timestamp_ms"]
    else:
        raw["timestamp_ms"] = value
    raw.update(extra)
    return translate_json_replay(raw, platform_id="uav-01")


@pytest.mark.parametrize("value", [_ABSENT] + _BAD_TIMES, ids=repr)
def test_replay_refuses_an_unusable_timestamp_ms(value):
    assert _replay(value) is None


def test_replay_missing_timestamp_is_refused_even_with_a_locked_timing_claim():
    locked = {
        "time_source": "GPS_PPS",
        "sync_state": "LOCKED",
        "est_error_ms": 1,
        "last_sync_ts": "2025-01-17T15:20:00Z",
    }
    assert _replay(_ABSENT, timing_quality=locked) is None


def test_replay_usable_timestamp_still_emits():
    event = _replay(946_684_800_000)
    assert event["event"]["ts"] == "2000-01-01T00:00:00.000Z"
    assert _replay(TS_MS)["event"]["ts"] == "2025-01-17T15:20:00.123Z"


_LIVE_PATHS = {
    "serial": lambda ts: translate_serial_line("2437.0,-45.2", platform_id="uav-01", timestamp_ms=ts),
    "tunnel": lambda ts: translate_tunnel_payload(TUNNEL_BYTES, platform_id="uav-01", timestamp_ms=ts),
    "custom": lambda ts: translate_custom_mavlink(CUSTOM_FRAME, platform_id="uav-01", timestamp_ms=ts),
}


@pytest.mark.parametrize("path", sorted(_LIVE_PATHS))
@pytest.mark.parametrize("value", [v for v in _BAD_TIMES if v is not None], ids=repr)
def test_live_paths_refuse_an_unusable_supplied_timestamp(path, value):
    assert _LIVE_PATHS[path](value) is None


@pytest.mark.parametrize("path", sorted(_LIVE_PATHS))
def test_live_paths_use_a_usable_supplied_timestamp(path):
    assert _LIVE_PATHS[path](TS_MS)["event"]["ts"] == "2025-01-17T15:20:00.123Z"


@pytest.mark.parametrize("path", sorted(_LIVE_PATHS))
def test_live_paths_without_a_timestamp_keep_the_clock_fallback(path):
    # Unchanged pending the maintainer's ruling (doctrine F4-03): no wire
    # format here carries a time, so the adapter's clock stands in, under the
    # degraded UNKNOWN/UNSYNCED fallback.
    event = _LIVE_PATHS[path](None)
    assert event is not None
    assert event["payload"]["timing_quality"]["sync_state"] == "UNSYNCED"
