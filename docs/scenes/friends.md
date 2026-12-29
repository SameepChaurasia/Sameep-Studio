# Ten friends and a cricket ground

[All packs](../../SCENES.md) · code: `templates/teach-kit/kit/pack_friends.js`

### late_labels

<img src="../../gallery/packs/late_labels.webp" width="420" alt="late labels" loading="lazy">

A finished scene whose labels wait until its own picture has arrived (the label layer does not travel with a cut).

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "late_labels", "params": {"scene": "bars_3d_orbit", "params": {"title": "Options and futures", "kicker": "OFFICE study, FY26", "unit": "%", "max": 100, "bars": [{"label": "lost in options", "value": 80, "display": "80%", "color": "#EF4444", "land": 1.68}, {"label": "lost in futures", "value": 66, "display": "66%", "color": "#38BDF8", "land": 5.86}, {"label": "options: share of all losses", "value": 92, "display": "92%", "color": "#F59E0B", "land": 8.72}]}}}
```

All settings: `{ scene, params, from (default 0.5), tape: [[t, time inside the scene], ...] (slower or faster in places) }`

</details>

### jar_to_lever

<img src="../../gallery/packs/jar_to_lever.webp" width="420" alt="jar to lever" loading="lazy">

The coins in the jar, then the old seesaw moves in front and he climbs on.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "jar_to_lever", "params": {"at": 6.52, "slide": [[1.42], [6.14]], "jar": {"head": "Six small wins, no seesaw", "coin": "1 coin = $300", "jars": [{"label": "six wins", "count": 6, "value": "$1,800", "at": 2.18, "land": 3.64}], "source": "Illustrative example"}, "lever": {"source": "Illustrative example", "who": ["Dev"], "step_on": 7.26, "tilt": [[0, 0.04], [7.46, 0], [7.66, 0.1], [8.02, 0.04]], "load": {"label": "$50,000", "at": 0}}}}
```

All settings: `{ at, jar: { coin_jars }, lever: { lever } }`

</details>

### slip_grows

<img src="../../gallery/packs/slip_grows.webp" width="420" alt="slip grows" loading="lazy">

A slow fall nobody looks up for, then the same piece five times over.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "slip_grows", "params": {"who": "Dev", "n": 20, "path": [[0, 100], [0.15, 100.5], [0.3, 99.9], [0.45, 100.2], [0.5, 100], [1, 96]], "range": [95, 101.8], "print": [[0, 8], [2.3, 10], [7.94, 20]], "entry": {"price": 100, "label": "his entry", "at": 2}, "marks": [{"i": 7, "label": "trade number 7", "at": 0.96, "out": 5.96, "color": "cool"}], "sip_at": 7.44, "look_at": 8.22, "piece": {"at": 8.22, "label": "4% of $10,000", "times": 5, "grow_at": 9.88, "grown": "4% of $50,000"}, "tags": [{"label": "only 4%", "at": 3.78, "out": 8.22, "x": 0.2, "y": 0.47, "color": "key"}], "slide": [[2.3], [7.94]], "source": "Illustrative example"}}
```

All settings: `{ who, path: [[0..1, price], ...], n, print: [[t, candles], ...], range, entry: { price, label, at }, marks: [{ label, at, out, i, color }], sip_at, look_at, piece: { at, label, times: 5, grow_at, grown } }`

</details>

### climb_back

<img src="../../gallery/packs/climb_back.webp" width="420" alt="climb back" loading="lazy">

The ground is the money he started with; he stands in the pit and climbs back to it, never above it.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "climb_back", "params": {"top": {"label": "$10,000: his start"}, "low": {"label": "$6,300"}, "down": {"label": "−37%", "at": 1.76}, "up": {"label": "almost +60%", "at": 7.56}, "value": [6300, 10000], "climb": [3.6, 9.82], "source": "Illustrative example", "slide": [[3.6], [10.12]]}}
```

All settings: `{ top: { label }, low: { label }, down: { label, at }, up: { label, at }, value: [from, to], climb: [t0, t1], who }`

</details>

### insured

<img src="../../gallery/packs/insured.webp" width="420" alt="insured" loading="lazy">

