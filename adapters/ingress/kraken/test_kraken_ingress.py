import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

from adapters.ingress.kraken.kraken_to_zmeta import (
    translate_csv_row,
    translate_http_body,
    translate_json,
)


ROOT = Path(__file__).resolve().parents[3]
SCHEMA_PATH = ROOT / "schema" / "zmeta-event-1.0.schema.json"
SCHEMA = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
# No format_checker: `date-time` is annotation-only without an RFC 3339 checker.
VALIDATOR = Draft202012Validator(SCHEMA)

CSV_FIELDS = ["1737127200.123", "123.4", "80", "-55.0", "433000000"]
JSON_RAW = {
    "timestamp_ms": 1737127200123,
    "bearing_deg": 123.4,
    "bearing_error_deg": 7.5,
    "power_dbm": -55.0,
    "center_freq_hz": 433000000.0,
}


def _csv_event(**kwargs):
    return translate_csv_row(CSV_FIELDS, platform_id="rf-node-1", **kwargs)


def _json_event(**kwargs):
    return translate_json(dict(JSON_RAW), platform_id="rf-node-1", **kwargs)


def test_csv_heading_compensation_rotates_doa_to_true_north():
    event = _csv_event(platform_heading_deg=90.0, array_offset_deg=0.0)

    assert event["payload"]["bearing"]["az_deg"] == pytest.approx(213.4)
    assert event["payload"]["quality"]["bearing_frame"] == "TRUE_NORTH"
    assert event["payload"]["features"]["doa_array_relative_deg"] == pytest.approx(123.4)


def test_csv_zero_heading_still_takes_compensated_path():
    # Heading 0.0 is a valid heading (north-facing fixed mount), not "absent":
    # the convert-or-omit pivot must be an `is None` check, never truthiness.
    event = _csv_event(platform_heading_deg=0.0)

    assert event["payload"]["bearing"]["az_deg"] == pytest.approx(123.4)
    assert event["payload"]["quality"]["bearing_frame"] == "TRUE_NORTH"


def test_csv_heading_compensation_wraps_past_360():
    fields = list(CSV_FIELDS)
    fields[1] = "300.0"
    event = translate_csv_row(fields, platform_id="rf-node-1", platform_heading_deg=120.0)

    assert event["payload"]["bearing"]["az_deg"] == pytest.approx(60.0)


def test_csv_negative_array_offset_applies_and_wraps():
    fields = list(CSV_FIELDS)
    fields[1] = "300.0"
    event = translate_csv_row(
        fields,
        platform_id="rf-node-1",
        platform_heading_deg=120.0,
        array_offset_deg=-30.0,
    )

    assert event["payload"]["bearing"]["az_deg"] == pytest.approx(30.0)
    assert event["payload"]["features"]["doa_array_relative_deg"] == pytest.approx(300.0)


def test_csv_without_heading_omits_canonical_bearing():
    event = _csv_event()

    assert "bearing" not in event["payload"]
    assert event["payload"]["features"]["doa_array_relative_deg"] == pytest.approx(123.4)
    assert "bearing_frame" not in event["payload"]["quality"]
    assert "heading_source" not in event["payload"]["quality"]


def test_csv_heading_source_propagates_to_quality():
    event = _csv_event(platform_heading_deg=90.0, heading_source="AHRS_TRUE")

    assert event["payload"]["quality"]["heading_source"] == "AHRS_TRUE"


def test_csv_heading_source_absent_when_not_given():
    event = _csv_event(platform_heading_deg=90.0)

    assert "heading_source" not in event["payload"]["quality"]


def test_csv_does_not_fabricate_snr():
    event = _csv_event(platform_heading_deg=90.0)

    assert "snr_db" not in event["payload"]["quality"]
    assert event["payload"]["features"]["power_dbm"] == pytest.approx(-55.0)


def test_json_heading_compensation_rotates_doa_to_true_north():
    event = _json_event(platform_heading_deg=90.0, heading_source="GPS_COURSE")

    assert event["payload"]["bearing"]["az_deg"] == pytest.approx(213.4)
    assert event["payload"]["quality"]["bearing_frame"] == "TRUE_NORTH"
    assert event["payload"]["quality"]["heading_source"] == "GPS_COURSE"
    assert event["payload"]["features"]["doa_array_relative_deg"] == pytest.approx(123.4)


