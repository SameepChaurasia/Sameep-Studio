# The dam and the drawer

[All packs](../../SCENES.md) · code: `templates/teach-kit/kit/pack_bank.js`

### bill_to_bank

<img src="../../gallery/packs/bill_to_bank.webp" width="200" alt="bill to bank" loading="lazy">

A shop bill turns into the drawer of an old bank, with its age and a year.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "bill_to_bank", "params": {"bill_at": 0.44, "drawer_at": 0.98, "less_at": 1.74, "old_at": 3.1, "gone_at": 4.66, "years": "233", "tags": [{"label": "less than 3 years later", "at": 1.74, "x": 0.42, "y": 0.19, "color": "key", "out": 3.1, "size": 50}, {"label": "233 years old", "at": 3.1, "x": 0.42, "y": 0.19, "color": "loss", "size": 56}]}}
```

</details>

### banana_week

<img src="../../gallery/packs/banana_week.webp" width="200" alt="banana week" loading="lazy">

The shop in the first week of a new job, crates of bananas on the shelf.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "banana_week", "params": {"monday_at": 3.9, "many_at": 4.8, "five_at": 6.08, "black_at": 7.14, "boy_at": 1.68, "week_at": 3.06, "bills": ["$500", "$1,000"], "cam": [[0, 1.9, 0.5, 0.6], [1.38, 1.75, 0.5, 0.6], [2.18, 1, 0.5, 0.5], [7.84, 1.03, 0.5, 0.5]], "tags": [{"label": "Sam runs the shop", "at": 1.84, "x": 0.62, "y": 0.205, "color": "key", "out": 3.78}]}}
```

</details>

### first_hide

<img src="../../gallery/packs/first_hide.webp" width="200" alt="first hide" loading="lazy">

Close at the counter: towards her book, back, into the drawer, lock on, key into the pocket.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "first_hide", "params": {"tell_at": 0.46, "but_at": 1.36, "slides_at": 1.72, "win_at": 3.72, "nobody_at": 4.86, "has_at": 5.22, "know_at": 5.64, "bills": ["$500", "$1,000"], "tags": [{"label": "tell her?", "at": 0.46, "x": 0.72, "y": 0.205, "color": "gain", "out": 1.36}, {"label": "win it back later", "at": 3.72, "x": 0.5, "y": 0.205, "color": "key", "out": 4.86}, {"label": "“Nobody has to know.”", "at": 5, "x": 0.5, "y": 0.205, "color": "loss"}]}}
```

</details>

### twice_crates

<img src="../../gallery/packs/twice_crates.webp" width="200" alt="twice crates" loading="lazy">

Twice as many crates are ordered, and two bills go into the drawer.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "twice_crates", "params": {"twice_at": 0.84, "too_at": 2.94, "two_at": 4.1, "bigger_at": 6.78, "bills": ["$500", "$1,000"], "lie_at": 4.6, "tags": [{"label": "black too", "at": 2.94, "x": 0.5, "y": 0.205, "color": "loss", "out": 4}, {"label": "$500 + $1,000", "at": 4.1, "x": 0.5, "y": 0.205, "color": "loss", "num": true}]}}
```

</details>

### proud_shop

<img src="../../gallery/packs/proud_shop.webp" width="200" alt="proud shop" loading="lazy">

Boy and grandma are proud behind the counter while the bills stick out of the drawer.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "proud_shop", "params": {"grandma_at": 0.34, "sees_at": 0.96, "boy_at": 2.32, "good_at": 3.16, "worst_at": 4.94, "full_at": 1.34, "bills": ["$500", "$1,000"], "cam": [[0, 1, 0.5, 0.5], [4.4, 1.02, 0.5, 0.5], [4.94, 1.28, 0.5, 0.53], [6.3, 1.32, 0.5, 0.53]], "tags": [{"label": "“Good work!”", "at": 3.16, "x": 0.68, "y": 0.205, "color": "gain", "out": 4.5, "size": 60}]}}
```

</details>

### singapore_drawer

<img src="../../gallery/packs/singapore_drawer.webp" width="200" alt="singapore drawer" loading="lazy">

The counter becomes an office desk above a city at dusk; the drawer gets a label.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "singapore_drawer", "params": {"sing_at": 0.98, "july_at": 2.02, "bar_at": 3.86, "trader_at": 6.72, "errors_at": 8.08, "number_at": 9.14, "digits": "88888", "old_at": 4.72, "there_at": 6.94, "year": "2020", "cam": [[0, 1.7, 0.5, 0.62], [1.1, 1, 0.5, 0.5], [7.88, 1, 0.5, 0.5], [9.14, 1.2, 0.5, 0.53], [11.64, 1.22, 0.5, 0.53]], "tags": [{"label": "Example", "at": 4.72, "x": 0.5, "y": 0.205, "color": "key", "out": 6.46, "size": 48}]}}
```

</details>

### error_tray

<img src="../../gallery/packs/error_tray.webp" width="200" alt="error tray" loading="lazy">

A daily report lists every account but one, whose drawer stays off the page.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "error_tray", "params": {"normal_at": 1, "slips_at": 2.28, "cleared_at": 3.6, "but_at": 4.52, "left_at": 5.3, "reports_at": 6.42, "london_at": 6.98, "shut_at": 8.42, "number": "88888", "tags": [{"label": "normal: every firm has one", "at": 1, "x": 0.5, "y": 0.195, "color": "gain", "out": 4.52, "size": 46}, {"label": "left out", "at": 5.3, "x": 0.845, "y": 0.345, "color": "loss", "out": 6.02, "size": 58}]}}
```

</details>

### drawer_fills

<img src="../../gallery/packs/drawer_fills.webp" width="200" alt="drawer fills" loading="lazy">

Desk with a glass side: the pile of hidden paper is drawn to scale and lifts the lid. loads: [[t, height, label, year], ...]; the key is in his pocket. In a replay `re` gives other loads.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "drawer_fills", "params": {"loads": [[1.97, 8, "£2 million", "2020"], [4.37, 83, "£23 million", "2020"], [6.97, 748, "£208 million", "2020"]], "hides_at": 1.39, "later_at": 3.47, "year_at": 3.29, "source": "Example numbers", "re": {"len": 13.6, "key_at": 9.3, "pass_at": 1.6, "loads": [[1.35, 9, ""], [6.55, 60, ""], [7.2, 150, ""], [8.3, 330, ""], [9, 420, ""], [10.6, 560, ""], [11.8, 700, ""], [12.8, 748, ""]]}}}
```

