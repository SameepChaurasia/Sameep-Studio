# A city at night

[All packs](../../SCENES.md) · code: `templates/teach-kit/kit/pack_city.js`

### city_map

<img src="../../gallery/packs/city_map.webp" width="420" alt="city map" loading="lazy">

The whole city at night from above, with the way of the parcel.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "city_map", "params": {"path": [[0, 0.38], [10.3, 0.42]], "glow_at": 7.48, "window_at": -5, "lit": [], "tags": [{"label": "his window: still dark", "at": 3.84, "x": 0.5, "y": 0.9, "color": "muted", "out": 4.18}], "cam": [[0, 1.2, 0.6, 0.45], [3.42, 2, 0.9, 0.3], [3.84, 2.1, 0.93, 0.3], [4.76, 1.7, 0.45, 0.5], [7.48, 1.15, 0.6, 0.4], [10.3, 1.1, 0.6, 0.35]]}}
```

All settings: `{ path: [[t, 0..1]] place of the parcel on its road, trail: true, lit: [{ id: home|factory|gate|exchange|clearing|sign|neon|tower|lamps, at, out, label, color }], window_at (a dark window with his name), window_on, unroll: true, zones: [{ id, at, label }], stop_at (a gloved hand fills the picture), glow_at (green light over the roofs) }`

</details>

### tap_road

<img src="../../gallery/packs/tap_road.webp" width="420" alt="tap road" loading="lazy">

The phone lies in front, a road leads from it into the city; the thumb taps and the parcel shoots out.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "tap_road", "params": {"tap": 0.36, "go_at": 2.08, "away": 2.3, "tags": [{"label": "$100 is on its way", "at": 2.18, "x": 0.72, "y": 0.12, "color": "key"}]}}
```

All settings: `{ tap, away: seconds the parcel needs to the horizon, amount_at, small: true (far away, a window lit) }`

</details>

### empty_places

<img src="../../gallery/packs/empty_places.webp" width="420" alt="empty places" loading="lazy">

Three glass cases, only one thing is missing in each.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "empty_places", "params": {"phone_at": 4.4, "broker_at": 5.44, "grin_at": 2, "tags": [{"label": "not in the phone", "at": 3.84, "x": 0.29, "y": 0.93, "color": "loss"}, {"label": "not at the broker", "at": 5.74, "x": 0.7, "y": 0.93, "color": "loss"}]}}
```

All settings: `{ cases: [{ kind: 'phone'|'broker', look_at }], done_at } The parcel drives past behind them.`

</details>

### factory_day

<img src="../../gallery/packs/factory_day.webp" width="420" alt="factory day" loading="lazy">

The factory at the edge of town.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "factory_day", "params": {"drive": [[0, -0.05], [1.82, 0.18], [6.04, 0.3], [7.52, 0.42]], "sign": {"text": "example only", "at": 3.72}, "smell_at": 6.04, "fx": 900, "tags": [{"label": "first stop", "at": 0.1, "x": 0.32, "y": 0.12, "color": "cool", "out": 3.72}]}}
```

All settings: `{ drive: [[t, 0..1]] the parcel, sign: { text, at }, smell_at, shut: true, counter: { label, value, at }, board: { from, to, at, note }, truck_at, queue_at }`

</details>

### oven_room

<img src="../../gallery/packs/oven_room.webp" width="420" alt="oven room" loading="lazy">

One oven burns and dashed outlines show the ovens the baker still wants.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "oven_room", "params": {"orders_at": 1.62, "more_at": 2.84, "months_at": 8.2, "tags": [{"label": "a bank would lend", "at": 5.56, "x": 0.42, "y": 0.12, "color": "cool"}, {"label": "too expensive for her", "at": 3.08, "x": 0.51, "y": 0.88, "color": "loss", "out": 5.56}]}}
```

All settings: `{ orders_at, more_at, bank_at, months_at, crowd: { at, build_at }, old: { at, to_at }, } three ovens; the second and third are outlines until money arrives`

</details>

### cut_company

<img src="../../gallery/packs/cut_company.webp" width="420" alt="cut company" loading="lazy">

The factory is cut into equal tiles; some float to buyers, one becomes "1 share".

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "cut_company", "params": {"cut_at": 2.18, "sell_at": 4.58, "one_at": 5.92, "tags": [{"label": "1 slice = 1 share", "at": 6.62, "x": 0.5, "y": 0.8, "color": "key", "size": 64}]}}
```

All settings: `{ cut_at, sell_at, one_at }`

</details>

### one_slice

<img src="../../gallery/packs/one_slice.webp" width="420" alt="one slice" loading="lazy">

A hand holds one share, threads run to what it is a part of.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "one_slice", "params": {"parts": [{"kind": "oven", "at": 3.46}, {"kind": "brand", "at": 4.28}, {"kind": "cash", "at": 4.86}], "if_at": 5.44, "tags": [{"label": "a small part of everything", "at": 1.88, "x": 0.3, "y": 0.12, "color": "key"}]}}
```

All settings: `{ parts: [{ kind: 'oven'|'brand'|'cash', at }], if_at }`

</details>

### open_books

<img src="../../gallery/packs/open_books.webp" width="420" alt="open books" loading="lazy">

The bills fall away, the curtain opens, everybody reads the accounts and votes.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "open_books", "params": {"bills_at": 0.1, "open_at": 2.72, "crowd_at": 4.36, "look_at": 7.4, "vote_at": 8.52, "tags": [{"label": "no monthly bill", "at": 1, "x": 0.5, "y": 0.88, "color": "gain", "out": 2.14}, {"label": "a vote", "at": 8.52, "x": 0.5, "y": 0.72, "color": "key", "size": 56}]}}
```

All settings: `{ bills_at, open_at, look_at, vote_at }`

</details>

### ipo_doors

<img src="../../gallery/packs/ipo_doors.webp" width="420" alt="ipo doors" loading="lazy">