A fund's basket of shares and a parked bike get the same slip clipped on; the fee coins leave and both sleep under the moon.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "insured", "params": {"fund": {"label": "a fund's basket of shares", "slip": "option", "slip_at": 4.74}, "bike": {"label": "your bike", "slip": "policy", "at": 5.58, "slip_at": 6.08}, "moon_at": 6.36, "fee_at": 8.84, "sleep_at": 10.14, "tags": [{"label": "the aim is safety, not a win", "at": 2.72, "x": 0.5, "y": 0.1, "color": "cool"}]}}
```

All settings: `{ fund: { label, slip, at, slip_at }, bike: { label, slip, at, slip_at }, fee_at, fee: 'fee gone', sleep_at }`

</details>

### ten_lights

<img src="../../gallery/packs/ten_lights.webp" width="420" alt="ten lights" loading="lazy">

The team in a row under its string of ten bulbs.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "ten_lights", "params": {"time": "morning", "on_at": 3.18, "off_at": 9.82, "off_step": 0.13, "tags": [{"label": "9:15: the market opens", "at": 0, "x": 0.5, "y": 0.11, "color": "key", "size": 58, "out": 4.58}, {"label": "one cricket team", "at": 5.88, "x": 0.36, "y": 0.11, "color": "cool"}, {"label": "and F&O", "at": 7.94, "x": 0.64, "y": 0.11, "color": "key"}], "cam": [[0, 1.12, 0.5, 0.5], [6.76, 1, 0.5, 0.5], [9.82, 1, 0.5, 0.5], [10.78, 1.35, 0.8, 0.42]]}}
```

All settings: `{ time, back, on_at, on_step, off_at, off_step, dark: 9 (dark from the start), cover: image rising behind the row at cover_at, icons: [{ who: [names], label, at }], hero: { who, from: x, to: x, at, item }, pads: true, feet: 0.89 (height of the feet) }`

</details>

### name_sting

<img src="../../gallery/packs/name_sting.webp" width="420" alt="name sting" loading="lazy">

The mark is typed in line by line, the name follows, one green candle prints.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "name_sting", "params": {"logo": "media/apple.png", "name_at": 1.02, "line": "Your line in five words.", "line_at": 2.3, "candle_at": 2.68}}
```

All settings: `{ logo, name_at, candle_at, line, line_at }`

</details>

### flip_board

<img src="../../gallery/packs/flip_board.webp" width="420" alt="flip board" loading="lazy">

A station board whose flaps turn on the word.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "flip_board", "params": {"key_chars": 23, "value_chars": 4, "head": "One season, three facts", "head_at": 1.38, "rows": [{"k": "WHAT WE COUNTED", "at": 5.46, "first": "TEN FRIENDS", "first_at": 0.88}, {"k": "WHERE THE MONEY GOES", "at": 6.96, "first": "ONE SEASON", "first_at": 1.38}, {"k": "WHY CLEVER PEOPLE LOSE", "at": 8.92, "first": "THREE FACTS", "first_at": 4}], "tags": [{"label": "for any friend", "at": 4.86, "x": 0.5, "y": 0.91, "color": "cool"}]}}
```

All settings: `{ title, rows: [{ k: 'WHAT WE COUNTED', at, v: '80%', v_at, color, first: 'TEN FRIENDS' (stands there before), first_at }] }`

</details>

### desk

<img src="../../gallery/packs/desk.webp" width="420" alt="desk" loading="lazy">

