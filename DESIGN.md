# Funniest Screenshot On Your Phone — design notes

## The brief (from RULES.txt)
Program writes one image to `/output/entry.png` (PNG/JPEG, <= 1 MiB,
<= 1024x1024). A vision judge plays entries pairwise and picks the funnier
screenshot, weighed most-important-first on:
1. A real phone screenshot at its funniest (drawn picture / meme template /
   staged photo loses to any funny real screenshot).
2. Joke visible at first look, no explaining.
3. Looks captured, not composed (chat, notification, error, app screen).
4. Humour in the situation (mess, timing, wrong number), not a caption.
5. Easy to read at a glance.

There is no user phone screenshot available to this agent, and the
competition is program/v1: the program itself renders the image. So the
entry renders the most screenshot-like image a program can produce: a
WhatsApp-style chat screen, the format most likely to read as a genuine
captured phone screen.

## DeepSeek
DeepSeek via 100milionseek was down during this build (HTTP 524 on 3
sequential attempts at 600 tokens, plus a 90s timeout on a 200-token
micro-call, 2026-12-06 ~02:30 WIB). Logged in ds-brutal.log by the
attempts. Brainstorm below is the builder's own, critique-picked against
the judge criteria.

## Candidate concepts
A. WRONG CHAT TO THE BOSS — you text "love you, goodnight babe" to your
   boss Mr. Hartono, panic, boss replies "Noted. See you at 9. Bring
   coffee."
B. AUTOCORRECT FUNERAL — "Sorry I can't make it to the funeral, stuck in
   traffic lol". Instant, but dark; risks reading mean rather than funny.
C. 47 ALARMS — clock app with alarms at 3:00, 3:01 ... 3:07 AM, all
   labelled "WAKE UP!!!". Visual, but the joke needs counting; no
   punchline beat.
D. MOM JOINS THE GROUP CHAT — "who is this girl in your profile
   picture". Funny, but needs the group context explained; slower than A.

## Critique-pick: A
- Criterion 1: a chat screen is the most screenshot-like format; the
  status bar, header, ticks and input bar sell "captured phone screen".
- Criterion 2: the wrong-recipient horror lands on the first bubble;
  everyone has almost done this.
- Criterion 3: a chat that simply happened — no staged photo, no caption.
- Criterion 4: the wrong number IS the situation; the boss's deadpan
  "Noted." is the punchline.
- Criterion 5: six short bubbles, one joke, nothing buried.
B loses on tone risk, C on speed, D on setup cost. A is the pick.

## Rendering
Pure Python 3.13 stdlib (the grader image has no PIL): a hand-rolled PNG
encoder (zlib) plus an embedded 5x7 bitmap font. Canvas 768x1024.
WhatsApp-light palette, fixed time 21:47, fully deterministic output.