The factory door opens to everybody; a thick document with its risks lands; three letters.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "ipo_doors", "params": {"open_at": 2.2, "doc_at": 3.9, "risk_at": 6.38, "ipo_at": 8.68, "words": [9.82, 10.24, 10.64], "tags": [{"label": "open to everybody", "at": 2.94, "x": 0.38, "y": 0.93, "color": "cool", "out": 8.38}]}}
```

All settings: `{ open_at, doc_at, risk_at, ipo_at, words: [t, t, t] }`

</details>

### hand_to_hand

<img src="../../gallery/packs/hand_to_hand.webp" width="420" alt="hand to hand" loading="lazy">

One share walks along a street from owner to owner, the money goes the other way, the factory only watches.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "hand_to_hand", "params": {"pay_at": 0.26, "first_at": 3.94, "moves": [5.72, 6.36, 6.74, 7.36], "tags": [{"label": "paid once, on the first day", "at": 3.94, "x": 0.25, "y": 0.12, "color": "gain"}, {"label": "after that: from hand to hand", "at": 6.74, "x": 0.68, "y": 0.12, "color": "key"}]}}
```

All settings: `{ first_at, moves: [t, t, ...] }`

</details>

### owner_board

<img src="../../gallery/packs/owner_board.webp" width="420" alt="owner board" loading="lazy">

Why she still looks at the price.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "owner_board", "params": {"source": "Illustrative example", "look_at": 1.4, "kept_at": 3.56, "oven_at": 6.18, "decide": [[6.92, 100], [7.86, 150], [8.6, 62], [10.7, 118]], "tags": [{"label": "her own slices", "at": 3.84, "x": 0.16, "y": 0.55, "color": "key", "size": 38}, {"label": "a fourth oven?", "at": 6.18, "x": 0.547, "y": 0.66, "color": "cool", "size": 38}, {"label": "money per new slice", "at": 8.8, "x": 0.8, "y": 0.88, "color": "gain", "size": 38}]}}
```

All settings: `{ look_at, kept_at, oven_at, decide: [[t, price], ...] }`

</details>

### last_in_line

<img src="../../gallery/packs/last_in_line.webp" width="420" alt="last in line" loading="lazy">

The factory closes; bank and workers first, the owners of slices last, and the box is empty.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "last_in_line", "params": {"slice_at": 3.36, "close_at": 6.58, "first": [{"who": "bank", "at": 7.48}, {"who": "workers", "at": 8.04}], "last_at": 11.26, "tags": [{"label": "an owner, not a lender", "at": 3.36, "x": 0.78, "y": 0.12, "color": "key", "out": 9.88}, {"label": "the owners come last", "at": 11.26, "x": 0.78, "y": 0.12, "color": "loss"}]}}
```

All settings: `{ slice_at, close_at, first: [{ who, at }], last_at }`

</details>

### broker_gate

<img src="../../gallery/packs/broker_gate.webp" width="420" alt="broker gate" loading="lazy">

The order leaves the phone and stops at the barrier in front of the broker.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "broker_gate", "params": {"gate_at": 0.5, "guard_at": 1.16, "stamp_at": 1.66, "sign_at": 3.04, "phone_at": 4.7, "door_at": 6.86, "drive": [[0, 0.47], [7.8, 0.48]], "tags": [{"label": "only the door", "at": 6.86, "x": 0.156, "y": 0.93, "color": "cool"}]}}
```

All settings: `{ gate_at, guard_at, stamp_at, sign_at, phone_at, door_at, drive: [[t, 0..1]], lid_at, checks: [{ icon: 'id'|'coin'|'paper', label, at }], open_at } What has no time is simply there.`

</details>

### fence_road

<img src="../../gallery/packs/fence_road.webp" width="420" alt="fence road" loading="lazy">

Only members may drive into the exchange; the broker carries the parcel over.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "fence_road", "params": {"bump_at": 1.02, "members_at": 3.94, "carry_at": 8.62, "tags": [{"label": "only registered members", "at": 3.52, "x": 0.5, "y": 0.12, "color": "key", "out": 8.06}, {"label": "the broker carries it in", "at": 8.62, "x": 0.5, "y": 0.12, "color": "cool"}]}}
```

All settings: `{ bump_at, members_at, carry_at }`

</details>

### second_lane

<img src="../../gallery/packs/second_lane.webp" width="420" alt="second lane" loading="lazy">

Max pushes a parcel that is too big for his account.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "second_lane", "params": {"want_at": 3.38, "have_at": 6.043, "argue_at": 7.52, "down_at": 10, "tags": [{"label": "the next lane", "at": 0.36, "x": 0.2, "y": 0.12, "color": "cool"}, {"label": "$50,000", "at": 3.38, "x": 0.2, "y": 0.3, "color": "key", "num": true}]}}
```

All settings: `{ want_at, have_at, down_at, want, have }`

</details>

### order_label

<img src="../../gallery/packs/order_label.webp" width="420" alt="order label" loading="lazy">

The label on the parcel in close-up, a pen writes.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "order_label", "params": {"rows": [{"key": "For", "text": "1 share"}, {"key": "Of", "text": "Example Biscuits"}], "blink_at": 0.78, "price": {"text": "any price, fast", "at": 2.9, "len": 1.4, "w": 760}, "stamp": {"text": "MARKET ORDER", "at": 5.22, "color": "#B91C1C"}}}
```

All settings: `{ rows: [{ text, at, done: true }], price: { text, at }, stamp: { text, at, color }, blink_at, wait_at, back_at }`

</details>

### far_seller

<img src="../../gallery/packs/far_seller.webp" width="420" alt="far seller" loading="lazy">

An empty road; the parcel drives past the price it saw until somebody sells.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "far_seller", "params": {"slide": [[0], [6.34]], "see_at": 4.8, "pay_at": 6.34, "tags": [{"label": "you see $100", "at": 4.8, "x": 0.25, "y": 0.12, "color": "cool"}, {"label": "you pay $104", "at": 6.34, "x": 0.25, "y": 0.22, "color": "loss"}], "source": "Illustrative example"}}
```

All settings: `{ see_at, pay_at }`

</details>

### coin_slots

<img src="../../gallery/packs/coin_slots.webp" width="420" alt="coin slots" loading="lazy">

Small coins stay at the gate; a bill nobody opens.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "coin_slots", "params": {"slots": [{"label": "broker|fee", "at": 2.2, "n": 2}, {"label": "taxes", "at": 4.76, "n": 2}, {"label": "exchange|charges", "at": 5.74, "n": 1}], "bill_at": 8.08, "tags": [{"label": "never opened", "at": 8.88, "x": 0.83, "y": 0.38, "color": "loss"}]}}
```

All settings: `{ slots: [{ label, at, n }], bill_at, never_at }`

</details>

### hall_ahead

<img src="../../gallery/packs/hall_ahead.webp" width="420" alt="hall ahead" loading="lazy">

