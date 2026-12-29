# Lessons with a cast

[All packs](../../SCENES.md) · code: `templates/teach-kit/kit/pack_lessons.js`

### fare_meter

<img src="../../gallery/packs/fare_meter.webp" width="200" alt="fare meter" loading="lazy">

Ticks for every right decision, and under them the meter that runs all the same.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "fare_meter", "params": {"ticks": [0, 0.12, 0.46, 0.76, 0.96], "flips": [1.84], "runs": [[1.84, 0], [2.9, 266]], "hot": 2.9, "head": null}}
```

All settings: `{ ticks: [at, …], flips: [at, …], runs: [[at, value], …], hot: at }`

</details>

### chai_ride

<img src="../../gallery/packs/chai_ride.webp" width="200" alt="chai ride" loading="lazy">

An auto crosses the town and stops at every tea stall; after every cup the meter starts again and one more base fare lies on the pile.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "chai_ride", "params": {"stops": [1.88, 2.58, 3.68, 4.36, 5.2], "word": "BASE FARE", "zoom": 6.86}}
```

All settings: `{ stops: [5 times], word: "BASE FARE", zoom: at }`

</details>

### home_window

<img src="../../gallery/packs/home_window.webp" width="200" alt="home window" loading="lazy">

Sam at home, the lane behind the window. Phone mode: his phone comes up and five trades land on one flat line. Rest mode: the phone lies on the table, his hands are behind his head, one auto rides by.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "home_window", "params": {"pass": [0, 1.86], "phone": 2.8, "taps": [4.34, 4.68, 5.46, 5.66, 6.26]}}
```

All settings: `{ laugh: at, pass: [from, until], phone: at, taps: [at, …], clock: true } or { rest: true, pass, flip: at, text }`

</details>

### fresh_start

<img src="../../gallery/packs/fresh_start.webp" width="200" alt="fresh start" loading="lazy">

The same small movement twice. Above, Sam's thumb on the trade button; below, the driver's hand on the flag of the meter.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "fresh_start", "params": {"clicks": [0.1, 1.06, 2.88, 3.34], "driver": 4.68, "same": [6.26, 6.46]}}
```

All settings: `{ clicks: [at, …], fresh: at, driver: at, same: [at, …] }`

</details>

### trade_ride

<img src="../../gallery/packs/trade_ride.webp" width="200" alt="trade ride" loading="lazy">

One trade as a ride in an auto. He buys at the door IN and sells at the door OUT, for the same money; then the hands of the bill come out, one by one, and the meter over the roof counts them.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "trade_ride", "params": {"buy": 2.84, "sell": 4.76, "even": 6.82, "level": 9.1, "even_text": "$50,000 = $50,000", "source": "Example: same price in and out"}}
```

All settings: `{ buy: at, sell: at, even: at, broker: [in, out], stt: at, change: [exchange, stamp, GST], total: at, start: value the meter begins with, final, note: text side: 'both' | 'exit' (camera), again: { … } the same keys in seconds: the whole ride once more for the replay, again.over: the flag flips and it starts anew }`

</details>

### buy_and_sell

<img src="../../gallery/packs/buy_and_sell.webp" width="200" alt="buy and sell" loading="lazy">

A taxi between an IN and an OUT gate; the meter adds a fee at both.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "buy_and_sell", "params": {"click": 0.48, "broker": [3.32, 4.28], "even": 7.44, "even_text": "$15 + $15 = $30", "even_bad": true, "source": "Example: brokerage $15 per order"}}
```

</details>

### exit_tax

<img src="../../gallery/packs/exit_tax.webp" width="200" alt="exit tax" loading="lazy">

Hands reach in at the exit and each takes its part of the fare.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "exit_tax", "params": {"start": 30, "side": "exit", "stt_in": 2.52, "stt": 3.68, "sad": 5.52, "again": {"click": 0.6, "broker": [2.6, 3.8], "stt_in": 5.4, "stt": 5.8, "sad": 6.2, "change": [7.6, 8.1, 8.6], "total": 9.6, "over": 11.2}, "tax": "$12.5", "change": [6.98, 7.9, 8.42], "total": 11.02, "final": 53, "source": "Example: $50,000 bought and sold on one day"}}
```

</details>

### flat_walk

<img src="../../gallery/packs/flat_walk.webp" width="200" alt="flat walk" loading="lazy">

The price line is his road. He walks it five times to the same height, and at every fifth of the way the meter prints a receipt.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "flat_walk", "params": {"trips": [0.22, 0.68, 1.2, 1.52, 2.2], "values": [53, 106, 159, 212, 266], "still": 4.2, "gone": 6.12, "source": "Illustrative: a share that did not move"}}
```

All settings: `{ trips: [5 times], values: [5 totals], still: at, gone: at }`

</details>

### receipt_year

<img src="../../gallery/packs/receipt_year.webp" width="200" alt="receipt year" loading="lazy">

The meter prints one endless receipt over the calendar of a year; under it the jar for the profit stays empty.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "receipt_year", "params": {"from": 0.3, "until": 3.66, "big": 3.66, "total": "$66,000", "zero": 6.04, "pulse": 1.7, "days": 250}}
```

All settings: `{ from: at, until: at, total: "$66,000", big: at, zero: at, days: 250 }`

</details>

### receipt_fan

<img src="../../gallery/packs/receipt_fan.webp" width="200" alt="receipt fan" loading="lazy">

Five receipts in Max's hand, the station far down the road; then a phone with the same five lines comes beside it.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "receipt_fan", "params": {"count": [0.1, 0.26, 0.84, 1.98, 2.34], "station": 3.82, "phone": 4.88, "quiet": 6.36}}
```

All settings: `{ count: [5 times], station: at, phone: at, quiet: at }`

</details>

### morning_hole

<img src="../../gallery/packs/morning_hole.webp" width="200" alt="morning hole" loading="lazy">

The day starts below the ground line; every rung is a part of the bill, and only at the top he stands at zero.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "morning_hole", "params": {"hole": 1.7, "climb": [3.32, 5.26], "depth": 53, "line": 5.26, "rise": "$53"}}
```

All settings: `{ hole: at, climb: [from, until], depth: 53, line: at }`

</details>

### bill_first

<img src="../../gallery/packs/bill_first.webp" width="200" alt="bill first" loading="lazy">

One trade was right, one was wrong, and the same stamp comes down on both; then a counter of clicks beside the meter.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "bill_first", "params": {"right": 1.62, "bill": 2.58, "win": 3.5, "lose": 3.76, "five": 4.56, "fifty": 5.16, "source": "Example: $53 a trade"}}
```

All settings: `{ right: at, bill: at, win: at, lose: at, five: at, fifty: at }`

</details>

### size_slider

<img src="../../gallery/packs/size_slider.webp" width="200" alt="size slider" loading="lazy">

One win glows on his phone, his chest grows, and the thumb pulls the size of the next trade to the end of the scale.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "size_slider", "params": {"win": 0.88, "grow": 2.14, "drag": [3.48, 4.3], "amount": "+$1,000"}}
```

All settings: `{ win: at, grow: at, drag: [from, until], amount: "+$1,000" }`

</details>

### whole_menu

<img src="../../gallery/packs/whole_menu.webp" width="200" alt="whole menu" loading="lazy">

One plate was good, and every line of the menu gets its tick; the plates land all over the table.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "whole_menu", "params": {"one": 0.18, "all": [1.32, 2.44]}}
```

All settings: `{ one: at, all: [from, until] }`

</details>

### plate_tower

<img src="../../gallery/packs/plate_tower.webp" width="200" alt="plate tower" loading="lazy">

Plates on a café table. The pile grows, nobody counts any more, a waiter slips on one wet tile, and the pile comes down plate by plate.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "plate_tower", "params": {"plates": [[0, 11, 0], [5.06, 30, 1.9]], "uncount": 0.8, "first": 1.98, "greedy": 4.22, "high": 5.86, "mood": "happy"}}
```

All settings: `{ plates: [[at, count], …], uncount: at, first: at, high: at, uncle: { in, slam, shout, text }, win: at, account: ["$10,000", "$11,000"], greedy: at, waiter: [from, until], slip: at, lean: at, fall: at, steel: true (one steel plate stays), again: { … seconds } }`

</details>

### tower_fall

<img src="../../gallery/packs/tower_fall.webp" width="200" alt="tower fall" loading="lazy">

A waiter slips and the tower of plates stands without him.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "tower_fall", "params": {"plates": [[0, 30, 0]], "mood": "greedy", "count": false, "waiter": [0.1, 0.54], "slip": 0.54, "calm": 2.46, "wobble": 4.18, "lean": 5.2, "fall": 6.44, "steel": true, "again": {"plates": [[0, 1], [2.6, 30, 1.8]], "mood": "happy", "waiter": [4.4, 5.5], "slip": 5.5, "lean": 5.7, "fall": 6.3}}}
```

</details>

### risk_phone

<img src="../../gallery/packs/risk_phone.webp" width="200" alt="risk phone" loading="lazy">

His account as ten equal slices. The first trade put one slice in danger, now it is three; then a small dip on the line above takes those three.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "risk_phone", "params": {"had": 1.1, "high": 2.12, "won": 3.66, "first": 6.2, "now": 8.78, "sums": ["$10,000", "$1,000", "$1,100"]}}
```

All settings: `{ had: at, won: at, first: at, now: at, words: {…} } or { line: true, dip: at, size: at, loss: at }`

</details>

### small_drop

<img src="../../gallery/packs/small_drop.webp" width="200" alt="small drop" loading="lazy">

The account falls a little, but the size was three times bigger.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "small_drop", "params": {"start3": true, "line": true, "dip": 1.66, "size": 3.46, "loss": 5.92, "takes": "$3,300", "source": "Illustrative"}}
```

</details>

### plates_left

<img src="../../gallery/packs/plates_left.webp" width="200" alt="plates left" loading="lazy">

The account as ten plates on a shelf; three ordinary slips, and every slip takes three of them.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "plates_left", "params": {"slips": [0.1, 0.8, 1.48], "gone": 4.5, "calm": 5.44, "high": 8.52, "sums": ["$9,900", "$11,000"], "count": [7.06, 7.34, 7.72]}}
```

All settings: `{ slips: [3 times], gone: at, calm: at, high: at }`

</details>

### steel_plate

<img src="../../gallery/packs/steel_plate.webp" width="200" alt="steel plate" loading="lazy">

Grandma pulls one steel plate out of the shards; it falls on the table and does not break.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "steel_plate", "params": {"pull": 0.34, "ten": 2.72, "test": 3.86, "drop": 4.98, "text": "Test one!"}}
```

All settings: `{ pull: at, ten: at, test: at, drop: at, text }`

</details>

### hundred_coins

<img src="../../gallery/packs/hundred_coins.webp" width="200" alt="hundred coins" loading="lazy">

$10,000 as a tray of 100 coins of $100. One coin is the 1%; or ten wrong trades take ten coins, one after the other.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "hundred_coins", "params": {"fill": [0, 5.32], "rule": 1.5, "advice": 3.2, "one": 6.209, "value": 7.08, "sums": ["$10,000", "$100"]}}
```

All settings: `{ fill: [from, until], one: at, value: at } or { wrong: [from, until], left: at, uncle: at, grandma: at }`

</details>

### ten_wrong

<img src="../../gallery/packs/ten_wrong.webp" width="200" alt="ten wrong" loading="lazy">

Ten wrong tries in a row take only a few coins off a full board.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "ten_wrong", "params": {"uncle": 0.94, "uncle_text": "Just $100?", "grandma": 3.58, "grandma_text": "Count again!", "wrong": [4.82, 5.7], "left": 6.36}}
```

</details>

### exit_door

<img src="../../gallery/packs/exit_door.webp" width="200" alt="exit door" loading="lazy">

He buys on the floor of $100 and has a door at $95 through which he leaves; the step between them is his risk on one share.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "exit_door", "params": {"price": 0.78, "leave": 3.12, "wrong": 4.3, "risk": 5.42, "sums": ["$100", "$95", "$5"]}}
```

All settings: `{ price: at, leave: at, wrong: at, risk: at }`

</details>

### cut_hundred

<img src="../../gallery/packs/cut_hundred.webp" width="200" alt="cut hundred" loading="lazy">

The $100 note falls into twenty coins of $5, and every coin carries one share. Then all twenty are lost, and the big heap beside them has not moved.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "cut_hundred", "params": {"cut": 0.1, "shares": [1.42, 2.76], "not": 3.82, "wrong": 5.36, "lose": 6.28, "keep": 8.1, "count": 20}}
```

All settings: `{ cut: at, shares: [from, until], not: at, wrong: at, keep: at }`

</details>

### napkin_keep

<img src="../../gallery/packs/napkin_keep.webp" width="200" alt="napkin keep" loading="lazy">

Ten plates seen from above; a sleeve wipes nine of them off the table, one stays, and a pen writes on the napkin.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "napkin_keep", "params": {"cancel": 1.38, "keep": 3.14, "write": 4, "text": "$100"}}
```

All settings: `{ cancel: at, keep: at, write: at, text: "$100" }`

</details>

### wrong_plates

<img src="../../gallery/packs/wrong_plates.webp" width="200" alt="wrong plates" loading="lazy">

Ten small plates get their verdict one after the other, six wrong and four right; then they lie on a scale that does not know yet which way to go.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "wrong_plates", "params": {"marks": [1.68, 3.18], "scale": 3.94, "lose": 4.22, "ahead": 6.5}}
```

All settings: `{ marks: [from, until], scale: at, ahead: at }`

</details>

### missed_six

<img src="../../gallery/packs/missed_six.webp" width="200" alt="missed six" loading="lazy">

Six balls go wide or against the post, and still the trophy lands in her hands.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "missed_six", "params": {"misses": [0, 1.08], "cup": 2.2}}
```

All settings: `{ misses: [from, until], cup: at }`

</details>

### shootout_start

<img src="../../gallery/packs/shootout_start.webp" width="200" alt="shootout start" loading="lazy">

The goal in the lane, Sam with the whistle, ten balls for each of the two, and the trophy on a stool.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "shootout_start", "params": {"whistle": 2.4, "balls": [3.1, 4.32], "smirk": 5.66, "cup": 7.24, "text": "Score more!", "count": 10}}
```

All settings: `{ whistle: at, balls: [from, until], smirk: at, cup: at, text }`

</details>

### penalty_board

<img src="../../gallery/packs/penalty_board.webp" width="200" alt="penalty board" loading="lazy">

Ten kicks onto the goal and ten lamps. goals first or misses first; then the trophy lap, or Sam with pad and hand.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "penalty_board", "params": {"who": "uncle", "order": [1, 1, 0, 1, 0, 1, 1, 0, 1, 0], "runs": [[0.3, 3.6, 0, 9]], "marks_at": [1.9, 3, 3.86], "lap": 4.58, "moods": [[0, "smug"], [4.58, "laugh"]]}}
```

All settings: `{ who, order: [1,0,…], runs: [[from, until, first, last], …], lap: at, write: [from, until], stop: at }`

</details>

### penalty_girl

<img src="../../gallery/packs/penalty_girl.webp" width="200" alt="penalty girl" loading="lazy">

Four goals and six misses on the board, and the score card.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "penalty_girl", "params": {"who": "girl", "order": [0, 0, 1, 0, 0, 1, 0, 1, 0, 1], "runs": [[0.3, 4.32, 0, 9]], "marks_at": [1.38, 2.94, 3.72], "write": [5.42, 6.04], "stop": 6.82, "moods": [[0, "worried"], [4.32, "calm"]]}}
```