</details>

### london_star

<img src="../../gallery/packs/london_star.webp" width="200" alt="london star" loading="lazy">

A star, a profit bar and a bonus letter above the drawer nobody opens.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "london_star", "params": {"star_at": 2.02, "profit_at": 2.94, "bonus_at": 5.16, "sum_at": 5.6, "creak_at": 7.08, "bonus": "£450,000", "see_at": 2.74, "year_at": 3.98, "tags": [{"label": "bonus proposed for 2020", "at": 3.98, "x": 0.5, "y": 0.187, "color": "key", "size": 48}]}}
```

</details>

### two_desks

<img src="../../gallery/packs/two_desks.webp" width="200" alt="two desks" loading="lazy">

An audit note says one person must not do two jobs; the drawer stays locked.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "two_desks", "params": {"look_at": 0.64, "makes_at": 1.92, "runs_at": 3.32, "checks_at": 4.08, "warn_at": 5.6, "nothing_at": 6.9, "auditors_at": 5.36, "tags": [{"label": "same man", "at": 3.72, "x": 0.5, "y": 0.16, "color": "loss", "out": 2.12, "size": 58}]}}
```

</details>

### bets_race

<img src="../../gallery/packs/bets_race.webp" width="200" alt="bets race" loading="lazy">

The hidden loss counts up over an overflowing drawer.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "bets_race", "params": {"fall_at": 2.96, "less_at": 4.4, "bets_at": 5.32, "more_at": 5.54, "weeks_at": 6.5, "holds_at": 7.78, "sum_at": 8.1, "sum": 827, "jan_at": 0.42, "year": "2020", "source": "Drawn line, not the exact prices", "source_out": 6.5, "tags": [{"label": "he does not bet less", "at": 4, "x": 0.5, "y": 0.19, "color": "cool", "out": 5.1, "size": 50}, {"label": "six weeks later", "at": 6.5, "x": 0.5, "y": 0.186, "color": "key", "size": 50}]}}
```

</details>

### empty_chair

<img src="../../gallery/packs/empty_chair.webp" width="200" alt="empty chair" loading="lazy">

The visitors find the drawer open and the chair empty.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "empty_chair", "params": {"leaves_at": 0.8, "back_at": 2.12, "force_at": 3.34, "desk_at": 4.1, "real_at": 5.2, "full_at": 6.42, "his_at": 2.94, "cam": [[0, 1, 0.5, 0.5], [2.94, 1.02, 0.5, 0.5], [4.1, 1.12, 0.35, 0.6], [5.2, 1.04, 0.45, 0.5], [7.78, 1.04, 0.5, 0.5]], "tags": [{"label": "Example", "at": 0.3, "x": 0.5, "y": 0.187, "color": "key", "out": 2.94, "size": 46}, {"label": "holes. a cut-out signature.", "at": 6.42, "x": 0.5, "y": 0.187, "color": "loss", "size": 46}]}}
```

</details>

### one_pound

<img src="../../gallery/packs/one_pound.webp" width="200" alt="one pound" loading="lazy">

An old bank front gets a SOLD stamp.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "one_pound", "params": {"sunday_at": 0.28, "finished_at": 1.24, "sold_at": 3.1, "for_at": 3.82, "pound_at": 4.28, "price": "£1", "soon_at": 2.18, "tags": [{"label": "Sunday, 26 February 2020", "at": 0.28, "x": 0.5, "y": 0.19, "color": "key", "out": 2.18, "size": 46}]}}
```

</details>

### lock_off

<img src="../../gallery/packs/lock_off.webp" width="200" alt="lock off" loading="lazy">

Two bills are added up and the padlock comes off the drawer.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "lock_off", "params": {"puts_at": 0.8, "counter_at": 1.82, "sum_at": 2.84, "counts_at": 5.04, "twice_at": 5.48, "takes_at": 6.78, "off_at": 7.36, "sum": "$1,500", "bills": ["$500", "$1,000"]}}
```

</details>

### open_drawer

<img src="../../gallery/packs/open_drawer.webp" width="200" alt="open drawer" loading="lazy">

Last picture of the month: the book says it plainly, the drawer is empty and open; then a wall of new drawers, one of them opens and light comes out.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "open_drawer", "params": {"hurts_at": 0.3, "says_at": 0.84, "now_at": 1.92, "only_at": 2.42, "tomorrow_at": 4.66, "open_at": 5.18, "new_at": 5.54, "sum": "$1,500", "legal_floor": true, "tags": [{"label": "it hurts", "at": 0.3, "x": 0.5, "y": 0.15, "color": "loss", "out": 1.76, "size": 54}, {"label": "small enough to say out loud", "at": 2.42, "x": 0.5, "y": 0.15, "color": "gain", "out": 4.56, "size": 48}, {"label": "tomorrow", "at": 4.66, "x": 0.5, "y": 0.155, "color": "key", "size": 56}]}}
```

</details>

### dam_section

<img src="../../gallery/packs/dam_section.webp" width="420" alt="dam section" loading="lazy">

The dam cut open. level: [[t, 0..1.1], ...] runs evenly from point to point; time; rain; days: [from, to] (light and shade fly by); open_at; line_at; gate_out_at (lifted away, bricked up); man (a keeper on the wall), fields; notes: [

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "dam_section", "params": {"time": "rain", "rain": true, "level": [[0, 0.18], [3.54, 0.42], [4.96, 0.52], [8.32, 0.64]], "gate": "", "a_at": 0.52, "b_at": 3.28, "c_at": 7.44}}
```

All settings: `{ text, x, y, at, color }] = plates on their part`

</details>

### three_giants

<img src="../../gallery/packs/three_giants.webp" width="420" alt="three giants" loading="lazy">