The bar goes up, the parcel runs along the main road, a hall full of people without faces.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "hall_ahead", "params": {"open_at": 0.58, "run_at": 1.8, "hall_at": 4.58, "tags": [{"label": "no faces", "at": 6.84, "x": 0.5, "y": 0.93, "color": "cool"}]}}
```

All settings: `{ open_at, run_at, hall_at, face_at }`

</details>

### two_halls

<img src="../../gallery/packs/two_halls.webp" width="420" alt="two halls" loading="lazy">

NORTH and SOUTH light up, the old shouting and the paper dissolve, one computer and two queues stay.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "two_halls", "params": {"first_at": 2.68, "second_at": 3.22, "shout_at": 4.58, "paper_at": 6.22, "computer_at": 7.86, "queues_at": 8.62, "tags": [{"label": "India has two big ones", "at": 1.58, "x": 0.5, "y": 0.08, "color": "cool", "out": 4.32}]}}
```

All settings: `{ first_at, second_at, shout_at, paper_at, computer_at, queues_at }`

</details>

### two_queues

<img src="../../gallery/packs/two_queues.webp" width="420" alt="two queues" loading="lazy">

Buyers left, sellers right, a gap in the middle.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "two_queues", "params": {"source": "Illustrative example", "left": [{"price": 100}, {"price": 99}, {"price": 98}], "right": [{"price": 101}, {"price": 102}, {"price": 103}], "block": {"at": 4.88, "n": 40}, "parcel": [[0, -0.1], [0.74, -0.1], [2.5, 0.12], [8.14, 0.13], [8.58, 0.245], [11.56, 0.245]], "clock_at": 10.34, "tags": [{"label": "a good number", "at": 3.5, "x": 0.2, "y": 0.13, "color": "gain", "out": 8.14}]}}
```

All settings: `{ tint: { buy, sell }, left/right: [{ price, at, hot }] from the front backwards (no at = there), gap: { at, label }, block: { at, n } crates marked with the shares that wait in front of Sam, parcel: [[t, 0..1]], clock_at, tremble: { down, up, stop }, match: { down_at, tiles_at, part_at, hit_at } }`

</details>

### queue_sort

<img src="../../gallery/packs/queue_sort.webp" width="420" alt="queue sort" loading="lazy">

Only the cards: they sort themselves by price, then by time.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "queue_sort", "params": {"source": "Illustrative example", "most_at": 3.14, "least_at": 5.54, "same_at": 7.44, "first_at": 8.86, "tags": [{"label": "pays most", "at": 3.14, "x": 0.25, "y": 0.9, "color": "gain", "out": 6.54}, {"label": "asks least", "at": 5.54, "x": 0.75, "y": 0.9, "color": "loss", "out": 6.54}, {"label": "same price: who came first", "at": 7.44, "x": 0.5, "y": 0.9, "color": "key"}]}}
```

All settings: `{ most_at, least_at, same_at, first_at }`

</details>

### polite_queue

<img src="../../gallery/packs/polite_queue.webp" width="420" alt="polite queue" loading="lazy">

Max tries a big name, then a loud voice, then walks to the back.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "polite_queue", "params": {"source": "Illustrative example", "name_at": 2.7, "loud_at": 4.32, "no": [3.38, 5.24], "back_at": 6.56, "tags": [{"label": "to the back, please", "at": 6.84, "x": 0.2, "y": 0.12, "color": "key"}]}}
```

All settings: `{ name_at, loud_at, back_at, no: [t, t] }`

</details>

### tired_seller

<img src="../../gallery/packs/tired_seller.webp" width="420" alt="tired seller" loading="lazy">

His thumb over a higher price; then on the other side somebody lowers her card first.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "tired_seller", "params": {"ask_at": 2.48, "thumb_at": 4.34, "side_at": 6.4, "tired_at": 7.4}}
```

All settings: `{ ask_at, thumb_at, side_at, tired_at }`

</details>

### strangers

<img src="../../gallery/packs/strangers.webp" width="420" alt="strangers" loading="lazy">

Two people without a face, one locked parcel between them; both turn away.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "strangers", "params": {"number_at": 2.84, "moment_at": 3.44, "he_at": 4.3, "she_at": 6.1, "tags": [{"label": "two strangers", "at": 1.96, "x": 0.5, "y": 0.08, "color": "cool", "out": 4.04}]}}
```

All settings: `{ number_at, moment_at, he_at, she_at }`

</details>

### suspects

<img src="../../gallery/packs/suspects.webp" width="420" alt="suspects" loading="lazy">

Three figures in a line-up under a cone of light: the company, the app, the man in the dark suit.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "suspects", "params": {"source": "Illustrative example", "price_at": 0.8, "company_at": 5.68, "app_at": 6.64, "suit_at": 7.7, "who_at": 9.54, "tags": [{"label": "somebody decided this?", "at": 3.28, "x": 0.2, "y": 0.1, "color": "key"}, {"label": "the company?", "at": 5.68, "x": 0.29, "y": 0.93, "color": "cool"}, {"label": "the app?", "at": 6.64, "x": 0.54, "y": 0.93, "color": "cool"}, {"label": "a man in a suit?", "at": 7.7, "x": 0.79, "y": 0.93, "color": "cool"}]}}
```

All settings: `{ price_at, company_at, app_at, suit_at, who_at }`

</details>

### last_handshake

<img src="../../gallery/packs/last_handshake.webp" width="420" alt="last handshake" loading="lazy">

Two faceless hands meet, the number falls out of the handshake and freezes; the future is a closed curtain.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "last_handshake", "params": {"source": "Illustrative example", "sign_at": 1.3, "shake_at": 2.8, "agree_at": 5.22, "future_at": 8.02, "tags": [{"label": "two people agreed on this", "at": 4.92, "x": 0.4, "y": 0.92, "color": "gain", "out": 6.82}]}}
```

All settings: `{ sign_at, shake_at, agree_at, future_at }`

</details>

### price_steps

<img src="../../gallery/packs/price_steps.webp" width="420" alt="price steps" loading="lazy">

A stair of prices, each step carries its crates; a truck eats step after step, the board shows the last handshake.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "price_steps", "params": {"up": true, "steps": [{"price": 101, "n": 100, "at": 2.18}, {"price": 102, "n": 100, "at": 4.7}, {"price": 103, "n": 100, "at": 7.16}], "truck_at": 11.24, "source": "Illustrative example", "tags": [{"label": "the sellers", "at": 0.72, "x": 0.2, "y": 0.12, "color": "loss"}]}}
```