def test_json_without_heading_omits_canonical_bearing():
    event = _json_event()

    assert "bearing" not in event["payload"]
    assert event["payload"]["features"]["doa_array_relative_deg"] == pytest.approx(123.4)
    assert "bearing_frame" not in event["payload"]["quality"]


def test_json_angular_error_preserved_in_both_paths():
    compensated = _json_event(platform_heading_deg=90.0)
    refused = _json_event()

    for event in (compensated, refused):
        assert event["payload"]["features"]["angular_error_deg"] == pytest.approx(7.5)
        assert event["payload"]["quality"]["measurement_error"]["value"] == pytest.approx(7.5)


def test_json_refuses_missing_center_freq():
    # center_freq_hz is measured by the sensor: absence means broken input,
    # so the adapter refuses instead of fabricating a value.
    raw = dict(JSON_RAW)
    del raw["center_freq_hz"]

    assert translate_json(raw, platform_id="rf-node-1") is None


def test_json_refuses_missing_power():
    raw = dict(JSON_RAW)
    del raw["power_dbm"]

    assert translate_json(raw, platform_id="rf-node-1") is None


def test_json_missing_bearing_error_omits_error_fields():
    # angular_error_deg and quality.measurement_error are schema-optional:
    # when the input carries no bearing_error_deg they are omitted entirely,
    # never fabricated (earlier versions invented 15.0 deg / 1_SIGMA).
    raw = dict(JSON_RAW)
    del raw["bearing_error_deg"]
    event = translate_json(raw, platform_id="rf-node-1")

    assert event is not None
    assert "angular_error_deg" not in event["payload"]["features"]
    assert "measurement_error" not in event["payload"]["quality"]
    VALIDATOR.validate(event)


def test_json_missing_bandwidth_keeps_documented_zero_sentinel():
    # bandwidth is the one physically-unmeasurable field (KrakenSDR reports
    # receiver bandwidth, not emitter), so it keeps the documented 0.0
    # sentinel used by the CSV path instead of refusing.
    assert "bandwidth_hz" not in JSON_RAW
    event = _json_event()

    assert event["payload"]["features"]["bandwidth_hz"] == 0.0


def test_json_fully_populated_input_unchanged():
    raw = dict(JSON_RAW)
    raw["bandwidth_hz"] = 12500.0
    event = translate_json(raw, platform_id="rf-node-1", platform_heading_deg=90.0)

    features = event["payload"]["features"]
    assert features["center_freq_hz"] == pytest.approx(433000000.0)
    assert features["bandwidth_hz"] == pytest.approx(12500.0)
    assert features["power_dbm"] == pytest.approx(-55.0)
    assert features["angular_error_deg"] == pytest.approx(7.5)
    error = event["payload"]["quality"]["measurement_error"]
    assert error == {"value": 7.5, "unit": "deg", "metric": "1_SIGMA"}
    VALIDATOR.validate(event)


def test_http_body_passes_heading_params_through():
    body = ",".join(CSV_FIELDS)
    events = translate_http_body(
        body,
        platform_id="rf-node-1",
        platform_heading_deg=90.0,
        array_offset_deg=0.0,
        heading_source="FIXED_MOUNT_SURVEYED",
    )

    assert len(events) == 1
    assert events[0]["payload"]["bearing"]["az_deg"] == pytest.approx(213.4)
    assert events[0]["payload"]["quality"]["heading_source"] == "FIXED_MOUNT_SURVEYED"


def test_csv_row_with_nan_rssi_is_refused():
    """The CSV path's own float() accepts the literal "nan" as valid syntax,

    so parsing alone does not mean the row is usable. A non-finite RSSI is
    not a power reading, and the row is refused the same way an unparseable
    row is (see README, "The CSV path refuses any row it cannot parse").
    """
    fields = list(CSV_FIELDS)
    fields[3] = "nan"

    assert translate_csv_row(fields, platform_id="rf-node-1") is None


def test_csv_row_with_nan_doa_is_refused():
    fields = list(CSV_FIELDS)
    fields[1] = "nan"

    assert translate_csv_row(fields, platform_id="rf-node-1") is None


