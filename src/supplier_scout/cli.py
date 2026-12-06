"""Command line: supplier-scout demo | search QUERY."""

from __future__ import annotations

import argparse
import json
from importlib import resources

from supplier_scout import __version__
from supplier_scout.scout import Facility, fetch, near_chicago, parse, stages


def show(found: list[Facility], assembly: set[str], components: set[str]) -> str:
    groups: dict[str, list[tuple[Facility, list[str]]]] = {
        "components and materials": [],
        "final assembly": [],
        "stage not stated": [],
    }
    for f in found:
        s = stages(f, assembly, components)
        hit = False
        for name, why in s.items():
            if why:
                groups[name].append((f, why))
                hit = True
        if not hit:
            groups["stage not stated"].append((f, list(f.types)))
    rows = []
    for name, items in groups.items():
        rows.append(f"{name.capitalize()} ({len(items)})")
        for f, why in items:
            reason = ", ".join(why) if why else "no type given"
            rows.append(f"  {f.km_from_loop:>6.1f} km  {f.os_id:<15}{f.name[:30]:<32}{reason}")
    rows.append(
        f"{len(found)} facilities within the radius. A facility can appear in both groups; "
        "the stage comes only from its own type fields. Review each one before contact."
    )
    return "\n".join(rows)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="supplier-scout")
    parser.add_argument("--version", action="version", version=f"supplier-scout {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)
    d = sub.add_parser("demo", help="filter a bundled MODEL API page")
    d.add_argument("--radius-km", type=float, default=80)
    for p in (d,):
        p.add_argument("--assembly-type", action="append", default=[])
        p.add_argument("--component-type", action="append", default=[])
    s = sub.add_parser("search", help="query the live API (needs OSH_API_TOKEN)")
    s.add_argument("query")
    s.add_argument("--sector")
    s.add_argument("--radius-km", type=float, default=80)
    s.add_argument("--pages", type=int, default=5)
    s.add_argument("--assembly-type", action="append", default=[])
    s.add_argument("--component-type", action="append", default=[])
    args = parser.parse_args(argv)
    if args.command == "search":
        found = near_chicago(fetch(args.query, args.sector, args.pages), args.radius_km)
        print(show(found, set(args.assembly_type), set(args.component_type)))
        return 0
    text = resources.files("supplier_scout").joinpath("examples/model_page.json").read_text()
    print("SYNTHETIC data: an invented API page in Open Supply Hub's response shape.")
    found = near_chicago(parse(json.loads(text)), args.radius_km)
    print(show(found, set(args.assembly_type), set(args.component_type)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