All settings: `{ up: true|false, steps: [{ price, n, at, eat, left }], truck_at, board: [[t, '$100']...], want: { text, at }, tail_at }`

</details>

### fund_truck

<img src="../../gallery/packs/fund_truck.webp" width="420" alt="fund truck" loading="lazy">

Many people drop their coins into one truck; it wants a lot and has no patience.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "fund_truck", "params": {"collect_at": 2.24, "all_at": 4.76, "want_at": 6.92, "wait_at": 8.84, "tags": [{"label": "a fund", "at": 1, "x": 0.55, "y": 0.1, "color": "cool", "out": 6.16}], "source": "Illustrative example"}}
```

All settings: `{ collect_at, all_at, want_at, wait_at }`

</details>

### main_road

<img src="../../gallery/packs/main_road.webp" width="420" alt="main road" loading="lazy">

Who drives: a line of trucks passes, each with its sign; small parcels between them.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "main_road", "params": {"trucks": [{"text": "FUNDS|FROM ABROAD", "color": "#2563EB", "at": 2.24}, {"text": "INDIA'S FUNDS|FAMILY SAVINGS", "color": "#0F766E", "at": 3.48}, {"text": "TRADING FIRMS|FAST COMPUTERS", "color": "#7C3AED", "at": 5.86}], "small_at": 9.3}}
```

All settings: `{ trucks: [{ text, color, at }], small_at }`

</details>

### swarm_truck

<img src="../../gallery/packs/swarm_truck.webp" width="420" alt="swarm truck" loading="lazy">

One parcel does not move the board; a swarm of parcels takes the shape of a truck.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "swarm_truck", "params": {"one_at": 1.82, "many_at": 2.98, "truck_at": 5.86, "rumour_at": 7.52, "tags": [{"label": "one parcel: nothing", "at": 1.82, "x": 0.3, "y": 0.12, "color": "muted", "out": 2.8}, {"label": "10,000 parcels: a truck", "at": 3.2, "x": 0.3, "y": 0.12, "color": "key", "out": 6.86}, {"label": "only a rumour, not checked", "at": 9.8, "x": 0.3, "y": 0.12, "color": "loss"}], "source": "Illustrative example"}}
```

All settings: `{ one_at, many_at, truck_at, rumour_at, check_at }`

</details>

### headlines_turn

<img src="../../gallery/packs/headlines_turn.webp" width="420" alt="headlines turn" loading="lazy">

Trucks in lanes; three sheets of paper fall; on "news" every truck turns at the same moment.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "headlines_turn", "params": {"turn_at": 2.82, "news": [{"text": "NEW LAW", "at": 3.86}, {"text": "PORT CLOSED", "at": 4.94}, {"text": "SURPRISE|RESULT", "at": 5.8}], "known_at": 7.76, "tags": [{"label": "everybody expected it", "at": 8.16, "x": 0.5, "y": 0.1, "color": "cool"}, {"label": "moved already", "at": 9.68, "x": 0.8, "y": 0.815, "color": "gain"}], "source": "Illustrative example"}}
```

All settings: `{ turn_at, news: [{ text, at }], known_at, moved_at }`

</details>

### hanging_tile

<img src="../../gallery/packs/hanging_tile.webp" width="420" alt="hanging tile" loading="lazy">

The parcel, the match ticket and the money are there, but the biscuit hangs in the air over an open hand.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "hanging_tile", "params": {"tap_at": 1.22, "match_at": 2.66, "paid_at": 3.6, "still_at": 5.22, "wait_at": 7.2}}
```

All settings: `{ tap_at, match_at, paid_at, still_at, wait_at }`

</details>

### proud_phone

<img src="../../gallery/packs/proud_phone.webp" width="420" alt="proud phone" loading="lazy">

The share is up, he opens the app, the little line under it is grey.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "proud_phone", "params": {"up_at": 0.6, "genius_at": 2.18, "open_at": 3.2, "share_at": 4.36, "line_at": 5.78, "not_at": 7.3}}
```

All settings: `{ up_at, genius_at, open_at, share_at, line_at, not_at }`

</details>

### rope_two

<img src="../../gallery/packs/rope_two.webp" width="420" alt="rope two" loading="lazy">

Sam left, the unknown seller right, a rope between them.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "rope_two", "params": {"names_at": -5, "enter_at": -5, "trust_at": 1.58, "fail_at": 3.76, "settle_at": 5.88, "vault_at": 8.1, "tags": [{"label": "if one side fails", "at": 3.76, "x": 0.8, "y": 0.1, "color": "loss", "out": 5.58}, {"label": "deposits, paid in advance", "at": 8.4, "x": 0.5, "y": 0.93, "color": "key"}]}}
```

All settings: `{ doubt_at, empty_at, money_at, snap_at, alone_at, enter_at, seller_at, buyer_at, trust_at, fail_at, settle_at, vault_at, swap: [t, t], tower_at }`

</details>

### grey_house_scene

<img src="../../gallery/packs/grey_house_scene.webp" width="420" alt="grey house scene" loading="lazy">

Grey_house: the parcel rolls to a house without a sign; people walk by; its name appears.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "grey_house_scene", "params": {"in_at": 1.4, "never_at": 3.6, "name_at": 5.26, "tags": [{"label": "no signboard", "at": 2.16, "x": 0.2, "y": 0.12, "color": "muted", "out": 0.18}]}}
```

All settings: `{ in_at, never_at, name_at }`

</details>

### shield_deal

<img src="../../gallery/packs/shield_deal.webp" width="420" alt="shield deal" loading="lazy">

The grey house holds its shield over the handshake; the price falls next to it.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "shield_deal", "params": {"deal_at": 1.92, "not_at": 2.64, "drop_at": 4.66, "nobody_at": 5.78, "tags": [{"label": "the deal: protected", "at": 1.92, "x": 0.285, "y": 0.13, "color": "gain"}, {"label": "the price: not", "at": 2.64, "x": 0.9, "y": 0.06, "color": "loss"}], "source": "Illustrative example"}}
```

All settings: `{ deal_at, not_at, drop_at, nobody_at }`

</details>

### netting

<img src="../../gallery/packs/netting.webp" width="420" alt="netting" loading="lazy">

500 bought against 480 sold; the same pieces cancel each other, 20 stay. One block is 20 shares.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "netting", "params": {"bought_at": 4.24, "sold_at": 5.46, "all_at": 8.5, "cancel_at": 10.7, "rest_at": 11.38, "source": "Illustrative example", "tags": [{"label": "one block = 20 shares", "at": 3.86, "x": 0.5, "y": 0.08, "color": "cool"}]}}
```

