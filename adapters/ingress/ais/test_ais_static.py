"""AIS ingress: static and voyage data merged into a position report.

Messages 5 and 24 carry a vessel's declared IMO number, dimensions, draught,
destination and ETA, and no position. A merging step places those fields,
under AIS-catcher's JSON names, into a later position report of the same MMSI
and passes the static message's own `rxtime` under `static_rxtime`. These
tests pin the adopted rules of the AIS static ruling (2026-11-18, refuted and
adopted with corrections on 2026-11-24): each omission rule has a refusing
input beside a carrying control, and every value is made up (the IMO number's
check digit fails on purpose).
"""

import importlib.util
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import jsonschema  # noqa: E402

from adapters.ingress.ais.ais_to_zmeta import (  # noqa: E402
    ADAPTER_VERSION,
    translate_message,
)
from adapters.ingress.ais.test_ais_ingress import reference_violations  # noqa: E402

SCHEMA_DIR = ROOT / "schema"
VALIDATOR_1_0 = jsonschema.Draft202012Validator(
    json.loads((SCHEMA_DIR / "zmeta-event-1.0.schema.json").read_text(encoding="utf-8"))
)
VALIDATOR_1_1_0 = jsonschema.Draft202012Validator(
    json.loads((SCHEMA_DIR / "zmeta-event-1.1.0.schema.json").read_text(encoding="utf-8"))
)

_compat_spec = importlib.util.spec_from_file_location("zmeta_check_compat", ROOT / "tools" / "check_compat.py")
check_compat = importlib.util.module_from_spec(_compat_spec)
_compat_spec.loader.exec_module(check_compat)

BASE = dict(platform_id="ais-node-01", receiver_id="rtlsdr-01")
_ABSENT = object()

# A type 1 position report with a merged message 5. Made-up values only.
MERGED = {
    "type": 1, "mmsi": 366123456, "lat": 33.7405, "lon": -118.2712,
    "speed": 12.4, "course": 271.3, "heading": 270, "status": 0,
    "accuracy": True, "second": 42, "signalpower": -31.2,
    "rxtime": "20260731120000",
    "shipname": "ZMETA SHIP@@@@@@", "callsign": "Q0XX@@@", "shiptype": 70,
    "imo": 1234560,
    "to_bow": 100, "to_stern": 20, "to_port": 5, "to_starboard": 7,
    "draught": 7.4,
    "destination": "NOWHERE PORT@@@@@@@@",
    "month": 8, "day": 2, "hour": 6, "minute": 30,
    "static_rxtime": "20260731114500",
}

R2_KEYS = (
    "ais_imo",
    "ais_to_bow_m", "ais_to_stern_m", "ais_to_port_m", "ais_to_starboard_m",
    "ais_draught_m",
    "ais_destination",
    "ais_eta_utc_month", "ais_eta_utc_day", "ais_eta_utc_hour", "ais_eta_utc_minute",
)
SETTLED_KEYS = ("ais_shipname", "ais_callsign", "ais_shiptype_code")
DIMENSION_KEYS = ("ais_to_bow_m", "ais_to_stern_m", "ais_to_port_m", "ais_to_starboard_m")


def merged(**over):
    """The merged report, with overrides; an override of `_ABSENT` removes
    the key."""
    out = dict(MERGED)
    for key, value in over.items():
        if value is _ABSENT:
            out.pop(key, None)
        else:
            out[key] = value
    return out


def features(**over):
    event = translate_message(merged(**over), **BASE)
    assert event is not None, "the position report itself was refused"
    return event["payload"]["features"]


def static_keys(feats):
    return {k for k in feats if k in R2_KEYS or k in SETTLED_KEYS or k == "ais_static_rx_ts"}