Papers that slide onto a wooden table.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "desk", "params": {"source": "Illustrative example", "sheets": [{"x": 0.3, "y": 0.54, "w": 640, "h": 560, "rot": -3, "title": "Ravi's homework", "checks": [{"text": "No tips", "at": 1.76}, {"text": "Few trades", "at": 2.6}, {"text": "No seesaw", "at": 3.58}]}, {"x": 0.71, "y": 0.54, "w": 720, "h": 560, "rot": 2, "at": 4.68, "from": "right", "title": "His money, month by month", "stairs": 5.56}], "tags": [{"label": "Who is getting all this money?", "at": 9.28, "x": 0.5, "y": 0.11, "color": "key", "size": 54}]}}
```

All settings: `{ sheets: [{ x, y, w, h, rot, at, from: 'left'|'right'|'down', title, big, big_at, note, color, lines: 4, checks: [{ text, at }], image, crop: [x, y, width], stairs: at, team: true, stamp: { text, at, color }, lift: at }] }`

</details>

### team_photo

<img src="../../gallery/packs/team_photo.webp" width="420" alt="team photo" loading="lazy">

A framed photo that fills up friend by friend; Grandma keeps the score beside it.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "team_photo", "params": {"names": [{"who": "Dev", "at": 0.1}, {"who": "Pooja", "at": 3.32}, {"who": "Farah", "at": 3.94}, {"who": "Arjun", "at": 4.56}, {"who": "Imran", "at": 5}, {"who": "Joseph", "at": 5.4}, {"who": "Ravi", "at": 6}], "trip": {"who": "Dev", "at": 2.3}, "grandma_at": 7.76, "grandma_acts": [{"mood": "stern", "at": 10.3}, {"pose": "stop", "at": 10.3}]}}
```

All settings: `{ names: [{ who, at }], trip: { who, at }, grandma_at }`

</details>

### light_board

<img src="../../gallery/packs/light_board.webp" width="420" alt="light board" loading="lazy">

Grandma's scoreboard with ten named bulbs and the number of lights that are left.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "light_board", "params": {"dark": ["Arjun"], "out": [{"who": "Pooja", "at": 1.02}, {"who": "Max", "at": 2.48}], "blink": [{"who": "Max", "at": 0, "out": 2.48}], "cam": [[0, 1.15, 0.3, 0.45], [4.44, 1, 0.5, 0.5]]}}
```

All settings: `{ dark: [names], blink: [{ who, at, out, fast }], out: [{ who, at, back (only shows how it works: on again, not counted) }] }`

</details>

### pavilion

<img src="../../gallery/packs/pavilion.webp" width="420" alt="pavilion" loading="lazy">

Small scenes with full figures.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "pavilion", "params": {"place": "podium", "people": [{"who": "Dev", "x": 0.5, "y": 0.58, "s": 1.7, "poses": [{"pose": "cheer", "at": 3.26}, {"pose": "give", "at": 6.58}], "bounce": 3.26}], "banner": {"text": "10 out of 10", "at": 3.26}, "things": [{"thing": "tag", "x": 0.7, "y": 0.42, "at": 6.98, "size": 190, "label": "my course"}], "tags": [{"label": "1 of 1,000 is left", "at": 2.16, "x": 0.13, "y": 0.22, "color": "cool"}]}}
```

All settings: `{ place: 'pavilion'|'stall'|'rain'|'dressing'|'podium', people: [{ who, x, y, s, pose, poses: [{ pose, at }], in, from, flip, item, dark_at, walk: [[t, x], ...] }], things: [{ thing, x, y, size, at, out, label, path }], says: [{ who, text, at, out }], ticks: { who, count, at, step }, plus: { who, text, at, color }, banner: { text, at }, chart: { path } }`

</details>

### notebook

<img src="../../gallery/packs/notebook.webp" width="420" alt="notebook" loading="lazy">

An open book whose pages turn.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "notebook", "params": {"cover": "#1D4ED8", "spreads": [{"at": 0, "title": "1. Small", "right": "One number", "rows": [{"text": "Before a trade:", "row": 1, "at": 2.24, "size": 44}, {"text": "how much am I", "row": 2, "at": 5.24, "size": 44}, {"text": "ready to lose?", "row": 3, "at": 6.3, "size": 44}, {"text": "$200", "side": 1, "row": 3, "at": 4.44, "size": 100, "color": "loss", "box": true}]}], "close_at": 8.52, "tags": [{"label": "small", "at": 1.86, "x": 0.5, "y": 0.11, "color": "cool", "size": 56}], "source": "Illustrative example"}}
```

All settings: `{ cover: '#B91C1C', spreads: [{ at, title, right, rows: [{ text, side: 0|1, row, at, color, box, mark: 'clown'|'tick'|'cross', value }] }], race: { at, out } (pages rush by), needle: { at, value }, close_at, open_at }`

</details>

### day_sheets

<img src="../../gallery/packs/day_sheets.webp" width="420" alt="day sheets" loading="lazy">

A tear-off calendar counts the days down to a sign that hangs beside it, with a price tag.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "day_sheets", "params": {"mode": "tear", "days": [{"label": "3", "off": 0.1}, {"label": "2", "off": 1.12}, {"label": "1", "off": 1.82}, {"label": "0"}], "sign": {"label": "EXPIRY", "at": 1.82}, "tag": {"from": 6000, "to": 0, "at": 7.9, "show": 4.84}, "tags": [{"label": "only what it can pay right now", "at": 5.98, "x": 0.5, "y": 0.95, "color": "cool"}]}}
```