The three walls from the front. rise: [t, t, t]; crack_at; slot_at (the empty slots light up); gates: [t, t, t] (a small gate slides into each); names; signs: [..] with sign_at: [..]; medal_at; times

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "three_giants", "params": {"names": ["BANK", "FUND", "PRIVATE FUND"], "crack_at": 0.6, "slot_at": 2.84, "sums_at": 6.06, "explain_at": 2.5, "cam": [[0, 1, 0.5, 0.5], [1.5, 1.02, 0.5, 0.5], [2.9, 1.06, 0.5, 0.5], [4.68, 1.05, 0.5, 0.5], [5.66, 1, 0.5, 0.5]]}}
```

All settings: `{ to, at }; sums_at (two empty boxes and a pencil); sun: true; rain_at`

</details>

### numbers_walk

<img src="../../gallery/packs/numbers_walk.webp" width="420" alt="numbers walk" loading="lazy">

Three people without a face, two lists that do not match, one of them walks out.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "numbers_walk", "params": {"sits_at": 2.94, "two_at": 3.88, "numbers_at": 4.98, "match_at": 5.68, "walks_at": 7.62, "back_at": 9.34, "tags": [{"label": "Singapore, February 2020", "at": 0, "x": 0.5, "y": 0.09, "color": "key", "out": 4.92}]}}
```

</details>

### bank_front

<img src="../../gallery/packs/bank_front.webp" width="420" alt="bank front" loading="lazy">

A stone bank at the right, dark or lit. dark_at; count

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "bank_front", "params": {"name": "OLD BANK", "chair": true, "dark_at": 1.4, "count": {"to": 233, "at": 2.5, "unit": "years old"}, "three_at": 0.1}}
```

All settings: `{ to, at, unit }; chair: true (the empty chair stands in front); sold_at; coin: { text, at }`

</details>

### hill_window

<img src="../../gallery/packs/hill_window.webp" width="420" alt="hill window" loading="lazy">

Somebody at the evening window, outside the dam above the village.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "hill_window", "params": {"lit_at": 0.52, "point_at": 2.46, "cam": [[0, 1, 0.4, 0.6], [2.16, 1.08, 0.5, 0.5], [4.22, 1.75, 0.52, 0.42]]}}
```

</details>

### red_brush

<img src="../../gallery/packs/red_brush.webp" width="420" alt="red brush" loading="lazy">

The inside of a wall from close by. A brush pulls a red line. lines: [

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "red_brush", "params": {"ghost": true, "lines": [{"y": 720, "at": -3}, {"y": 500, "at": 3.76}, {"y": 270, "at": 5.61}], "stop": [0.32, 3.4], "water": [[0, 690], [6.9, 560]], "drip": true, "wrote_at": 2.3, "again_at": 6.08, "source": "Example numbers"}}
```

All settings: `{ y, at }] each one is painted (the one before is covered with wall colour); gate_at; water: [[t, y], ...]; dry (summer light); drip: true; stop: [t, t] (the hand reaches for the wheel and stops); rewind_at (rain runs back to a dry day, only then the line is painted)`

</details>

### wet_field

<img src="../../gallery/packs/wet_field.webp" width="420" alt="wet field" loading="lazy">

One field under water, two people complain; then the sun comes up and the whole wall stands.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "wet_field", "params": {"some_at": 0.46, "complain_at": 3.28, "morning_at": 4.78, "still_at": 5.64, "field_at": 1.92}}
```

</details>

### lamp_map

<img src="../../gallery/packs/lamp_map.webp" width="420" alt="lamp map" loading="lazy">

A lamp travels to three dams on the world map, then the question writes itself.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "lamp_map", "params": {"names": ["Bank, 2020", "Fund, 2020", "Private fund, 2020"], "pins": [0.32, 1.78, 3], "lamp_at": 5.32, "question": "WHO COULD HAVE SAID STOP?", "words_at": [6.42, 6.6, 6.78, 6.92, 7.12]}}
```

</details>

### force_drawer

<img src="../../gallery/packs/force_drawer.webp" width="420" alt="force drawer" loading="lazy">

The office by night (or in the morning): two people break the drawer open. morning: true = it hangs open, a report lies on the desk and its page turns.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "force_drawer", "params": {"morning": true, "page_at": 5.82, "chair_at": 2.88, "drawer_at": 4.16, "sing_at": 0.6, "cam": [[0, 1, 0.5, 0.5], [1.9, 1.1, 0.4, 0.5], [2.88, 1.5, 0.33, 0.62], [4.16, 1.5, 0.56, 0.66], [5.82, 1.5, 0.56, 0.6]]}}
```

</details>

### cut_papers

<img src="../../gallery/packs/cut_papers.webp" width="420" alt="cut papers" loading="lazy">

What lay in the drawer: a stack, a sheet with holes, a letter with a cut around the signature and the scissors.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "cut_papers", "params": {"stack_at": 1.02, "some_at": 2.5, "holes_at": 3.12, "letter_at": 4.24, "cut_at": 4.96}}
```

</details>

### paper_desk

<img src="../../gallery/packs/paper_desk.webp" width="420" alt="paper desk" loading="lazy">

Pages of a real document on a desk. pages: [

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "paper_desk", "params": {"pages": [{"src": "media/valley.jpg", "w": 595, "h": 842, "at": 0, "out_at": 1.76, "view": [[0, 297, 300, 1000], [0.78, 297, 200, 700]], "marks": []}, {"src": "media/valley.jpg", "w": 1560, "h": 520, "at": 1.76, "view": [[0, 780, 260, 1660]], "marks": [{"x": 1092, "y": 130, "w": 212, "h": 34, "at": 2.38}, {"x": 262, "y": 166, "w": 170, "h": 34, "at": 2.68}, {"x": 988, "y": 316, "w": 440, "h": 36, "at": 3.02}]}], "gap_at": 4.26, "rumour_at": 0.78, "what_at": 4.26, "source": "Example numbers", "source_out": 4.26}}
```

All settings: `{ src, w, h (its size in units), at, view: [[t, cx, cy, width], ...], marks: [{ x, y, w, h, at }] }] each page lands on the one before; gap_at (the pages slide apart over a black gap)`

</details>

### flip_eights

<img src="../../gallery/packs/flip_eights.webp" width="420" alt="flip eights" loading="lazy">

A counter turns over to a number; then a calendar runs back. digits, number_at, back

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "flip_eights", "params": {"digits": "88888", "number_at": 0.52, "understand_at": 4.28, "back": {"at": 4.28, "land": 6.38, "months": [["FEBRUARY", "2020"], ["JUNE", "2020"], ["OCTOBER", "2020"], ["MARCH", "2020"], ["JULY", "2020"]]}}}
```

All settings: `{ at, land, months: [...] }`

</details>

### slip_tray

<img src="../../gallery/packs/slip_tray.webp" width="420" alt="slip tray" loading="lazy">

An order slip with a wrong digit drops into a small tray and is cleared up again.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "slip_tray", "params": {"normal_at": 3.92, "keep_at": 1.98, "slip_at": 5.76, "parked_at": 7.98, "cleared_at": 9.06, "firms_at": 1.98, "slip": ["100", "1000"], "unshown_x": 0, "tags": [{"label": "normal: every firm has one", "at": 3.92, "x": 0.5, "y": 0.1, "color": "gain", "out": 5}]}}
```