</details>

### two_rules

<img src="../../gallery/packs/two_rules.webp" width="200" alt="two rules" loading="lazy">

The trophy goes back, and two rule sheets hang side by side: what a goal pays and what a miss costs.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "two_rules", "params": {"back": 0.36, "rules": 2.04, "goal": 4.62, "miss": 6.48}}
```

All settings: `{ back: at, rules: at, goal: at, miss: at }`

</details>

### score_lift

<img src="../../gallery/packs/score_lift.webp" width="200" alt="score lift" loading="lazy">

Every goal is a green block that lifts the player, every miss an iron ball that pushes them down; the lane is zero.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "score_lift", "params": {"players": [{"who": "uncle", "x": 540, "up": [6, 1], "down": [4, 2], "ups": [1.96, 2.72], "downs": [3.9, 4.6], "done": 6.92}], "steps_at": [1.96, 2.94, 3.68, 4.6], "source": "Example: points as in the match"}}
```

All settings: `{ players: [{ who, x, up: [n, points], down: [n, points], ups: [from, until], downs: [from, until], done }], result: at, again: { players: [...] } }`

</details>

### score_lift2

<img src="../../gallery/packs/score_lift2.webp" width="200" alt="score lift2" loading="lazy">

Two players on lifts: every point moves them up or down.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "score_lift2", "params": {"players": [{"who": "uncle", "x": 280, "up": [6, 1], "down": [4, 2], "ups": [-9, -8], "downs": [-7, -6]}, {"who": "girl", "x": 790, "demo": [2.16, 3.76], "up": [4, 2], "down": [6, 1], "ups": [5.02, 5.56], "downs": [6.36, 6.86], "done": 8.26}], "steps_at": [2.16, 3.76, 4.74, 5.56, 6.36], "zero_x": 535, "source": "Example: points as in the match", "again": {"players": [{"who": "girl", "x": 790, "up": [4, 2], "down": [6, 1], "ups": [1, 2.6], "downs": [3.6, 4.8], "done": 5}, {"who": "uncle", "x": 280, "up": [6, 1], "down": [4, 2], "ups": [5.8, 7], "downs": [7.6, 8.6], "done": 8.8}]}}}
```

</details>

### heavy_misses

<img src="../../gallery/packs/heavy_misses.webp" width="200" alt="heavy misses" loading="lazy">

Six small wins against four misses; then the four grow to double weight and land.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "heavy_misses", "params": {"freeze": 0.28, "six": 1.273, "four": 1.88, "boy": 3.46, "shake": 3.62, "heavy": 5.7, "text": "6 beats 4!"}}
```

All settings: `{ freeze: at, six: at, four: at, shake: at, heavy: at, text }`

</details>

### rupee_pegs

<img src="../../gallery/packs/rupee_pegs.webp" width="200" alt="rupee pegs" loading="lazy">

The scoreboard pays in $100 notes. They land on a line one after the other, then a hand takes some away; what is left glows.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "rupee_pegs", "params": {"who": "girl", "x100": 0.18, "in": [8, 4.38, 4.74], "out": [6, 5.68, 5.9], "left": 7.56, "each": 2.4, "sums": ["$800", "$600", "$200"], "source": "Example: $100 for every point, before costs"}}
```

All settings: `{ who, x100: at, in: [n, from, until], out: [n, from, until], left: at, chase: at, weigh: at }`

</details>

### rupee_debt

<img src="../../gallery/packs/rupee_debt.webp" width="200" alt="rupee debt" loading="lazy">

Notes on a washing line, each win pinned up, then the scale shows what is owed.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "rupee_debt", "params": {"who": "uncle", "x100": -1, "in": [6, 0.1, 0.48], "out": [8, 1.66, 1.84], "left": 4.06, "sums": ["$600", "$800", "$200"], "chase": 4.88, "right": 5.56, "weigh": 7.12, "source": "Example: $100 for every point, before costs"}}
```

</details>

### toll_goalpost

<img src="../../gallery/packs/toll_goalpost.webp" width="200" alt="toll goalpost" loading="lazy">

Every kick has a fee ticket, and the goal of two points slides away; three of ten go in, minus one.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "toll_goalpost", "params": {"fee": 3.1, "away": 4.92, "order": [0, 1, 0, 0, 1, 0, 0, 1, 0, 0], "kicks": [6.36, 7.7], "result": 8.62, "sums": ["3", "1"], "source": "Example: points as in the match"}}
```

All settings: `{ fee: at, away: at, order, kicks: [from, until], result: at }`

</details>

### shrink_miss

<img src="../../gallery/packs/shrink_miss.webp" width="200" alt="shrink miss" loading="lazy">

The trophy changes hands; Max looks at his boots and at the heavy ball beside them, opens its valve, and it shrinks.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "shrink_miss", "params": {"hand": [0.2, 0.92], "boots": 1.38, "stare": 2.14, "shrink": 4.2}}
```

All settings: `{ hand: [from, until], boots: at, shrink: at }`

</details>

### borrowed_boot

<img src="../../gallery/packs/borrowed_boot.webp" width="200" alt="borrowed boot" loading="lazy">

A boot five times too big slides under him, and with it he kicks; the ball tears the goal off the ground.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "borrowed_boot", "params": {"idea": 0.92, "board": 1.98, "borrow": 2.84, "five": 3.56, "kick": 4.06, "end": 5.4}}
```

All settings: `{ idea: at, borrow: at, five: at, kick: at, end: at }`

</details>

### giant_umbrella

<img src="../../gallery/packs/giant_umbrella.webp" width="200" alt="giant umbrella" loading="lazy">

He stands safe and dry under the huge cloth; then the wind gets under it and takes him along.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "giant_umbrella", "params": {"wind": 2.46, "up": 2.62}}
```

All settings: `{ wind: at, up: at }`

</details>

### umbrella_pair

<img src="../../gallery/packs/umbrella_pair.webp" width="200" alt="umbrella pair" loading="lazy">

A small black umbrella, and beside it one five sizes wider snaps open.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "umbrella_pair", "params": {"black": 2.34, "pop": 3.78, "wider": 4.96, "brag": 6.46, "text": "More cover!"}}
```

All settings: `{ black: at, pop: at, brag: at, text }`

</details>

### cloth_test

<img src="../../gallery/packs/cloth_test.webp" width="200" alt="cloth test" loading="lazy">

Clouds push in; the wind glides past the small cloth and piles up under the big one; then all is calm again and he enjoys the shade.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "cloth_test", "params": {"clouds": 0.9, "big": 1.82, "catches": 2.22, "wave": 4.32, "calm": 5.46, "sky": 7.06}}
```

All settings: `{ clouds: at, big: at, catches: at, calm: at }`

</details>

### five_panels

<img src="../../gallery/packs/five_panels.webp" width="200" alt="five panels" loading="lazy">

The cloth from above, five wedges: one is yours, four are carried by the broker; one coin of yours, four that are not.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "five_panels", "params": {"mine": 2.32, "rest": 3.98, "five": 5.76, "one": 7.24, "four": 8.22}}
```

All settings: `{ mine: at, rest: at, five: at, one: at, four: at }`

</details>

### wind_stack

<img src="../../gallery/packs/wind_stack.webp" width="200" alt="wind stack" loading="lazy">

His $10,000 as five blocks of $2,000 beside him, the cloth above him carries $50,000. A rise puts a block on, a gust takes blocks away.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "wind_stack", "params": {"own": 0.56, "big": 2.24, "shares": 3.32, "same": 6, "times": 6.52}}
```

All settings: `{ big: at (the cloth grows; default: is big), own: at, gain: { move: at, block: at, share: at }, bear: at, losses: [[at, "−4%"], …], left: text, wizard: at, same: at, again: { … } }`

</details>

### wind_gain

<img src="../../gallery/packs/wind_gain.webp" width="200" alt="wind gain" loading="lazy">

Wind lifts the umbrella by a few percent and the stack of notes grows.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "wind_gain", "params": {"gain": {"move": 0.92, "block": 4.72, "share": 6.32}, "wizard": 2.2, "sums": ["$10,000"], "of": 3.6, "source": "Example, before costs"}}
```

</details>

### wind_loss

<img src="../../gallery/packs/wind_loss.webp" width="200" alt="wind loss" loading="lazy">

The wind turns and the stack of notes shrinks.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "wind_loss", "params": {"start_gain": true, "bear": 0.28, "losses": [[6.7, "−4%", 1, 4]], "sums": ["$2,000"], "tiny": 2.56, "storm": 5.1, "source": "Example, before costs"}}
```

</details>

### wind_wipe

<img src="../../gallery/packs/wind_wipe.webp" width="200" alt="wind wipe" loading="lazy">

One strong gust and the whole stack is gone.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "wind_wipe", "params": {"bear": 0, "losses": [[0.7, "−4%"], [1.04, "−8%"], [1.536, "−12%"], [2.58, "−16%"], [4.88, "−20%"]], "sums": ["$50,000", "$10,000"], "every": 4.88, "gone": 7.04, "source": "Example, before costs", "again": {"bear": 3.9, "big": 1.4, "own": 0.1, "losses": [[4.6, "−4%", 1], [6.9, "−20%", 4]], "gone": 7.6}}}
```

</details>

### heels_up

<img src="../../gallery/packs/heels_up.webp" width="200" alt="heels up" loading="lazy">

A gust takes one of five coins off the wet road; then close to the ground his shoes lose the road.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "heels_up", "params": {"fifth": 1.18, "catch": 2.9, "lift": 4.54}}
```

All settings: `{ fifth: at, catch: at, lift: at }`

</details>

### margin_alarm

<img src="../../gallery/packs/margin_alarm.webp" width="200" alt="margin alarm" loading="lazy">

The phone rings; the bar of his money runs to zero, two buttons, and a clock that does not wait: the broker's finger is faster.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "margin_alarm", "params": {"call": 1.44, "add": 2.66, "close": 3.86, "time": 5.64}}
```

All settings: `{ call: at, add: at, close: at, time: at }`

</details>

### gap_ladder

<img src="../../gallery/packs/gap_ladder.webp" width="200" alt="gap ladder" loading="lazy">

The price walks down its steps with a floor of zero for his money; then the step is missing, he falls through the floor, and below waits a paper: you owe.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "gap_ladder", "params": {"sums": ["$10,000"], "warn": 0.4, "gap": 2.42, "more": 3.9, "repay": 5.76, "back": 7}}
```

All settings: `{ warn: at, gap: at, more: at, repay: at }`

</details>

### over_kirana

<img src="../../gallery/packs/over_kirana.webp" width="200" alt="over kirana" loading="lazy">

He spins above the roof of the shop, both hands on the handle.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "over_kirana", "params": {"spin": 0.34, "shade": 3.26, "brakes": 4.78, "texts": ["Bigger shade!", "Terrible brakes!"]}}
```

All settings: `{ spin: at, shade: at, brakes: at, texts: [a, b] }`

</details>

### small_shelter

<img src="../../gallery/packs/small_shelter.webp" width="200" alt="small shelter" loading="lazy">

The crook of a stick pulls him down onto the verandah; the giant one lies broken in the drain; she hands him the small black one.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "small_shelter", "params": {"pull": [0.26, 1.5], "drain": 2.48, "bent": 3.42, "small": 5.12, "one": 5.68}}
```

All settings: `{ pull: [from, until], drain: at, small: at }`

</details>

### promise_sheet

<img src="../../gallery/packs/promise_sheet.webp" width="200" alt="promise sheet" loading="lazy">

A long paper: I promise to buy for lakhs; only a slice of it is cut off and paid today.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "promise_sheet", "params": {"sums": ["5×", "5x"], "limit": 0.9, "paper": 2.76, "sign": 3.36, "lakhs": 4.14, "slice": 5.18, "read": 6.7}}
```

All settings: `{ limit: at, paper: at, sign: at, lakhs: at, slice: at, read: at }`

</details>

### two_papers_door

<img src="../../gallery/packs/two_papers_door.webp" width="200" alt="two papers door" loading="lazy">

One door, two papers. Sam hangs on a chain, Maya walks away.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "two_papers_door", "params": {"lock": 2.32, "leave": 3.18, "same": [0, 1.04], "again": {"split": 0.2, "split_out": 1.2, "lock": 1.3, "must": 1.9, "may": 2.5, "fee": 2.9, "seller": 4, "leave": 99, "stay": true}}}
```

All settings: `{ lock: at, leave: at, again: { split, must, may, fee, seller … seconds } }`

</details>

### flat_for_sale

<img src="../../gallery/packs/flat_for_sale.webp" width="200" alt="flat for sale" loading="lazy">

Grandma with the key in front of her flat; three calendar pages; the price; and two papers are pinned on the door.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "flat_for_sale", "params": {"key": 0.4, "months": 1.14, "price": 2.62, "buyers": 4.08, "papers": 5.74, "source": "Example with round numbers"}}
```

All settings: `{ key: at, months: at, price: at, buyers: at, papers: at }`

</details>

### must_paper

<img src="../../gallery/packs/must_paper.webp" width="200" alt="must paper" loading="lazy">

He signs without a fee, and with the last stroke a chain closes around his wrist.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "must_paper", "params": {"fee": 1.88, "sign": 3, "price": 4.18, "free": 5.78, "laugh": 7.24, "source": "Example with round numbers"}}
```

All settings: `{ fee: at, sign: at, price: at, free: at, laugh: at }`

</details>

### may_paper

<img src="../../gallery/packs/may_paper.webp" width="200" alt="may paper" loading="lazy">

$50,000 go to Grandma, and Maya gets a paper with a switch: yes or no.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "may_paper", "params": {"pay": 1.02, "right": 3.78, "price": 4.32, "not": 5.6, "choice": 6.44, "source": "Example with round numbers"}}
```

All settings: `{ pay: at, right: at, not: at, choice: at }`

</details>

### flat_lift

<img src="../../gallery/packs/flat_lift.webp" width="200" alt="flat lift" loading="lazy">

The flat on a lift beside a price rule from 40 to 60K. Months fly off, then it sinks or rises; the promised price stays as a line at 50.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "flat_lift", "params": {"months": [0.1, 0.76], "to": 40, "move": 2.78, "sum": 3.2, "sale": 4.4, "source": "Example with round numbers"}}
```

All settings: `{ months: [from, until], to: 40|60, move: at, sale: at, buys: at, gain: at, start }`

</details>

### flat_rise

<img src="../../gallery/packs/flat_rise.webp" width="200" alt="flat rise" loading="lazy">