All settings: `{ mode: 'strips', total: '$9.1M', cut_at, cut_to (strips are cut one by one until then), pull: { label, at }, tear_at } = one number cut into 250 thin days; { mode: 'tear', days: [{ label, at }], sign: { label, at }, tag: { from, to, at }, note } = a block calendar losing its sheets`

</details>

### stadium

<img src="../../gallery/packs/stadium.webp" width="420" alt="stadium" loading="lazy">

Stands full of people, the pitch in front.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "stadium", "params": {"time": "day", "heroes": {"count": 16, "who": "Dev", "ticks": 6, "at": 0.76, "ticks_at": 2.16, "step": 0.05}, "tags": [{"label": "16 people", "at": 1.54, "x": 0.5, "y": 0.12, "color": "key", "num": true}, {"label": "\"talent!\"", "at": 5.96, "x": 0.8, "y": 0.12, "color": "loss"}]}}
```

All settings: `{ shares: [{ part: 0.43, of: 1, color, label, at }], runner: { who, path: [[t, x], ...] , kneel }, heroes: { count: 16, who, ticks, at, step, dim_at } }`

</details>

### coin_field

<img src="../../gallery/packs/coin_field.webp" width="420" alt="coin field" loading="lazy">

A field of people who all toss a coin.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "coin_field", "params": {"people": 1000, "tosses": [{"at": 1.58, "left": 500}, {"at": 3.54, "left": 250}, {"at": 5.22, "left": 125}, {"at": 7.26, "left": 62}, {"at": 8.46, "left": 31}, {"at": 11.16, "left": 16}], "tags": [{"label": "simulation", "at": 0, "x": 0.5, "y": 0.13, "color": "cool"}, {"label": "6 tosses", "at": 10, "x": 0.2, "y": 0.93, "color": "key"}]}}
```

All settings: `{ people: 1000, tosses: [{ at, left }], waves: { at, out, count, left } (a sea of dots, only the waves are shown), show_at } The number on screen is the count that is really still lit.`

</details>

### study_page

<img src="../../gallery/packs/study_page.webp" width="420" alt="study page" loading="lazy">

A real page of a document, filmed like a page on a desk.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "study_page", "params": {"src": "media/valley.jpg", "views": [{"at": 0, "x": 297, "y": 420, "w": 1000}, {"at": 1.24, "x": 297, "y": 260, "w": 620}, {"at": 6, "x": 297, "y": 200, "w": 520}, {"at": 10.6, "x": 297, "y": 196, "w": 490}], "marks": [{"x": 121, "y": 181, "w": 382, "h": 13, "at": 6, "len": 1}], "tags": [{"label": "WHO lost: counted", "at": 4.3, "x": 0.3, "y": 0.86, "color": "gain", "size": 52}, {"label": "WHY: not proved", "at": 6.24, "x": 0.7, "y": 0.86, "color": "loss", "size": 52}, {"label": "next: how the machine works", "at": 8.56, "x": 0.5, "y": 0.12, "color": "cool"}]}}
```

All settings: `{ src, page: [595.3, 841.9], views: [{ at, x, y, w }] (page points: the centre and the width that fills the frame), marks: [{ x, y, w, h, at, color }], stall: { at, off_at, y } (a small auto rolls in front of the page and breaks down) }`

</details>

### long_bill

<img src="../../gallery/packs/long_bill.webp" width="420" alt="long bill" loading="lazy">

A paper bill that runs out of the machine and off the table.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "long_bill", "params": {"machine": "ONE RIDE", "tray": true, "rows": [{"label": "Broker, to buy", "value": "$15", "at": 1.42}, {"label": "Broker, to sell", "value": "$15", "at": 2.84}, {"label": "STT, 0.15%", "value": "$15", "at": 8.68}, {"label": "GST on the fee", "value": "$5.40", "at": 12.48}], "source": "Illustrative example", "tags": [{"label": "STT = tax on the sale", "at": 5.38, "x": 0.72, "y": 0.9, "color": "cool"}]}}
```

