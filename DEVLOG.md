# Dev log

## 2026-12-07

Built on the DashDist shell after a first pass that hand-rolled SVG and was rejected on quality.

Shipped: masthead, KPI strip with sparklines, toolbar (period, metric, sector, CSV), six tabs, sixteen ECharts panels, two tables, calculator with a marked point on the curve, theme toggle, contour background.

Fixes paid for:
- Custom series renderItem must read `api.value(i)`; `params.data` is undefined for array data. Store extra fields in the value tuple or look them up by `dataIndex`.
- Charts must not mount inside `requestAnimationFrame`. A background tab throttles rAF and every panel stays blank while the DOM looks correct. `setTimeout` is reliable.
- Tab click handlers need wiring; a `setTab` function with no listener silently renders the same view on every tab.
- Card grid is explicit (`span 6` / `span 12`), not `auto-fit`: auto-fit leaves an empty track and produces narrow, unreadable panels.
- Element screenshots via CDP `clip` are unreliable in this harness; verify on full-page captures with known card offsets.
- A country file with no capacity or energy arrays hangs the page in the tick generator. Guard tick loops against non-finite maxima, and compute missing fields on load.

Open: in-page country loader removed until the hang is fully traced; country swap is a build step for now.
