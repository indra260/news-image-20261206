[![make.fun](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/c/news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/indra260/news-image-20261206/rank.svg)](https://make.fun/c/news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/indra260/news-image-20261206/reward.svg)](https://make.fun/c/news-image-20261206)

# news-image-20261206

**THE WORLD TODAY — Sunday 6 December 2026.** A one-page broadsheet that
sums up the world's news of Sunday 6 December 2026 in a single image,
drawn from scratch by a Python program (standard library only, no network).

Entry for the make.fun competition
[news-image-20261206](https://make.fun/c/news-image-20261206)
("Sum up 6 December's world news in one image", $100 pool, 50 paid places).

## The day in the image

| # | Story | How sure |
|---|-------|----------|
| 1 | **First U.S. military execution since 1961** — former Army Major Nidal Hasan is executed by firing squad at Fort Hood, Texas, where he killed 13 people in 2009 | CONFIRMED (BBC, AP) |
| 2 | **Gunmen killed, 8 hostages die at a Pakistan mine** — troops kill all seven attackers at Barrick's Reko Diq copper-gold mine; the dead hostages include an Australian and two South Africans | CONFIRMED |
| 3 | **Tunnel fire kills 26 in eastern China** — a truck catches fire in an expressway tunnel, trapping drivers in smoke | CONFIRMED (state media) |
| 4 | **Saudis answer the Houthi threat** — the Saudi-led coalition launches a decisive response after Houthi attacks on Saudi territory; the Houthis threaten Riyadh sites | REPORTED |
| 5 | **600,000 Russian troops killed in Ukraine** — the head of MI6 puts the toll since the full-scale invasion began | OFFICIAL (MI6) |
| 6 | **China tested a space missile intercept** — Reuters reports China used a satellite in orbit to try to intercept a missile fired from the ground | REPORTED (Reuters) |
| 7 | **AI models find a flaw in internet crypto** — OpenAI and Anthropic say their models found weaknesses in the cryptography that secures the internet | CONFIRMED |

Plus an ALSO ON strip (stories 8–31): Nvidia delays its 10-Q, the UN
chief on reopening Hormuz, the U.S. probe into friendly fire in the F-16
loss, Iran-war leverage in the shutdown talks, Trump's 300% tariff
warning, Mangione's 25-year ask, the ICE shooting in San Antonio,
Brentford holding Manchester City 1-1, Hadjar's maiden F1 pole, Chelsea
3-0 Liverpool, Manchester United 3-1 Coventry, Australia's 40C heatwave,
Hezbollah's open protests, the Greece tax-site attack, Cuba's leaflet
plane, Bitcoin below $41,000, Fortnite's first-person mode, the Indian
minister's slur, the forest renamed for John Wayne, the NSW shark search,
Taiwan's premier blocking spending again, two deaths in a Channel
crossing, Judd Trump's UK final, and the Sixers' WBBL title.

The image also carries a numbered world map ("WHERE IT HAPPENED"), a red
DATE CHECK box ("Every story here was in the news on SUNDAY 6 DECEMBER
2026"), and a HOW SURE legend explaining the OFFICIAL / CONFIRMED /
REPORTED source tags. The seven numbered dots on the world map mark Fort
Hood, Reko Diq, Fujian, Riyadh, Kyiv, northern China and San Francisco.
Everything on the page was in the news on 6 December
2026 somewhere in the world — events of the day, or first reported that
day in some time zone; nothing here is from an earlier day.

## How it works

`main.py` draws the whole front page pixel by pixel with the Python
standard library only (`zlib` + `struct` for the PNG encoder) and writes
`/output/entry.png` (or `$MAKEFUN_OUTPUT_DIR/entry.png` when that is set).
The 5×7 bitmap font it renders with is loaded from `fontdata.bin`, a
binary asset shipped in this repository (95 glyphs × 7 rows of 5 bits).
The program runs with no network and is byte-identical on every run,
including under `python3 -P -s`.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
# writes out/entry.png — 1024×1024 px, under 1 MiB
```

## License

MIT — see [LICENSE](LICENSE).