The flat rises on a price scale far above the agreed line.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "flat_rise", "params": {"to": 60, "move": 2.1, "sum": 2.58, "buys": 4.14, "at": 4.52, "gain": 6.12, "source": "Example with round numbers"}}
```

</details>

### bundle_deal

<img src="../../gallery/packs/bundle_deal.webp" width="200" alt="bundle deal" loading="lazy">

What one pays and what the flat is worth, as bundles of $10K side by side; the difference falls, or flies to her.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "bundle_deal", "params": {"who": "boy", "pays": 5, "worth": 4, "chained": true, "pay": [0.18, 0.98], "show": 2.04, "diff": 3.66, "down": 4.26, "free": 4.94, "costly": 5.78, "sums": ["$50K"], "source": "Example with round numbers"}}
```

All settings: `{ who, pays: 5, worth: 4|6, pay: [from, until], show: at, diff: at, fee: at, chained: true, end: at, last: text }`

</details>

### bundle_gain

<img src="../../gallery/packs/bundle_gain.webp" width="200" alt="bundle gain" loading="lazy">

What is paid and what it is worth, as two stacks of bundles; the difference glows.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "bundle_gain", "params": {"who": "girl", "uses": 0.66, "pays": 5, "worth": 6, "pay": [1.7, 1.88], "show": 3.3, "sixty": 3.52, "diff": 4.02, "fee": 5.38, "end": 6.92, "sums": ["$50K", "$60K"], "source": "Example with round numbers"}}
```

</details>

### drop_paper

<img src="../../gallery/packs/drop_paper.webp" width="200" alt="drop paper" loading="lazy">

She lets go of the paper, it sails into the bin, and outside she buys for 40.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "drop_paper", "params": {"look": 0.92, "drop": 2.12, "buys": 3, "lose": 5.24, "all": 4.6, "source": "Example with round numbers"}}
```

All settings: `{ look: at, drop: at, buys: at, lose: at }`

</details>

### who_paid

<img src="../../gallery/packs/who_paid.webp" width="200" alt="who paid" loading="lazy">

A tall pile of money without an owner; the light goes on: Grandma. One small note came into her box, the tall pile went out.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "who_paid", "params": {"who": 0.16, "she": 2.8, "sold": 4, "easy": 5.22, "money": 6.46, "jump": 7.9, "sums": ["$9.5K"], "source": "Example with round numbers"}}
```

All settings: `{ who: at, she: at, sold: at, easy: at, jump: at }`

</details>

### paper_names

<img src="../../gallery/packs/paper_names.webp" width="200" alt="paper names" loading="lazy">

Both papers get their market name; behind the option stands the one who sold it, with a rock.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "paper_names", "params": {"market": 0.3, "future": 1.82, "option": 3.32, "sells": 4.6, "risk": 6.2}}
```

All settings: `{ market: at, future: at, option: at, sells: at, risk: at }`

</details>

### dark_windows

<img src="../../gallery/packs/dark_windows.webp" width="200" alt="dark windows" loading="lazy">

A house with ten windows, in each one a trader; after costs nine lights go out.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "dark_windows", "params": {"count": [0, 4.68], "regulator": 1.1, "traders": 2.96, "costs": 4.68, "out": [4.68, 6.88], "number": 5.34, "lost": 6.88, "nine": 8.2, "source": "Example numbers"}}
```

All settings: `{ count: [from, until], costs: at, out: [from, until], number: at, nine: at }`

</details>

### must_or_may

<img src="../../gallery/packs/must_or_may.webp" width="200" alt="must or may" loading="lazy">

The pen comes down on the table, and a magnifying glass stops on one word of each paper.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "must_or_may", "params": {"pen": 1.7, "sigh": 2.46, "read": 3.92, "must": 4.86, "may": 5.36}}
```

All settings: `{ pen: at, read: at, must: at, may: at }`

</details>

### clock_eats

<img src="../../gallery/packs/clock_eats.webp" width="200" alt="clock eats" loading="lazy">

Maya’s paper beside a clock with a mouth; it bites pieces off the paper, day after day.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "clock_eats", "params": {"paper": 0.62, "months": 1.5, "first": 3.06, "bites": [1.78, 5.15]}}
```

All settings: `{ paper: at, months: at, first: at, bites: [from, until] }`

</details>

### ticket_melts

<img src="../../gallery/packs/ticket_melts.webp" width="200" alt="ticket melts" loading="lazy">

The ticket beside a clock; the hands run, the price runs down, at nine it is grey paper.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "ticket_melts", "params": {"clock": [[0, 5], [2.02, 5.02], [2.9, 5.4], [3.02, 9]], "price": [[0, 300], [2.9, 300], [3.02, 60], [3.72, 0]], "paper": 3.72, "at": [2.9, 3.88], "again": {"clock": [[0, 5], [4.9, 9]], "price": [[0, 300], [1.2, 260], [3.2, 80], [4.6, 0]], "paper": 4.6}}}
```

All settings: `{ clock: [[at, hour], …], price: [[at, rupees], …], paper: at, again: { …, unfold: at, names: [3 times] } }`

</details>

### stuck_lane

<img src="../../gallery/packs/stuck_lane.webp" width="200" alt="stuck lane" loading="lazy">

His scooter in a jam, the ticket in the air, the cinema far behind.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "stuck_lane", "params": {"ticket": 0.66, "show": 2.5, "jam": 3.52, "cool": 5.08, "stays": 6.74, "text": "No problem!", "sums": ["6 PM"]}}
```

All settings: `{ ticket: at, show: at, jam: at, cool: at, stays: at, text }`

</details>

### cannot_melt

<img src="../../gallery/packs/cannot_melt.webp" width="200" alt="cannot melt" loading="lazy">

Popcorn and a ticket held to the light: the printed 300 does not drip. Behind them a watch taps.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "cannot_melt", "params": {"corn": 0.48, "sure": 2.2, "paper": 3.06, "printed": 3.42, "melt": 5.12, "taps": 6.2, "text": "Sure, bro!"}}
```

All settings: `{ corn: at, paper: at, printed: at, melt: at, taps: at, text }`

</details>

### price_offer

<img src="../../gallery/packs/price_offer.webp" width="200" alt="price offer" loading="lazy">

Ten minutes before the show. A buyer's hand first holds 300 back, then puts 80 down; later a fan's hands go up to 500.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "price_offer", "params": {"clock": [[0, 5.66], [0.32, 5.834], [8.52, 5.87]], "to": "$80", "minutes": 2.26, "rush": 4.1, "drop": 7.08, "sums": ["5:50", "$300"]}}
```

All settings: `{ clock: [[at, hour], …], from: "$300", to: "$80", drop: at, minutes: at, text, star: at, full: at, hands: at }`

</details>

### star_jump

<img src="../../gallery/packs/star_jump.webp" width="200" alt="star jump" loading="lazy">

The hall sells out and the price on the cinema ticket jumps.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "star_jump", "params": {"yes": 2.26, "star": 3.48, "full": 5.02, "hands": 7.1, "fans": 6.18, "to": "$500", "source": "Example: suppose the hall sells out"}}
```

</details>

### credits_roll

<img src="../../gallery/packs/credits_roll.webp" width="200" alt="credits roll" loading="lazy">

Inside the hall: empty chairs, the names run over the screen, the clock goes from six to nine and his ticket fades out.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "credits_roll", "params": {"clock": [[0, 5.84], [1.92, 6], [3.04, 6.6], [3.26, 9], [4.42, 9.05]], "from": 1.92, "credits": 4.42, "fine": 5.62, "film": 6.5, "zero": 8.14, "sums": ["6 PM", "9 PM"]}}
```

All settings: `{ clock: [[at, hour], …], credits: at, fine: at, zero: at }`

</details>

### ticket_words

<img src="../../gallery/packs/ticket_words.webp" width="200" alt="ticket words" loading="lazy">

The ticket fills the picture and each part gets its market word.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "ticket_words", "params": {"option": 0.68, "seat": 1.68, "strike": 2.48, "price": 3.72, "premium": 5.12, "show": 6.16, "expiry": 6.78, "source": "Example with a cinema ticket"}}
```

All settings: `{ option: at, seat: at, strike: at, price: at, premium: at, show: at, expiry: at }`

</details>

### queue_grows

<img src="../../gallery/packs/queue_grows.webp" width="200" alt="queue grows" loading="lazy">

A price line climbs towards the door of the hall before the clock is round; the queue for his ticket grows, and its price with it.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "queue_grows", "params": {"moves": [2.76, 3.66], "expiry": 4.06, "more": 4.92, "costs": 6.76, "same": 1.44, "source": "Illustrative"}}
```

All settings: `{ moves: [from, until], expiry: at, more: at, costs: at }`

</details>

### hourglass_note

<img src="../../gallery/packs/hourglass_note.webp" width="200" alt="hourglass note" loading="lazy">

A flat price line that does not move; below it the premium lies in an hourglass and runs out grain by grain.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "hourglass_note", "params": {"flat": 0.78, "one": 1.58, "clock": 2.48, "decay": 4.66, "eats": 6.24, "end": 7.18, "source": "Illustrative"}}
```

All settings: `{ flat: at, clock: at, decay: at, eats: at }`

</details>

### loss_shield

<img src="../../gallery/packs/loss_shield.webp" width="200" alt="loss shield" loading="lazy">

Arrows of loss fly at the buyer; a ticket is the shield, and nothing gets past $300.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "loss_shield", "params": {"shield": 0.88, "walk": 1.76, "most": 2.64, "never": 5.42, "paid": 3.6, "source": "Example with a cinema ticket"}}
```

All settings: `{ shield: at, walk: at, most: at, never: at }`

</details>

### ticket_counter

<img src="../../gallery/packs/ticket_counter.webp" width="200" alt="ticket counter" loading="lazy">

Behind the glass sits the seller: $300 slide in; then the crowd pushes and a rock hangs over the counter.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "ticket_counter", "params": {"counter": 1.06, "took": 2.6, "explodes": 4.78, "risk": 6.66, "promise": 7.78, "source": "Example with a cinema ticket"}}
```

All settings: `{ counter: at, took: at, explodes: at, risk: at }`

</details>

### stub_boat

<img src="../../gallery/packs/stub_boat.webp" width="200" alt="stub boat" loading="lazy">

The grey ticket folds itself into a boat and floats in a puddle; beside it an empty popcorn box.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "stub_boat", "params": {"fold": [1.66, 3.64], "tiny": 3.44, "box": 5.4, "stares": 4.84, "sigh": 6.84, "text": "Great movie!", "sums": ["9:05", "$300"]}}
```

All settings: `{ fold: [from, until], box: at, sigh: at, text }`

</details>

### giant_valve

<img src="../../gallery/packs/giant_valve.webp" width="200" alt="giant valve" loading="lazy">

A small clock on the wall; then the wall opens on a huge valve wheel, a hand turns it, and the houses of Mumbai shake.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "giant_valve", "params": {"small": 0.62, "who": 2.04, "valve": 2.88, "wash": 3.26, "shakes": 3.88, "mumbai": 4.86}}
```

All settings: `{ small: at, who: at, valve: at, shakes: at }`

</details>

### valve_ripple

<img src="../../gallery/packs/valve_ripple.webp" width="200" alt="valve ripple" loading="lazy">

The tank of Washington on one side of the globe, a pipe over the sea, the tap of Mumbai on the other side.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "valve_ripple", "params": {"turn": 0.4, "change": 2.1, "to": 0.05, "mumbai": 2.62, "again": {"from": 1, "to": 0.05, "turn": 0.6, "change": 1.2, "dollars": [1.3, 2.5], "boards": 2, "wave": 2.75}}}
```

All settings: `{ turn: at, change: at, to: 0..1 (how much runs after), again: { …, dollars: [from, until], boards: at, wave: at } }`

</details>

### thin_trickle

<img src="../../gallery/packs/thin_trickle.webp" width="200" alt="thin trickle" loading="lazy">

Only a thread of water comes out of her brass tap; who touched it? Behind the window stands the tank of the colony.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "thin_trickle", "params": {"turns": 1.72, "thin": 3.42, "who": 4.26, "shrug": 5.98, "tank": 7.12, "text": "Who touched it?"}}
```

All settings: `{ turns: at, thin: at, who: at, tank: at, text }`

</details>

### fed_phone

<img src="../../gallery/packs/fed_phone.webp" width="200" alt="fed phone" loading="lazy">

The news on his phone, and a globe: a long dotted way from Washington to one small kitchen.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "fed_phone", "params": {"relax": 2.08, "meeting": 3.16, "away": 4.3, "half": 4.76, "room": 6.44}}
```

All settings: `{ meeting: at, away: at, room: at, text }`

</details>

### world_tank

<img src="../../gallery/packs/world_tank.webp" width="200" alt="world tank" loading="lazy">

The tank grows until it is higher than everything; its valve is the interest rate, and on the loan of dollars hangs a price.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "world_tank", "params": {"fed": 0.74, "biggest": 1.76, "valve": 3.76, "rate": 4.28, "price": 6.28, "borrow": 6.7}}
```

All settings: `{ fed: at, biggest: at, valve: at, rate: at, price: at }`

</details>

### valve_tight

<img src="../../gallery/packs/valve_tight.webp" width="200" alt="valve tight" loading="lazy">

A hand closes the valve; the price of a dollar loan climbs, and the pile of money parked in America grows faster.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "valve_tight", "params": {"tight": 0.78, "costlier": 2.28, "parked": 3.68, "more": 5.14}}
```

All settings: `{ tight: at, costlier: at, parked: at, more: at }`

</details>

### dollars_home

<img src="../../gallery/packs/dollars_home.webp" width="200" alt="dollars home" loading="lazy">

A belt in Mumbai: shares go in, rupees come out, turn into dollars, and the dollars fly home.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "dollars_home", "params": {"pull": 0.8, "sell": 2.88, "rupees": 4.64, "dollars": 5.04, "wire": 5.76}}
```

All settings: `{ pull: at, sell: at, rupees: at, dollars: at, wire: at }`

</details>

### three_taps

<img src="../../gallery/packs/three_taps.webp" width="200" alt="three taps" loading="lazy">

The pipe arrives in Mumbai with three taps: rupee, loans, shares; the pressure falls and each one shows it.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "three_taps", "params": {"hit": 0.6, "fewer": 1.58, "rupee": 3.26, "bills": 5.5, "shares": 6.4, "pressure": 7.14}}
```

All settings: `{ hit: at, rupee: at, bills: at, shares: at, pressure: at }`

</details>

### flow_out

<img src="../../gallery/packs/flow_out.webp" width="200" alt="flow out" loading="lazy">

The valve opens, and dollars run through a fan of pipes to many markets, one of them India.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "flow_out", "params": {"loose": 0.56, "flow": 1.62, "rush": 4.56, "globe": 5.82, "india": 6.46}}
```

All settings: `{ loose: at, flow: at, rush: at, india: at }`

</details>

### easy_code

<img src="../../gallery/packs/easy_code.webp" width="200" alt="easy code" loading="lazy">