def test_csv_row_with_nan_freq_is_refused():
    fields = list(CSV_FIELDS)
    fields[4] = "nan"

    assert translate_csv_row(fields, platform_id="rf-node-1") is None


def test_csv_row_with_nan_timestamp_is_refused():
    fields = list(CSV_FIELDS)
    fields[0] = "nan"

    assert translate_csv_row(fields, platform_id="rf-node-1") is None


def test_json_nan_power_is_refused():
    """power_dbm is measured, same rule as a missing power_dbm above."""
    raw = dict(JSON_RAW, power_dbm=float("nan"))

    assert translate_json(raw, platform_id="rf-node-1") is None


def test_json_nan_center_freq_is_refused():
    raw = dict(JSON_RAW, center_freq_hz=float("nan"))

    assert translate_json(raw, platform_id="rf-node-1") is None


def test_json_nan_bearing_deg_is_refused():
    raw = dict(JSON_RAW, bearing_deg=float("nan"))

    assert translate_json(raw, platform_id="rf-node-1") is None


def test_json_nan_bearing_error_is_dropped_not_fabricated():
    """bearing_error_deg is schema-optional: a non-finite value is dropped,

    same as an absent one, rather than refusing the whole event.
    """
    raw = dict(JSON_RAW, bearing_error_deg=float("nan"))
    event = translate_json(raw, platform_id="rf-node-1")

    assert event is not None
    assert "angular_error_deg" not in event["payload"]["features"]
    assert "measurement_error" not in event["payload"]["quality"]


def test_json_nan_snr_is_dropped():
    raw = dict(JSON_RAW, snr_db=float("nan"))
    event = translate_json(raw, platform_id="rf-node-1")

    assert event is not None
    assert "snr_db" not in event["payload"]["quality"]


def test_events_validate_against_v1_0_schema():
    for event in (
        _csv_event(platform_heading_deg=90.0, heading_source="AHRS_TRUE"),
        _csv_event(),
        _json_event(platform_heading_deg=90.0, heading_source="GPS_COURSE"),
        _json_event(),
    ):
        VALIDATOR.validate(event)


# The C1-01 altitude-datum boundary on the caller-supplied sensor position:
# only a declared WGS-84 HAE vertical (alt_hae_m) may occupy canonical
# geo.alt_m; the legacy alt_m key asserts no datum and degrades to the
# declared 2-D form with the value preserved. Both translate paths share the
# boundary.

VALIDATOR_1_1_0 = Draft202012Validator(
    json.loads((ROOT / "schema" / "zmeta-event-1.1.0.schema.json").read_text(encoding="utf-8"))
)


def test_legacy_sensor_geo_alt_m_never_reaches_canonical_alt_m():
    for event in (
        _csv_event(sensor_geo={"lat": 43.49, "lon": -112.04, "alt_m": 1500.0}),
        _json_event(sensor_geo={"lat": 43.49, "lon": -112.04, "alt_m": 1500.0}),
    ):
        geo = event["payload"]["geo"]
        assert geo == {"lat": 43.49, "lon": -112.04, "dimensionality": "2D"}
        assert "alt_m" not in geo
        quality = event["payload"]["quality"]
        assert quality["kraken_sensor_alt_unspecified_datum_m"] == 1500.0
        assert quality["geo_status"] == "VERTICAL_UNAVAILABLE"
        assert event["zmeta_version"] == "1.1.0"
        VALIDATOR_1_1_0.validate(event)


def test_declared_hae_sensor_geo_maps_to_canonical_alt_m():
    for event in (
        _csv_event(sensor_geo={"lat": 43.49, "lon": -112.04, "alt_hae_m": 1433.0}),
        _json_event(sensor_geo={"lat": 43.49, "lon": -112.04, "alt_hae_m": 1433.0}),
    ):
        assert event["payload"]["geo"] == {
            "lat": 43.49,
            "lon": -112.04,
            "alt_m": 1433.0,
        }
        assert event["payload"]["quality"]["geo_status"] == "AVAILABLE"
        assert event["zmeta_version"] == "1.0"
        VALIDATOR.validate(event)


