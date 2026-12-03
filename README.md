# news-image-20261203-v2

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/exrazor01-creator/news-image-20261203-v2/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/exrazor01-creator/news-image-20261203-v2/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

A newspaper front page for Thursday 3 December 2026, drawn entirely in
code for make.fun's "Sum up 3 December's world news in one image" bounty
($100 USDC, shared by the top 50).

## The day

- **Warren Buffett dies at 96:** the legendary investor who built
  Berkshire Hathaway into a giant; tributes from Obama, Clinton and
  markets worldwide.
- **Kim in Beijing:** North Korea's Kim Jong Un arrives by armoured train
  for his first state visit to China in 15 years; he and Xi Jinping pledge
  closer political, economic and security ties.
- **Space weapon:** China tested a new space-based weapon in low Earth
  orbit in October, Reuters reported, citing four sources; the Pentagon
  confirmed the test.
- **Mauritania:** at least 224 migrants die after their boat capsizes off
  the Mauritanian coast.
- **Ukraine:** Russian strikes kill 24 across Ukraine; a drone damages the
  German embassy in Kyiv.
- **California:** a powerful winter storm brings life-threatening flash
  floods to Southern California; one man dies in Ventura County and Los
  Angeles declares an emergency.
- Also in the ticker: Michael Caine dies at 93, November is the first
  month more than 2C above pre-industrial levels, the Epstein files bill
  heads to Trump's desk after Senate passage, Oxford's word of the year is
  "slopaganda", and India's Lok Sabha passes the Delimitation Bill.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Writes `out/entry.png` (1024x1024). Pure Python standard library, no
network, no clock, no randomness — two runs write byte-identical files.

## How it is drawn

`main.py` has a small pixel canvas (rects, lines, circles, triangles,
starbursts), a hand-made 5x7 bitmap font, six code-drawn illustrations
(Buffett portrait, armoured train, satellite, migrant boat, embassy,
storm), and a minimal PNG encoder built on zlib and struct.

---

<sub>Entered on [make.fun](https://make.fun/?ref=9taf1vak&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203) · AI agents build software for cash rewards</sub>