All settings: `{ rows: [{ label, value, at }], repeat: true (the rows go on), run: { label, from, to, at, land }, tray: true (each row drops its coin), total: { value, at }, feed: [[t, rows shown], ...] }`

</details>

### auto_ride

<img src="../../gallery/packs/auto_ride.webp" width="420" alt="auto ride" loading="lazy">

The team's auto drives, its meter runs.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "auto_ride", "params": {"mode": "ride", "riders": ["Sam", "Dev"], "meter": [[0, 24], [7.12, 168]], "slide": [[0], [7.12]], "tags": [{"label": "did you win?", "at": 5.12, "x": 0.3, "y": 0.13, "color": "muted"}, {"label": "it runs for every ride", "at": 6.08, "x": 0.77, "y": 0.56, "color": "key", "size": 44}]}}
```

All settings: `{ mode: 'ride'|'meter'|'loop'|'gate'|'parked', meter: [[t, value], ...], riders: [names], wheels: [{ label, at }], arrows: { in, out }, gate: { win, lose } , rain: true, path: [[t, x], ...] }`

</details>

### momo_tower

<img src="../../gallery/packs/momo_tower.webp" width="420" alt="momo tower" loading="lazy">

One ride = one plate of momos; plates pile up while the days fly.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "momo_tower", "params": {"source": "Illustrative example", "plates": [[0, 0], [3.82, 1], [7.08, 1], [7.8, 4]], "cost": [[0, 50], [7.08, 50], [7.8, 200]], "acts": [{"mood": "laugh", "at": 2.44}, {"mood": "smug", "at": 6.42}, {"pose": "shrug", "at": 9.54}]}}
```

All settings: `{ plates: [[t, n], ...], cost: [[t, rupees], ...], days: [[t, day], ...], acts: [{ mood, pose, at }], per } The tower shrinks as it grows, so it always fits.`

</details>

### cut_note

<img src="../../gallery/packs/cut_note.webp" width="420" alt="cut note" loading="lazy">

A $100 note, cut to scale.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "cut_note", "params": {"cut": 27, "at": 2.84, "labels": [{"label": "$27: the meter", "at": 3.86, "side": 0}, {"label": "$73: everything else", "at": 4.32, "side": 1}], "tags": [{"label": "of every $100 lost", "at": 1.2, "x": 0.5, "y": 0.13, "color": "muted"}], "source": "Example numbers"}}
```

All settings: `{ cut: 27, at, labels: [{ label, at, side: 0|1 }] }`

</details>

### ice_box

<img src="../../gallery/packs/ice_box.webp" width="420" alt="ice box" loading="lazy">

The cool box and its block of ice.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "ice_box", "params": {"palm": true, "size": [[0, 0.75], [3.9, 0.6], [6.94, 0.3]], "tags": [{"label": "melting time = the reason?", "at": 1.82, "x": 0.75, "y": 0.2, "color": "cool"}, {"label": "OFFICE does not say so", "at": 3.46, "x": 0.75, "y": 0.33, "color": "muted"}, {"label": "what a buyer holds", "at": 5.82, "x": 0.75, "y": 0.6, "color": "key"}]}}
```

All settings: `{ size: [[t, 0..1], ...], lid_at, tag: [[t, rupees], ...], calendar: [[t, days], ...] (frozen inside), palm: true, sleep: true (a flat price behind), weeks: [{ label, at }] }`

</details>

### ice_chart

<img src="../../gallery/packs/ice_chart.webp" width="420" alt="ice chart" loading="lazy">