All settings: `{ bought_at, sold_at, all_at, cancel_at, rest_at }`

</details>

### settle_calendar

<img src="../../gallery/packs/settle_calendar.webp" width="420" alt="settle calendar" loading="lazy">

Days in a row; the parcel hops from the day of the trade to the next working day.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "settle_calendar", "params": {"hop_at": 0.74, "name_at": 4.76, "t_at": 5.68, "friday_at": 7.88, "monday_at": 9.46, "tags": [{"label": "T = the day of the trade", "at": 6.24, "x": 0.3, "y": 0.12, "color": "key"}, {"label": "T+1 = the next working day", "at": 4.96, "x": 0.7, "y": 0.12, "color": "gain"}]}}
```

All settings: `{ hop_at, name_at, t_at, friday_at, monday_at, if_at }`

</details>

### wrong_way

<img src="../../gallery/packs/wrong_way.webp" width="420" alt="wrong way" loading="lazy">

He waits at his window with the phone; the parcel drives past his house to a tower.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "wrong_way", "params": {"phone_at": 2.48, "wrong_at": 3.9, "past_at": 5.64, "tower_at": 6.94, "tags": [{"label": "not to his phone", "at": 3.9, "x": 0.5, "y": 0.93, "color": "loss", "out": 5.12}]}}
```

All settings: `{ phone_at, wrong_at, past_at, tower_at }`

</details>

### two_towers

<img src="../../gallery/packs/two_towers.webp" width="420" alt="two towers" loading="lazy">

The two depositories; one window opens: one account, one name.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "two_towers", "params": {"a_at": 3.04, "b_at": 3.68, "win_at": 5.4, "name_at": 7.46, "live_at": 8.86, "tags": [{"label": "the depository", "at": 0.52, "x": 0.5, "y": 0.08, "color": "key", "out": 4.98}, {"label": "Example", "at": 6.16, "x": 0.34, "y": 0.79, "color": "cool"}]}}
```

All settings: `{ a_at, b_at, win_at, name_at, live_at }`

</details>

### register_window

<img src="../../gallery/packs/register_window.webp" width="420" alt="register window" loading="lazy">

The book behind the window with one line per owner; the app only reads it.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "register_window", "params": {"paper_at": 0.56, "rows_at": [3.9, 4.44, 5.12], "read_at": 6.66, "tags": [{"label": "no paper", "at": 0.56, "x": 0.81, "y": 0.66, "color": "muted", "out": 2.96}, {"label": "it only reads", "at": 6.38, "x": 0.69, "y": 0.93, "color": "cool"}]}}
```

All settings: `{ paper_at, rows_at: [name, company, count], read_at, lose_at, still_at, delete_at, name_at }`

</details>

### dividend_scene

<img src="../../gallery/packs/dividend_scene.webp" width="420" alt="dividend scene" loading="lazy">

Dividend: a part of the profit leaves the factory, the tower gives the names, coins fly to the windows.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "dividend_scene", "params": {"part_at": 4.28, "asks_at": 5.56, "names_at": 6.74, "fly_at": 7.86, "none_at": 9.68, "tags": [{"label": "a dividend", "at": 8.76, "x": 0.5, "y": 0.08, "color": "key"}, {"label": "no company has to pay one", "at": 10.22, "x": 0.5, "y": 0.42, "color": "muted", "size": 48}]}}
```

All settings: `{ part_at, asks_at, names_at, fly_at, none_at }`

</details>

### straight_road

<img src="../../gallery/packs/straight_road.webp" width="420" alt="straight road" loading="lazy">

The old way with a stop in the broker's yard, the new way straight to the window.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "straight_road", "params": {"old_at": 2.92, "yard_at": 4.32, "now_at": 5.72, "window_at": 7.98, "tags": [{"label": "before", "at": 2.92, "x": 0.5, "y": 0.93, "color": "muted"}, {"label": "now: straight to your window", "at": 6.72, "x": 0.5, "y": 0.4, "color": "gain"}]}}
```

All settings: `{ old_at, yard_at, now_at, window_at }`

</details>

### index_sign_scene

<img src="../../gallery/packs/index_sign_scene.webp" width="420" alt="index sign scene" loading="lazy">

Index_sign

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "index_sign_scene", "params": {"on_at": 0.24, "look_at": 3.16, "news_at": 6.14}}
```

All settings: `{ on_at, look_at, news_at, tiles_at, parcel_at, ask_at } the sign over the roofs; later its 50 parts and one parcel that is none of them.`

</details>

### sign_wires

<img src="../../gallery/packs/sign_wires.webp" width="420" alt="sign wires" loading="lazy">

Thick and thin wires from the sign to its companies; one factory has none.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "sign_wires", "params": {"wires_at": 0.86, "few_at": 4.04, "thick_at": 6.8, "tags": [{"label": "50 large companies on the NORTH", "at": 1.4, "x": 0.5, "y": 0.9, "color": "gain", "out": 4.04}, {"label": "not all of them", "at": 4.34, "x": 0.5, "y": 0.9, "color": "muted", "out": 5.44}, {"label": "bigger company, thicker wire", "at": 5.5, "x": 0.5, "y": 0.9, "color": "key"}]}}
```

All settings: `{ wires_at, few_at, thick_at }`

</details>

### roof_boy

<img src="../../gallery/packs/roof_boy.webp" width="420" alt="roof boy" loading="lazy">

The sign is green, his share is not.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "roof_boy", "params": {"green_at": 1.78, "share_at": 3.16, "price_at": 4.44, "lying_at": 6.42, "factory_at": 8.4, "tags": [{"label": "no wire to his factory", "at": 9.7, "x": 0.744, "y": 0.9, "color": "muted"}]}}
```

All settings: `{ green_at, share_at, price_at, lying_at, factory_at }`

</details>

### road_fork

<img src="../../gallery/packs/road_fork.webp" width="420" alt="road fork" loading="lazy">

Under the sign the road splits: a quiet street to the tower, a neon gate with music.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "road_fork", "params": {"take_at": 10.94, "tags": [{"label": "worth $100, fully paid", "at": 2.52, "x": 0.5, "y": 0.12, "color": "gain", "out": 5.46}, {"label": "worst case: $0", "at": 6.86, "x": 0.5, "y": 0.12, "color": "loss", "out": 7.78}, {"label": "never asks for more", "at": 8.2, "x": 0.5, "y": 0.12, "color": "gain"}]}}
```

