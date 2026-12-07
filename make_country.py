#!/usr/bin/env python3
"""Merge a country config and a measures table into one country file for DashFlexDemand.

    python3 make_country.py country.config.json measures.csv -o country.json

The config supplies the country metadata, the periods of analysis and the reference
costs. The CSV supplies one row per measure per period. Any row that leaves the
levelised cost columns blank is calculated by the tool from the physical and cost
inputs in that row.
"""
import argparse, csv, json, sys

REQUIRED = ["poa", "measure", "sector", "resource_type"]
NUMERIC = ["capex", "opex", "life", "drmax", "cf", "units", "uptake", "facil",
           "lcodf_low", "lcodf_medium", "lcodf_high", "lcodt_low", "lcodt_medium", "lcodt_high",
           "capacity_low_mw", "capacity_medium_mw", "capacity_high_mw",
           "energy_low_gwh", "energy_medium_gwh", "energy_high_gwh"]
TEXT = ["id", "subsector", "end_use", "unit", "subtype"]


def clean(v):
    if v is None:
        return None
    v = v.strip()
    if v == "" or v.lower() in ("na", "n/a", "none", "-"):
        return None
    return v


def as_number(v):
    v = clean(v)
    if v is None:
        return None
    try:
        return float(v.replace(",", "").replace("$", ""))
    except ValueError:
        return None


def triple(row, stem):
    vals = [as_number(row.get(f"{stem}_low")), as_number(row.get(f"{stem}_medium")), as_number(row.get(f"{stem}_high"))]
    if all(v is None for v in vals):
        return None
    med = vals[1]
    return [vals[0] if vals[0] is not None else med,
            med,
            vals[2] if vals[2] is not None else med]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("config")
    ap.add_argument("measures")
    ap.add_argument("-o", "--out", required=True)
    args = ap.parse_args()

    cfg = json.load(open(args.config))
    periods = [p["hours"] for p in cfg.get("periods", [])]
    if not periods:
        sys.exit("config has no periods array")

    records, problems = [], []
    with open(args.measures, newline="", encoding="utf-8-sig") as fh:
        for n, row in enumerate(csv.DictReader(fh), start=2):
            if not clean(row.get("measure")):
                continue
            miss = [k for k in REQUIRED if not clean(row.get(k))]
            if miss:
                problems.append(f"line {n}: missing {', '.join(miss)}")
                continue
            poa = as_number(row.get("poa"))
            if poa is None or int(poa) not in periods:
                problems.append(f"line {n}: poa {row.get('poa')!r} is not one of {periods}")
                continue
            rec = {"poa": int(poa)}
            for k in TEXT:
                v = clean(row.get(k))
                if v:
                    rec[k] = v
            rec["measure"] = clean(row["measure"])
            rec["sector"] = clean(row["sector"])
            rec["resource_type"] = clean(row["resource_type"])
            for k in NUMERIC:
                v = as_number(row.get(k))
                if v is not None:
                    rec[k] = v
            for stem, key in (("lcodf", "lcodf"), ("lcodt", "lcodt"),
                              ("capacity", "cap"), ("energy", "energy")):
                t = triple(row, stem)
                if t:
                    rec[key] = t
            has_published = "lcodt" in rec or "lcodf" in rec
            rec["basis"] = "published" if has_published else "calculated"
            if not has_published and (rec.get("capex") is None or rec.get("drmax") is None
                                      or rec.get("cf") is None or rec.get("units") is None):
                problems.append(f"line {n}: no published costs and not enough inputs to calculate "
                                f"(needs capex, drmax, cf, units)")
                continue
            records.append(rec)

    if problems:
        print("Rejected rows:", file=sys.stderr)
        for p in problems:
            print("  " + p, file=sys.stderr)
    if not records:
        sys.exit("no usable rows")

    cfg["records"] = records
    cfg.setdefault("schema", "dashflexdemand-country/1")
    json.dump(cfg, open(args.out, "w"), separators=(",", ":"), ensure_ascii=False)
    # coverage check: every period should have at least one measure
    have = {r["poa"] for r in records}
    missing = [p for p in periods if p not in have]
    print(f"wrote {args.out}: {len(records)} records across {len(have)} periods")
    if missing:
        print(f"  note: no measures for period(s) {missing}")


if __name__ == "__main__":
    main()