class TestTheMergedReport:
    def test_every_adopted_key_rides_on_a_merged_report(self):
        """The control. Every refusal below is meaningless without it."""
        f = features()
        assert f["ais_imo"] == 1234560
        assert (f["ais_to_bow_m"], f["ais_to_stern_m"], f["ais_to_port_m"], f["ais_to_starboard_m"]) == (100, 20, 5, 7)
        assert f["ais_draught_m"] == 7.4
        assert f["ais_destination"] == "NOWHERE PORT"
        assert (f["ais_eta_utc_month"], f["ais_eta_utc_day"]) == (8, 2)
        assert (f["ais_eta_utc_hour"], f["ais_eta_utc_minute"]) == (6, 30)
        assert f["ais_shipname"] == "ZMETA SHIP"
        assert f["ais_callsign"] == "Q0XX"
        assert f["ais_shiptype_code"] == 70
        assert f["ais_static_rx_ts"] == "2026-07-31T11:45:00.000Z"

    def test_the_integers_are_integers(self):
        f = features()
        for key in R2_KEYS:
            if key not in ("ais_draught_m", "ais_destination"):
                assert type(f[key]) is int, key

    def test_the_adapter_version_moved_for_the_unaged_drop(self):
        assert ADAPTER_VERSION == "1.3.0"

    def test_the_input_key_itself_is_not_carried(self):
        f = features()
        assert "static_rxtime" not in f
        assert not any(k.startswith("ais_") and k.endswith("rxtime") for k in f)

    def test_no_eta_string_and_no_year_is_invented(self):
        """The ETA rides as two pairs of integers, never as a year-less
        timestamp a reader would be tempted to complete."""
        payload = json.dumps(features())
        for invented in ('"ais_eta"', '"ais_eta_declared"', '"ais_eta_utc_year"', '"eta"'):
            assert invented not in payload


class TestTheReceiptTime:
    """R1-e: `ais_static_rx_ts` rides whenever a merged field rides, and a
    claim of unknown receipt time is not merged. The adapter also refuses a
    receipt time later than the report (R1-c) or from another clock channel
    than the report's (R1-i)."""

    def test_no_receipt_time_no_adopted_key(self):
        f = features(static_rxtime=_ABSENT)
        assert not any(k in f for k in R2_KEYS)
        assert "ais_static_rx_ts" not in f

    def test_no_receipt_time_drops_the_three_names_on_a_type_1(self):
        """M5, answered 2026-11-25: a merged name, call sign or ship type of
        unknown age is dropped (fail-safe)."""
        f = features(static_rxtime=_ABSENT)
        assert static_keys(f) == set()

    def test_a_receipt_time_holding_none_is_the_absent_case(self):
        f = features(static_rxtime=None)
        assert static_keys(f) == set()
        assert features(static_rxtime=None, type=19)["ais_shipname"] == "ZMETA SHIP"

    @pytest.mark.parametrize("bad", [
        "2026073111450", "202607311145000", "2026-07-31T11:45:00Z", "2026073111450x",
        20260731114500, 1785498300.0, True, ["20260731114500"], "",
    ])
    def test_a_receipt_time_of_another_shape_carries_no_merged_field(self, bad):
        """Present and not AIS-catcher's rxtime shape: a merge of unknown age,
        so nothing merged rides, the three settled names included."""
        f = features(static_rxtime=bad)
        assert static_keys(f) == set()

    @pytest.mark.parametrize("bad", ["20268888888888", "20260231114500", "20260731246000", "00000000000000"])
    def test_fourteen_digits_that_are_not_a_moment_carry_no_merged_field(self, bad):
        f = features(static_rxtime=bad)
        assert static_keys(f) == set()

    def test_a_receipt_time_after_the_report_carries_no_merged_field(self):
        """A static claim never rides on a report received before it."""
        f = features(static_rxtime="20260731120001")
        assert static_keys(f) == set()

    def test_a_receipt_time_equal_to_the_report_rides(self):
        f = features(static_rxtime="20260731120000")
        assert f["ais_static_rx_ts"] == "2026-07-31T12:00:00.000Z"
        assert f["ais_imo"] == 1234560

    def test_a_report_dated_by_timestamp_merges_nothing(self):
        """The two times must come from one clock channel kind. A report
        dated by its epoch `timestamp` cannot be compared with an `rxtime`."""
        event = translate_message(merged(rxtime=_ABSENT, timestamp=1785499200), **BASE)
        assert event is not None
        assert static_keys(event["payload"]["features"]) == set()

    def test_a_report_dated_by_the_callers_clock_merges_nothing(self):
        event = translate_message(merged(rxtime=_ABSENT), now_epoch_s=1785499200, **BASE)
        assert event is not None
        assert static_keys(event["payload"]["features"]) == set()

    def test_the_report_itself_is_never_refused_for_its_merge(self):
        """A bad receipt time drops the merge, not the position report."""
        event = translate_message(merged(static_rxtime="20268888888888"), **BASE)
        assert event is not None
        assert event["payload"]["geo"]["lat"] == 33.7405

    def test_the_receipt_time_rides_when_only_a_settled_name_rides(self):
        f = features(imo=0, to_bow=0, to_stern=0, to_port=0, to_starboard=0, draught=_ABSENT,
                     destination=_ABSENT, month=_ABSENT, day=_ABSENT, hour=_ABSENT, minute=_ABSENT,
                     callsign=_ABSENT, shiptype=0)
        assert f["ais_shipname"] == "ZMETA SHIP"
        assert f["ais_static_rx_ts"] == "2026-07-31T11:45:00.000Z"

    def test_no_receipt_time_rides_when_no_static_field_rides(self):
        """Presence follows what rides on the output, not what was merged
        into the input (refutation N9b)."""
        f = features(shipname="@@@@", callsign=_ABSENT, shiptype=0, imo=0, to_bow=0, to_stern=0,
                     to_port=0, to_starboard=0, draught=0, destination="@@@@", month=0, day=0,
                     hour=24, minute=60)
        assert static_keys(f) == set()

    def test_the_receipt_time_is_utc_z_and_passes_the_compat_timestamp_rule(self):
        """`tools/check_compat.py` binds every `_ts` key to UTC with a
        trailing Z (refutation N7). The control: the offset form fails it."""
        event = translate_message(merged(), **BASE)
        issues = []
        check_compat.check_timestamp_format(event, 1, issues)
        assert issues == []
        event["payload"]["features"]["ais_static_rx_ts"] = "2026-07-31T11:45:00+00:00"
        check_compat.check_timestamp_format(event, 1, issues)
        assert [i["path"] for i in issues] == ["$.payload.features.ais_static_rx_ts"]


