# Sunday 29 November 2026 — The World in One Day (Masthead Bottom)

[![make.fun bounty](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/akbare12/news-29-b37/rank.svg)](https://make.fun/bounty/news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/akbare12/news-29-b37/reward.svg)](https://make.fun/bounty/news-image-20261129)

One image summing up the world's news of Sunday 29 November 2026 — 43 stories
across 12 regions, 13 of them drawn as picture cards. The masthead sits at the
bottom as a closing title, under a wide Spain election hero on top.

## What the image shows

- **Hero (top):** Spain's right wins 186 of 350 seats and Sánchez concedes —
  seat semicircle, stacked seat bar (PP 132 + UPN 2 · Vox 52 · Others 48 ·
  PSOE 116), turnout over 79%, highest since 1982.
- **Map (top right):** where it happened — 13 numbered pins, one per drawn card:
  1 Madrid · 2 Hormuz · 3 Kyiv · 4 Inner Mongolia · 5 Bern · 6 Jerusalem ·
  7 Kohlu · 8 West Kordofan · 9 Crete · 10 Shariatpur · 11 Bologna ·
  12 Quito · 13 Cape Canaveral.
- **Regions (12, total 43):** Europe 11 · Middle East 9 · Eastern Europe 5 ·
  South Asia 4 · Africa 4 · North America 3 · East Asia 2 · Asia-Pacific 1 ·
  Latin America 1 · Central Asia 1 · Global 1 · Oceania 1.
- **Cards 2–13:** Hormuz tankers (CLAIM), Zelensky's ceasefire offer, Shenzhou-23
  landing, Swiss arms-export vote, Gaza stabilisation force, Kohlu miners,
  Sudan drone strikes, Crete arrivals, Bangladesh lockdown, Davis Cup,
  Ecuador mayors, Cygnus XL launch — each with its own drawn mini-scene,
  badge (OFFICIAL / CONFIRMED / REPORTED / CLAIM) and named sources.
- **KPI strip:** 186 seats · 3 tankers · 1,246 drones claimed · 2,027 arrivals ·
  54.3% Swiss yes · 6,000 Ebola deaths.
- **ALSO:** 30 more briefs, each with its source; one-sided claims marked CLAIM.
- **DATE CHECK:** Sat 28 stories (Taiwan elections, Kunar blast, LA quake …)
  and the Mon 30 Duterte ICC trial are excluded — they are not Sunday's news.
- **Masthead (bottom):** "Sunday 29 November 2026" with the utility bar
  "43 STORIES · 12 REGIONS · 13 DRAWN SCENES", plus the HOW SURE legend.

## How it is built

`draw.py` (Pillow, build time only) renders `entry.png` — 1024×1024, under
1 MiB, deterministic. `main.py` is standard library only (`os` + `shutil`) and
copies `entry.png` to `$MAKEFUN_OUTPUT_DIR/entry.png`, so it runs in the
grader's stdlib-only sandbox with no network.

```sh
python3 draw.py            # render entry.png
MAKEFUN_OUTPUT_DIR=out python3 main.py   # copy it to out/entry.png
```

Render is deterministic: running `draw.py` twice writes byte-identical PNGs.

## Verification (this build)

- **Crop-check:** hero, map, all 13 cards at 2× zoom, ALSO list, DATE CHECK,
  masthead and footer read clean — every mini-scene drawn, no overlap, no
  clipped text. Fixed in this build: the Davis Cup tennis ball moved out
  from under the "ITALY 2-1 SPAIN" callout chip (it was invisible), the
  Crete sun moved clear of the card-number badge, the Shariatpur moon
  moved out from under the "2 KILLED" chip. Earlier fixes kept: tanker
  mines sit in the water, the Swiss ballot box is clear of the callout
  chip, the Jerusalem dome is fully inside its scene, the Davis Cup
  trophy is clear of the card-number badge.
- **pHash gate:** min dHash distance 21 vs submitted entries (nearest
  b32-entry.png), gate ≥ 17 — LOLOS. (vs top-1 kevin d=28, info only.)
- **Grader-sim:** `main.py` run from a different cwd against a read-only repo
  copy in a venv without Pillow — exit 0, output byte-identical to
  `entry.png` (225,628 bytes, 1024×1024, < 1 MiB, sha256
  1ac39bfcbe26b913d2670cf87014b0ccb0f478db3955e7d4dfa7e8ccc1b6b666).
  Re-render is deterministic (same size + sha256 twice).

## Sources

Interior Ministry · RTÉ · CNN · France 24 · Tasnim · Al Jazeera · CENTCOM ·
Kyiv Post · Xinhua · CMSA · RTHK · swissinfo · AFP · France 24 · CNBC ·
Arab News · Reuters · Dawn · Sudan Tribune · Kathimerini · Dhaka Tribune ·
ITF · Primicias · NASA · SpaceX — and the outlets named on each of the 30
briefs in the image. Times are UTC.

## License

MIT — see LICENSE.
