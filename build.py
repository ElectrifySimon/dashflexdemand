#!/usr/bin/env python3
"""Build DashFlexDemand into one self-contained HTML file.

Inlines the font files, Apache ECharts and the country data, so the output
opens from disk with no server, no network and no sibling folder.
"""
import base64, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent
src = json.loads((ROOT / "src" / "dashflexdemand.json").read_text())
src["meta"].setdefault("symbol", {"AUD": "$", "USD": "$", "EUR": "\u20ac", "GBP": "\u00a3"}.get(
    str(src["meta"].get("currency", "")).upper(), "$"))

js = "window.DFD = " + json.dumps(src, ensure_ascii=False, separators=(",", ":")) + ";\n"
(ROOT / "src" / "data.js").write_text(js)

tpl = (ROOT / "index.tpl.html").read_text()

# 1. fonts as data URIs
for f in (ROOT / "vendor" / "fonts").glob("*.woff2"):
    b64 = base64.b64encode(f.read_bytes()).decode()
    tpl = tpl.replace(f"url(vendor/fonts/{f.name})", f"url(data:font/woff2;base64,{b64})")

# 2. echarts inline
ech = (ROOT / "vendor" / "echarts.min.js").read_text()
tpl = tpl.replace('<script src="vendor/echarts.min.js"></script>',
                  "<script>/* Apache ECharts 6, Apache-2.0 */\n" + ech + "\n</script>")

# 3. data inline
tpl = tpl.replace('<script src="src/data.js"></script>',
                  "<script>" + js + "</script>")

out = ROOT / "build" / "index.html"
out.parent.mkdir(exist_ok=True)
out.write_text(tpl)
print(f"wrote {out.relative_to(ROOT)}: {len(tpl)/1e6:.2f} MB, {len(src['records'])} records")