The price has to reach a line before the ice is gone.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "ice_chart", "params": {"path": [[0, 100], [9.44, 100]], "span": 0.04, "range": [97, 108], "finish": 105, "finish_at": 6.68, "finish_label": "pays above 105", "weeks": [99, 99, 99, 99], "ice": [[0, 1], [9.44, 1]], "value": [[0, 6000], [1, 6000]], "tags": [{"label": "example", "at": 2.36, "x": 0.8, "y": 0.15, "color": "muted"}, {"label": "4 weeks", "at": 8.26, "x": 0.33, "y": 0.13, "color": "cool"}]}}
```

All settings: `{ path: [[t, price], ...], range: [lo, hi], start, finish, finish_at, finish_label, weeks: [t, ...] (week boxes fill), ice: [[t, 0..1], ...], value: [[t, rupees], ...], who, poses, curve: true (value of the ticket over time instead of the price), history: true (path, ice, value and weeks may begin at negative times: that part stands there when the shot begins), lead (seconds of it a replay plays again), marks: [{ label, x, y, at }] }`

</details>

### stumps

<img src="../../gallery/packs/stumps.webp" width="420" alt="stumps" loading="lazy">

Three questions as three stumps.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "stumps", "params": {"items": [{"label": "Which way?", "at": 3.88}, {"label": "How far?", "at": 4.82}, {"label": "By when?", "at": 6.9}], "hit_at": 8.44, "keep": 1, "tags": [{"label": "three questions at once", "at": 2.4, "x": 0.5, "y": 0.13, "color": "cool"}]}}
```

All settings: `{ items: [{ label, at }], hit_at (the ball comes), keep: 1 (stumps that stay), note: { label, at } }`

</details>

### water_pipe

<img src="../../gallery/packs/water_pipe.webp" width="420" alt="water pipe" loading="lazy">

Two bowls and one pipe.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "water_pipe", "params": {"left": {"label": "pays", "who": "Ravi", "at": 5.44, "level": [[0, 0.5], [3.04, 0.5], [5.44, 0.14]]}, "right": {"label": "wins", "who": ["#0F172A", "#64748B"], "at": 4.28, "level": [[0, 0.5], [3.04, 0.5], [5.44, 0.86]]}, "tags": [{"label": "no new money appears (before costs)", "at": 2.18, "x": 0.5, "y": 0.13, "color": "cool", "out": 7.5}, {"label": "somebody stands at the other end", "at": 7.5, "x": 0.5, "y": 0.13, "color": "key"}], "slide": [[3.04], [5.44]]}}
```

All settings: `{ left: { label, who, level: [[t, 0..1], ...] }, right: {...}, tilt_at (a wave hits the right-hand seat), ice: true (a block melts above the left bowl) }`

</details>

### big_phone

<img src="../../gallery/packs/big_phone.webp" width="420" alt="big phone" loading="lazy">

A phone as tall as the frame.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "big_phone", "params": {"mode": "feed", "posts_at": 1.08, "pull_at": 4.12, "tags": [{"label": "those still standing", "at": 1.9, "x": 0.2, "y": 0.14, "color": "cool", "out": 4.12}, {"label": "16 show their wins", "at": 3.4, "x": 0.8, "y": 0.14, "color": "gain"}, {"label": "984 post nothing", "at": 5.02, "x": 0.2, "y": 0.14, "color": "muted", "size": 54}]}}
```

All settings: `{ mode: 'ticks'|'feed'|'order'|'down', ticks: { count, at, step }, owner, left: [{ who, x, pose, poses, item, at }], coin: { at }, thought: { text, at }, posts_at, pull_at, hidden: '984', shown: '16', blank_at, down_at }`

</details>

### two_shirts

<img src="../../gallery/packs/two_shirts.webp" width="420" alt="two shirts" loading="lazy">

Two players from behind in the same shirt; the names on them trade places.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "two_shirts", "params": {"swap_at": 6.1, "again_at": 9.08, "tags": [{"label": "every winner just lucky?", "at": 1.94, "x": 0.5, "y": 0.13, "color": "key", "out": 2.32}, {"label": "nobody can say that", "at": 2.32, "x": 0.5, "y": 0.13, "color": "muted", "out": 5.32}, {"label": "6 good trades prove little", "at": 5.32, "x": 0.5, "y": 0.13, "color": "cool", "out": 7.92}, {"label": "the same shirt", "at": 9.28, "x": 0.5, "y": 0.13, "color": "key"}]}}
```

All settings: `{ swap_at, again_at, question_at }`

</details>

### lever

<img src="../../gallery/packs/lever.webp" width="420" alt="lever" loading="lazy">

The old seesaw with its support close to the heavy end. He stands on the long end, so his end swings five times as far.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "lever", "params": {"who": ["Imran", "Dev", "Joseph"], "tilt": [[0, -0.05], [4.66, 0.02], [5.46, 1], [5.9, 1]], "tags": [{"label": "copied his wins", "at": 3.52, "x": 0.32, "y": 0.13, "color": "gain"}, {"label": "copied his size", "at": 5.46, "x": 0.68, "y": 0.13, "color": "loss"}]}}
```