All settings: `{ left_at, right_at, uncle_at, corner_at, take_at }`

</details>

### neon_gate

<img src="../../gallery/packs/neon_gate.webp" width="420" alt="neon gate" loading="lazy">

Behind the gate nobody trades parcels, only papers about them.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "neon_gate", "params": {"name_at": 1.84, "no_at": 4.42, "paper_at": 6.52, "sign_at": 8.18, "tags": [{"label": "about a parcel", "at": 7.36, "x": 0.333, "y": 0.76, "color": "key"}, {"label": "about the sign", "at": 9.04, "x": 0.672, "y": 0.76, "color": "gain"}]}}
```

All settings: `{ name_at, no_at, paper_at, sign_at }`

</details>

### truck_yard

<img src="../../gallery/packs/truck_yard.webp" width="420" alt="truck yard" loading="lazy">

Max signs for a whole truck.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "truck_yard", "params": {"sign_at": 2.7, "shares_at": 4.26, "price_at": 5.3, "month_at": 6.76, "worth_at": 8.72, "dep_at": 11.92, "source": "Illustrative example", "tags": [{"label": "deposit paid today", "at": 11.08, "x": 0.2, "y": 0.12, "color": "key"}]}}
```

All settings: `{ sign_at, shares_at, price_at, month_at, worth_at, dep_at }`

</details>

### truck_king

<img src="../../gallery/packs/truck_king.webp" width="420" alt="truck king" loading="lazy">

Max on the roof of the truck with a crown; then the one word on the paper.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "truck_king", "params": {"king_at": 0.94, "fifth_at": 3.54, "skip_at": 5.58, "must_at": 7.76, "tags": [{"label": "1/5 of the price", "at": 3.54, "x": 0.78, "y": 0.27, "color": "key", "out": 5.14}]}}
```

All settings: `{ king_at, fifth_at, skip_at, must_at }`

</details>

### deposit_break

<img src="../../gallery/packs/deposit_break.webp" width="420" alt="deposit break" loading="lazy">

Ten rupees times 1,000 shares eat half the deposit.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "deposit_break", "params": {"slip_at": 0.8, "ten_at": 2.78, "times_at": 4.96, "down_at": 7.04, "half_at": 9.08, "hold_at": 11.54, "source": "Illustrative example", "tags": [{"label": "−10%", "at": 2.993, "x": 0.172, "y": 0.36, "color": "loss", "num": true}]}}
```

All settings: `{ slip_at, ten_at, times_at, down_at, half_at, hold_at }`

</details>

### tag_truck

<img src="../../gallery/packs/tag_truck.webp" width="420" alt="tag truck" loading="lazy">

The second paper: a small fee keeps the truck reserved; he may take it.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "tag_truck", "params": {"buyer_at": 2.58, "fee_at": 4.36, "same_at": 7.32, "price_at": 8.34, "may_at": 10.4, "not_at": 11.78, "source": "Illustrative example", "tags": [{"label": "an option", "at": 1.16, "x": 0.7, "y": 0.1, "color": "cool", "out": 10.18}]}}
```

All settings: `{ buyer_at, fee_at, same_at, price_at, may_at, not_at }`

</details>

### two_ends

<img src="../../gallery/packs/two_ends.webp" width="420" alt="two ends" loading="lazy">

The same option twice: one price below, one above.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "two_ends", "params": {"low_at": 0.56, "go_at": 2.44, "lost_at": 3.54, "high_at": 6.14, "take_at": 7.76, "gain_at": 8.86, "left_at": 11.66, "source": "Illustrative example"}}
```

All settings: `{ low_at, go_at, lost_at, high_at, take_at, gain_at, left_at }`

</details>

### three_people

<img src="../../gallery/packs/three_people.webp" width="420" alt="three people" loading="lazy">

Max with MUST, the man with the tag and a clock, the seller of the tag; a small fee in, a big truck out.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "three_people", "params": {"clock_at": 2.44, "end_at": 3.64, "flat_at": 5.32, "dead_at": 7.18, "fee_at": 8.68, "source": "Illustrative example", "re": {"len": 17.6, "all": true, "must_at": 5.8, "may_at": 7.7, "stop_at": 9.6, "seller_at": 11, "in_at": 12.4, "out_at": 13.6, "dep_at": 14.9, "not_at": 16.4}, "tags": [{"label": "it has an end date", "at": 3.64, "x": 0.5, "y": 0.93, "color": "key"}]}}
```

All settings: `{ clock_at, end_at, flat_at, dead_at, fee_at, all: false|true, must_at, may_at, stop_at, seller_at, in_at, out_at, dep_at, not_at }`

</details>

### paper_flip

<img src="../../gallery/packs/paper_flip.webp" width="420" alt="paper flip" loading="lazy">

The option from behind: the face of the one who sold it.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "paper_flip", "params": {"flip_at": 0.28, "got_at": 4.3, "must_at": 6.44, "price_at": 8.1, "cost_at": 10.5, "source": "Illustrative example"}}
```

All settings: `{ flip_at, got_at, must_at, price_at, cost_at }`

</details>

### fall_column

<img src="../../gallery/packs/fall_column.webp" width="420" alt="fall column" loading="lazy">

A tiny fee next to a loss that has no top.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "fall_column", "params": {"short_at": 1.74, "fee_at": 4.46, "climb_at": 6.92, "risk_at": 10.48, "source": "Illustrative example", "tags": [{"label": "1,000 × $50", "at": 2.84, "x": 0.535, "y": 0.3, "color": "loss", "out": 5.78, "num": true}]}}
```

All settings: `{ short_at, fee_at, climb_at, risk_at }`

</details>

### exit_count

<img src="../../gallery/packs/exit_count.webp" width="420" alt="exit count" loading="lazy">

A hundred traders walk out of the district; the ones who lost turn red.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "exit_count", "params": {"count_at": 3.2, "share_at": 6.36, "lost_at": 9.82, "source": "Example numbers", "tags": [{"label": "Example", "at": 8.34, "x": 0.62, "y": 0.12, "color": "cool"}]}}
```

All settings: `{ count_at, share_at, lost_at } 80 of 100.`

</details>

### lamp_street

<img src="../../gallery/packs/lamp_street.webp" width="420" alt="lamp street" loading="lazy">