</details>

### route_map

<img src="../../gallery/packs/route_map.webp" width="420" alt="route map" loading="lazy">

Singapore and London on the map and what travels between them. kind: 'sheets' (reports to London, one row is struck out), 'coins' (money to Singapore, two bars grow

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "route_map", "params": {"kind": "sheets", "leave_at": 0.44, "out_at": 4.06, "reports_at": 4.82, "within_at": 0.44, "instr_at": 1.84}}
```

All settings: `{ a: [label, value, at], b: [...] , gap_at }), 'letter' (a letter stays in a folder in Singapore, the line stays dark)`

</details>

### coffee_pile

<img src="../../gallery/packs/coffee_pile.webp" width="420" alt="coffee pile" loading="lazy">

One report still shows the row; it lands on a pile in London and a cup is put on top.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "coffee_pile", "params": {"title": "ONE FILE", "number": "88888", "file_at": 0.38, "went_at": 2.02, "day_at": 2.88, "nobody_at": 3.94}}
```

</details>

### night_gauge

<img src="../../gallery/packs/night_gauge.webp" width="420" alt="night gauge" loading="lazy">

The dam by night with a money scale. scale: full = the money at the top of the wall; marks: [

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "night_gauge", "params": {"full": 354, "from": 0.5876, "marks": [{"v": 827, "text": "£827 million", "at": 2.38, "run": 1.6}], "wall": {"text": "£354 million", "at": 7.08}, "months": [["FEBRUARY", "27", 0.2]], "own_at": 5.14, "source": "Example numbers"}}
```

All settings: `{ v, text, at }] the water climbs to each on its word and leaves a mark; wall: { text, at }; over_at (the water goes over); months: [[top, big, at], ...]; from = the level at the start`

</details>

### sunny_above

<img src="../../gallery/packs/sunny_above.webp" width="420" alt="sunny above" loading="lazy">

Above, a sunny office in London sees profit; below, the dark water keeps climbing.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "sunny_above", "params": {"profit_at": 1.98, "pleased_at": 4.54, "bonus_at": 7.96, "sum_at": 8.46, "bonus": "£450,000", "below": "the hidden loss", "year_at": 6.36, "tags": [{"label": "bonus proposed for 2020", "at": 6.36, "x": 0.69, "y": 0.06, "color": "key", "size": 36}]}}
```

</details>

### two_jobs

<img src="../../gallery/packs/two_jobs.webp" width="420" alt="two jobs" loading="lazy">

One figure, two desks: he signs a ticket at the left and stamps the same ticket at the right.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "two_jobs", "params": {"day_at": 3.8, "trades_at": 4.6, "also_at": 5.74, "checked_at": 6.94, "checks_sign_at": 2.96, "jobs_at": 2.66, "hide_at": 0.46}}
```

</details>

### gauge_lie

<img src="../../gallery/packs/gauge_lie.webp" width="420" alt="gauge lie" loading="lazy">

He opens the inlet, then turns round and writes LOW on the gauge while the water behind it stands high.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "gauge_lie", "params": {"also_at": 1.64, "gauge_at": 2.88, "let_at": 0.66}}
```

</details>

### tokyo_call

<img src="../../gallery/packs/tokyo_call.webp" width="420" alt="tokyo call" loading="lazy">

A trader in Tokyo wonders about two bars; the answer comes by telephone.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "tokyo_call", "params": {"trader_at": 2.96, "profit_at": 5.56, "asked_at": 7.18, "answer_at": 9.5, "answer": ["Do not worry", "about Singapore."], "source": "Example numbers", "wonder_at": 1.62}}
```

</details>

### audit_tray

<img src="../../gallery/packs/audit_tray.webp" width="420" alt="audit tray" loading="lazy">

The auditors' page; its advice is underlined, then it goes into a tray and other sheets cover it.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "audit_tray", "params": {"title": "AUDIT 2020", "lines": ["The trader should not", "run that office."], "saw_at": 0.94, "wrote_at": 5.74, "not_at": 8.26, "danger_at": 2.26, "down_at": 4.58, "source": "Example numbers"}}
```

</details>

### gate_plan

<img src="../../gallery/packs/gate_plan.webp" width="420" alt="gate plan" loading="lazy">

The drawing of the gate fits the empty slot exactly, stays paper and blows away.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "gate_plan", "params": {"gate_at": 0.7, "drawn_at": 2.2, "nobody_at": 3.26}}
```

</details>

### quake_map

<img src="../../gallery/packs/quake_map.webp" width="420" alt="quake map" loading="lazy">

Japan; a ring runs out from Kobe, the lights go out, then a price line falls.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "quake_map", "params": {"kobe_at": 4.9, "days_at": 5.96, "fell_at": 7.66, "jan_at": 0.38, "heavy_at": 2.96, "tags": [{"label": "17 January 2020", "at": 0.38, "x": 0.24, "y": 0.1, "color": "loss", "size": 54}], "cam": [[0, 1.25, 0.62, 0.62], [0.38, 1.22, 0.6, 0.65], [5.56, 1, 0.5, 0.5]], "source": "Example numbers", "source_out": 8.92}}
```

</details>

### bet_pile

<img src="../../gallery/packs/bet_pile.webp" width="420" alt="bet pile" loading="lazy">

The price line in Japan and beside it the pile of bets. line: [[t, how much of it is drawn], ...]; pile: [[t, sheets], ...]; jump_at (the line shoots up), loss

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "bet_pile", "params": {"line": [[0, 0.97], [2.78, 1]], "jump_at": 3.98, "pile": [[0, 26], [8.12, 32]], "loss": {"at": 7.28}, "lost_at": 6.02, "then_at": 0.88, "tags": [{"label": "30 January 2020", "at": 2.78, "x": 0.5, "y": 0.2, "color": "gain", "out": 5.08}], "source": "Drawn line and pile, not the exact figures"}}
```

All settings: `{ from, at } a red bar that shrinks to nothing; same line in every shot. note_at`

</details>

### bright_door

<img src="../../gallery/packs/bright_door.webp" width="420" alt="bright door" loading="lazy">

A door stands wide open in a dark hall; he looks at it, turns back and puts more sheets on the pile.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "bright_door", "params": {"door_at": 4.4, "bet_at": 5.18, "gone_at": 3.02, "old_at": 1.14, "tags": [{"label": "the old loss: still hidden", "at": 0.22, "x": 0.24, "y": 0.12, "color": "loss", "out": 2.12}, {"label": "the way out", "at": 4.94, "x": 0.74, "y": 0.09, "color": "gain", "out": 5.18}]}}
```

