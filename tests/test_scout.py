import json
from pathlib import Path

import pytest

from supplier_scout.cli import main
from supplier_scout.scout import haversine_km, near_chicago, parse, stages

PAGE = json.loads(
    (Path(__file__).parents[1] / "src/supplier_scout/examples/model_page.json").read_text()
)


def test_parse_skips_features_without_a_point() -> None:
    assert [f.os_id for f in parse(PAGE)] == [f"SYN-US-000{i}" for i in range(1, 6)]


def test_radius_filter_and_order() -> None:
    near = near_chicago(parse(PAGE), 80)
    assert [f.os_id for f in near] == ["SYN-US-0001", "SYN-US-0003", "SYN-US-0004", "SYN-US-0002"]


def test_stages_come_only_from_the_facility_type_fields() -> None:
    by_id = {f.os_id: stages(f) for f in parse(PAGE)}
    assert by_id["SYN-US-0001"] == {
        "final assembly": [],
        "components and materials": ["Component Manufacturing"],
    }
    assert by_id["SYN-US-0002"]["final assembly"] == ["Final Product Assembly"]
    both = by_id["SYN-US-0003"]
    assert both["final assembly"] and both["components and materials"]
    assert by_id["SYN-US-0004"] == {"final assembly": [], "components and materials": []}


def test_extra_type_values_can_be_added() -> None:
    f = [x for x in parse(PAGE) if x.os_id == "SYN-US-0004"][0]
    assert stages(f, components={"Warehousing / Distribution"})["components and materials"]


def test_haversine_known_distance() -> None:
    # Chicago Loop to Houston downtown is roughly 1,500 km.
    assert haversine_km(41.8781, -87.6298, 29.7604, -95.3698) == pytest.approx(1515, rel=0.02)


def test_search_needs_a_token(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("OSH_API_TOKEN", raising=False)
    with pytest.raises(SystemExit):
        main(["search", "castings"])


def test_demo(capsys) -> None:  # type: ignore[no-untyped-def]
    assert main(["demo"]) == 0
    out = capsys.readouterr().out
    assert "Components and materials (2)" in out and "Final assembly (2)" in out
    assert "Stage not stated (1)" in out and "4 facilities within the radius" in out