His notebook with two lines: valve tight, arrow down; valve loose, arrow up; and a proud stamp.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "easy_code", "params": {"easy": 0.74, "tight": 2.9, "down": 3.66, "loose": 4.98, "up": 5.7, "code": 6.64}}
```

All settings: `{ tight: at, down: at, loose: at, up: at, code: at }`

</details>

### dry_splash

<img src="../../gallery/packs/dry_splash.webp" width="200" alt="dry splash" loading="lazy">

Many eyes on one valve for weeks; then his phone lies under the dry tap, and the water comes as a jet.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "dry_splash", "params": {"watch": 2.28, "weeks": 3.2, "bets": 4.18, "drop": 4.8, "holds": 5.74, "dry": 6.74, "rush": 8.4}}
```

All settings: `{ watch: at, weeks: at, bets: at, holds: at, dry: at, rush: at }`

</details>

### small_surprise

<img src="../../gallery/packs/small_surprise.webp" width="200" alt="small surprise" loading="lazy">

A dial: everybody planned for tight; the needle stops a little before it, and that little gap sends a wave through the street.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "small_surprise", "params": {"planned": 0.62, "softer": 2.9, "floods": 3.86, "tiny": 5.32, "more": 6.76}}
```

All settings: `{ planned: at, softer: at, floods: at, tiny: at, more: at }`

</details>

### kettle_full

<img src="../../gallery/packs/kettle_full.webp" width="200" alt="kettle full" loading="lazy">

The tap runs steady into her kettle; he rubs his phone dry with her towel; on it stands: valve turned. Water: ?

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "kettle_full", "params": {"fills": 0.28, "steady": 2.04, "dries": 3.56, "towel": 4.78, "only": 7.16, "turned": 8.2, "not": 9.3, "water": 9.76}}
```

All settings: `{ fills: at, steady: at, dries: at, only: at, not: at }`

</details>

### same_phone

<img src="../../gallery/packs/same_phone.webp" width="200" alt="same phone" loading="lazy">

The rupee rolls out of the pipe; then a phone under glass that stays the same while its price tag climbs.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "same_phone", "params": {"pipe": 0.92, "rupee": 2.64, "phone": 3.96, "same": 4.68, "more": 5.4}}
```

All settings: `{ pipe: at, rupee: at, phone: at, same: at, more: at }`

</details>

### tag_flip

<img src="../../gallery/packs/tag_flip.webp" width="200" alt="tag flip" loading="lazy">

The phone from behind, four screws light up one after the other, all there; only its price tag flips.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "tag_flip", "params": {"changed": 0.76, "screw": 1.96, "cost": 3.36, "year": 3.9, "was": "$$", "now": "$$$"}}
```

All settings: `{ changed: at, screw: at, cost: at, year: at, was, now }`

</details>

### counter_slam

<img src="../../gallery/packs/counter_slam.webp" width="200" alt="counter slam" loading="lazy">

Two boxes with the same chip on the glass counter, one tag higher; his fist makes them jump; then five cards WHY?

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "counter_slam", "params": {"slam": 0.22, "box": 1.9, "chips": 2.38, "price": 3.04, "greedy": 4.56, "laughs": 6.42, "why": 7.16, "n5": 7.54, "text": "Greedy shop!", "n": "five"}}
```

All settings: `{ slam: at, box: at, chips: at, price: at, greedy: at, laughs: at, why: at, text }`

</details>

### same_cut

<img src="../../gallery/packs/same_cut.webp" width="200" alt="same cut" loading="lazy">

Two towers of price: the slice of the shop is equally high in both; the part paid in dollars has grown.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "same_cut", "params": {"why": 0, "profit": 2.06, "no": 2.94, "same": 4.46, "cut": 4.7, "dollars": 5.92, "abroad": 6.46, "n": "one"}}
```

All settings: `{ why: at, profit: at, same: at, dollars: at, abroad: at }`

</details>

### fewer_cents

<img src="../../gallery/packs/fewer_cents.webp" width="200" alt="fewer cents" loading="lazy">

A money machine: one rupee goes in and four cents fall out; the dollars behind the glass run short, and the next rupee brings only two.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "fewer_cents", "params": {"why": 0, "dollar": 1.5, "harder": 4, "rupee": 5.34, "cents": 6.3, "n": "two", "one": "One", "source": "Illustrative"}}
```

All settings: `{ why: at, harder: at, rupee: at, cents: at }`

</details>

### train_fare

<img src="../../gallery/packs/train_fare.webp" width="200" alt="train fare" loading="lazy">

The platform with the dollar train: buyers stream in, seats fill, and the fare board jumps.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "train_fare", "params": {"why": 0, "chasing": 1.78, "platform": 4.12, "train": 5.5, "seats": 6.62, "watch": 7.94, "fares": ["$10", "$12", "$14"], "n": "three", "one": "One", "source": "Illustrative fares, not real rates", "crowd": [0, 1.78], "again": {"crowd": [0.3, 2.6], "seats": 3.4, "watch": 3.2, "watch2": 5.6, "coach": 6.6, "calm": 7.4}}}
```

All settings: `{ train: at, seats: at, watch: at, fares: ['$10', '$12'], again: { crowd: [from, to], seats, watch, watch2, coach: at, calm: at } }`

</details>

### seats_go

<img src="../../gallery/packs/seats_go.webp" width="200" alt="seats go" loading="lazy">

Twelve dollar seats from the front; oil, phones and parts sit down one after the other, until one seat is left.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "seats_go", "params": {"seat": 0.76, "oil": 2.72, "phones": 3.14, "parts": 3.54, "line": 4.04, "shrink": 6}}
```

All settings: `{ seat: at, oil: at, phones: at, parts: at, line: at, shrink: at }`

</details>

### squeeze_top

<img src="../../gallery/packs/squeeze_top.webp" width="200" alt="squeeze top" loading="lazy">

The platform from above: heads, more heads, suitcases of the funds; it gets tight, and the fare is pushed up.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "squeeze_top", "params": {"funds": 0.6, "out": 1.42, "squeeze": 2.74, "demand": 4.7, "upward": 6.36, "fares": ["$12", "$14"], "source": "Illustrative fares, not real rates"}}
```

All settings: `{ funds: at, squeeze: at, demand: at, upward: at, fares: [a, b] }`

</details>

### seats_open

<img src="../../gallery/packs/seats_open.webp" width="200" alt="seats open" loading="lazy">

Goods, software and shares of India go out; for each of them dollars climb into the train; seats open and the rupee rises.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "seats_open", "params": {"flip": 0.1, "buyers": 1.8, "goods": 2.64, "software": 3.2, "shares": 3.96, "more": 4.68, "open": 6.32, "gains": 7.4}}
```

All settings: `{ flip: at, goods: at, software: at, shares: at, more: at, open: at, gains: at }`

</details>

### price_wall

<img src="../../gallery/packs/price_wall.webp" width="200" alt="price wall" loading="lazy">

A brick wall with FIXED on it; at `price` it breaks, and behind it a price tag swings up and down on a line.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "price_wall", "params": {"why": 0.88, "move": 2.84, "fixed": 4.44, "shakes": 5.7, "price": 7.68, "wall": 8.3, "n": "four"}}
```

All settings: `{ why: at, move: at, fixed: at, price: at, wall: at }`

</details>

### reserve_shed

<img src="../../gallery/packs/reserve_shed.webp" width="200" alt="reserve shed" loading="lazy">

A block of ice comes over the fare board, and does not fit; then the shutter of the BANK shed goes up: spare coaches full of dollars.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "reserve_shed", "params": {"why": 0.36, "freeze": 2.26, "hold": 4.08, "reserve": 4.4, "spare": 5.56, "fares": ["$14"], "n": "five", "source": "Illustrative fares, not real rates"}}
```

All settings: `{ why: at, freeze: at, hold: at, reserve: at, spare: at, fares: ['$14'] }`

</details>

### swing_coach

<img src="../../gallery/packs/swing_coach.webp" width="200" alt="swing coach" loading="lazy">

The fare hangs on a spring over a crowded train and jumps wildly; the BANK coach rolls in and couples on, the jumps get small; a padlock comes and goes again.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "swing_coach", "params": {"panic": 0.26, "roll": 2.66, "coach": 3.4, "slow": 3.92, "still": 5.42, "lock": 6.38, "fares": ["$13", "$15", "$11"], "source": "Illustrative fares, not real rates"}}
```

All settings: `{ panic: at, roll: at, slow: at, lock: at, fares: [a, b, c] }`

</details>

### toy_train

<img src="../../gallery/packs/toy_train.webp" width="200" alt="toy train" loading="lazy">

In front of the shop: the seller grins behind his counter, he says sorry; in the window a toy train full of buyers goes round.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "toy_train", "params": {"sorry": 1.24, "seller": 2.38, "profit": 3.14, "grandma": 4.44, "train": 5.86, "text": "Sorry!"}}
```

All settings: `{ sorry: at, seller: at, profit: at, grandma: at, train: at, text }`

</details>

### no_boss

<img src="../../gallery/packs/no_boss.webp" width="200" alt="no boss" loading="lazy">

The rupee stands on INDIA, the dollar on AMERICA; then a record of light comes that stands on nothing; country, bank, boss: crossed out.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "no_boss", "params": {"rupees": 0.1, "dollars": 1.58, "next": 3.1, "digital": 3.78, "country": 4.92, "bank": 5.48, "boss": 6.1}}
```

All settings: `{ rupees: at, dollars: at, digital: at, country: at, bank: at, boss: at }`

</details>

### no_boss_book

<img src="../../gallery/packs/no_boss_book.webp" width="200" alt="no boss book" loading="lazy">

Cap and umpire hat are crossed out; then an eraser goes for the page, and all the other books snap at it.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "no_boss_book", "params": {"captain": 0.2, "umpire": 1.34, "cheat": 2.92}}
```

All settings: `{ captain: at, umpire: at, cheat: at }`

</details>

### who_scores

<img src="../../gallery/packs/who_scores.webp" width="200" alt="who scores" loading="lazy">

Bat and ball in the lane; captain, boss, umpire do not exist; who holds the scorebook? Eleven books go up.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "who_scores", "params": {"lane": 0, "captain": 1.98, "boss": 2.84, "umpire": 3.54, "asks": 4.62, "smiles": 6.7, "holds": 5.02, "nobody": 7.74, "every": 8}}
```

All settings: `{ lane: at, captain: at, boss: at, umpire: at, holds: at, nobody: at, every: at }`

</details>

### eleven_pens

<img src="../../gallery/packs/eleven_pens.webp" width="200" alt="eleven pens" loading="lazy">

Eleven books, eleven pens; the ball flies for 4, and all write the same 4; then lines tie them together.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "eleven_pens", "params": {"over": 0.1, "hits": 3.52, "runs": 1.98, "pens": 4.6, "match": 6.14, "sums": ["Eleven", "4", "4."], "again": {"over": -2, "hits": -9, "pens": 1.6, "match": 3, "fake": 3.9, "block": 5.3, "mine": 6.3, "cap": 6.9}}}
```

All settings: `{ over: at, hits: at, pens: at, match: at, again: { …, fake: at, block: at, mine: at, cap: at } }`

</details>

### forty_four

<img src="../../gallery/packs/forty_four.webp" width="200" alt="forty four" loading="lazy">

Behind the scooter a hand writes one more 4 beside the 4; the grin; and a hand stretched out for the trophy.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "forty_four", "params": {"sneaks": 0.26, "scratches": 1.86, "four": 2.94, "fake": 3.28, "easy": 4.22, "trophy": 6.84}}
```

All settings: `{ sneaks: at, scratches: at, fake: at, easy: at, trophy: at }`

</details>

### ten_to_one

<img src="../../gallery/packs/ten_to_one.webp" width="200" alt="ten to one" loading="lazy">

Ten books with a 4 stand round one with 44; the count is ten to one; his page is crushed and falls into the bin.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "ten_to_one", "params": {"snap": 0.76, "reads": 3, "only": 3.68, "outvoted": 5.44, "ten": 6.26, "fake": 7.08, "trash": 8.24, "sums": ["Ten", "ten to one", "4", "4.", "44", "44."]}}
```

All settings: `{ snap: at, reads: at, only: at, outvoted: at, ten: at, fake: at, trash: at }`

</details>

### world_books

<img src="../../gallery/packs/world_books.webp" width="200" alt="world books" loading="lazy">

Computers round the globe, each with the same page; in the middle no master file; whoever changes one, is changed back.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "world_books", "params": {"shared": 0.88, "computers": 2.34, "nobody": 3.74, "master": 4.3, "edit": 6.02, "page": 6.74}}
```

All settings: `{ shared: at, computers: at, nobody: at, edit: at, page: at }`

</details>

### page_chain

<img src="../../gallery/packs/page_chain.webp" width="200" alt="page chain" loading="lazy">

A filled page folds into a block, a chain ties it to the one before; a clock of 10 minutes; computers race, and the next block is sealed.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "page_chain", "params": {"page": 0.54, "block": 1.08, "chained": 1.3, "ten": 3.32, "race": 4.78, "check": 5.34, "seal": 6.44}}
```

All settings: `{ page: at, block: at, chained: at, ten: at, race: at, seal: at }`

</details>

### mining_prize

<img src="../../gallery/packs/mining_prize.webp" width="200" alt="mining prize" loading="lazy">

Three checkers hack at the same block; one gets through first, and new coins fall to that one: 3.125 per block.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "mining_prize", "params": {"race": 0.54, "mining": 1.14, "winning": 2.12, "earns": 2.7, "april": 4.2, "reward": 6.16, "perblock": 7.6, "y": "2020"}}
```

All settings: `{ race: at, mining: at, winning: at, earns: at, april: at, reward: at }`

</details>

### hard_cap

<img src="../../gallery/packs/hard_cap.webp" width="200" alt="hard cap" loading="lazy">

A glass tube fills with coins until a slab of steel: 21 million, not one more; the printing press beside it gets a cross.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "hard_cap", "params": {"rule": 0.7, "never": 2.76, "million": 3.56, "print": 5.96, "pages": 6.5}}
```

All settings: `{ rule: at, never: at, million: at, print: at }`

</details>

### no_net

<img src="../../gallery/packs/no_net.webp" width="200" alt="no net" loading="lazy">

The coin balances on a rope; the net under it falls away; bank and government are only outlines; then only the hand of the next buyer decides.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "no_net", "params": {"boss": 0.5, "net": 1.88, "no": 1.28, "bank": 2.9, "government": 3.54, "value": 5.48, "buyer": 6.78}}
```

All settings: `{ boss: at, net: at, bank: at, government: at, value: at, buyer: at }`

</details>

### lost_key

<img src="../../gallery/packs/lost_key.webp" width="200" alt="lost key" loading="lazy">

A wild swing on a line; then the secret key falls through a grating; the helpline is dead, the reset button does nothing.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "lost_key", "params": {"swings": 0.72, "sudden": 1.74, "lose": 3, "key": 3.64, "helpline": 4.66, "reset": 6.18}}
```

All settings: `{ swings: at, sudden: at, lose: at, key: at, helpline: at, reset: at }`

</details>

### real_four

<img src="../../gallery/packs/real_four.webp" width="200" alt="real four" loading="lazy">

His pen flies into the bin; a pencil writes the true 4 into his book, and the others hold theirs beside it.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "real_four", "params": {"tosses": 1.12, "copies": 2.38, "four": 3, "cheat": 3.96, "laughs": 5.56, "text": "Hard to cheat a whole team!"}}
```