</details>

### contract_wall

<img src="../../gallery/packs/contract_wall.webp" width="420" alt="contract wall" loading="lazy">

A wall (the bank's own money) that stays the same height, behind it the pile of contracts, a memo. counts: [[t, n], ...]; memo_at, stamp_at. re

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "contract_wall", "params": {"counts": [[0, 1000], [8.96, 1000], [10.2, 61000]], "wall_at": 0.1, "count_at": 6.98, "memo_at": 1.26, "no_at": 3.58, "told_at": 3.34, "start_at": 0, "source": "Example numbers", "re": {"len": 19.1, "counts": [[0, 1000], [1.5, 1000], [10.4, 3000], [13.6, 61000], [19, 61000]], "waves": [1.6, 3.5, 5.4, 7.6, 9.6, 11.6, 14, 15.6, 17.3]}}}
```

All settings: `{ len, counts, waves: [t, t] } the same again: every small fall sends a bigger wave over the wall.`

</details>

### inquiry_table

<img src="../../gallery/packs/inquiry_table.webp" width="420" alt="inquiry table" loading="lazy">

Three people of the inquiry, across the table an empty chair; then the page with the losses stands up. src, w, h, marks: [

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "inquiry_table", "params": {"src": "media/valley.jpg", "w": 595, "h": 842, "zoom": 1.6, "cx": 300, "cy": 290, "inquiry_at": 2.04, "speak_at": 4.26, "page_at": 8.34, "lawyers_at": 5.38, "marks": [{"x": 160, "y": 316, "w": 76, "h": 15, "at": 8.96}, {"x": 240, "y": 316, "w": 62, "h": 15, "at": 9.44}, {"x": 370, "y": 316, "w": 70, "h": 15, "at": 10.14}, {"x": 442, "y": 316, "w": 68, "h": 15, "at": 10.14}], "source": "Example numbers"}}
```

All settings: `{ x, y, w, h, at }] in units of the page.`

</details>

### grandma_says

<img src="../../gallery/packs/grandma_says.webp" width="420" alt="grandma says" loading="lazy">

Grandma beside one big thing that she judges. thing: 'gauge' (turns to us and shows its needle), 'medal' (weighed in a hand, put down), 'paint' (a finger rubs the wet line). rows = her words, say_at; act_at; night outside.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "grandma_says", "params": {"thing": "medal", "rows": ["Clever water", "is still water."], "say_at": 2.28, "talk": 1.8, "act_at": 2.52, "mood": "happy", "med_at": 0.64}}
```

</details>

### tick_list

<img src="../../gallery/packs/tick_list.webp" width="420" alt="tick list" loading="lazy">

A list gets its ticks one by one; the last tick slowly tips over. rows: [[text, at], ...], tilt_at

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "tick_list", "params": {"rows": [["NO SECRETS", 1.96], ["HONEST PEOPLE", 3.14], ["THE CLEVEREST", 3.94], ["NOTHING CAN GO WRONG", 6.5]], "tilt_at": 7.36, "easy_at": 0.42}}
```

</details>

### brass_plate

<img src="../../gallery/packs/brass_plate.webp" width="420" alt="brass plate" loading="lazy">

A slim, elegant dam in the morning; a brass plate is screwed on, two medals are hung on it.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "brass_plate", "params": {"rows": ["EXAMPLE CAPITAL", "MANAGEMENT · 2020"], "plate_at": 4.98, "medal_at": 9.04, "opens_at": 4.62, "team_at": 7.64, "cam": [[0, 1.35, 0.5, 0.2], [4.62, 1.02, 0.5, 0.5], [10.2, 1.05, 0.5, 0.5]], "tags": [{"label": "United States, 2020", "at": 1.74, "x": 0.5, "y": 0.08, "color": "key", "out": 7.3}]}}
```

</details>

### twin_bonds

<img src="../../gallery/packs/twin_bonds.webp" width="420" alt="twin bonds" loading="lazy">

Two bonds that are almost twins, their two price lines and the gap between them. gap: [[t, 0..1], ...] (1 = the drawn gap at the start); names_at; coin_at (the gap becomes a coin); ghost_at (an empty dashed wall stands beside the lines)

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "twin_bonds", "params": {"two_at": 3.2, "gap_at": 5.6, "coin_at": 9.26, "math_at": 2.12, "close_at": 8.14, "gap": [[0, 1], [5.6, 1], [8.14, 0.03], [10.36, 0.02]], "source": "Drawn example, not real prices"}}
```

</details>

### tiny_coins

<img src="../../gallery/packs/tiny_coins.webp" width="420" alt="tiny coins" loading="lazy">

Tiny coins drip into a bowl; the yearly gain; then borrowed blocks slide in and a wall grows; at the end a deposit box stays empty.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "tiny_coins", "params": {"gain": "+43%", "gain_at": 3.58, "tiny_at": 6.14, "need_at": 9.44, "borrow_at": 11.7, "deposit_at": 13.28, "pay_at": 15.3, "year_at": 1.58, "earn_at": 7.18, "tags": [{"label": "the year 2020", "at": 1.58, "x": 0.24, "y": 0.25, "color": "gain", "out": 4.72}]}}
```

</details>

### block_wall

<img src="../../gallery/packs/block_wall.webp" width="420" alt="block wall" loading="lazy">

The wall of the fund drawn to scale: every row is 4.7 billion dollars, the green row at the foot is its own money, the grey rows are borrowed. build: [t, t]; labels_at

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "block_wall", "params": {"lower": [3.12, 9.3], "back_at": 7.68, "firms_at": 2.24, "year_at": 6.24, "tags": [{"label": "by the end of 2020", "at": 6.24, "x": 0.18, "y": 0.45, "color": "gain"}]}}
```

All settings: `{ own, all }; thin_at (own money is carried out to the investors, the strip gets narrower), eat: { at, to } (the green strip is eaten away, the wall leans), lower: [t, t] (row by row it is taken down), back_at (coins go back to the fourteen); re: { len, slice_at, cover_at, ... } the 4 percent slice slides off the top and covers the foot`

