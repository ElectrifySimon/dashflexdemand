# DashFlexDemand

A country-level dashboard for demand-side energy resources, holding the levelised cost of each technology and of the facilitation it needs. Each measure carries the capacity and energy it can deliver across four periods of system constraint, and Australia 2026 ships as the worked example, with the country file as the only input. Australia 2026 ships as the worked example, and the country file is the only input, so the same shell carries another country when its measures table exists.

Summary of what the repository holds.

| Field | Value |
|---|---|
| What it is | Country-level dashboard of demand-side energy cost curves |
| Worked example | Australia 2026, 128 records across four constraint periods |
| Source data | CSIRO FlexCost tables, 2 December 2026, collection csiro:79261 |
| Output | One self-contained HTML file with fonts, ECharts and data inlined |
| Build | `python3 build.py` |
| Adding a country | `make_country.py` merges a config and a measures table into a country file |
| Server | None; no network request at runtime |

## Files

| File | What it is |
|---|---|
| `index.html` | The dashboard, fonts and ECharts inlined. Open it anywhere. |
| `preview.png` | The overview as shipped. |
| `src/dashflexdemand.json` | The country file: metadata, periods, benchmarks, 128 records. |
| `index.tpl.html` | Source template. Edit this, then rebuild. |
| `build.py` | Inlines fonts, ECharts and the country file into the single HTML. |
| `starter-measures.csv` | The 32 CSIRO measure categories across four periods, costs blank, for a new country. |
| `countries/` | Blank config and a worked template for a new country. |
| `make_country.py` | Merges a country config and a measures CSV into a country file. |
| `dashflexdemand-data.csv` | The same 128 records flattened. |
| `csiro-flexcost-tables_2026-12-02.xlsx` | CSIRO's workbook, for tracing every number. |

## Local build

```
python3 build.py            # writes build/index.html
```

## Adding a country

1. Copy `countries/template.config.json`, fill the metadata, the periods, the reference costs.
2. Fill a measures table, starting from `starter-measures.csv` if the measure list suits.
3. `python3 make_country.py my.config.json my-measures.csv -o src/dashflexdemand.json`
4. `python3 build.py`

Rows carry either published levelised costs or physical inputs (capex, life, demand reduction, coincidence factor, units, uptake, facilitation). Rows without published costs are calculated in the page.

## Method

```
CRF      = r(1+r)^n / ((1+r)^n - 1)
ACE      = drmax (kW) x hours in period x coincidence factor
LCODT    = (capex x CRF + opex) / ACE
LCODF    = annual facilitation cost / ACE
Capacity = drmax x units x uptake / 1000      MW
Energy   = ACE x units x uptake / 1e6         GWh per year
```

## Verification

`selftest.py` asserts the Australian headline figures against the report: 14,779 MW total, 14,212 MW below the price cap, 8,216 MW below average supply, 8,501 GWh below $0.30 per kWh. Twelve checks, all passing.

## Data sources

CSIRO Data Access Portal, FlexCost project data, collection csiro:79261, `FlexCost2026FinalTables_20261202.xlsx`, 2 December 2026.

Aryai V, Dunstan C, Poruschi L, Sethuvenkatraman S, Graham P, Lawry K, Clarke T, Whitelaw C, Goldsworthy M, Mediwaththe C (2026). FlexCost: Estimating costs and potential of Australia's demand-side resources. First edition. CSIRO, Australia.

## Licence

The code in this repository is MIT licensed; see LICENSE. Third-party data republished here remains subject to the terms of its original publisher, and those terms, not the MIT licence, govern its reuse.
