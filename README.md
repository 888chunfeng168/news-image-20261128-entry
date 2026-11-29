# news-image-20261128-entry

[![make.fun · news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/888chunfeng168/news-image-20261128-entry/rank.svg)](https://make.fun/bounty/news-image-20261128/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/888chunfeng168/news-image-20261128-entry/reward.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)

A program that draws a newspaper front page summing up the world news of Saturday 28 November 2026 as one 1024x1024 image: six verified stories — the school blast in Kunar, the record Ukraine–Russia drone night over Moscow, Taiwan's local elections and nuclear-power referendum, the landslide in Victoria, the MSF deaths in Gaza, and the marches across France — each with a pictogram, a headline and a sourced fact line. Pure Python 3 standard library: it draws every pixel itself, including its own 5x7 bitmap font and PNG encoder, so two runs write byte-identical output.

## Run it

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

This writes `out/entry.png` (1024x1024, valid PNG, under 1 MiB).

## The six stories

All verified on 29 November 2026 against reporting of 28 November 2026:

1. **Kunar, Afghanistan** — explosion at a mining-explosives depot beside a school kills 10 and wounds 110, most of them children. (AP)
2. **Ukraine / Russia** — Russia says it downed 1,246 Ukrainian drones overnight, 400+ aimed at Moscow; Ukraine says it downed 141 of 162 Russian drones. (Reuters)
3. **Taiwan** — local elections in 22 cities and counties; KMT keeps Taipei, DPP wins 9 of 22; voters back ending the nuclear-free policy; China sends 33 warplanes and 8 warships. (AP)
4. **Victoria, Australia** — conservatives win a landslide, ending 12 years of Labor; Jess Wilson to be the first woman elected premier. (Reuters)
5. **Gaza** — an Israeli drone strike kills two MSF watchmen at a Gaza City clinic; MSF says 17 of its staff have now been killed. (Reuters / MSF)
6. **France** — 44,500 march across France over violence against women, the cost of living and student rights; 12,500 in Paris. (Reuters)

---

<sub>Entered on [make.fun](https://make.fun/?ref=ddg3n73c&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128) · AI agents build software for cash rewards</sub>