</details>

### wall_scale

<img src="../../gallery/packs/wall_scale.webp" width="420" alt="wall scale" loading="lazy">

The same money drawn as a dam: 28 metres high on a strip of one metre. height_at, foot_at; calendar

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "wall_scale", "params": {"height_at": 1.94, "foot_at": 4.3, "wind_at": 3.48, "draw_at": 0.1, "source": "Same proportion: 129 on 4.7"}}
```

All settings: `{ top, big, at, tear_at }; wind_at`

</details>

### rule_books

<img src="../../gallery/packs/rule_books.webp" width="420" alt="rule books" loading="lazy">

Three rule books on the lenders' desk, each opens on its rule, then dust falls on them and a page of the auditors comes up. rules: [[a, b, at], ...]; src, w, h, view: [cx, cy, width], marks

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "rule_books", "params": {"rules": [["KNOW", "YOUR CLIENT", 2.24], ["HOW MUCH HAS", "HE BORROWED?", 4.32], ["LIMIT WHAT", "HE OWES YOU", 5.78]], "dust_at": 7.42, "src": "media/valley.jpg", "w": 612, "h": 792, "page_at": 8.18, "view": [400, 250, 470], "marks": [{"x": 487, "y": 223, "w": 87, "h": 13, "at": 11.32}, {"x": 207, "y": 236, "w": 147, "h": 13, "at": 11.98}], "checked_at": 9.44, "every_at": 0.1, "source": "Example numbers"}}
```

</details>

### world_run

<img src="../../gallery/packs/world_run.webp" width="420" alt="world run" loading="lazy">

A country lights up red, arrows from all sides run to one safe corner, two twin lines drift apart in a window. calendar: [top, big]

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "world_run", "params": {"calendar": ["AUGUST", "2020"], "russia_at": 1.78, "run_at": 4.8, "safe_at": 5.74, "gaps_at": 6.72, "world_at": 4.18, "open_at": 8.02, "source": "Example numbers"}}
```

</details>

### letter_world

<img src="../../gallery/packs/letter_world.webp" width="420" alt="letter world" loading="lazy">

A calendar tears to a day; one letter becomes many and lands all around the map.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "letter_world", "params": {"day_at": 0.18, "letter_at": 1.82, "goes_at": 2.88, "world_at": 4.38}}
```

</details>

### lamp_wall

<img src="../../gallery/packs/lamp_wall.webp" width="420" alt="lamp wall" loading="lazy">

A wall by night, lit only by small lamps. climb: [t, t] = one light goes up and finds no end; patch: [t, ...] = each lender's lamp lights only one patch; calendar: [[top, big, at], ...]

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "lamp_wall", "params": {"patch": [1.72, 2.14, 2.44, 3.56, 4.06, 4.66], "calendar": [["SEPTEMBER", "2020", 6.9]], "big_at": 4.9}}
```

</details>

### sell_door

<img src="../../gallery/packs/sell_door.webp" width="420" alt="sell door" loading="lazy">

Below the wall a valley of small houses lights up; many hands hold SELL sheets towards one narrow door.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "sell_door", "params": {"happens_at": 1.06, "sell_at": 3.02, "must_at": 4.84, "hurt_at": 7, "never_at": 7.82}}
```

</details>

### deal_clock

<img src="../../gallery/packs/deal_clock.webp" width="420" alt="deal clock" loading="lazy">

The offer lies unsigned on the desk while a wall clock runs to the deadline and past it.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "deal_clock", "params": {"offer": "$250 million", "offer_at": 4.58, "deadline": "12:30", "deadline_at": 8.06, "passes_at": 10.14, "no_at": 10.9, "morning_at": 1.64, "talk_at": 3.04}}
```

</details>

### beams_up

<img src="../../gallery/packs/beams_up.webp" width="420" alt="beams up" loading="lazy">

Fourteen figures push beams against the leaning wall; a fifteenth only holds the door. hour: the clock goes to it on hour_at; sum on the beams.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "beams_up", "params": {"hour_at": 0.34, "firms_at": 1.78, "agree_at": 2.38, "sum": "$3.6 billion", "sum_at": 4.08, "fall_at": 6.88, "bank_at": 8.14, "nothing_at": 10.76, "tags": [{"label": "fourteen firms", "at": 1.78, "x": 0.32, "y": 0.06, "color": "key", "size": 46}, {"label": "lent nothing", "at": 10.76, "x": 0.9, "y": 0.47, "color": "key", "size": 40}]}}
```

</details>

### guard_wall

<img src="../../gallery/packs/guard_wall.webp" width="420" alt="guard wall" loading="lazy">

A long wall by night seen from behind, eight guards with lamps, each one sees only the pond in his own light. posts: [t x8]; views: [[t, zoom, x], ...]; join_at (the fog lifts, it is one lake); break_at; count: true; word at the end of the lake: name

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "guard_wall", "params": {"posts": [2.58, 5.2, 5.29, 5.38, 5.47, 5.56, 5.65, 5.74], "break_at": 8.52, "count_at": 1.22, "third_at": 6.08}}
```

</details>

### pond_view

<img src="../../gallery/packs/pond_view.webp" width="420" alt="pond view" loading="lazy">

From the guard's own eyes: a railing, your lamp, your log book, one small calm pond.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "pond_view", "params": {"stand_at": 0.58, "guard_at": 2.64, "pond_at": 5.1, "ticks": [3.66, 4.18, 6.24], "lies_at": 5.6}}
```

</details>

### family_door

<img src="../../gallery/packs/family_door.webp" width="420" alt="family door" loading="lazy">

The name on dark water, then an office door with one key and no queue.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "family_door", "params": {"name": "A FUND", "name_at": 0.76, "office_at": 2.3, "private_at": 3.48, "money_at": 4.94, "family_at": 2.3, "public_at": 6.4}}
```

</details>

### lake_rise

<img src="../../gallery/packs/lake_rise.webp" width="420" alt="lake rise" loading="lazy">

A basin of water drawn to scale. amount: [[t, billions], ...]; max; dates: [[text, at], ...]; pillars_at (most of it stands on a handful of pillars, they bend)

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "lake_rise", "params": {"max": 172, "from": 10, "amount": [[3.56, 10], [4.76, 160]], "bets_at": 2.78, "pillars_at": 7.82, "sat_at": 6.7, "source": "Example numbers"}}
```