All settings: `{ tosses: at, copies: at, four: at, cheat: at, laughs: at, text }`

</details>

### exit_toll

<img src="../../gallery/packs/exit_toll.webp" width="200" alt="exit toll" loading="lazy">

A man between two coins drops through a trap door; then a gate at the exit: every paper TRADE that passes pays one coin into a quiet hand.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "exit_toll", "params": {"middleman": 1.32, "stock": 2.64, "gate": 4.6, "tax": 5.66, "trade": 6.44}}
```

All settings: `{ middleman: at, stock: at, gate: at, tax: at, trade: at }`

</details>

### gone_twenty

<img src="../../gallery/packs/gone_twenty.webp" width="200" alt="gone twenty" loading="lazy">

Two equal signs, in and out; the pile of money loses two coins that burn up into nothing.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "gone_twenty", "params": {"sold": 0.12, "bought": 1.34, "yet": 2.12, "vanished": 2.86, "sums": ["$20", "$100"]}}
```

All settings: `{ sold: at, bought: at, vanished: at, sums }`

</details>

### loud_phone

<img src="../../gallery/packs/loud_phone.webp" width="200" alt="loud phone" loading="lazy">

His phone on the counter: bought 100 at $100, one night later sold 100 at $100, result −$20; he yells.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "loud_phone", "params": {"slams": 0.26, "bought": 2.5, "next": 5.18, "sold": 4.66, "stole": 7.34, "yells": 8.52, "text": "They stole $20!", "sums": ["100", "$100", "$20"]}}
```

All settings: `{ slams: at, bought: at, next: at, sold: at, stole: at, yells: at, text }`

</details>

### gate_twice

<img src="../../gallery/packs/gate_twice.webp" width="200" alt="gate twice" loading="lazy">

Through the frame of the shop door one sees the highway; the car goes through one gate, and through a second.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "gate_twice", "params": {"door": 1.22, "highway": 1.9, "robbed": 2.98, "booth": 4.46, "twice": 5.44, "again": {"gate1": 2, "gate2": 3.2, "other": 3.6, "ask": 6}}}
```

All settings: `{ door: at, highway: at, robbed: at, booth: at, twice: at, again: { gate1, gate2, other, ask } } : in the replay coins fall, other lanes appear above, and nobody asks.`

</details>

### stt_line

<img src="../../gallery/packs/stt_line.webp" width="200" alt="stt line" loading="lazy">

The receipt unrolls, three letters step out of it and get their full names; then the coin goes from the gate of the exchange to the government.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "stt_line", "params": {"opens": 0.24, "three": 1.44, "stt": 2.62, "s": 3.02, "t1": 3.4, "t2": 3.9, "exchange": 5, "gate": 6, "government": 6.64, "n": "three"}}
```

All settings: `{ opens: at, three: at, stt: at, s: at, t1: at, t2: at, exchange: at, government: at }`

</details>

### two_coins

<img src="../../gallery/packs/two_coins.webp" width="200" alt="two coins" loading="lazy">

A load of $10,000 goes through BUY 0.1% and SELL 0.1%; each gate takes $10; below the sum is laid.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "two_coins", "params": {"worth": 1.44, "first": 3.42, "in": 5.02, "second": 5.66, "out": 7.18, "ten": 8.18, "ten2": 8.74, "twenty": 10.24, "source": "Example numbers"}}
```

All settings: `{ worth: at, first: at, in: at, second: at, out: at, ten: at, ten2: at, twenty: at }`

</details>

### one_barrier

<img src="../../gallery/packs/one_barrier.webp" width="200" alt="one barrier" loading="lazy">

Two lanes from above: the long way with a barrier in and out, the fast lane with only one at the exit; its coin is smaller; a sign FREE is crossed out.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "one_barrier", "params": {"same": 0.98, "fast": 2.3, "only": 3.46, "barrier": 4.46, "smaller": 6, "free": 7.68}}
```

All settings: `{ same: at, fast: at, only: at, barrier: at, smaller: at, free: at }`

</details>

### big_truck

<img src="../../gallery/packs/big_truck.webp" width="200" alt="big truck" loading="lazy">

The truck with futures of $16.25K stops at the bar; the counter runs up to $812.5, only then it opens.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "big_truck", "params": {"truck": 0.44, "sits": 1.92, "futures": 3.06, "lakh": 4.28, "sells": 6.44, "gate": 7.2, "opens": 7.36, "toll": 8.2, "source": "Example numbers"}}
```

All settings: `{ truck: at, sits: at, futures: at, lakh: at, sells: at, gate: at, opens: at, toll: at }`

</details>

### sign_flip

<img src="../../gallery/packs/sign_flip.webp" width="200" alt="sign flip" loading="lazy">

A road sign as big as the picture: 0.02% turns to 0.05% in April 2026, and beside it the bar grows two and a half times; he drives past with his eyes on the phone.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "sign_flip", "params": {"not": 0.44, "april": 2.84, "more": 4.92, "doubled": 5.46, "never": 6.54, "reads": 8.16, "y": "2020", "source": "Example numbers"}}
```

All settings: `{ not: at, april: at, more: at, doubled: at, never: at, reads: at }`

</details>

### small_window

<img src="../../gallery/packs/small_window.webp" width="200" alt="small window" loading="lazy">

He walks up with a little paper worth $6,500; the man in the booth holds out his hand and gets $9.75; then a whole line of little papers pays.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "small_window", "params": {"walks": 0.6, "paper": 1.5, "option": 2.32, "sells": 3.4, "man": 5.76, "wants": 6.78, "even": 8.84, "source": "Example numbers"}}
```

All settings: `{ walks: at, paper: at, sells: at, man: at, wants: at, even: at }`

</details>

### both_pay

<img src="../../gallery/packs/both_pay.webp" width="200" alt="both pay" loading="lazy">

A car with a green plus and a car with a red minus at the same gate; the coin is the same, and the board PROFIT? stays dark.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "both_pay", "params": {"profit": 0.7, "nobody": 1.66, "loss": 4.56, "paid": 5.4, "winner": 6.28}}
```

All settings: `{ profit: at, nobody: at, loss: at, paid: at, winner: at }`

</details>

### budget_spin

<img src="../../gallery/packs/budget_spin.webp" width="200" alt="budget spin" loading="lazy">

Quiet faces; on the one big sign the number spins like a wheel; when it stops, every toll gate in the country flips.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "budget_spin", "params": {"quiet": 1.12, "budget": 1.62, "number": 2.82, "sign": 3.88, "every": 4.6, "price": 6.32, "n": "One"}}
```

All settings: `{ quiet: at, budget: at, number: at, sign: at, every: at, price: at }`

</details>

### read_sign

<img src="../../gallery/packs/read_sign.webp" width="200" alt="read sign" loading="lazy">

He lays the receipt beside her register; then lane after lane has its gate, and over them one sign: read me first.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "read_sign", "params": {"puts": 1.4, "register": 2.88, "nobody": 3.9, "toll": 6.52, "lane": 7.32, "read": 8.32}}
```

All settings: `{ puts: at, nobody: at, toll: at, lane: at, read: at }`

</details>

### hidden_bill

<img src="../../gallery/packs/hidden_bill.webp" width="200" alt="hidden bill" loading="lazy">

The receipt shines openly; then a drawer that cannot hold its bill, it grows out of it; and a bank goes down in the water.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "hidden_bill", "params": {"sits": 0.52, "honest": 1.74, "trader": 3.38, "bigger": 4.3, "drawer": 5.04, "bank": 6.16, "sank": 6.38}}
```

All settings: `{ sits: at, trader: at, bigger: at, drawer: at, bank: at, sank: at }`

</details>

### rope_pull

<img src="../../gallery/packs/rope_pull.webp" width="200" alt="rope pull" loading="lazy">

A tug of war between Bull (right, price up) and Bear (left, price down). The knot IS the price: its way draws a lying candle, which then stands up.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "rope_pull", "params": {"round": "ROUND 5", "name": "Shooting Star", "name_at": 0.48, "flip": 2.3, "pull": [[3.64, -0.6], [4, 0.85], [4.68, 0.8], [4.88, 0.4], [5.42, -0.55], [6.16, -0.7]], "stand": 4.88, "turns": 2}}
```

All settings: `{ pull: [[at, -1..1], …] way of the knot, 0 = start line · round: "ROUND 1", name: "Marubozu", name_at, flip: at (the board turns upside down; turns: 2 = right round, upright again) candle: false hides it · stand: at (the candle stands up) · prev: { c, lo, hi } a finished small candle beside it (engulfing) tags: [{ at, out, part: 'body'|'upper'|'lower', text }] after `stand` · mud: at (splash under Bull) · slip: at (boots slip) · tired: at (Bull has nothing left) exit: { who: 'bear'|'bull', at } walks away with the rope · bull, bear: { moods: [[at, mood], …] } · crowd: number of people behind boy: { moods, poses, says: [{ text, at, out }] } commentator with a microphone, only without candle · mic_drop: at }`

</details>

### window_letter

<img src="../../gallery/packs/window_letter.webp" width="200" alt="window letter" loading="lazy">

A fogged café window at night. A finger draws the letter, the letter is the chart. The clear line shows the street outside.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "window_letter", "params": {"points": [[0.05, 100], [0.27, 80], [0.5, 95], [0.73, 80], [0.95, 97]], "range": [72, 108], "draw": [[0, 4]], "hand": false, "flip": 0.1, "labels": [{"text": "the twin of the M", "at": 2.56, "out": 3.48}, {"text": "W · double bottom", "at": 3.48, "color": "gain"}]}}
```

All settings: `{ points: [[0..1 left to right, price], …] · range: [low, high] price at the bottom and top of the glass · draw: [[at, point number], …] how far the finger is hand: 'girl'|'boy'|false · flip: at (the window turns upside down, M becomes W; `points` then give the finished W and are shown mirrored before) levels: [{ price, at, text, color, out, pulse: at }] line across the glass · zone: { price, at, out, text, side: 'below'|'above' } marks: [{ i, at, text, out, color, below }] label at point i · cross: [{ i, at }] refused · run: [[at, price], …] the price runs on from the last point, run_color fade: at (the letter mists over) · wipe: at (one wipe, all clear) · wiped: true clear from the start · melt: [from, until] (the letter runs down and is gone) · set_down: at (Maya's cup lands) · lights: at (headlights, the bus arrives) · bus: false people: { boy: { x, moods, poses, says: [{ text, at, out }] }, girl: {…} } · spill: at (Sam's cup) }`

</details>

### court_sheet

<img src="../../gallery/packs/court_sheet.webp" width="200" alt="court sheet" loading="lazy">

An answer sheet with holes, laid over an exam paper on the judge's table. It fits the old paper; under it slides a new one, and the ticks sit on nothing.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "court_sheet", "params": {"slam": 0.05, "ticks": 0.3, "stamps": [{"at": 0.18, "text": "FULL MARKS", "color": "gain", "out": 2.62}], "swap": 2.66}}
```

All settings: `{ old: "LAST YEAR'S PAPER", new: "THIS YEAR'S PAPER", sheet: "ANSWER SHEET" · slam: at (the sheet lands on the old paper) · ticks: at (one tick after the other) · swap: at (the new paper slides in, ticks turn to crosses) stamps: [{ at, text, color, out }] · frame: at (gold frame round it), frame_small: at (it shrinks into the corner) fan: { at, names: [ten short names], lit: index of the paper the sheet belongs to, step: seconds between two papers, grey: at (all others lose their colour), first: how many are there from the start } gavel: [at, …] · fold: at (the sheet is folded small and put away) · box: at (a steel toolbox is pushed onto the empty table) }`

</details>

### day_squeeze

<img src="../../gallery/packs/day_squeeze.webp" width="200" alt="day squeeze" loading="lazy">

One market day as a tomato running along a price line from dawn to evening; then the whole day is squeezed into one candle.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "day_squeeze", "params": {"stops": [{"name": "open", "price": 40, "at": 0}, {"name": "high of the day", "price": 52, "at": 3.66, "time": "rush hour"}, {"price": 30, "at": 60}, {"price": 44, "at": 80}], "bull": [0.92, 3.66]}}
```

All settings: `{ stops: [{ name, price, at, time }] first = open, last = close · squeeze: at · done: true = the candle is there from the start tags: [{ at, out, part: 'body'|'open'|'high'|'low'|'close'|'upper'|'lower', text, color, side }] after the squeeze · red: { at, out, close, text, fall: [from, until] } the same candle closing lower · chips: false + marks: true (the price chips show here, a replay of the shot leaves them out) · carry: [from, until] (men carry the crates in) bull: [from, until] he pulls the price up over a pulley · bear: [from, until] he hauls it down · only: { at, text } nothing but the last price is known, the other three are question marks fall: { at, out } red arrow from high to low beside the candle · shopper: at (Grandma walks to the crates in the noon sun) · six: at (six small shapes in a row) · calm: { at, stops: [open, high, low, close], text, war_text, form: at (it grows), war: [at open, high, low, close] (the wild one forms live) } a quiet candle beside it · unit · thing: 'tomato'`

</details>

### tank_ball

<img src="../../gallery/packs/tank_ball.webp" width="200" alt="tank ball" loading="lazy">