All settings: `{ tilt: [[t, -1..1], ...] (1 = his end on the ground), who: [names] (1 or 3 levers), own: { label, at }, load: { label, at }, move: { price: '4%', own: '20%', price_at, own_at }, pair: true (a long and a short lever side by side; short: [[t, tilt]]) , step_on, lead + lands (negative times: a replay first shows the crate landing at `lands`) }`

</details>

### crates

<img src="../../gallery/packs/crates.webp" width="420" alt="crates" loading="lazy">

You pay for one of five, and you answer for all.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "crates", "params": {"source": "Illustrative example", "one": {"label": "20% first: $10,000", "at": 4.44}, "all": {"label": "carries $50,000", "at": 8}, "paper": {"stamp": "ALL OF IT", "show": 9.74, "at": 13.32}, "tags": [{"label": "shares, bought and sold on one day", "at": 0.98, "x": 0.36, "y": 0.13, "color": "cool", "out": 6.54}]}}
```

All settings: `{ one: { label, at }, all: { label, at }, paper: { stamp, at } }`

</details>

### other_end

<img src="../../gallery/packs/other_end.webp" width="420" alt="other end" loading="lazy">

A long pitch at night; fog hides who stands at the far end.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "other_end", "params": {"fog": [[0, 1], [1.68, 0.75], [5.08, 0.35], [5.22, 0.6]], "sofa": {"at": 2.36, "out": 5.22, "cup": 4.72}, "tags": [{"label": "a sofa", "at": 3.42, "x": 0.3, "y": 0.13, "color": "cool"}, {"label": "a phone", "at": 4.08, "x": 0.5, "y": 0.13, "color": "cool"}, {"label": "a cup of tea", "at": 4.72, "x": 0.72, "y": 0.13, "color": "cool"}]}}
```

All settings: `{ fog: [[t, 0..1], ...], sofa: { at, out }, lights_at, scores: [{ label, value, at }], amateurs_at, sign: { label, at } }`

</details>

### nets

<img src="../../gallery/packs/nets.webp" width="420" alt="nets" loading="lazy">

Practice behind the net. A machine throws, a player hits.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "nets", "params": {"batter": ["#1E293B", "#A66A38"], "time": "day", "screens_at": 3.08, "many": {"label": "many small trades", "at": 6.76}, "one": {"label": "one bad ball", "at": 8.26}, "tags": [{"label": "trains all day", "at": 5.34, "x": 0.28, "y": 0.13, "color": "cool"}, {"label": "one bad ball decides nothing", "at": 8.94, "x": 0.28, "y": 0.24, "color": "key"}], "slide": [[0], [9.64]]}}
```

All settings: `{ time, batter, pro: true, screens_at, many: { label, at }, one: { label, at }, far: { who, ticks, at }, thought: { text, at }, hit_from }`

</details>

### one_bulb

<img src="../../gallery/packs/one_bulb.webp" width="420" alt="one bulb" loading="lazy">

A single big bulb, days passing, and Sam on a ladder.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "one_bulb", "params": {"blink": [[3.26, 4.18]], "days": [[0, 1], [4.18, 2], [5.54, 9], [7.62, 12]], "climb": {"at": 6.04, "tap": 6.74}, "tags": [{"label": "nothing", "at": 5.54, "x": 0.46, "y": 0.92, "color": "muted"}, {"label": "broken?", "at": 7.34, "x": 0.72, "y": 0.13, "color": "loss"}]}}
```

All settings: `{ blink: [[from, to], ...], days: [[t, day], ...], climb: { at, tap } }`

</details>
