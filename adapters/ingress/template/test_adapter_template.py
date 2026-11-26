"""Colocated tests for the teaching template's mapping-pack loader.

``load_mapping_pack`` once built ``mapping-packs/<schema_id>.yaml``, a path
that never exists: the colon-separated ``schema_id`` is an identifier that
never appears on the filesystem (adapters/mapping-packs/README.md), so the
loader returned ``None`` for every shipped pack. It now finds the pack whose
``pack.json`` declares the ``schema_id`` and loads that pack's
``mapping.yaml``.
"""

import json
from pathlib import Path

import pytest

from adapters.ingress.template import adapter_template
from adapters.ingress.template.adapter_template import load_mapping_pack

PACKS = Path(__file__).resolve().parents[2] / "mapping-packs"
SHIPPED = sorted(PACKS.glob("*/pack.json"))


def test_there_are_shipped_packs_to_resolve():
    assert len(SHIPPED) >= 3


@pytest.mark.parametrize("manifest", SHIPPED, ids=lambda p: p.parent.name)
def test_every_shipped_pack_resolves_by_its_schema_id(manifest):
    schema_id = json.loads(manifest.read_text(encoding="utf-8"))["schema_id"]
    mapping = load_mapping_pack(schema_id)
    assert isinstance(mapping, dict), schema_id
    assert mapping["schema_id"] == schema_id


def test_an_undeclared_schema_id_resolves_to_none():
    assert load_mapping_pack("vendor:no_such_pack:v1") is None


def _pack(root, directory, schema_id, slug, mapping=True):
    pack_dir = root / directory
    pack_dir.mkdir()
    (pack_dir / "pack.json").write_text(
        json.dumps({"schema_id": schema_id, "pack_slug": slug}), encoding="utf-8"
    )
    if mapping:
        (pack_dir / "mapping.yaml").write_text(f"schema_id: {schema_id}\n", encoding="utf-8")


def test_a_pack_whose_slug_is_not_its_directory_resolves_to_none(tmp_path, monkeypatch):
    _pack(tmp_path, "acme-rf", "vendor:acme_rf:v1", "acme-rf-other")
    monkeypatch.setattr(adapter_template, "MAPPING_PACKS_DIR", tmp_path)
    assert load_mapping_pack("vendor:acme_rf:v1") is None


def test_a_pack_without_mapping_yaml_resolves_to_none(tmp_path, monkeypatch):
    _pack(tmp_path, "acme-rf", "vendor:acme_rf:v1", "acme-rf", mapping=False)
    monkeypatch.setattr(adapter_template, "MAPPING_PACKS_DIR", tmp_path)
    assert load_mapping_pack("vendor:acme_rf:v1") is None


def test_a_well_formed_pack_in_the_same_tree_resolves(tmp_path, monkeypatch):
    # The positive companion of the two refusals above: a loader that
    # returned None for everything would pass both of them.
    _pack(tmp_path, "acme-rf", "vendor:acme_rf:v1", "acme-rf")
    monkeypatch.setattr(adapter_template, "MAPPING_PACKS_DIR", tmp_path)
    assert load_mapping_pack("vendor:acme_rf:v1") == {"schema_id": "vendor:acme_rf:v1"}