A rubber ball held under water. The depth is the price, and the candle beside the tank is drawn by the ball.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "tank_ball", "params": {"start": 100, "range": [80, 106], "ball": [[0, 99], [0.76, 92], [1.22, 83], [2.32, 83], [2.94, 102]], "push": [0, 2.32], "let_go": 2.32, "bull": 2.94, "candle": false, "source": "Illustrative example"}}
```

All settings: `{ start: 100 (the water line), range: [low, high], ball: [[at, price], …], push: [from, until] Bear's arm holds it down · let_go: at levels: [{ price, at, out, text, color }] · force: [from, until] arrows of the water under the ball · flat: at (the air is out, the ball only sinks) tags: [{ at, out, part: 'body'|'tail'|'top', text, color }] at the candle · bull: at (he looks over the edge, happy) · candle: false · closed: true (candle finished from the start)`

</details>

### lift_shaft

<img src="../../gallery/packs/lift_shaft.webp" width="200" alt="lift shaft" loading="lazy">

A lift in a cut-open house. The height of the car is the price; a floor holds until it does not.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "lift_shaft", "params": {"range": [70, 155], "car": [[0, 140], [0.24, 135], [2.14, 100], [2.66, 100], [3.8, 118]], "floors": [{"price": 100, "name": "FLOOR 2", "text": "$100"}], "dots": [{"price": 100, "at": 2.42, "text": "3rd stop", "out": 3.8}], "marker": {"price": 100, "at": 4.06, "text": "unbreakable!"}, "rider": {"who": "boy", "moods": [[0, "calm"], [3.8, "smug"]]}}}
```

All settings: `{ car: [[at, price], …], range: [low, high], roof: true (the roof of the car is the price, and a floor above stops it), floors: [{ price, name: "FLOOR 2", text: "$100", color, up: true (price above the slab) }] · dots: [{ price, at, text, dy }] counted stops bull: { price, moods, … } waits on the left landing · bear: { price, … } blocks the right landing · rider: 'boy' or { who, moods, poses, says } in the car marker: { price, at, text, out } Sam's thick line under a floor · crack: { price, at } the floor breaks · snap: at (the cable goes) zones: [{ price, at, text, color, to: { at, text, color } }] the floor becomes a band and may change its job · crowd: { price, at, text, turn: at, turn_text } people who remember trace: true (the way of the lift is drawn as a price line) · bump: at (head against the floor above)`

</details>

### kite_wires

<img src="../../gallery/packs/kite_wires.webp" width="200" alt="kite wires" loading="lazy">

A kite on a string under the cable wires. The wires are the price ceiling, one gust is not the wind.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "kite_wires", "params": {"kite": [[0, 99], [0.4, 106], [1.44, 105], [2.9, 100.5]], "wind": [[0, 1], [1.44, 0.1]], "tangle": 2.9, "cheer": [[0, 1.44]], "crowd": 9, "source": "Illustrative example", "people": {"boy": {"moods": [[0, "laugh"], [2.9, "shock"]], "poses": [[0, "up"], [2.9, "head"]]}, "uncle": {"moods": [[0, "laugh"], [2.9, "sad"]], "poses": [[0, "cheer"], [2.9, "rest"]]}}}}
```

All settings: `{ wire: 100, wire_text, range: [low, high], kite: [[at, price], …], wind: [[at, 0..1], …] · tangle: at (it hangs in the wires) · trace: from (its way glows from then on), way: [[at, 0..1], …] across the sky candle: true (a candle on the same scale) · labels · tags: [{ at, out, price, text, color }] beside the kite's scale · cheer: [[from, until], …] the terrace jumps people: { boy: { x, moods, poses, says }, uncle, girl, bear } on the terrace, Sam holds the string · crowd: number · evening: true`

</details>

### last_bus

<img src="../../gallery/packs/last_bus.webp" width="200" alt="last bus" loading="lazy">

The share is a bus that climbs a hill, one stop a day; the height of the road is the price. Sam runs after it.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "last_bus", "params": {"bus": [[0, 3.8], [1.38, 4]], "boy": {"pos": [[0, 3.55], [1.38, 3.8]], "moods": [[0, "greedy"]], "poses": [[0, "phone"]]}, "tap": {"at": 2.26, "text": "BUY $150"}, "freeze": 0, "riders": 4, "source": "Illustrative example"}}
```

All settings: `{ stops: [100, 112, …] prices, names: ["DAY 1", …] · bus: [[at, stop number], …] 0 = first stop, 1.5 = half way to the third boy: { pos: [[at, stop number], …], moods, poses, says } runs when he moves · board: at (he is inside from then on) · lace: true · tap: { at, text: "BUY $150" } riders: how many sit inside (0..5), fill: at (the empty bus fills one by one), bull: true at the window · tickets: { at, text: "SELL $150" } hands out of the windows · off: { at, text: "+$50" } the early riders get off counter: { from: 150, at, out } the loss runs in red over the bus · off.at may be a list, one time per person · waiting: [people at stop 1, 2, …] · wave: at · driver: { who: 'bear', at } · freeze: at (everything stops, frame marks) · tags: [{ at, out, stop, text, color }] · look: [[at, stop number], …] camera`

</details>

### tool_box

<img src="../../gallery/packs/tool_box.webp" width="200" alt="tool box" loading="lazy">

Grandma's steel toolbox on the counter. The lid opens and shows five places; each tool is held up, shows what it does, and clicks in.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "tool_box", "params": {"have": 4, "tools": [{"kind": "diary", "label": "Diary", "at": 0.2, "in": 5.42, "lines": [[2.48, "Why I entered"], [3.66, "What I risked"], [4.46, "What happened"]]}], "glow": [[6.8, 5]]}}
```

All settings: `{ clang: at (it lands) · open: at (default from the start), shut: at · have: how many tools are inside from the start tools: [{ kind: 'size'|'data'|'chart'|'test'|'diary', label, at (held up), in (clicks in), lines: [[at, text], …] (diary) , words: { … } }] glow: [[at, place 1..5], …] a ring of light on one place · cards: [{ at, text, fix: at }] the mistakes as red cards that turn green; without box: `box: false` keeper: { who: 'grandma', until } stands behind the counter and sets the box down drill: { at, no: at, out } a gold drill comes down and gets a red cross · lie: true (it lies on the counter in front) , push: at (it is pushed aside) meter: { at, run: at } an auto meter is set on the counter and starts to count · from: number it lands with, it ticks on from there`

</details>

### court_room

<img src="../../gallery/packs/court_room.webp" width="200" alt="court room" loading="lazy">

The court is open. Maya on the bench, Max in the box, the public in front.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "court_room", "params": {"uncle": {"moods": [[0, "smug"], [4.52, "laugh"]], "poses": [[0, "rest"], [2.64, "phone"], [4.52, "up"]], "says": [{"text": "My rule beats the market!", "at": 4.24, "out": 5.81}, {"text": "Write it down!", "at": 6.16}]}, "girl": {"moods": [[0, "stern"]]}, "phone": 2.64, "book": 6.5}}
```

All settings: `{ uncle, girl, boy: { moods, poses, says: [{ text, at, out }] } (Sam sits below the bench) · hop: [from, until] Max jumps · phone: at (his clip glows green), phone_text papers: { at, n, text } grey papers slide out from behind the phone · book: at (Maya opens the attendance book, pages turn) · hush: at (the public freezes) · sign`

</details>

### two_curves

<img src="../../gallery/packs/two_curves.webp" width="200" alt="two curves" loading="lazy">

A real test, two lines on one chart. Points come from the research file of the video, already thinned out.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "two_curves", "params": {"series": [{"name": "Max's rule", "color": "key", "points": [1, 0.9988, 0.971, 0.987, 0.9852, 0.9566, 0.9457, 0.979, 0.9918, 0.9975, 0.9967, 1.0141, 0.992, 1.0109, 1.0254, 0.999, 0.9941, 1.0181, 1.0332, 1.0048, 1.0231, 1.0056, 1.0178, 1.0171, 1.026, 1.0327, 1.0222, 1.0038, 1.0263, 1.0421, 1.0258, 1.0105, 1.0115, 1.025, 1.0169, 1.0412, 1.0519, 1.0631, 1.0631, 1.0631, 1.0631, 1.0631, 1.0631, 1.0631, 1.0631, 1.0631, 1.0631, 1.0631, 1.0631, 1.0631, 1.0631, 1.0631, 1.0631, 1.0631, 1.0631, 1.0631, 1.0631, 1.0631, 1.0631, 1.0631, 1.0631, 1.0631, 1.0631, 1.0631, 1.0631, 1.0631, 1.0631, 1.0618, 1.0421, 1.0391, 1.0543, 1.0485, 1.0363, 1.0494, 1.0391, 1.0293, 1.0443, 1.0511, 1.0289, 1.1006, 1.0979, 1.0887], "end": "+8.9%", "end_at": 6.08}, {"name": "Doing nothing", "color": "cool", "points": [1, 0.9698, 0.9426, 0.9582, 0.9565, 0.9285, 0.9179, 0.9504, 0.9629, 0.9685, 0.9677, 0.9848, 0.9632, 0.9816, 0.9957, 0.97, 0.9652, 0.9886, 1.0034, 0.9757, 0.9936, 0.9765, 0.9883, 0.9876, 0.9963, 1.0029, 0.9926, 0.9746, 0.9966, 1.012, 0.9962, 0.9812, 0.9822, 0.9954, 0.9874, 1.0112, 1.0217, 1.0376, 1.0549, 1.0387, 1.0583, 1.0651, 1.0615, 1.0608, 1.0781, 1.0589, 1.0752, 1.0713, 1.0391, 1.0199, 1.0298, 1.071, 1.0833, 1.0849, 1.1056, 1.0858, 1.089, 1.0676, 1.0822, 1.079, 1.0783, 1.09, 1.0573, 1.0595, 1.0668, 1.0446, 1.0311, 1.0236, 1.0045, 1.0016, 1.0163, 1.0107, 0.9989, 1.0116, 1.0016, 0.9922, 1.0066, 1.0133, 0.9918, 1.0611, 1.0584, 1.0496], "end": "+5.0%", "end_at": 8.12, "end_below": true, "draw": [[0, 0], [2.14, 0.1], [6.08, 0.6], [8.12, 1]]}], "years": ["Oct 2020", "Sep 2020"], "draw": [[0, 0], [2.14, 0.1], [6.08, 1]], "labels": [{"text": "the clip", "at": 0.88, "out": 2.14}, {"text": "one single year", "at": 2.14, "out": 3.02}, {"text": "from October 2020", "at": 3.02, "out": 4.06}, {"text": "to September 2020", "at": 4.06, "out": 9.18}, {"text": "so far, right", "at": 9.18, "color": "gain"}], "notes": ["Example", "Test, costs 0.12% per trade side. Past results promise nothing."]}}
```

All settings: `{ series: [{ name, color, points: [...], end: "$258K", end_at, draw: [[at, 0..1], …] of its own }] same number of points · years: ["2016", …] · draw: [[at, 0..1], …] · window: { from: 0..1, to: 0..1, at, out, text } unit_text: "$1K at the start" · notes: [two lines at most] on the floor below the captions · head`

</details>

### truck_price

<img src="../../gallery/packs/truck_price.webp" width="200" alt="truck price" loading="lazy">

Fresh trucks unload, and Bear hauls the price board down. Works for any flood of supply.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "truck_price", "params": {"from": 52, "to": 30, "at": {"truck": 0.32, "unload": 1.44, "slam": 2.54}, "labels": [{"text": "the low", "at": 5.74, "color": "loss"}]}}
```

All settings: `{ from, to, unit, at: { truck, unload, slam }, item_sign: "TOMATO", bear: false hides him, moods: [[at, mood], …] }`

</details>

### chai_counter

<img src="../../gallery/packs/chai_counter.webp" width="200" alt="chai counter" loading="lazy">

The bet is paid in cups. Cups land one by one on a tea counter and are counted; a scorecard above it; the steam can draw a candle.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "chai_counter", "params": {"boy": {"x": 820, "moods": [[0, "worried"], [3.48, "shock"], [7.14, "sad"]]}, "card": {"at": 0, "out": 6.64, "rows": [{"at": 0.88, "name": "Round 1", "won": true, "by": "Bull won", "result_at": 2.26}, {"at": 2.04, "name": "Round 7", "won": false, "by": "Bear next", "result_at": 3.48}], "y": 480}, "cups": {"at": 7.14, "n": 30, "len": 1.3}}}
```

All settings: `{ cups: { at, n: 30, len: seconds }, pay: at (a note slides over), boy: { moods: [[at, mood], …], poses } · steam: { at, stops: [open, high, low, close] 0..1, text } card: { at, out, rows: [{ at, name: "Round 1", won: true, by: "Bull won", result_at }] } two rounds with the same shape and what came of it }`

</details>

### candle_gulp

<img src="../../gallery/packs/candle_gulp.webp" width="200" alt="candle gulp" loading="lazy">

A tiny red candle steps forward on little feet; the next candle grows from below it to above it, opens its mouth and swallows it whole.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "candle_gulp", "params": {"head": "Round 6 · Engulfing", "step": 1.64, "grow": 4.28, "gulp": 4.9, "small": "tiny red", "big": "next round", "proof": {"at": 5.4, "text": "whole box inside"}}}
```

All settings: `{ board: "Round 6 · Engulfing", step: at, grow: at, gulp: at, small: "tiny red", big: "next candle", proof: { at, text } }`

</details>

### two_tanks

<img src="../../gallery/packs/two_tanks.webp" width="200" alt="two tanks" loading="lazy">

The same push and the same fight back in two tanks; one ball ends a little above the water line (green body), one a little below (red body).

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "two_tanks", "params": {"green": 2.82, "red": 3.1, "push": 5.6, "back": 6.74, "low": "$82", "labels": [{"text": "same message", "at": 3.96, "out": 5.38}, {"text": "dragged back before the close", "at": 6.74, "color": "gain"}]}}
```

All settings: `{ green: at, red: at (the finished candles pop up), push: at (Bear's paws press both balls down), back: at (both shoot up), low: "$82", labels }`

</details>

### lone_hammer

<img src="../../gallery/packs/lone_hammer.webp" width="200" alt="lone hammer" loading="lazy">

The hammer that failed hangs from a string over an empty plain. The long fall that should come before it is only a dashed ghost; then the empty shelter NEXT DAY.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "lone_hammer", "params": {"hang": 0, "fall": {"at": 4.44, "text": "no long fall before it"}, "wait": {"at": 7.44, "pan": 6, "text": "nobody waited", "sign": "NEXT DAY"}, "runner": 6.68, "labels": [{"text": "1 · the place", "at": 1.86, "out": 6}, {"text": "2 · the hurry", "at": 6.68}]}}
```

All settings: `{ hang: at, fall: { at, text }, wait: { at, text, sign: "NEXT DAY" }, runner: at (Sam runs past the shelter) }`

</details>

### memory_floor

<img src="../../gallery/packs/memory_floor.webp" width="200" alt="memory floor" loading="lazy">

A floor made of what people remember. Thought bubbles rise from their heads and join; the price bounces on them; bad news bursts them and it falls.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "memory_floor", "params": {"join": 0.28, "text": "$100", "wall": {"at": 2.88, "out": 4.84}, "news": {"at": 5.14}, "burst": 6.3, "labels": [{"text": "held up by memory", "at": 1.32, "out": 2.28}, {"text": "memory breaks fast", "at": 6.3, "color": "loss"}]}}
```

All settings: `{ join: at, text: "$100", ball: "PRICE", wall: { at, out } (a brick wall as a dashed ghost, crossed out), news: { at, text: "BAD NEWS" }, burst: at }`

</details>

### wire_hangers

<img src="../../gallery/packs/wire_hangers.webp" width="200" alt="wire hangers" loading="lazy">

Close to the cable wires. Everyone who chased the kite hangs there by the hands and swings; the torn kite between them, the price tag falls.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "wire_hangers", "params": {"from": 106, "to": 97, "fall": 0.18, "who": [{"who": "uncle", "at": 4.4, "mood": "sad"}, {"who": "boy", "at": 4.62, "mood": "dead"}], "more": 5.1, "labels": [{"text": "down $9", "at": 0.18, "out": 2.1, "color": "loss"}, {"text": "caught on the wires", "at": 2.56, "color": "loss"}]}}
```

All settings: `{ from: 106, to: 97, fall: at, who: [{ who: 'uncle', at, mood }, { who: 'boy', at, mood }], more: at (small people along the wire), text: { at, text } }`

</details>

### lift_door

<img src="../../gallery/packs/lift_door.webp" width="200" alt="lift door" loading="lazy">

Looking out of the lift. The doors slide open and somebody fills the doorway with both arms; the doors shut and the floors run past.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "lift_door", "params": {"floor": 5, "to": 2, "open": 0, "block": 1.2, "text": "$150", "down": 4.32}}
```

All settings: `{ floor: 5, to: 2, who: 'bear', open: at, block: at, text: "$150", down: at }`

</details>

### bull_ceiling