class TestImo:
    @pytest.mark.parametrize("imo", [1000000, 1234560, 9999999])
    def test_a_seven_digit_number_rides(self, imo):
        assert features(imo=imo)["ais_imo"] == imo

    @pytest.mark.parametrize("bad", [0, 999999, 10000000, 1073741823, -1234560, True, 1234560.0, "1234560"])
    def test_anything_else_is_left_out(self, bad):
        """0 is not available; above seven digits the field holds an official
        flag-state number, which is not an IMO number."""
        f = features(imo=bad)
        assert "ais_imo" not in f
        assert f["ais_static_rx_ts"]  # the rest of the merge still rides


class TestDimensions:
    """All four or none (adoption B1)."""

    @pytest.mark.parametrize("dims", [(0, 120, 5, 7), (100, 20, 0, 12), (100, 0, 5, 7), (100, 20, 5, 0), (511, 511, 63, 63)])
    def test_a_declared_set_rides_whole_zeros_and_maxima_included(self, dims):
        bow, stern, port, starboard = dims
        f = features(to_bow=bow, to_stern=stern, to_port=port, to_starboard=starboard)
        assert tuple(f[k] for k in DIMENSION_KEYS) == dims

    @pytest.mark.parametrize("dims", [
        (0, 0, 0, 0),      # not available
        (0, 120, 0, 12),   # bow and port 0: no reference point declared
        (0, 0, 5, 7),      # zero length
        (100, 20, 0, 0),   # zero beam
    ])
    def test_an_undeclared_set_rides_not_at_all(self, dims):
        bow, stern, port, starboard = dims
        f = features(to_bow=bow, to_stern=stern, to_port=port, to_starboard=starboard)
        assert not any(k in f for k in DIMENSION_KEYS)

    @pytest.mark.parametrize("missing", ["to_bow", "to_stern", "to_port", "to_starboard"])
    def test_a_missing_member_drops_all_four(self, missing):
        f = features(**{missing: _ABSENT})
        assert not any(k in f for k in DIMENSION_KEYS)

    @pytest.mark.parametrize("key, bad", [
        ("to_bow", 512), ("to_stern", 512), ("to_port", 64), ("to_starboard", 64),
        ("to_bow", -1), ("to_stern", -1), ("to_port", -1), ("to_starboard", -1),
        ("to_bow", True), ("to_port", False), ("to_stern", 20.0), ("to_starboard", "7"),
    ])
    def test_a_member_outside_its_field_or_not_an_integer_drops_all_four(self, key, bad):
        f = features(**{key: bad})
        assert not any(k in f for k in DIMENSION_KEYS)

    def test_no_length_or_beam_key_is_minted(self):
        """`ais_length_m` and `ais_beam_m` are a candidate only."""
        f = features(to_bow=0, to_stern=120, to_port=0, to_starboard=12)
        assert "ais_length_m" not in f
        assert "ais_beam_m" not in f


