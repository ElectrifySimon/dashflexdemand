# Design

Shell inherited from DashDist. Structure, tokens and motion are not invented here.

## Tokens

Graphite and mint. Dark: background #07090a, surface #0e1113, line #1d2327, ink #f3f7f5, muted #8b969b, accent #7bf7c8. Light: background #f5f5f1, surface #ffffff, accent #0b5c46. Every surface, hairline and ink reads from a token, so the theme switch repaints everything including canvases, which are rebuilt on toggle.

## Type

Bricolage Grotesque for the h1 only. Instrument Sans for everything else, Figtree as fallback. Numerals tabular. Card headings 13.5px at 600 with a 3px accent rule; subtitles 12px muted.

## Layout

Max width 1440. Twelve column grid, cards span 6 or 12, thirds for the sector multiples. Symbols at least 44px. One idea per card, and the card heading states the finding, not the chart type.

## Charts

Apache ECharts 6, canvas renderer, transparent background, one shared base option for tooltip, grid and axis styling. Log axes carry a "log scale" note in the axis name. Benchmark lines are dashed for the average and dotted for the cap. Sector colour is the only categorical encoding, held constant across every panel.

## Motion

Cards rise 8px over 320ms, KPI cards stagger 30ms, theme switch is a 220ms colour transition. All disabled under prefers-reduced-motion.

## Copy

No em dashes. Card headings are claims with an actor. Units sit in the subtitle, not in the heading. No build talk, no per-card source lines; one citation block at the foot.