A dark street, lamps light up one after the other.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "lamp_street", "params": {"lamps": [0.92, 2.58, 3.78], "office_at": 6.02, "drive": [[0, 0.17], [8.78, 0.3]]}}
```

All settings: `{ lamps: [t, t, ...], guard_at, tower_at, office_at, drive: [[t, 0..1]], limits: [{ kind: 'carry'|'way'|'pay', at }], uncle_at, ahead_at }`

</details>

### light_cones

<img src="../../gallery/packs/light_cones.webp" width="420" alt="light cones" loading="lazy">

Broker, exchange, clearing and tower stand under its lights; a cheat is stopped.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "light_cones", "params": {"rules_at": 0.98, "broker_at": 2.46, "others": [4.74, 5.18, 6.16], "cheat_at": 8.06, "fine_at": 9.12, "out_at": 9.94}}
```

All settings: `{ rules_at, broker_at, others: [t, t, t], cheat_at, fine_at, out_at }`

</details>

### dark_lane

<img src="../../gallery/packs/dark_lane.webp" width="420" alt="dark lane" loading="lazy">

A gap between two lamps; somebody without a face whispers out of it.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "dark_lane", "params": {"whisper_at": -5, "says": [{"text": "“psst… hot tip”", "at": 0.2, "w": 460, "x": 1130, "y": 170, "out": 3.28}], "pull_at": 2.14, "ask_at": 4.88, "stop_at": 7.74, "tags": [{"label": "…no answer", "at": 7.46, "x": 0.66, "y": 0.3, "color": "muted"}]}}
```

All settings: `{ whisper_at, says: [{ text, at }], uncle: in|0, pull_at, ask_at, number_at, stop_at }`

</details>

### register_search

<img src="../../gallery/packs/register_search.webp" width="420" alt="register search" loading="lazy">

A number and a name are checked against the public list.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "register_search", "params": {"type_at": 0.66, "match_at": 3.62, "not_at": 6.04, "known_at": 8.56, "source": "Illustrative example of a check", "tags": [{"label": "Example", "at": 2, "x": 0.8, "y": 0.08, "color": "cool"}]}}
```

All settings: `{ type_at, match_at, not_at, known_at }`

</details>

### morning_bed

<img src="../../gallery/packs/morning_bed.webp" width="420" alt="morning bed" loading="lazy">

Before the curtains he opens the app; in the grey house the sums are done, $100 goes to a woman.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "morning_bed", "params": {"app_at": 2.74, "house_at": 5.18, "done_at": 6.44, "pay_at": 7.34}}
```

All settings: `{ app_at, house_at, done_at, pay_at }`

</details>

### tower_climb

<img src="../../gallery/packs/tower_climb.webp" width="420" alt="tower climb" loading="lazy">

The share goes up the stairs in the tower, past lit rooms, to one dark window; then the light goes on.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "tower_climb", "params": {"on": {"at": 0.58, "name_at": 1.38, "one_at": 2.16}, "tags": [{"label": "Sam: 1 share", "at": 1.38, "x": 0.5, "y": 0.12, "color": "gain", "size": 72}]}}
```

All settings: `{ in_at, up_at, names_at, dark_at, on: { at, name_at, one_at } }`

</details>

### app_door

<img src="../../gallery/packs/app_door.webp" width="420" alt="app door" loading="lazy">

He wants to point at the app; the screen opens like a door, and behind it stands the whole crowd.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "app_door", "params": {"point_at": 3.84, "door_at": 6.18, "people_at": 7.94, "word_at": 9.86, "tags": [{"label": "the app is the door", "at": 6.18, "x": 0.5, "y": 0.93, "color": "cool", "out": 2.58}, {"label": "people who keep their word", "at": 9.86, "x": 0.5, "y": 0.08, "color": "gain"}]}}
```

All settings: `{ point_at, door_at, people_at, word_at }`

</details>

### lesson_walk

<img src="../../gallery/packs/lesson_walk.webp" width="420" alt="lesson walk" loading="lazy">

A calm morning street, every shop sign is a written lesson; the address stands on the arch.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "lesson_walk", "params": {"walk_at": 0, "site_at": 3.26}}
```

All settings: `{ walk_at, site_at }`

</details>

### empty_case

<img src="../../gallery/packs/empty_case.webp" width="200" alt="empty case" loading="lazy">

The order is done, the money flies out, a glass case with his name is empty.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "empty_case", "params": {"gone_at": 0.92, "own_at": 2.78}}
```

All settings: `{ gone_at, own_at }`

</details>

### wish_two

<img src="../../gallery/packs/wish_two.webp" width="200" alt="wish two" loading="lazy">

Yesterday sneakers, today a share, and he wants it now.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "wish_two", "params": {"shoe_at": 1.02, "share_at": 2.84, "price_at": 4.34, "now_at": 6.3, "tags": [{"label": "right now!", "at": 6.4, "x": 0.5, "y": 0.1, "color": "key", "size": 60}]}}
```

All settings: `{ shoe_at, share_at, price_at, now_at }`

</details>

### cafe_tap

<img src="../../gallery/packs/cafe_tap.webp" width="200" alt="cafe tap" loading="lazy">

He taps, the whole screen turns green, he jumps; she does not look up from her cup.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "cafe_tap", "params": {"tap_at": 0.34, "green_at": 1.56, "jump_at": 2.38, "own_at": 3.34, "show_at": 6, "tags": [{"label": "“I own a company!”", "at": 3.34, "x": 0.36, "y": 0.13, "color": "gain", "out": 4.6, "size": 60}, {"label": "“Show me.”", "at": 6, "x": 0.7, "y": 0.13, "color": "cool", "size": 60}]}}
```

All settings: `{ tap_at, green_at, jump_at, own_at, show_at }`

</details>

### old_shoes

<img src="../../gallery/packs/old_shoes.webp" width="200" alt="old shoes" loading="lazy">

He shows the phone, she points down, the camera falls to his feet.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "old_shoes", "params": {"show_at": 0.92, "point_at": 2.48, "way_at": 4.94, "tapped_at": 7.06, "down_at": 7.94, "old_at": 8.96, "tags": [{"label": "the sneakers?", "at": 3.88, "x": 0.5, "y": 0.12, "color": "key", "out": 4.94}, {"label": "“On the way.”", "at": 5.26, "x": 0.32, "y": 0.14, "color": "cool", "out": 6.64, "size": 56}, {"label": "“But you tapped.”", "at": 7.06, "x": 0.66, "y": 0.14, "color": "loss", "out": 7.8, "size": 56}, {"label": "old shoes", "at": 8.96, "x": 0.5, "y": 0.14, "color": "loss", "size": 64}]}}
```

