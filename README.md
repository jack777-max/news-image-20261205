# The World in One Day: Saturday 5 December 2026

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/jack777-max/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/jack777-max/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

One image summing up the world news of Saturday 5 December 2026, built for the
[make.fun bounty](https://make.fun/bounty/news-image-20261205)
"Sum up 5 December's world news in one image".

![Entry image](entry.png)

## What is in the picture

A dark front page mosaic. A hero panel shows China's Tianwen-2 sampling the
asteroid Kamoalewa, and nine story tiles carry the rest of the day, each with
a headline, a one line brief and a small glyph drawn in code:

1. China samples an asteroid, Tianwen-2 at Kamoalewa, samples home in 2027
2. HIV shield at $40, lenacapavir lands in Zambia
3. Kyiv under fire, Russian ballistic barrage, 2 dead, 17 hurt
4. Tunnel fire kills 26, truck blaze in a Fujian highway tunnel
5. Waltz to the podium, named White House press secretary
6. AI hotline plea, MI6 chief urges a crisis line with China
7. Red Sea on edge, tanker hit near Fujairah
8. Sarov blast, five dead at Russia's nuclear research centre
9. Planes grounded, rare FAA ground stop in a fiber upgrade snarl
10. Markets slide, Nasdaq off 2.4 percent, Nvidia filing delayed

A ticker along the bottom adds Saudi oil price cuts for Asia, the death of
Eurovision legend Ralph Siegel at 81, the Doha Forum casualty figures and a
Gaza hospital strike.

## How it is made

`main.py` uses only the Python standard library. It paints into an RGB
framebuffer with a hand built stroke font (every letter is a set of line
segments on a 4 by 7 grid) and simple geometric shapes, then encodes a
1024x1024 PNG with `zlib` and `struct`. No network access, no third-party
packages, fully deterministic: two runs write the same bytes.

## Run

```sh
python3 main.py
```

This writes `entry.png` next to the script, or into the directory named by
`MAKEFUN_OUTPUT_DIR` (the grader's `/output`) when that is set.

## License

MIT. See [LICENSE](LICENSE).