class TestDraught:
    def test_a_draught_in_metres_rides(self):
        """AIS-catcher scales the tenths field by 0.1 and reports metres."""
        assert features(draught=7.4)["ais_draught_m"] == 7.4

    def test_a_raw_tenths_value_above_the_field_is_dropped(self):
        """74 is the raw field for 7.4 m. As metres it is beyond what the
        field can declare, so an unscaled decoder's value is not carried as
        a 74 m draught."""
        assert "ais_draught_m" not in features(draught=74)

    @pytest.mark.parametrize("value", [0.1, 12, 25.5])
    def test_the_field_range_rides(self, value):
        assert features(draught=value)["ais_draught_m"] == float(value)

    @pytest.mark.parametrize("bad", [0, 0.0, -1.0, 25.6, 255, float("nan"), float("inf"), True, "7.4"])
    def test_outside_the_field_or_not_a_number_is_dropped(self, bad):
        assert "ais_draught_m" not in features(draught=bad)


class TestDestination:
    def test_padding_is_stripped_and_nothing_is_parsed(self):
        assert features(destination="  NOWHERE PORT @@@")["ais_destination"] == "NOWHERE PORT"

    @pytest.mark.parametrize("bad", ["@@@@@@@@@@@@@@@@@@@@", "    ", "", 42, None])
    def test_empty_or_padding_or_not_text_is_dropped(self, bad):
        assert "ais_destination" not in features(destination=bad)


class TestEta:
    """Two pairs, each all or none (adoption N11)."""

    def test_a_declared_date_survives_an_unavailable_time(self):
        f = features(hour=24, minute=60)
        assert (f["ais_eta_utc_month"], f["ais_eta_utc_day"]) == (8, 2)
        assert "ais_eta_utc_hour" not in f and "ais_eta_utc_minute" not in f

    def test_a_declared_time_survives_an_unavailable_date(self):
        f = features(month=0, day=0)
        assert (f["ais_eta_utc_hour"], f["ais_eta_utc_minute"]) == (6, 30)
        assert "ais_eta_utc_month" not in f and "ais_eta_utc_day" not in f

    @pytest.mark.parametrize("key, bad", [
        ("month", 0), ("month", 13), ("month", _ABSENT), ("month", True), ("month", 8.0),
        ("day", 0), ("day", 32), ("day", _ABSENT), ("day", "2"),
    ])
    def test_one_bad_part_drops_the_date_pair(self, key, bad):
        f = features(**{key: bad})
        assert "ais_eta_utc_month" not in f and "ais_eta_utc_day" not in f
        assert f["ais_eta_utc_hour"] == 6

    @pytest.mark.parametrize("key, bad", [
        ("hour", 24), ("hour", -1), ("hour", _ABSENT), ("hour", False),
        ("minute", 60), ("minute", -1), ("minute", _ABSENT), ("minute", 30.0),
    ])
    def test_one_bad_part_drops_the_time_pair(self, key, bad):
        f = features(**{key: bad})
        assert "ais_eta_utc_hour" not in f and "ais_eta_utc_minute" not in f
        assert f["ais_eta_utc_month"] == 8

    @pytest.mark.parametrize("month, day, hour, minute", [(1, 1, 0, 0), (12, 31, 23, 59), (2, 31, 12, 0)])
    def test_the_edges_ride_and_no_calendar_check_is_made(self, month, day, hour, minute):
        f = features(month=month, day=day, hour=hour, minute=minute)
        assert (f["ais_eta_utc_month"], f["ais_eta_utc_day"], f["ais_eta_utc_hour"], f["ais_eta_utc_minute"]) == (
            month, day, hour, minute)


