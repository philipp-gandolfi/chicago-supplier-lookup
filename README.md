# chicago-supplier-lookup

[![tests](https://github.com/philipp-gandolfi/chicago-supplier-lookup/actions/workflows/tests.yml/badge.svg)](https://github.com/philipp-gandolfi/chicago-supplier-lookup/actions/workflows/tests.yml)

**A component made in one place and finished in another needs suppliers you can find. chicago-supplier-lookup queries Open Supply Hub's open facility data for US facilities, keeps those within a radius of the Chicago Loop and lists components and materials apart from final assembly.**

Independent open-source project. Not affiliated with or endorsed by Open Supply Hub. Facility data belongs to its contributors; check Open Supply Hub's terms before reuse.

Status: `alpha` · Apache 2.0 · Python 3.11–3.13 · standard library at runtime

## Try it in two minutes

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/philipp-gandolfi/chicago-supplier-lookup?quickstart=1)

**No install:** open a codespace, wait until the terminal is ready (about two minutes), then run `supplier-scout demo`. A codespace runs on the free monthly hours of your own GitHub account.

With pip:

```sh
git clone https://github.com/philipp-gandolfi/chicago-supplier-lookup
cd chicago-supplier-lookup
python3 -m venv .venv && . .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -e .
supplier-scout demo
```

## What you will see

```text
SYNTHETIC data: an invented API page in Open Supply Hub's response shape.
Components and materials (2)
     3.3 km  SYN-US-0001    SYNTHETIC Westside Machining    Component Manufacturing
    14.4 km  SYN-US-0003    SYNTHETIC Midway Works          Textile or Material Production
Final assembly (2)
    14.4 km  SYN-US-0003    SYNTHETIC Midway Works          Final Product Assembly
    41.3 km  SYN-US-0002    SYNTHETIC Northwest Assembly    Final Product Assembly
Stage not stated (1)
    25.5 km  SYN-US-0004    SYNTHETIC O'Hare Logistics      Warehousing / Distribution
4 facilities within the radius. A facility can appear in both groups; the stage comes only from its own type fields. Review each one before contact.
```

## The problem

A manufacturer looking for a nearby finisher, caster or machining partner usually starts with personal contacts. Open facility data can widen the search, but the API answers by name and country, not by distance from the plant.

## What it does

- `supplier-scout search "machining" --radius-km 80` calls `GET /api/facilities/` with `countries=US` and your query (and an optional `--sector`), follows the `next` links for a few pages, keeps facilities within the radius of the Chicago Loop (great-circle distance) and lists them nearest first with their OS ID. It needs your own API token in `OSH_API_TOKEN`.
- Each facility near Chicago is sorted into **components and materials** or **final assembly** from its own `facility_type` and `processing_type` fields. The defaults are type values that appear in Open Supply Hub's public API examples ("Final Product Assembly", "Assembly", "Textile or Material Production", "Printing, Product Dyeing and Laundering") plus any type that names components or parts; add your own with `--assembly-type` and `--component-type`. A facility that states both appears in both groups; one that states neither is listed as "stage not stated", never guessed.
- `supplier-scout demo` runs the same filter and split on a synthetic page in the API's response shape.

The list is a starting point for calls, not a qualification: capabilities, certifications and capacity have to be checked with each supplier.

## Run the checks

```sh
pip install -e ".[test]" ruff==0.16.9 mypy==2.4.1
ruff check . && ruff format --check .
mypy
pytest -q
```

## Status: alpha

The live query did not run: the facilities API needs an account token, and this repository has none, so there is no saved response either. The parser follows the response shape in Open Supply Hub's public API examples. Many facilities state no type at all, so the split covers only those that do. The name query has limited fuzzy matching; Open Supply Hub documents a separate endpoint for geographic and fuzzy search. Demo data is invented and marked SYNTHETIC.

## How this was built

Requirements, decision rules and acceptance criteria by Philipp Gandolfi. Implemented with AI coding assistants (Claude, ChatGPT); the model that builds a change never reviews it. Acceptance is based on the tests in this repository.

The review fields this project reports (problem, change, what to check, cost, comparison, review date) follow [progress-test](https://github.com/philipp-gandolfi/progress-test).

## Releases and security

Every release carries the wheel, the source archive, an SBOM and signed build provenance. Verify a download with `gh attestation verify <file> --repo philipp-gandolfi/chicago-supplier-lookup`. Report a security problem privately, see [SECURITY.md](SECURITY.md).

## License

Apache 2.0, see [LICENSE](LICENSE).