All settings: `{ show_at, point_at, way_at, tapped_at, down_at, old_at }`

</details>

### track_page

<img src="../../gallery/packs/track_page.webp" width="200" alt="track page" loading="lazy">

The page with four ticks: first the sneakers, then the same page for the share.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "track_page", "params": {"order_at": 0.76, "deliver_at": 2.14, "page_at": 3.96, "ticks_at": 4.72, "share_at": 6.38, "hide_at": 7.8}}
```

All settings: `{ order_at, deliver_at, page_at, ticks_at, share_at, hide_at }`

</details>

### track_line

<img src="../../gallery/packs/track_line.webp" width="200" alt="track line" loading="lazy">

The way of the share as one road: phone, broker, exchange, clearing, lockers.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "track_line", "params": {"stops": [[0, 0.35], [0.12, 1], [7.68, 1], [8.56, 1.45]], "ticks": [0.12], "checks": [{"text": "his name", "at": 4.4, "out": 7.14}, {"text": "$100", "at": 5.32, "out": 7.14}], "tags": [{"label": "the company behind the app", "at": 1.78, "x": 0.5, "y": 0.22, "color": "cool", "out": 3.26}]}}
```

All settings: `{ stops: [[t, 0..4]], ticks: [t, t, t, t], checks: [{ text, at }], cross: [{ i: 0|1, at }], name_at, two: [t, t], fill_at, hud: false }`

</details>

### card_rush

<img src="../../gallery/packs/card_rush.webp" width="200" alt="card rush" loading="lazy">

The prices rush past; two equal ones stop and touch.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "card_rush", "params": {"look_at": 2.06, "found_at": 4.72, "deal_at": 6.96, "tags": [{"label": "two strangers, one price", "at": 5.52, "x": 0.5, "y": 0.27, "color": "cool"}]}}
```

All settings: `{ look_at, found_at, deal_at }`

</details>

### zero_page

<img src="../../gallery/packs/zero_page.webp" width="200" alt="zero page" loading="lazy">

He runs home, she puts on her glasses, the account page says 0.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "zero_page", "params": {"run_at": 2.22, "grandma_at": 2.98, "open_at": 3.92, "kept_at": 5.34, "zero_at": 7.64}}
```

All settings: `{ run_at, grandma_at, open_at, kept_at, zero_at }`

</details>

### between_two

<img src="../../gallery/packs/between_two.webp" width="200" alt="between two" loading="lazy">

The third tick: a grey figure between two shadows holds both sides.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "between_two", "params": {"third_at": 1.04, "stand_at": 3.14, "fail_at": 5.84, "settle_at": 7.48, "trust_at": 9.9, "tags": [{"label": "clearing", "at": 2.22, "x": 0.5, "y": 0.22, "color": "key", "out": 5.22, "size": 60}, {"label": "one side fails", "at": 5.84, "x": 0.72, "y": 0.22, "color": "loss", "out": 7.18}, {"label": "no need to trust a stranger", "at": 9.9, "x": 0.5, "y": 0.22, "color": "gain"}]}}
```

All settings: `{ third_at, stand_at, fail_at, settle_at, trust_at }`

</details>

### week_row

<img src="../../gallery/packs/week_row.webp" width="200" alt="week row" loading="lazy">

Tap on Friday, the share comes on Monday.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "week_row", "params": {"next_at": 1.24, "t_at": 3.3, "one_at": 3.74, "friday_at": 5.1, "weekend_at": 6.02, "without_at": 6.68, "tags": [{"label": "T = the day you tap", "at": 3.3, "x": 0.27, "y": 0.175, "color": "key"}, {"label": "T+1", "at": 3.74, "x": 0.86, "y": 0.175, "color": "gain"}]}}
```

All settings: `{ next_at, t_at, one_at, friday_at, weekend_at, without_at }`

</details>

### phone_falls

<img src="../../gallery/packs/phone_falls.webp" width="200" alt="phone falls" loading="lazy">

The app reads the label of the locker; the phone falls, the locker stays lit.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "phone_falls", "params": {"label_at": 1.42, "lose_at": 3.24, "not_at": 4.58, "tags": [{"label": "it only reads the label", "at": 0.8, "x": 0.5, "y": 0.13, "color": "cool", "out": 2.96}, {"label": "phone gone, share safe", "at": 4.58, "x": 0.5, "y": 0.13, "color": "gain", "size": 56}]}}
```

All settings: `{ label_at, lose_at, not_at }`

</details>

### two_arrive

<img src="../../gallery/packs/two_arrive.webp" width="200" alt="two arrive" loading="lazy">

The sneakers at the door, the share in the locker; then the thumb over a price that climbs.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "two_arrive", "params": {"shoes_at": 2.3, "share_at": 3.8, "wear_at": 5.62, "thumb_at": 7.62, "worst_at": 9.86, "legal_floor": true, "source": "Illustrative example", "tags": [{"label": "the worst second to tap", "at": 9.86, "x": 0.5, "y": 0.075, "color": "loss", "size": 60}]}}
```

All settings: `{ shoes_at, share_at, wear_at, thumb_at, worst_at }`

</details>

### average_loss

<img src="../../gallery/packs/average_loss.webp" width="420" alt="average loss" loading="lazy">

Many traders as bars over and under zero; they level out to the one average; then the real page of the study comes.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "average_loss", "params": {"src": "media/valley.jpg", "winners_at": 1.46, "level_at": 3.26, "number_at": 3.68, "page_at": 7.62, "views": [{"at": 7.62, "x": 297, "y": 235, "w": 580}, {"at": 12.7, "x": 297, "y": 205, "w": 510}], "marks": [{"x": 121, "y": 181, "w": 382, "h": 13, "at": 8.6, "len": 1}], "tags": [{"label": "winners included", "at": 1.46, "x": 0.5, "y": 0.06, "color": "gain", "out": 7.54}, {"label": "WHY: not proved", "at": 8.6, "x": 0.7, "y": 0.86, "color": "muted", "size": 52}, {"label": "WHO lost: counted", "at": 10.48, "x": 0.3, "y": 0.86, "color": "gain", "size": 52}], "source": "Example numbers"}}
```

All settings: `{ src, winners_at, level_at, number_at, page_at, marks, views }`

</details>