class TestNoReceiptTime:
    """M5 of the AIS static ruling, answered by the maintainer on 2026-11-25:
    with no `static_rxtime`, a name, call sign or ship type rides only where
    the report carries that field of its own (message 19: the name and the
    ship type). Anywhere else it is a merged claim of unknown age and is
    dropped. Each drop has a control in which the same input rides."""

    @pytest.mark.parametrize("msg_type", [1, 2, 3, 18, 19, 27])
    def test_control_every_type_carries_the_three_names_with_a_receipt_time(self, msg_type):
        f = features(type=msg_type)
        assert (f["ais_shipname"], f["ais_callsign"], f["ais_shiptype_code"]) == ("ZMETA SHIP", "Q0XX", 70)
        assert f["ais_static_rx_ts"] == "2026-07-31T11:45:00.000Z"

    @pytest.mark.parametrize("msg_type", [1, 2, 3, 18, 27])
    def test_a_type_with_no_static_field_of_its_own_drops_all_three(self, msg_type):
        assert static_keys(features(type=msg_type, static_rxtime=_ABSENT)) == set()

    def test_a_message_19_keeps_its_own_name_and_ship_type_and_drops_a_call_sign(self):
        f = features(type=19, static_rxtime=_ABSENT)
        assert f["ais_shipname"] == "ZMETA SHIP"
        assert f["ais_shiptype_code"] == 70
        assert "ais_callsign" not in f
        assert "ais_static_rx_ts" not in f
        assert not any(k in f for k in R2_KEYS)

    def test_a_message_19_with_only_a_call_sign_carries_no_static_field(self):
        f = features(type=19, static_rxtime=_ABSENT, shipname=_ABSENT, shiptype=_ABSENT)
        assert static_keys(f) == set()

    def test_a_message_19_with_an_unusable_receipt_time_carries_no_static_field(self):
        """An unusable receipt time is a merge of unknown age: nothing static
        rides, a message 19's own name and ship type included."""
        assert static_keys(features(type=19, static_rxtime="20260731120001")) == set()

    def test_control_a_typeless_record_carries_the_names_with_a_receipt_time(self):
        event = translate_message(merged(type=_ABSENT, transceiver_class="B"), **BASE)
        f = event["payload"]["features"]
        assert f["ais_transceiver_class"] == "B"
        assert f["ais_shipname"] == "ZMETA SHIP"
        assert f["ais_static_rx_ts"] == "2026-07-31T11:45:00.000Z"

    def test_a_typeless_record_drops_all_three_with_no_receipt_time(self):
        """It may be a message 19, but no type is inferred, so its name and
        ship type are dropped as well."""
        event = translate_message(merged(type=_ABSENT, transceiver_class="B", static_rxtime=_ABSENT), **BASE)
        f = event["payload"]["features"]
        assert f["ais_transceiver_class"] == "B"
        assert static_keys(f) == set()

    def test_a_report_dated_by_timestamp_with_no_receipt_time(self):
        """The absent case on another clock channel: a type 1 drops all three,
        a message 19 keeps its own two."""
        type_1 = translate_message(merged(rxtime=_ABSENT, timestamp=1785499200, static_rxtime=_ABSENT), **BASE)
        assert static_keys(type_1["payload"]["features"]) == set()
        type_19 = translate_message(merged(type=19, rxtime=_ABSENT, timestamp=1785499200, static_rxtime=_ABSENT),
                                    **BASE)
        assert static_keys(type_19["payload"]["features"]) == {"ais_shipname", "ais_shiptype_code"}

    def test_the_report_itself_still_rides(self):
        event = translate_message(merged(static_rxtime=_ABSENT), **BASE)
        assert event["payload"]["geo"]["lat"] == 33.7405
        assert event["payload"]["features"]["ais_mmsi"] == 366123456


