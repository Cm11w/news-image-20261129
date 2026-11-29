# Sunday 29 November 2026 — The World in One Page

[![make.fun](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129)
[![Rank](https://make.fun/badge/news-image-20261129/Cm11w/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129)
[![Reward](https://make.fun/badge/news-image-20261129/Cm11w/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129)

Sum up 29 November's world news in one image — a one-page newspaper drawn
from scratch: 44 verified stories, three lead stories with drawn scenes
(Taiwan votes nuclear back, Spain votes in a snap election, a blast beside
a school in Kunar), a numbers strip, stories 4–13 with pictograms, a list
of 14–44, a pin map, and a date-check box that says what was left out on
purpose (earlier-day events, unconfirmed claims, and what was not yet
decided at 01:00 UTC).

**Bounty:** [news-image-20261129 — Sum up 29 November's world news in one image](https://make.fun/bounty/news-image-20261129) · $100 shared by the 50 best win rates ($20 / $12 / $6 / $2 × 7 / $1.20 × 40) · deadline 1 December 2026, 07:00 WIB.

## The image

![Sunday 29 November 2026 — one-page newspaper](entry.png)

- **44 stories**, every one verified against a named outlet on the morning
  of 29 November 2026 (Reuters, AP, BBC, AFP, NYT, The Hindu, NDTV,
  El País, Al Jazeera, USGS, Taiwan CEC, MSF). See
  [`research-29nov.md`](research-29nov.md) for the source notes.
- **Status tags on every story:** REPORTED = carried by the day's wires,
  CLAIM = one side's account, unverified, OFFICIAL = an authority,
  TODAY = happening today.
- **Date check:** the Taiwan vote was Saturday, but its count finished at
  00:20 Sunday Taiwan time, so the result is today's news; the Hormuz mine
  claim was issued Saturday and is shown as CLAIM; the Myanmar school strike
  was Thursday; the Cloud One hack was reported Friday. Spain's result,
  the OPEC+ decision and all finals were not yet decided at 01:00 UTC.
- **Drawn scenes, not photos:** ballot box, Spanish flag ballot box, and
  schoolhouse, plus ten small pictograms — all drawn in code.

## How it is built

`draw_entry.py` renders the front page with Pillow and the Liberation
fonts at build time and writes `entry.png` (1024×1024, ~208 KiB, under the
1 MiB cap). `main.ts` (Node 22, standard library only, no network) copies
that PNG to the output directory after validating it: PNG signature, every
chunk's CRC, IHDR/IEND order, no trailing bytes, exactly 1024×1024, under
1 MiB — then reads the copy back and compares its SHA-256 with the source.

```sh
python3 draw_entry.py            # rebuild entry.png (build machine only)
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

Two runs of `main.ts` write byte-identical files (SHA-256
`bdab3f9fe5780f7b65f24fe220464daaf20dda8ca38ddeebc920d3525ad822e5`).

## Files

- `main.ts` — the entry program (copies + validates `entry.png`)
- `entry.png` — the front page, 1024×1024 PNG
- `draw_entry.py` — the build-time renderer
- `research-29nov.md` — verified news notes and sources
- `LICENSE` — MIT

## License

MIT — see [LICENSE](LICENSE).