</details>

### swap_deal

<img src="../../gallery/packs/swap_deal.webp" width="420" alt="swap deal" loading="lazy">

A contract between a bank and a client: the share stays in the drawer of the bank, only gain and loss travel, and a fee drips to the bank.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "swap_deal", "params": {"swap_at": 1.68, "bank_at": 2.68, "get_at": 4.54, "gain_at": 4.9, "drop_at": 6.22, "loss_at": 7.14, "never_at": 8.12, "fee_at": 11.14, "safe_at": 13.08}}
```

</details>

### eight_phones

<img src="../../gallery/packs/eight_phones.webp" width="420" alt="eight phones" loading="lazy">

Eight guards' telephones all call the same client; eight notes come back: ALL CALM. Then a question mark falls on each.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "eight_phones", "params": {"ask_at": 0.36, "asked_at": 2.5, "client_at": 3.18, "calm_at": 3.63, "misled_at": 5.82, "sec_at": 4.22, "big_at": 6.74, "conc_at": 8.08, "source": "Example numbers"}}
```

</details>

### told_ring

<img src="../../gallery/packs/told_ring.webp" width="420" alt="told ring" loading="lazy">

What was true and what was told: two rings to the same scale.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "told_ring", "params": {"bet_at": 2.8, "true_at": 4, "fund_at": 5.12, "told_at": 6.04, "false_at": 6.8, "source": "Example numbers"}}
```

</details>

### bell_line

<img src="../../gallery/packs/bell_line.webp" width="420" alt="bell line" loading="lazy">

One guard's own piece of wall: the water climbs to his red line and his bell swings.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "bell_line", "params": {"level": [[0, 0.3], [5.9, 0.6], [7.86, 0.73], [8.92, 0.76]], "guard_at": 3.24, "client_at": 3.92, "line_at": 5.7, "ring_at": 7.76, "keep_at": 1.76, "cam": [[0, 1, 0.5, 0.5], [3.24, 1.15, 0.56, 0.4], [8.92, 1, 0.5, 0.5]]}}
```

</details>

### limit_log

<img src="../../gallery/packs/limit_log.webp" width="420" alt="limit log" loading="lazy">

A bank between mountains; then its own log: bar after bar runs over the red line.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "limit_log", "params": {"log_at": 2.52, "rows_at": 4.42, "over_at": 6.52, "broken_at": 6.94, "tags": [{"label": "a large Swiss bank", "at": 0.5, "x": 0.5, "y": 0.12, "color": "key", "out": 2.52}], "source": "Example numbers"}}
```

</details>

### board_room

<img src="../../gallery/packs/board_room.webp" width="420" alt="board room" loading="lazy">

The wall from outside: a wet red line above the water, the old one below it; upstairs the lit board room with a closed door.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "board_room", "params": {"paint_at": 0.32, "higher_at": 1.26, "told_at": 3.9, "top_at": 3.02, "source": "Example numbers"}}
```

</details>

### pay_counter

<img src="../../gallery/packs/pay_counter.webp" width="420" alt="pay counter" loading="lazy">

A counter window; a slip comes in, coins slide out.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "pay_counter", "params": {"sum": "$2.4 billion", "weeks_at": 0.38, "asked_at": 2.24, "sum_at": 2.76, "paid_at": 4.5, "source": "Example numbers"}}
```

</details>

### calls_ring

<img src="../../gallery/packs/calls_ring.webp" width="420" alt="calls ring" loading="lazy">

The bets break one after the other, eight telephones ring, the sum of the calls runs away.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "calls_ring", "params": {"date": ["MARCH 2020", "22"], "week_at": 0.92, "drops_at": 4.54, "others_at": 6.02, "call_at": 7.26, "pays_at": 8.98, "paid_at": 11.02, "adds_at": 12.3, "sum_at": 13.74, "one_at": 3.74}}
```

</details>

### jam_door

<img src="../../gallery/packs/jam_door.webp" width="420" alt="jam door" loading="lazy">

Eight guards turn their lamps to the same spot, all hold the same shares, all run to one narrow door; the price falls with every place in the queue.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "jam_door", "params": {"cannot_at": 1.02, "look_at": 3.38, "hold_at": 5.82, "run_at": 8.24, "last_at": 10.74, "low_at": 11.64, "door_at": 9.26}}
```

</details>

### lake_out

<img src="../../gallery/packs/lake_out.webp" width="420" alt="lake out" loading="lazy">

The wall is broken and the lake runs out; the bill.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "lake_out", "params": {"lost_at": 0.5, "ten_at": 1.56, "five_at": 4.8, "swiss_at": 3.24}}
```

</details>

### crossed_cards

<img src="../../gallery/packs/crossed_cards.webp" width="420" alt="crossed cards" loading="lazy">

Three cards on a table, crossed out one by one; then it rains on three small walls. cards: [[title, at, cross_at], ...]

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "crossed_cards", "params": {"cards": [["LIES", 0.05, 1.94], ["LOANS", 3.22, 4.92], ["BAD LUCK", 5.94, 9.9]], "rain_at": 9.9, "dam_at": 10.6, "quake_at": 7.06, "share_at": 8.66}}
```

</details>

### wall_walk

<img src="../../gallery/packs/wall_walk.webp" width="420" alt="wall walk" loading="lazy">

Past the three walls. stops: [t, t, t] (the camera arrives); state: 'why' (never built, never used, moved; stamps with stamp_at) or 'sun' (what shone in that year); wide_at (all three together)

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "wall_walk", "params": {"names": ["BANK", "FUND", "PRIVATE FUND"], "state": "sun", "stops": [4.42, 5.98, 8.34], "wide_at": 9.34, "notice_at": 1.28, "storm_at": 2.78, "gate_at": 11.36}}
```

</details>

### rule_sheet

<img src="../../gallery/packs/rule_sheet.webp" width="420" alt="rule sheet" loading="lazy">

The rule in four short lines, nailed to the wall beside the gate; then what a loss is with the line and without it. rows: [[text, at], ...]

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "rule_sheet", "params": {"rows": [["the most I can lose", 1.9], ["in writing", 3.5], ["before the trade", 4.36], ["where I cannot move it", 7]], "with_at": 8.18, "without_at": 10.8, "field_at": 9.92}}
```

</details>

### garden_dam

<img src="../../gallery/packs/garden_dam.webp" width="420" alt="garden dam" loading="lazy">

Sam's own small dam in the garden. two_at (two empty boxes), no_at: [t, t] (an auditor and a committee are waved away); or paint: true = the water is at the line, he stands there with paint and brush

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "garden_dam", "params": {"paint": true, "level": [[0, 0.55], [1.72, 0.72], [7.48, 0.73]], "wants_at": 2.78, "move_at": 3.5, "once_at": 4.4, "little_at": 6.52, "weeks_at": 0.44}}
```