class TestShipTypeBound:
    """The ship type field is eight bits (refutation N12)."""

    @pytest.mark.parametrize("code", [1, 70, 255])
    def test_a_code_the_field_can_encode_rides(self, code):
        assert features(shiptype=code)["ais_shiptype_code"] == code

    @pytest.mark.parametrize("bad", [0, 256, 1000, -5, True, 70.0])
    def test_a_code_the_field_cannot_encode_is_dropped(self, bad):
        assert "ais_shiptype_code" not in features(shiptype=bad)

    def test_the_bound_holds_with_no_receipt_time_too(self):
        """On a message 19, whose ship type is its own and rides with no
        receipt time."""
        assert "ais_shiptype_code" not in features(type=19, shiptype=256, static_rxtime=_ABSENT)
        assert features(type=19, shiptype=255, static_rxtime=_ABSENT)["ais_shiptype_code"] == 255


class TestEveryPathAndSchema:
    def test_a_positioned_merged_event_validates_on_its_1_1_0_stamp(self):
        event = translate_message(merged(), **BASE)
        assert event["zmeta_version"] == "1.1.0"
        errors = sorted(VALIDATOR_1_1_0.iter_errors(event), key=lambda e: list(e.path))
        assert not errors, f"schema-invalid: {errors[0].message}"

    def test_a_positionless_merged_event_stays_on_1_0_and_validates(self):
        """The adopted keys need no 1.1.0 vocabulary (R3-c)."""
        event = translate_message(merged(lat=91.0, lon=181.0), **BASE)
        assert event["zmeta_version"] == "1.0"
        assert event["payload"]["features"]["ais_imo"] == 1234560
        assert "protocol" not in event["payload"]["features"]
        errors = sorted(VALIDATOR_1_0.iter_errors(event), key=lambda e: list(e.path))
        assert not errors, f"schema-invalid: {errors[0].message}"

    @pytest.mark.parametrize("profile", ["H", "M"])
    @pytest.mark.parametrize("over", [{}, {"lat": 91.0, "lon": 181.0}])
    def test_a_merged_event_passes_the_reference_validation(self, profile, over):
        event = translate_message(merged(**over), **BASE)
        assert "ais_static_rx_ts" in event["payload"]["features"]
        assert reference_violations(event, profile) == []

    def test_the_reference_validation_would_refuse_a_key_it_reserves(self):
        """The control of the test above: the same event carrying a key the
        policy reserves for identity is refused."""
        event = translate_message(merged(), **BASE)
        event["payload"]["features"]["Entity_Class"] = event["payload"]["features"].pop("ais_imo")
        assert reference_violations(event, "H") == [("fail", "OBSERVATION_HAS_IDENTITY")]

    @pytest.mark.parametrize("mtype", [1, 2, 3, 18, 19, 27])
    def test_every_position_report_type_carries_a_merge(self, mtype):
        f = features(type=mtype)
        assert f["ais_imo"] == 1234560
        assert f["ais_static_rx_ts"] == "2026-07-31T11:45:00.000Z"

    def test_a_typeless_record_carries_a_merge(self):
        f = features(type=_ABSENT, transceiver_class="B")
        assert f["ais_transceiver_class"] == "B"
        assert f["ais_draught_m"] == 7.4
        assert f["ais_static_rx_ts"] == "2026-07-31T11:45:00.000Z"

    @pytest.mark.parametrize("mtype", [5, 24])
    def test_a_static_message_on_its_own_still_produces_nothing(self, mtype):
        assert translate_message(merged(type=mtype), **BASE) is None

    def test_the_merged_claims_never_reach_a_state_event(self):
        """Contract 7.7: the projected track carries no features."""
        from adapters.projector.track.track_projector import TrackProjector

        projector = TrackProjector(platform_id="ais-node-01", confidence=0.9)
        fusion, state = projector.observe(translate_message(merged(), **BASE))
        assert "features" not in state["payload"]
        assert "ais_imo" not in json.dumps(state)
        assert "ais_static_rx_ts" not in json.dumps(state)
