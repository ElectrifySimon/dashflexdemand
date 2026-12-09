# Runbook

Operating manual for DashFlexDemand. Everything below is a command that has been run, in the order it was run.

## 1. Facts

| Item | Value |
|---|---|
| Local source | `~/projects/dashflexdemand` |
| Repo | `github.com/ElectrifySimon/dashflexdemand`, branch `main` |
| Live URL | `https://electrifysimon.github.io/dashflexdemand/` |
| Passphrase | `flex` (set in `publish.sh`, checked in the browser) |
| Page generator | GitHub Pages, branch `main`, path `/` |
| Source of data | CSIRO FlexCost, collection `csiro:79261`, workbook 2 December 2026 |
| Node tools | `npx staticrypt@3.5.4` (fetched on demand, nothing installed) |

The repo carries two copies of the page. `build/index.html` is the readable build and is gitignored. `index.html` at the root is the encrypted copy Pages serves. Never commit the plaintext build.

## 2. Publish, the normal path

```
cd ~/projects/dashflexdemand
./publish.sh
git add -A && git commit -m "<what changed>"
git push origin main
```

`publish.sh` does four things: runs `build.py`, copies the build to `gated/`, encrypts it with Staticrypt using `gate-template.html`, then copies the encrypted file to the repo root as `index.html`.

Pages takes 40 to 90 seconds to serve the new build. Check with:

```
curl -s -o /dev/null -w "%{http_code}\n" https://electrifysimon.github.io/dashflexdemand/
```

## 3. Change the passphrase

Edit the `--password` line in `publish.sh`, run `./publish.sh`, commit, push. The gate is client side, so anyone who reads the source can decrypt the page. It keeps casual readers out, not a determined one. Do not put anything confidential in the page.

## 4. Update a number

The page never holds figures in the markup. All of it comes from `src/dashflexdemand.json`.

```
# edit src/dashflexdemand.json, then
python3 selftest.py     # 12 checks against the CSIRO report
./publish.sh
```

If `selftest.py` fails, the data edit is wrong, not the page. Fix the data before publishing.

## 5. Add or switch country

```
cp countries/template.config.json belgium.config.json   # fill metadata, periods, reference costs
cp starter-measures.csv belgium-measures.csv            # 32 rows per period, costs or physical inputs
python3 make_country.py belgium.config.json belgium-measures.csv -o src/dashflexdemand.json
python3 build.py
```

Rows with no levelised cost are calculated in the browser from capex, life, demand reduction, coincidence factor, units, uptake and facilitation. The page marks those rows `calculated`.

The currency symbol comes from `meta.currency`: AUD and USD become `$`, EUR becomes the euro sign, GBP becomes the pound sign. Any other code needs `meta.symbol`.

## 6. Verify a release

Four checks, two minutes.

1. `curl` returns 200 and roughly 2.8 MB.
2. Open the live URL, type `flex`, and confirm the gate gives way to the dashboard.
3. In the console: `document.querySelectorAll('#views canvas').length` returns 3 on Overview. Zero means charts did not mount.
4. Fonts: `.kpi .n` computes to Instrument Sans. Arial means the button font rule was lost.

## 7. Failure modes, already met

**Charts blank, DOM correct.** Panels were mounting inside `requestAnimationFrame`. A background tab throttles it and the callbacks never run. Mount with `setTimeout` instead.

**KPI numbers look wrong.** KPI cards and tabs are `<button>` elements. Buttons do not inherit `font-family`, so they fall back to Arial. The stylesheet must set `button,input,select,textarea{font:inherit}`.

**A country file hangs the page.** A file with no capacity or energy columns drives the tick generator with a non-finite maximum and loops. Guard every tick loop against `Infinity` and `NaN`, and compute missing fields on load.

**Chart looks empty in a screenshot.** CDP `clip` captures are unreliable here. Capture the viewport, or use full page with `captureBeyondViewport`, and confirm with a second read before believing it.

**Chart empties on resize.** Do not rebuild the view on resize. Call `chart.resize()` on the stored instances, debounced.

**Grid leaves a dead column.** Card spans must be explicit, `span 6` or `span 12`. `auto-fit` invents an empty track.

**Plaintext leaks.** If `git status` shows `build/` staged, unstage it. `.gitignore` covers `build/` and `gated/`.

## 8. Rollback

```
cd ~/projects/dashflexdemand
git log --oneline -10
git revert <sha> && git push origin main
```

For a bad data file only, restore `src/dashflexdemand.json` from the previous commit, rerun `selftest.py`, then `./publish.sh`.

## 9. Files that matter

| File | Role |
|---|---|
| `index.tpl.html` | The page. All markup, CSS and chart code. Edit here. |
| `build.py` | Inlines fonts, ECharts and the country file into one HTML. |
| `src/dashflexdemand.json` | The data the page renders. |
| `publish.sh` | Build, encrypt, place at repo root. |
| `gate-template.html` | The passcode page. Palette and copy live here; `vendor/fonts/` must stay beside it, the gate loads from that path. |
| `countries/` | Templates and the worked Australia file. |
| `selftest.py` | 12 regression checks against the report. |
| `DESIGN.md`, `DEVLOG.md` | Why the shell looks as it does, and what broke on the way. |

## 10. Delivery to Simon

```
cd ~/projects/dashflexdemand
source ~/.hermes/skills/devops/host-network/scripts/load.sh
scp build/index.html root@"$HOST_NET_HOST_LAN":/tmp/dfd.html
ssh root@"$HOST_NET_HOST_LAN" "pct push 104 /tmp/dfd.html /home/simon/drop/out/DashFlexDemand_2026-12-07/index.html"
```

Then chown to `simon:simon`, chmod `0644`, and compare `md5sum` on both sides. A drop file that does not match the build is a silent, common failure.