<img src="../../gallery/packs/bull_ceiling.webp" width="200" alt="bull ceiling" loading="lazy">

Bull runs over a hill that has the shape of the letter M; at each peak his head hits the ceiling, where Bear sits, and he slides back.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "bull_ceiling", "params": {"pos": [[0, 0], [1.12, 0.15], [1.76, 1], [3.2, 1.05], [4.42, 2]], "ceiling": "$120", "hits": [1.76], "tags": [{"i": 1, "at": 1.76, "text": "first peak", "color": "gain"}, {"i": 2, "at": 4.42, "text": "$105"}]}}
```

All settings: `{ pos: [[at, 0..4], …] way over the points start, peak 1, dip, peak 2, end · price: [100, 120, 105, 120, 108] · ceiling: "$120" · hits: [at, …] · tired: at tags: [{ at, out, i: point number, text, color }] · line: { at, text } the middle line through the dip`

</details>

### cheer_phones

<img src="../../gallery/packs/cheer_phones.webp" width="200" alt="cheer phones" loading="lazy">

Sam in the middle, the phones of his friends pop up around him one by one, each with the same screenshot; he shrinks, then he cannot hold back.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "cheer_phones", "params": {"price": "$150", "gain": "+50%", "first": 1.2, "phones": [2.92, 5.9], "pop": 6.98, "moods": [[0, "calm"], [2.92, "worried"], [5.64, "sad"], [6.98, "greedy"]], "poses": [[0, "rest"], [6.98, "head"]]}}
```

All settings: `{ price: "$150", gain: "+50%", first: at (the big number), phones: [from, until], pop: at (he bursts out), moods, poses }`

</details>

### rsi_dial

<img src="../../gallery/packs/rsi_dial.webp" width="200" alt="rsi dial" loading="lazy">

A meter from 0 to 100 under a price line; the needle follows how hard the price has run; the two signs light up.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "rsi_dial", "params": {"needle": [[0, 50], [5.02, 62], [6.86, 48], [7.76, 29], [8.84, 34], [9.52, 71]], "scale": 2.48, "low": {"at": 7.76, "text": "buy"}, "high": {"at": 9.52, "text": "sell"}, "source": "Illustrative reading · the rule in the clip, not advice", "labels": [{"text": "RSI: 0 to 100", "at": 2.48, "out": 6.86}]}}
```

All settings: `{ needle: [[at, value], …] · low: { at, text } at 30 · high: { at, text } at 70 · scale: at (0 and 100 pop) }`

</details>

### habit_diary

<img src="../../gallery/packs/habit_diary.webp" width="200" alt="habit diary" loading="lazy">

The chart card has forgotten everything; the diary shows page after page the same stamp, and then a thread joins them.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "habit_diary", "params": {"chart": 0.8, "open": 2.7, "pages": [{"at": 4.86, "day": "TUESDAY"}, {"at": 5.48, "day": "FRIDAY"}, {"at": 5.88, "day": "NEXT MONTH"}], "join": 6.08}}
```

All settings: `{ chart: at, open: at, pages: [{ at, day: "TUESDAY", text: "Entered too late!" }, …], join: at }`

</details>

### market_door

<img src="../../gallery/packs/market_door.webp" width="200" alt="market door" loading="lazy">

Ten day sheets in front of the market hall; so many walk in, the others stay outside. First a tally of the trades.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "market_door", "params": {"tally": {"at": 3, "n": 8, "text": "8 trades in ten years"}, "days": 4.44, "in": {"at": 5.54, "n": 3, "text": "3 days out of 10"}, "out": {"at": 7.22, "text": "7 days outside"}, "lonely": 9.52, "notes": ["Example", "Test, costs 0.12% per trade side. Past results promise nothing."]}}
```

All settings: `{ tally: { at, n: 8, text: "8 trades" } · days: at (ten sheets land) · in: { at, n: 3, text } · out: { at, text } · lonely: at (the light over the door goes red) · notes: [source lines under the captions] }`

</details>

### old_floor

<img src="../../gallery/packs/old_floor.webp" width="200" alt="old floor" loading="lazy">

Seen from below the broken floor. The trapped buyers push up against the slab, each with a sign; the price comes up from below and bumps; the plate FLOOR turns into CEILING.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "old_floor", "params": {"signs": 2, "bump": 5.44, "turn": 6.14, "say": {"text": "Just give me my $100 back!", "at": 3.3, "out": 5.04}, "labels": [{"text": "who sold there?", "at": 0.1, "out": 2}]}}
```

All settings: `{ floor: "FLOOR 2", ceiling: "CEILING", price: "$100", sign: "SELL $100", signs: at, bump: at, turn: at, say: { text, at, out } }`

</details>

### roof_rush

<img src="../../gallery/packs/roof_rush.webp" width="200" alt="roof rush" loading="lazy">

Somebody stands on the parapet and shouts; the neighbours come running out of the stair door until the terrace is full; then everybody's hands go up with notes.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "roof_rush", "params": {"who": "uncle", "shout": {"text": "It broke out!", "at": 1.54, "out": 3.98}, "run": 4.08, "up": 5.24, "labels": [{"text": "call the whole street!", "at": 4.08, "out": 5.24, "color": "key", "y": 296}, {"text": "buy the sky!", "at": 5.24, "color": "loss", "y": 296}]}}
```

All settings: `{ who: 'uncle', shout: { text, at, out }, run: at, up: at, n: 24, kite: "$106" }`

</details>

### bus_front

<img src="../../gallery/packs/bus_front.webp" width="200" alt="bus front" loading="lazy">

The bus comes straight at you down the evening lane, faster and bigger every day; the board over the windscreen shows day and price; notes fly out, the kerb waves.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "bus_front", "params": {"days": [{"at": 0, "day": "DAY 3", "price": "$124"}, {"at": 2.24, "day": "DAY 4", "price": "$136"}], "speed": 4.74, "music": 5.86, "wave": 7.92, "source": "Illustrative prices", "labels": [{"text": "faster and louder", "at": 5.14, "out": 7.2}]}}
```

All settings: `{ days: [{ at, day: "DAY 3", price: "$124" }, …] · speed: at (it picks up) · music: at · wave: at }`

</details>

### tape_candle

<img src="../../gallery/packs/tape_candle.webp" width="200" alt="tape candle" loading="lazy">

One big candle on the workbench; a yellow tape measure is pulled along each part and its number stays beside it.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "tape_candle", "params": {"o": 100, "h": 103, "l": 82, "c": 102, "source": "Illustrative example", "measures": [{"at": 1.8, "part": "body", "text": "$2 tall", "out": 4.82}, {"at": 5.02, "part": "upper", "text": "$103", "out": 7.16}, {"at": 7.36, "part": "lower", "text": "$18 tail"}], "labels": [{"text": "the stick left behind", "at": 0.42, "out": 2.28}]}}
```

All settings: `{ o, h, l, c · measures: [{ at, part: 'body'|'upper'|'lower', text, out }] }`

</details>

### noon_bag

<img src="../../gallery/packs/noon_bag.webp" width="200" alt="noon bag" loading="lazy">

Grandma pays the evening price; a neighbour walks past with a full bag; then the same stall under the noon sky with its low price.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "noon_bag", "params": {"price": "$44", "low": "$30", "pay": 0.8, "pass": [2.88, 4.82], "tell": 5.86, "noon": 7.3, "source": "Illustrative prices"}}
```

All settings: `{ price: "$44", low: "$30", pay: at, pass: [from, until], tell: at, noon: at }`

</details>

### four_tags

<img src="../../gallery/packs/four_tags.webp" width="200" alt="four tags" loading="lazy">

The four prices of one day hang under the awning, as high as they are dear. One is lit, three are covered; then the covers drop and the gap that cost her money is marked.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "four_tags", "params": {"prices": [40, 52, 30, 44], "lit": 0.54, "count": 1.98, "open": 3.08, "gap": {"at": 3.96, "from": 3, "to": 2, "text": "$14"}, "source": "Illustrative prices"}}
```

All settings: `{ prices: [40, 52, 30, 44], lit: at, count: at (the covered ones knock), open: at, gap: { at, from: 3, to: 2, text: "$14" } }`

</details>

### share_day

<img src="../../gallery/packs/share_day.webp" width="200" alt="share day" loading="lazy">

One day of one share as one line: it opens, climbs, falls, closes, each on its word. Then the noise crumbles away, four dots stay and close up to one candle.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "share_day", "params": {"stops": [102, 109, 97, 105], "at": {"share": 0.22, "open": 2.08, "climb": 2.8, "fall": 3.46, "close": 4.06, "noise": 5.32, "keep": 7.06, "candle": 7.54}, "source": "Illustrative prices"}}
```

All settings: `{ stops: [open, high, low, close], at: { share, open, climb, fall, close, noise, keep, candle }, names: false hides the words, times: ["9:15 AM", "3:30 PM"] }`

</details>

### rope_finish

<img src="../../gallery/packs/rope_finish.webp" width="200" alt="rope finish" loading="lazy">

Rope_pull with a longer way and an END flag the knot reaches in one go (Marubozu: from START to END, never a step back).

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "rope_finish", "params": {"round": "ROUND 1", "name": "Marubozu", "name_at": 0.42, "pull": [[0, 0], [0.14, 0], [1.8, 0.12], [2.96, 0.9], [3.84, 1]], "reach": 160, "stand": 4.96, "tags": [{"at": 5.38, "part": "body", "text": "no tails"}]}}
```

</details>

### mic_desk

<img src="../../gallery/packs/mic_desk.webp" width="200" alt="mic desk" loading="lazy">

The commentator at his desk in the ring. He puffs his chest, taps the microphone, boasts of his six shapes, and the empty glasses of his bet are set out.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "mic_desk", "params": {"puff": 0.26, "tap": 1.26, "say": {"text": "Easy!", "at": 2.42, "out": 4.44}, "six": [4.44, 5.94], "bear": 6.28, "glasses": 7.18, "n": 10}}
```

All settings: `{ puff: at, tap: at, say: { text, at, out }, six: [from, until], bear: at, glasses: at, n: 10, sign: "COMMENTARY" }`

</details>

### chart_more

<img src="../../gallery/packs/chart_more.webp" width="200" alt="chart more" loading="lazy">

Chart_walk with something in front of it. The extras stand in `tags`, so a replay of the shot leaves them out.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "chart_more", "params": {"head": "Round 7 · Marubozu on top", "source": "Illustrative chart", "candles": [[100, 108, 99, 107], [107, 116, 106, 115], [115, 125, 114, 124], [124, 135, 123, 134], [134, 146, 133, 145], [145, 158, 144, 157], [157, 178, 157, 178]], "print": [[0, 1], [0.46, 4], [1.46, 5], [2.72, 6], [4.28, 7]], "marks": [{"i": 6, "label": "Marubozu on top!", "at": 4.78, "out": 6.04, "side": "up", "color": "gain"}], "tags": [{"who": "boy", "text": "Bull owns the ring!", "at": 7.32, "up": 6.14}]}}
```

All settings: `{ ...chart_walk, tags: [{ who: 'boy', text: "Bull owns the ring!", at, up: at (he appears) } | { pulse: at, until, y: [top, bottom] in pixels, color }] }`

</details>

### second_hammer

<img src="../../gallery/packs/second_hammer.webp" width="200" alt="second hammer" loading="lazy">

His phone fills the picture. First the hammer he thinks he has understood, then next week's chart: sideways candles, and in the middle of nowhere the same shape; his thumb is already on Buy.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "second_hammer", "params": {"cracked": 0.84, "next": 1.94, "hammer": 2.56, "body": 4.2, "tail": 5.34, "cheer": 6.22, "rush": 7.28, "source": "Illustrative chart"}}
```

All settings: `{ cracked: at, next: at, hammer: at, body: at, tail: at, cheer: at, rush: at }`

</details>

### phone_hold

<img src="../../gallery/packs/phone_hold.webp" width="200" alt="phone hold" loading="lazy">

One of the cast holds his phone towards us and the line on it does what he says.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "phone_hold", "params": {"who": "boy", "moods": [[0, "calm"], [0.8, "worried"], [1.76, "shock"], [2.82, "sad"]], "says": [{"text": "Crash!", "at": 1.76, "out": 2.82}], "path": [[0, 99], [0.8, 94], [1.76, 88], [3.56, 83], [4.34, 82]], "range": [78, 102], "color": "loss", "shake": 1.76, "stamp": {"at": 2.82, "text": "SOLD", "color": "loss", "y": 10}, "labels": [{"text": "sold at the bottom", "at": 4.34, "color": "loss"}], "source": "Illustrative example"}}
```

All settings: `{ who, moods, poses, says, path: [[at, price], …], range, color: 'loss', unit, letter: true (price as big number off), stamp: { at, text, color }, dots: [{ at, price }], place: 'cafe'|'stop' }`

</details>

### lift_law

<img src="../../gallery/packs/lift_law.webp" width="200" alt="lift law" loading="lazy">

Inside the lift. Sam writes his law on the wall with the marker, draws the bounce that goes on for ever, taps Buy on trip four and pulls a sleep mask over his eyes.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "lift_law", "params": {"write": [0.34, 1.4], "bounce": [2.92, 3.76], "trip": 4.58, "text": "BUY $100", "buy": 5.36, "stop": 6.36, "source": "Illustrative example"}}
```

All settings: `{ write: [from, until], bounce: [from, until], trip: at, text: "BUY $100", buy: at, stop: at }`

</details>

### window_phone

<img src="../../gallery/packs/window_phone.webp" width="200" alt="window phone" loading="lazy">

He sits under the café window; outside the bus stop is empty, on his phone two peaks come up and he reads them as a letter.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "window_phone", "params": {"late": 0.84, "scroll": [1.72, 3.3], "range": [94, 126], "path": [[2.9, 104], [3.5, 120], [4.02, 107], [4.48, 120], [5.16, 110]], "peaks": [{"at": 3.55, "when": 3.5}, {"at": 4.48, "when": 4.48}], "price": {"at": 4.18, "text": "$120"}, "moods": [[0, "calm"], [5.66, "shock"]], "shake": 5.66, "source": "Illustrative chart"}}
```

All settings: `{ late: at (he looks out), scroll: [from, until] charts run through, path: [[at, price], …], range, peaks: [{ at, when }], price: { at, text }, letter: at (the letter is seen over the line), fall: at, sell: { at, text }, moods, says, near: true (closer from the start) }`

</details>

### letter_melt

<img src="../../gallery/packs/letter_melt.webp" width="200" alt="letter melt" loading="lazy">

Window_letter whose unfinished letter runs down with the drops until nothing is left of it. Takes every parameter of window_letter and `melt: [from, until]`.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "letter_melt", "params": {"points": [[0.05, 100], [0.27, 120], [0.5, 105]], "range": [90, 130], "draw": [[-1, 2]], "hand": false, "melt": [0.1, 5.22], "run": [[6.18, 103], [6.4, 109], [6.78, 99], [7.84, 112]], "run_color": "cool", "people": {"boy": {"moods": [[0, "worried"], [4.16, "think"]], "poses": [[0, "rest"], [2.9, "head"]]}}, "source": "Illustrative chart"}}
```

</details>