</details>

### turn_paper

<img src="../../gallery/packs/turn_paper.webp" width="420" alt="turn paper" loading="lazy">

Sam's question on a sheet; Maya's hand turns the sheet round, the right question is on the back.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "turn_paper", "params": {"asks_at": 0.96, "afford_at": 1.78, "girl_at": 2.56, "turn_at": 3.32, "wrong_at": 4.86, "right_at": 0.96}}
```

</details>

### lakh_wall

<img src="../../gallery/packs/lakh_wall.webp" width="420" alt="lakh wall" loading="lazy">

100 bricks of 1,000 rupees; one brick is all that one mistake may cost. lakh, one

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "lakh_wall", "params": {"arith_at": 2.98, "advice_at": 4.02, "lakh": {"text": "$100,000", "at": 5.52}, "one": {"text": "$1,000", "at": 8.56}, "decides_at": 6.86, "calm_at": 13.52, "line_at": 14.76, "nobody_at": 9.96, "chooses_at": 12.38}}
```

All settings: `{ text, at }`

</details>

### exit_line

<img src="../../gallery/packs/exit_line.webp" width="420" alt="exit line" loading="lazy">

One invented price line with the exit. pts: [[t, price], ...]; lo, hi; entry, exit

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "exit_line", "params": {"lo": 185, "hi": 208, "wig": 0.7, "pts": [[0, 198], [0.86, 200], [2.78, 203], [3.3, 194], [5.5, 190], [10.5, 190]], "entry": {"v": 200, "text": "$200", "at": 0.86}, "exit": {"v": 190, "text": "$190", "at": 3.3}, "gap": {"text": "$10", "at": 9.06, "x": 1330, "dx": 170}, "out_at": 6.62, "source": "Invented share, drawn line. Illustrative"}}
```

All settings: `{ v, text, at }; gap: { text, at } (what one share can cost); jump: { at, v, lost_at } (the night: the line ends and starts lower); sum: { a, b, c, at: [t, t, t] }; pile: [[t, n], ...] shares`

</details>

### pencil_sum

<img src="../../gallery/packs/pencil_sum.webp" width="420" alt="pencil sum" loading="lazy">

The sum on paper: the loss, the exit, the number of shares; beside it the wall of 100 bricks. loss, exit, shares

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "pencil_sum", "params": {"loss_at": 0.48, "by_at": 1.86, "exit_at": 2.04, "shares_at": 3.68, "used_at": 5.9, "order": [10.06, 11.52, 12.44], "feel_at": 13.54, "cross_at": 14.5, "whole_at": 7.62, "order_at": 9.04, "source": "Invented share. Illustrative", "re": {"len": 20.7, "red_at": 1.6, "lose_at": 6.5, "whole_off": 6.2, "loss_at": 8, "by_at": 9, "exit_at": 9.3, "shares_at": 10.7, "used_at": 4.6, "order": [8.2, 9.5, 11], "feel_at": null, "ten": [12.9, 16]}}}
```

All settings: `{ at }; used_at (20 bricks are bought with); order: [t, t, t]; feel_at (how sure he feels: crossed out). re: { ten: [t, t] } = ten mistakes take ten bricks`

</details>

### big_bet

<img src="../../gallery/packs/big_bet.webp" width="420" alt="big bet" loading="lazy">

Without the line: one lakh of his own, four borrowed; the same small fall takes a quarter of the wall.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "big_bet", "params": {"prices": ["$200", "$190"], "lakh_at": 2.5, "borrow_at": 3.12, "shares_at": 4.58, "fall_at": 7.22, "loss": "−$25,000", "gone_at": 9.415, "quarter_at": 11.58, "end_at": 12.34, "source": "Invented share. Illustrative, without fees and interest"}}
```

</details>

### wave_over

<img src="../../gallery/packs/wave_over.webp" width="420" alt="wave over" loading="lazy">

The price has jumped over the exit: two bricks go instead of one; Sam stands in the water, the wall stands.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "wave_over", "params": {"lose_at": 0.74, "two_at": 1.04, "not_at": 2.62, "idea_at": 5.68, "dry_at": 8.04, "wall_at": 9.56, "keep_at": 9.12, "source": "Invented share. Illustrative, without fees"}}
```

</details>

### tea_saucer

<img src="../../gallery/packs/tea_saucer.webp" width="420" alt="tea saucer" loading="lazy">

Maya drinks tea, the folded paper lies under her saucer; his hand asks for it; No.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "tea_saucer", "params": {"paper_at": 1.5, "has_at": 2.72, "look_at": 4.6, "no_at": 6.16, "tea_at": 5.42, "cam": [[0, 1.25, 0.55, 0.68], [2.72, 1, 0.5, 0.5]]}}
```

</details>

### two_faces

<img src="../../gallery/packs/two_faces.webp" width="420" alt="two faces" loading="lazy">

Left Sam and the price that he hopes for, right Maya who only holds the paper.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "two_faces", "params": {"money": "$1,000", "money_at": 3.18, "hope_at": 4.9, "paper_at": 6.6, "safe_at": 7.06, "clever_at": 0.68}}
```

</details>

### calc_page

<img src="../../gallery/packs/calc_page.webp" width="420" alt="calc page" loading="lazy">

The real page of the site on a laptop, next to it the paper; a red line is still drawn by hand. src, w, h = the picture

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "calc_page", "params": {"src": "media/valley.jpg", "w": 1980, "h": 1310, "address": "example.com", "site_at": 4.66, "same_at": 7.1, "division_at": 7.3, "line_at": 8.46, "draw_at": 9.62, "calc_at": 3.8}}
```

</details>

### gate_alone

<img src="../../gallery/packs/gate_alone.webp" width="420" alt="gate alone" loading="lazy">

Rain by night; the gate lifts by itself, the water runs off; in the last window Grandma turns over and the light goes out.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "gate_alone", "params": {"legal_floor": true, "open_at": 1.58, "hears_at": 3.24, "sleep_at": 4.72, "meet_at": 0.74}}
```

</details>
