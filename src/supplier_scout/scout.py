"""Query Open Supply Hub's facilities API and keep facilities near Chicago."""

from __future__ import annotations

import json
import math
import os
import urllib.parse
import urllib.request
from dataclasses import dataclass
from typing import Any

API = "https://opensupplyhub.org/api/facilities/"
LOOP = (41.8781, -87.6298)  # Chicago Loop, latitude and longitude

# Type values that appear in Open Supply Hub's public API examples. A facility counts as
# final assembly or as components and materials only when its own type fields say so;
# add values with --assembly-type or --component-type; everything else is "not stated".
ASSEMBLY = {"final product assembly", "assembly"}
COMPONENTS = {"textile or material production", "printing, product dyeing and laundering"}
COMPONENT_WORDS = ("component", "parts")


@dataclass(frozen=True)
class Facility:
    os_id: str
    name: str
    address: str
    lat: float
    lon: float
    types: tuple[str, ...] = ()

    @property
    def km_from_loop(self) -> float:
        return haversine_km(self.lat, self.lon, *LOOP)


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = math.radians(lat2 - lat1), math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def parse(page: dict[str, Any]) -> list[Facility]:
    """Facilities from one page of the API's GeoJSON response."""
    out = []
    for feature in page.get("features", []):
        geometry = feature.get("geometry") or {}
        coords = geometry.get("coordinates") or []
        if len(coords) != 2:
            continue
        props = feature.get("properties") or {}
        types: list[str] = []
        for key in ("facility_type", "processing_type"):
            value = props.get(key) or []
            items = value.split("|") if isinstance(value, str) else list(value)
            types += [str(t).strip() for t in items if str(t).strip()]
        out.append(
            Facility(
                os_id=str(feature.get("id", props.get("os_id", ""))),
                name=str(props.get("name", "")),
                address=str(props.get("address", "")),
                lon=float(coords[0]),
                lat=float(coords[1]),
                types=tuple(types),
            )
        )
    return out


def stages(
    f: Facility, assembly: set[str] | None = None, components: set[str] | None = None
) -> dict[str, list[str]]:
    """Which of the facility's own type values put it in final assembly or components."""
    a = ASSEMBLY | {t.lower() for t in (assembly or set())}
    c = COMPONENTS | {t.lower() for t in (components or set())}
    out: dict[str, list[str]] = {"final assembly": [], "components and materials": []}
    for t in f.types:
        low = t.lower()
        if low in a:
            out["final assembly"].append(t)
        elif low in c or any(w in low for w in COMPONENT_WORDS):
            out["components and materials"].append(t)
    return out


def near_chicago(facilities: list[Facility], radius_km: float) -> list[Facility]:
    return sorted(
        (f for f in facilities if f.km_from_loop <= radius_km), key=lambda f: f.km_from_loop
    )


def fetch(query: str, sector: str | None, pages: int) -> list[Facility]:
    """US facilities matching a name query, from the live API. Needs OSH_API_TOKEN."""
    token = os.environ.get("OSH_API_TOKEN")
    if not token:
        raise SystemExit("set OSH_API_TOKEN to your Open Supply Hub API token")
    params: dict[str, str] = {"countries": "US", "q": query}
    if sector:
        params["sector"] = sector
    url: str | None = API + "?" + urllib.parse.urlencode(params)
    out: list[Facility] = []
    for _ in range(pages):
        if not url:
            break
        req = urllib.request.Request(url, headers={"Authorization": f"Token {token}"})
        with urllib.request.urlopen(req, timeout=60) as response:
            page: dict[str, Any] = json.load(response)
        out.extend(parse(page))
        url = page.get("next")
    return out