### bus_closeup

<img src="../../gallery/packs/bus_closeup.webp" width="200" alt="bus closeup" loading="lazy">

, early_board, bus_jump, empty_stop: last_bus for one moment each. They take every parameter of last_bus. bus_closeup

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "bus_closeup", "params": {"bus": [[0, 3.8], [1.4, 4]], "boy": {"pos": [[0, 3.55], [1.4, 3.8]], "moods": [[0, "greedy"], [3.38, "laugh"]], "poses": [[0, "phone"]]}, "tap": {"at": -1, "text": "BUY $150", "out": 0.1}, "freeze": 0.02, "riders": 4, "lace": true, "close": [[0.3, "brow"], [1.42, "laces"], [2.6, "all"], [3.38, "grin"]]}}
```

All settings: `{ close: [[at, 'brow'|'laces'|'grin'], …] } goes near Sam in the frozen picture, a drop of sweat runs · early_board { boarders: { at: [time of each], n } } early buyers walk to the bus and get in one by one bus_jump { hop: at } he jumps off the kerb while he runs · empty_stop { shelter: stop number } a shelter with an empty bench, for `look` to go to`

</details>

### early_board

<img src="../../gallery/packs/early_board.webp" width="200" alt="early board" loading="lazy">

The bus is still low on the hill and there is room to get on.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "early_board", "params": {"bus": [[0, 0]], "riders": 4, "labels": [{"text": "day one", "at": 0.48, "out": 1.7}, {"text": "quiet, at $100", "at": 1.7, "out": 3.92}, {"text": "window seats", "at": 5.98, "color": "gain"}], "boarders": {"at": [3.92, 4.66, 5.36, 6.08], "walk": 0.8}, "look": [[0, -0.25]]}}
```

</details>

### bus_jump

<img src="../../gallery/packs/bus_jump.webp" width="200" alt="bus jump" loading="lazy">

Someone jumps on the bus near the top of the hill.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "bus_jump", "params": {"bus": [[0, 3.2], [4.1, 3.6], [6.303, 3.8], [7.4, 3.95]], "boy": {"pos": [[0, 2.55], [2.98, 2.85], [4.1, 3.05], [5.14, 3.335], [6.303, 3.55], [7.4, 3.74]], "moods": [[0, "smug"], [2.98, "greedy"]], "poses": [[0, "phone"], [5.79, "rest"]], "says": [{"text": "Everybody is in!", "at": 0.36, "out": 2.98}]}, "hop": 4.1, "tap": {"at": 5.54, "text": "BUY $150"}, "freeze": 6.303, "riders": 4, "source": "Illustrative example"}}
```

</details>

### empty_stop

<img src="../../gallery/packs/empty_stop.webp" width="200" alt="empty stop" loading="lazy">

The bus has left and the stop is empty.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "empty_stop", "params": {"bus": [[0, 4]], "riders": 0, "board": -1, "boy": {"pos": [[0, 4]], "moods": [[0, "happy"]]}, "shelter": 2.5, "look": [[0, 4.1], [1.62, 3.95], [3.66, 2.5], [5.22, 2.42]], "wind_blows": true, "labels": [{"text": "all have bought", "at": 0.74, "out": 2.44}, {"text": "0 waiting", "at": 3.66, "color": "loss"}], "source": "Illustrative example"}}
```

</details>

### ticket_bus

<img src="../../gallery/packs/ticket_bus.webp" width="200" alt="ticket bus" loading="lazy">

Last_bus with a second way for the replay. In the shot itself it is last_bus (give it `tags`, an empty list is enough); a replay leaves out `tags` and then takes the values of `again

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "ticket_bus", "params": {"bus": [[0, 4]], "boy": {"pos": [[0, 3.45]], "moods": [[0, "greedy"], [3.12, "think"]], "poses": [[0, "phone"]]}, "tap": {"at": -1, "text": "BUY $150"}, "riders": 4, "bull": true, "tickets": {"at": 4.44, "text": "SELL $150"}, "look": [[0, 4]], "tags": [{"text": "who sits inside?", "at": 1.28, "out": 4.44, "stop": 4, "lift": 760, "color": "key"}], "again": {"shelter": 2.5, "bus": [[0, 0], [2.4, 3.8], [2.8, 4]], "boy": {"pos": [[0, -0.75], [0.24, -0.685], [0.48, -0.528], [0.72, -0.19], [0.96, 0.423], [1.2, 1.4], [1.44, 2.377], [1.68, 2.99], [1.92, 3.328], [2.16, 3.485], [2.4, 3.55], [2.8, 3.6]], "moods": [[0, "greedy"]], "poses": [[0, "phone"]]}, "look": [[0, -0.1], [2.4, 3.7], [4.2, 3.7], [4.8, 2.5]], "tap": {"at": 2.4, "text": "BUY $150", "out": 4.1}, "tickets": {"at": 3, "text": "SELL $150"}}}}
```

All settings: `{ bus, boy, look, … }` (seconds of the shot) instead.`

</details>

### shop_door

<img src="../../gallery/packs/shop_door.webp" width="200" alt="shop door" loading="lazy">

Out of the shop door into the lane. Grandma stands inside with her glass of chai and shakes her head; the bus goes past outside; a ticket shows what a missed ride costs.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "shop_door", "params": {"chai": 2.5, "shake": [1.66, 2.5], "stop": 3.56, "bus": [3.84, 6.42], "ticket": {"at": 6.8, "text": "$0", "top": "MISSED RIDE"}, "moods": [[0, "calm"], [3.56, "stern"], [6.8, "happy"]], "boy": {"moods": [[0, "sad"], [6.8, "calm"]], "back": 4.42}, "source": "Illustrative example"}}
```

All settings: `{ chai: at (she lifts the glass), shake: [from, until], stop: at (she holds up her hand), bus: [from, until], ticket: { at, text: "$0", top: "MISSED RIDE" }, moods, boy: { moods, back: at (he steps back) } }`

</details>

### ten_years

<img src="../../gallery/packs/ten_years.webp" width="200" alt="ten years" loading="lazy">

Two_curves for a test over ten years. As it is, it shows the two lines; a replay of the shot (which leaves out `tags`) keeps both lines and lights the years instead: the year of the clip first, then the nine others one after the other, then the two end points.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "ten_years", "params": {"series": [{"name": "Max's rule", "color": "key", "points": [1, 1, 0.957, 0.96, 0.952, 0.995, 1.018, 1.018, 1.018, 1.018, 1.018, 1.018, 1.018, 1.018, 1.018, 1.018, 1.018, 1.018, 1.018, 1.018, 1.018, 1.018, 1.018, 1.018, 1.018, 1.018, 1.018, 1.018, 1.018, 1.018, 1.018, 1.018, 1.018, 1.018, 1.018, 0.973, 1.014, 1.034, 1.033, 1.045, 1.061, 1.035, 1.082, 1.082, 1.082, 1.082, 1.082, 1.082, 1.06, 1.046, 1.045, 1.108, 1.148, 1.151, 1.151, 1.151, 1.151, 1.151, 1.128, 0.891, 0.957, 0.94, 1.042, 1.057, 1.104, 1.104, 1.104, 1.104, 1.104, 1.104, 1.104, 1.104, 1.104, 1.104, 1.104, 1.104, 1.104, 1.104, 1.104, 1.104, 1.104, 1.104, 1.104, 1.104, 1.104, 1.104, 1.104, 1.104, 1.104, 1.104, 1.104, 1.104, 1.104, 1.104, 1.104, 1.104, 1.14, 1.067, 1.125, 1.18, 1.194, 1.194, 1.194, 1.194, 1.194, 1.194, 1.194, 1.194, 1.194, 1.194, 1.194, 1.194, 1.194, 1.194, 1.194, 1.194, 1.194, 1.194, 1.194, 1.194, 1.194, 1.23, 1.269, 1.269, 1.269, 1.269, 1.269, 1.269, 1.269, 1.269, 1.269, 1.269, 1.269, 1.269, 1.269, 1.269, 1.269, 1.269, 1.236, 1.294, 1.249, 1.217, 1.243, 1.183, 1.216, 1.239, 1.239, 1.239, 1.239, 1.239, 1.239, 1.239, 1.239, 1.239, 1.239, 1.239, 1.239, 1.239, 1.239, 1.26, 1.251, 1.134, 1.189, 1.193, 1.173, 1.186, 1.176, 1.193, 1.181, 1.15, 1.11], "end": "$1.11K", "end_at": 4.04, "end_below": false, "draw": [[0.1, 0], [2.22, 0.45], [3.52, 0.8], [4.04, 1]]}, {"name": "Doing nothing", "color": "cool", "points": [1, 0.995, 0.925, 0.927, 0.92, 0.961, 1.004, 1.024, 1.04, 1.047, 1.066, 1.098, 1.097, 1.106, 1.146, 1.125, 1.145, 1.12, 1.168, 1.17, 1.158, 1.2, 1.224, 1.201, 1.2, 1.162, 1.199, 1.214, 1.213, 1.236, 1.229, 1.273, 1.302, 1.319, 1.25, 1.161, 1.21, 1.233, 1.233, 1.247, 1.266, 1.234, 1.298, 1.337, 1.29, 1.366, 1.34, 1.324, 1.256, 1.238, 1.237, 1.312, 1.359, 1.362, 1.382, 1.398, 1.4, 1.392, 1.257, 0.991, 1.066, 1.046, 1.16, 1.177, 1.228, 1.269, 1.321, 1.317, 1.286, 1.359, 1.479, 1.546, 1.598, 1.673, 1.734, 1.742, 1.637, 1.641, 1.697, 1.779, 1.802, 1.793, 1.843, 1.899, 2.001, 2.012, 2.086, 2.044, 1.995, 1.966, 2.069, 1.995, 1.897, 1.967, 1.996, 1.862, 1.868, 1.747, 1.843, 1.934, 2.028, 2.049, 1.953, 2.025, 2.102, 2.129, 2.058, 2.044, 2.029, 1.987, 1.941, 2.036, 2.064, 2.113, 2.134, 2.208, 2.245, 2.205, 2.253, 2.243, 2.232, 2.22, 2.381, 2.472, 2.516, 2.48, 2.506, 2.513, 2.543, 2.546, 2.592, 2.69, 2.777, 2.855, 2.832, 2.898, 2.882, 2.785, 2.69, 2.817, 2.719, 2.649, 2.705, 2.574, 2.648, 2.663, 2.787, 2.826, 2.837, 2.913, 2.817, 2.852, 2.839, 2.81, 2.953, 2.954, 2.966, 2.984, 2.93, 2.933, 2.91, 2.639, 2.766, 2.777, 2.729, 2.759, 2.736, 2.776, 2.749, 2.675, 2.583], "end": "$2.58K", "end_at": 8.78, "draw": [[0, 0], [7.02, 0], [8.2, 1]]}], "years": ["2020", "2020", "2020", "2020", "2020", "2020"], "draw": [[0.1, 0], [2.22, 0.45], [3.52, 1]], "window": {"from": 0.2, "to": 0.3, "at": 10.76, "text": "the year in the clip"}, "notes": ["Example", "Test, costs 0.12% per trade side. Past results promise nothing."], "tags": [{"text": "both start with $1K", "at": 2.84, "out": 4.04, "y": 300}, {"text": "bought once, did nothing", "at": 7.02, "out": 10.76, "color": "cool", "y": 300}], "clip": 2, "light": [0.15, 0.3, 0.7, 0.78]}}
```

All settings: `{ ...two_curves, tags: [{ at, out, text, color }] labels over the board, years10: 10, clip: 2 (which year, from 0), light: [year in the clip, others from, others until, end points] as 0..1 of the shot }`

</details>

### door_bench

<img src="../../gallery/packs/door_bench.webp" width="200" alt="door bench" loading="lazy">

The closed market door; the rule sits on the bench outside while a calendar runs through the year. First the chart of that year hangs in front.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "door_bench", "params": {"points": [1.286, 1.359, 1.479, 1.546, 1.598, 1.673, 1.734, 1.742, 1.637, 1.641, 1.697, 1.779, 1.802, 1.793, 1.843, 1.899, 2.001, 2.012], "value": "+56%", "value_at": 6.08, "chart": 5.28, "draw": [5.28, 6.08], "sit": 8, "months": ["OCT 2020", "NOV 2020", "DEC 2020", "JAN 2020", "FEB 2020", "MAR 2020", "APR 2020", "MAY 2020", "JUN 2020", "JUL 2020", "AUG 2020", "SEP 2020"], "run": [2.4, 4.44], "name": "THE RULE", "zero": {"at": 10.02, "text": "0%"}, "notes": ["Example", "Test, costs 0.12% per trade side. Past results promise nothing."]}}
```

All settings: `{ points: [...] the year's line, value: "+56%", value_at, draw: [from, until], sit: at (chart away, the bench), months: ["OCT 2020", …], run: [from, until] calendar, name: "THE RULE", zero: { at, text: "0%" }, notes }`

</details>

### ad_phone

<img src="../../gallery/packs/ad_phone.webp" width="200" alt="ad phone" loading="lazy">

One large phone with a loud invented app ad, a price and a Checkout button, and a thumb that trembles over it.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "ad_phone", "params": {"app": "MEGA SIGNAL 9000", "marks": true, "ad": 2, "shout": [{"at": 2.5, "text": "ONLY TODAY!"}], "price": {"at": 3.12, "text": "$49,999"}, "checkout": 3.74, "thumb": 4.44, "source": "Invented ad"}}
```

All settings: `{ app: "GOLD BULL 9000", ad: at, price: { at, text }, checkout: at, thumb: at, close: at (the thumb comes closer), shout: [{ at, text }] flashing lines, marks: true five red crosses at the top, start: true (everything is there from the first picture) }`

</details>

### qty_panel

<img src="../../gallery/packs/qty_panel.webp" width="200" alt="qty panel" loading="lazy">

Calc_panel for a tool that is given away: the same calculator with a small FREE sticker on its corner.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "qty_panel", "params": {"head": "Tool 1 · Position-size calculator", "source": "Example numbers", "title": "example.com", "url": "example.com", "fields": [{"label": "Max capital at risk", "value": "$500", "at": 3.22}, {"label": "Risk per share", "value": "$10", "at": 7.46}], "result": {"label": "Recommended qty", "value": 50, "prefix": "", "suffix": " shares", "land": 9.22}, "sticker": {"at": 5.02, "text": "FREE"}, "slot": {"drop": 0.05, "shut": 1.26, "n": "1"}}}
```

All settings: `{ ...calc_panel, sticker: { at, text }, slot: { drop: at, shut: at, n: "1" } } slot: until the result comes, the tool drops into its place of the box and clicks in`

</details>

### blank_book

<img src="../../gallery/packs/blank_book.webp" width="200" alt="blank book" loading="lazy">

Four tools lie in the box; over it a hand holds up the fifth, a notebook that opens on empty pages, and Sam laughs.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "blank_book", "params": {"zero": {"at": 1.36, "text": "$0"}, "hold": 3.18, "laugh": 4.5, "open": 5.68}}
```

All settings: `{ zero: { at, text }, hold: at, laugh: at, open: at }`

</details>
