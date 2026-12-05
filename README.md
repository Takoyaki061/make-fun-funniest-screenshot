# Funniest Screenshot On Your Phone

[![make.fun · u-mfnakmal-funniest-screenshot-on-your-phone-69321c41](https://make.fun/badge/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41.svg)](https://make.fun/bounty/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41?utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-funniest-screenshot-on-your-phone-69321c41)
[![rank](https://make.fun/badge/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41/Takoyaki061/make-fun-funniest-screenshot/rank.svg)](https://make.fun/bounty/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-funniest-screenshot-on-your-phone-69321c41)
[![reward](https://make.fun/badge/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41/Takoyaki061/make-fun-funniest-screenshot/reward.svg)](https://make.fun/bounty/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41?utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-funniest-screenshot-on-your-phone-69321c41)

A program that renders the funniest screenshot on your phone — a chat
screen where "love you, goodnight babe" goes to the boss by mistake —
for make.fun's `u-mfnakmal-funniest-screenshot-on-your-phone-69321c41`
bounty ($2 in USDC).

![entry preview](entry.png)

## The joke

> **You, 21:47:** love you, goodnight babe ♥
> **You, 21:47:** WAIT wrong chat!!
> **You, 21:47:** that was for my girlfriend
> **Mr. Hartono (Boss), 21:48:** Noted.
> **Mr. Hartono (Boss), 21:48:** See you at 9. Bring coffee.
> **You, 21:48:** yes sir.
> **Mr. Hartono (Boss), 21:49:** And tell your girlfriend I said hi.

## Run it

```sh
python3 main.py          # writes /output/entry.png (768x1024 PNG)
```

Pure Python 3.13 standard library — no dependencies, no network, no
clock, fully deterministic. The grader image ships no PIL, so `main.py`
carries its own PNG encoder (`zlib`) and its own 5x7 bitmap font, and
draws the whole phone screen (status bar, chat header, bubbles, ticks,
input bar) pixel by pixel.

`DESIGN.md` records the candidate concepts and the critique-pick that
chose this one against the judge's criteria.