# --------------------------------------------------------------------------
# JSON timestamp_ms: required, never the adapter's clock (Fail closed)
# --------------------------------------------------------------------------
# translate_json once stamped the adapter's clock when timestamp_ms was
# missing, and raised on a null, non-finite or non-numeric value. event.ts is
# the observation time (contract 5.1), and AUTHORING's epoch floor refuses a
# value that cannot be epoch milliseconds.


def _json_with_timestamp(value, **raw_extra):
    raw = dict(JSON_RAW)
    if value is _ABSENT:
        del raw["timestamp_ms"]
    else:
        raw["timestamp_ms"] = value
    raw.update(raw_extra)
    return translate_json(raw, platform_id="rf-node-1")


_ABSENT = object()


@pytest.mark.parametrize(
    "value",
    [
        _ABSENT,
        None,
        float("nan"),
        float("inf"),
        float("-inf"),
        True,
        False,
        "abc",
        "1737127200123",
        [1737127200123],
        0,
        -5,
        1737127200,  # epoch seconds under a millisecond key
        946_684_799_999,  # one millisecond before the floor
        1e20,
    ],
    ids=lambda v: "absent" if v is _ABSENT else repr(v),
)
def test_json_refuses_an_unusable_timestamp_ms(value):
    assert _json_with_timestamp(value) is None


def test_json_missing_timestamp_is_refused_even_with_a_locked_timing_claim():
    # The record's own timing_quality would otherwise ride on the adapter's
    # clock, a time it never described.
    locked = {
        "time_source": "GPS_PPS",
        "sync_state": "LOCKED",
        "est_error_ms": 1,
        "last_sync_ts": "2025-01-17T15:20:00Z",
    }
    assert _json_with_timestamp(_ABSENT, timing_quality=locked) is None


@pytest.mark.parametrize(
    "value, ts",
    [
        (1737127200123, "2025-01-17T15:20:00.123Z"),
        (1.5e12, "2017-07-14T02:40:00.000Z"),
        (946_684_800_000, "2000-01-01T00:00:00.000Z"),
    ],
)
def test_json_usable_timestamp_ms_still_emits(value, ts):
    event = _json_with_timestamp(value)
    assert event is not None
    assert event["event"]["ts"] == ts
    VALIDATOR.validate(event)


# --------------------------------------------------------------------------
# CSV epoch_sec: the same 2000-01-01 floor, and no raise on wire data
# --------------------------------------------------------------------------
# translate_csv_row refused only ts_ms <= 0, so a seconds value before 2000
# dated the event near 1970, and a value the platform cannot convert raised
# out of translate_csv_row and ended translate_http_body for the whole body.


def _csv_with_epoch(epoch):
    return translate_csv_row([epoch] + CSV_FIELDS[1:], platform_id="rf-node-1")


@pytest.mark.parametrize("epoch", ["1.0", "0.001", "86400", "946684799", "946684799.999"])
def test_csv_refuses_an_epoch_before_2000(epoch):
    assert _csv_with_epoch(epoch) is None


@pytest.mark.parametrize("epoch", ["999999999999", "1e12", "1e15", "1000000000000"])
def test_csv_refuses_an_unconvertible_epoch_without_raising(epoch):
    # Read as seconds by the > 1e12 test, these land past year 3000, which
    # datetime.fromtimestamp cannot represent on Windows (OSError) and past
    # year 9999 elsewhere for the larger ones (ValueError/OverflowError).
    assert _csv_with_epoch(epoch) is None


def test_http_body_keeps_good_rows_beside_an_unconvertible_one():
    good = ",".join(CSV_FIELDS)
    bad = ",".join(["999999999999"] + CSV_FIELDS[1:])
    body = "\n".join([good, bad, ""])
    events = translate_http_body(body, platform_id="rf-node-1")
    assert len(events) == 1
    assert events[0]["event"]["ts"] == "2025-01-17T15:20:00.123Z"


@pytest.mark.parametrize(
    "epoch, ts",
    [
        ("946684800", "2000-01-01T00:00:00.000Z"),
        ("1000000000001", "2001-09-09T01:46:40.001Z"),
        ("1737127200.123", "2025-01-17T15:20:00.123Z"),
    ],
)
def test_csv_usable_epoch_still_emits(epoch, ts):
    event = _csv_with_epoch(epoch)
    assert event is not None
    assert event["event"]["ts"] == ts
    VALIDATOR.validate(event)
