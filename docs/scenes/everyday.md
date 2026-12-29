# Everyday life

[All packs](../../SCENES.md) · code: `templates/teach-kit/kit/pack_everyday.js`

### heavy_only

<img src="../../gallery/packs/heavy_only.webp" width="200" alt="heavy only" loading="lazy">

The headline was true; all the jars, then only the heavy ones stay; the shelf leaves, a profit paper goes up while the share price beside it falls.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "heavy_only", "params": {"sign": "INDEX 50", "headline": "MARKET FELL", "profit": "RECORD PROFIT", "at": {"lie": 1.02, "says": 2.12, "question": 3.8, "all": 4.9, "only": 5.94, "next": 6.72, "company": 7.8, "record": 8.48, "falls": 9.72}, "labels": [{"text": "all the jars?", "at": 4.9, "out": 5.94, "color": "cool", "y": 334}, {"text": "or only the heavy ones?", "at": 5.94, "out": 6.72, "color": "key", "y": 334}, {"text": "Illustrative line, not real data", "y": 1462, "size": 32, "color": "muted", "at": 9.56}]}}
```

All settings: `{ sign, headline, profit, at: { lie, says, question, all, only, next, company, record, falls } }`

</details>

### promise_sale

<img src="../../gallery/packs/promise_sale.webp" width="200" alt="promise sale" loading="lazy">

He still brings home 90, but the line he promised comes down below it; then along the lane to a stall: one shirt, half off, and half on hung over it. The answer stays open.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "promise_sale", "params": {"marks": 90, "before": 95, "now": 80, "cuts": ["−50%", "+50%"], "at": {"brings": 1.14, "marks": 2.14, "but": 3.12, "promise": 4.18, "next": 5.28, "sale": 5.56, "off": 6, "back": 6.66, "ask": 7.56}}}
```

All settings: `{ marks, before, now, say, cuts: ["−50%", "+50%"], at: { brings, marks, but, promise, next, sale, off, back, ask } }`

</details>

### draw_crowd

<img src="../../gallery/packs/draw_crowd.webp" width="200" alt="draw crowd" loading="lazy">

Crowd_grid; in a replay the crowd fills the picture without its old labels, and the names walk in as the tape starts.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "draw_crowd", "params": {"head": "100 lots, 300 names", "cols": 20, "rows": 15, "scatter": true, "source": "Simplified: the small-investor part of an IPO", "groups": [{"count": 100, "color": "gain", "label": "100 names: one lot each", "at": 2.24, "len": 1.4}, {"count": 200, "color": "loss", "label": "200 names: nothing", "at": 4.62, "len": 1.6}, {"count": 0, "label": "their money is set free", "at": 6.18, "color": "cool"}]}}
```

</details>

### doc_or_message

<img src="../../gallery/packs/doc_or_message.webp" width="200" alt="doc or message" loading="lazy">

Nothing won, nothing lost; the thick offer document and the short message side by side in front of him; a ceiling with a fan; then the price tag of a share that moves with nobody touching it.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "doc_or_message", "params": {"message": "Everybody is applying!!", "from": 100, "prices": [104, 97, 102], "at": {"shares": 0.36, "loss": 1.02, "did": 2.76, "document": 3.36, "message": 4.42, "ceiling": 6.6, "next": 7.46}}}
```

All settings: `{ message, from, prices: [104, 97, …], at: { shares, loss, did, document, message, ceiling, next } }`

</details>

### shop_sold

<img src="../../gallery/packs/shop_sold.webp" width="200" alt="shop sold" loading="lazy">

The sold half flies to the buyers, who keep their pieces in the hand; a money bag lands in front of Grandma.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "shop_sold", "params": {"head": "1 piece = 1 share", "at": {"buys": 0.52, "gets": 1.98, "bag": 2.36}, "tags": [{"text": "100 × $10,000", "y": 882, "at": 2.14}, {"text": "= $10K", "y": 948, "at": 2.36}], "prices": ["$10,000", "$12,500"]}}
```

All settings: `{ head, at: { buys, gets, bag }, tags: [{ text, y, at }], prices: ["$10,000", "$12,500"] } In a replay the same shop runs from the start on a tape of 15 steps: 1.3 one piece lifts, 4.3 it goes home, 5.3 the empty bag, 6.8 the cut, 9.1 buyers pay, 10 pieces fly, 12.5 price tag, 13.6 the next offer.`

</details>

### piece_rights

<img src="../../gallery/packs/piece_rights.webp" width="200" alt="piece rights" loading="lazy">

One piece of the shop in Maya's hand: a thin slice of every shelf belongs to it, one coin of the profit rolls to it, and when the shutter comes down it is worth nothing.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "piece_rights", "params": {"sign": "GRANDMA'S SHOP", "price": 10000, "at": {"holds": 0.22, "share": 2.9, "shelf": 4.88, "earns": 6.94, "profit": 8.58, "closes": 9.82, "zero": 11.62}, "labels": [{"text": "1 piece = 1 share", "at": 2.9, "out": 3.86, "color": "key", "y": 334}, {"text": "a small part of every shelf", "at": 4.44, "out": 6.36, "color": "key", "y": 334}, {"text": "maybe a part of the profit", "at": 7.66, "out": 9.42, "color": "gain", "y": 334}, {"text": "her piece can fall to $0", "at": 10.98, "color": "loss", "y": 334}]}}
```

All settings: `{ sign, price, at: { holds, share, shelf, earns, profit, closes, zero } }`

</details>

### dark_corner

<img src="../../gallery/packs/dark_corner.webp" width="200" alt="dark corner" loading="lazy">

The lane of lane_exchange at night; the camera goes round the corner into a side street, ten windows are lit, `out` of them go dark.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "dark_corner", "params": {"sign": "EXCHANGE", "street": "F&O", "out": 9, "source": "Example numbers", "at": {"corner": 0.42, "sign": 1.6, "danger": 2.28, "there": 3.36, "dark": 3.86, "last": 6.18}, "labels": [{"text": "a dangerous corner", "at": 2.28, "out": 3.36, "color": "loss"}, {"text": "9 out of 10 lost money", "at": 3.86, "color": "loss"}]}}
```

All settings: `{ sign, street, out, at: { corner, sign, danger, there, dark, last }, source }`

</details>

### paced

<img src="../../gallery/packs/paced.webp" width="200" alt="paced" loading="lazy">

Another scene whose bar grows slowly while the voice talks, instead of standing finished

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "paced", "params": {"scene": "bar_vs_line", "from": 1.5, "to": 3.4, "params": {"head": "Good is not enough", "bars": [{"label": "His exam", "value": 90, "expect": 95, "max": 104, "at": 1.5, "expect_at": 0.8, "gap": {"label": "5 too few", "at": 4.8}, "note": {"label": "90 is good", "at": 3.4}}]}}}
```

All settings: `{ scene, from, to, params } (in params write the slow bar's `at` exactly as `from`).`

</details>

### count_shelf

<img src="../../gallery/packs/count_shelf.webp" width="200" alt="count shelf" loading="lazy">

Jar_index, and before its number exists somebody counts jar by jar while the clock runs: +

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "count_shelf", "params": {"head": "One number for the whole shelf", "big": 5, "small": 45, "big_weight": 0.4, "base": 1000, "source": "Example shelf, weights invented", "number_at": 2.7, "moves": [{"who": "small", "from": 0, "count": 15, "pct": 1, "at": 6.32}, {"who": "small", "from": 15, "count": 15, "pct": 1, "at": 6.86}, {"who": "small", "from": 30, "count": 15, "pct": 1, "at": 7.56}, {"who": "big", "count": 5, "pct": 1, "at": 8.76}], "tags": [{"label": "yesterday: 1,000", "at": 4.36, "out": 5.84}, {"label": "today: 1,010", "at": 9.16, "color": "gain"}], "count": {"from": 0.1, "to": 2.7}}}
```

All settings: `{ count: { from, to } }`

</details>

### grandma_guards

<img src="../../gallery/packs/grandma_guards.webp" width="200" alt="grandma guards" loading="lazy">

Years go by over a thin tree, two neighbours come with an axe, she steps in between.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "grandma_guards", "params": {"at": {"years": 0.1, "nothing": 1.96, "neighbours": 2.96, "cut": 3.64, "waited": 5}, "labels": [{"text": "almost nothing", "at": 1.96, "out": 2.8, "color": "cool"}, {"text": "she waited", "at": 5, "color": "gain"}]}}
```

All settings: `{ at: { years, nothing, neighbours, cut, waited } }`

</details>

### jars_together

<img src="../../gallery/packs/jars_together.webp" width="200" alt="jars together" loading="lazy">

The first two jars go into one and stay lower than the third; then coins throw out coins, and those again; the word lands.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "jars_together", "params": {"count": [2, 7, 20], "names": ["first 20 years", "last 10 years"], "word": "COMPOUNDING", "at": {"checks": 0.3, "pour": 1.7, "together": 3.48, "growth": 6, "word": 8.28}, "labels": [{"text": "growth earns growth", "at": 6, "out": 8.18, "color": "key"}]}}
```

All settings: `{ count: [2, 7, 20], names: [2], word, at: { checks, pour, together, growth, word } }`

</details>

### pocket_pieces

<img src="../../gallery/packs/pocket_pieces.webp" width="200" alt="pocket pieces" loading="lazy">

The money goes back into the pocket, the hand is empty; then she lifts a small shop onto the counter and it comes apart into pieces.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "pocket_pieces", "params": {"say": "But where do I plant it?", "at": {"puts": 0.28, "pocket": 1.38, "where": 3.66, "smiles": 5.44, "show": 6.5, "pieces": 8.7}}}
```

All settings: `{ say, at: { puts, pocket, where, smiles, show, pieces } }`

</details>

### lane_exchange

<img src="../../gallery/packs/lane_exchange.webp" width="200" alt="lane exchange" loading="lazy">

The shop turns into a company, the piece into a share, the lane into an exchange, each on its word.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "lane_exchange", "params": {"lane": "GRANDMA'S LANE", "names": ["NORTH", "SOUTH"], "at": {"swap": 0.1, "company": 2, "piece": 3.04, "share": 3.48, "lane": 4.4, "exchange": 4.82, "names": [5.42, 6.02]}}}
```

All settings: `{ lane, at: { swap, company, piece, share, lane, exchange, names: [2] }, names: ["NORTH", "SOUTH"] }`

</details>

### full_phone

<img src="../../gallery/packs/full_phone.webp" width="200" alt="full phone" loading="lazy">

The phone fills the picture and shows what the voice says is on it; the face beside it reacts.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "full_phone", "params": {"screen": "ad", "who": "boy", "night": true, "app": "FOREX APP", "lines": ["Trade dollars", "from your bed!", "Start with $500"], "moods": [{"who": "boy", "mood": "think", "at": 0.72}, {"who": "boy", "mood": "greedy", "at": 1.72}, {"who": "boy", "mood": "smug", "at": 4.84}], "poses": [{"who": "boy", "pose": "hold", "at": 0}, {"who": "boy", "pose": "up", "at": 3.04}, {"who": "boy", "pose": "show", "at": 4.24}], "at": {"lines": [1.66, 2.34, 3.04], "thumb": 4.84}}}
```

All settings: `{ screen: alloc | news | ad | search, who, with (a second one, right), moods, poses, says: [{ who, text, at, out }], night, at: { buzz, thumb, … of the screen } }`

</details>

### price_note

<img src="../../gallery/packs/price_note.webp" width="200" alt="price note" loading="lazy">

Price_tag with a note under it that leaves again on its word: +

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "price_note", "params": {"item": "shirt", "steps": [{"price": 1000, "at": -1}, {"price": 500, "badge": "−50%", "at": 1.52, "land": 2.32}, {"price": 750, "badge": "+50%", "at": 3.1, "land": 6.4}], "gap": {"label": "$250 short", "at": 7.4}, "note": {"text": "$1,000 again?", "at": 4.1, "out": 6.4}}}
```

All settings: `{ note: { text, at, out } }`

</details>

### lot_lock

<img src="../../gallery/packs/lot_lock.webp" width="200" alt="lot lock" loading="lazy">

One share, a lot of a hundred, the money for it; then the bank: a lock closes on the pile and it stays where it is.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "lot_lock", "params": {"price": "$100", "lot": "1 LOT = 100 SHARES", "total": "$10,000", "at": {"price": 1.36, "lot": 2.88, "cost": 5.86, "bank": 7.32, "blocks": 7.98, "left": 9.08}, "labels": [{"text": "one share", "at": 1.36, "out": 2.66, "color": "key"}, {"text": "the smallest application", "at": 4.82, "out": 7.32, "color": "key"}, {"text": "blocked", "at": 7.98, "out": 9.08, "color": "loss"}, {"text": "it has not left yet", "at": 9.66, "color": "gain"}]}}
```

All settings: `{ price, lot, total, at: { price, lot, cost, bank, blocks, left } }`

</details>

### thick_form

<img src="../../gallery/packs/thick_form.webp" width="200" alt="thick form" loading="lazy">

Ten lots in one form, thrown into the pot: ten chances are hoped for, one slip comes out, as small as all the others.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "thick_form", "params": {"who": "uncle", "form": "10 LOTS", "name": "MAX", "say": "Apply for 10 lots!", "at": {"apply": 0.58, "throw": 1.72, "ask": 2.78, "no": 4.68, "one": 6.46}, "labels": [{"text": "10 lots = 10 chances?", "at": 3.46, "out": 4.68, "color": "key"}, {"text": "1 application = 1 chance", "at": 6.46, "color": "gain"}]}}
```

All settings: `{ who, form, name, at: { apply, throw, ask, no, one } }`

</details>

### money_way

<img src="../../gallery/packs/money_way.webp" width="200" alt="money way" loading="lazy">

One road, two ways: the buyer's coins go into the shop and it grows a floor; then they fly past it into the old owner's hand.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "money_way", "params": {"signs": ["FRESH ISSUE", "OFFER FOR SALE"], "at": {"fresh": 1.5, "company": 3.02, "grow": 5, "offer": 5.24, "goes": 6.8, "owners": 7.22, "part": 7.92}, "labels": [{"text": "the company gets the money", "at": 3.02, "out": 5.24, "color": "gain"}, {"text": "the old owner gets the money", "at": 7.22, "color": "loss"}]}}
```

All settings: `{ signs: [2], at: { fresh, company, grow, offer, goes, owners, part } }`

</details>

### shelf_index

<img src="../../gallery/packs/shelf_index.webp" width="200" alt="shelf index" loading="lazy">

The sign of the shelf turns into the index, one small jar into a small company, the heavy jar into a large one.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "shelf_index", "params": {"sign": "GRANDMA'S SHELF", "index": "INDEX 50", "heavy": "RICE", "at": {"swap": 0.1, "index": 2.48, "jar": 3.8, "company": 4.28, "heavy": 5.36, "value": 6.66}, "labels": [{"text": "a jar = a company", "at": 4.28, "out": 4.16, "color": "key", "y": 338}, {"text": "heavy = high market value", "at": 6.66, "color": "gain", "y": 338}]}}
```

All settings: `{ sign, index, heavy, at: { swap, index, jar, company, heavy, value } }`

</details>

### wall_write

<img src="../../gallery/packs/wall_write.webp" width="200" alt="wall write" loading="lazy">

The wrong question is struck out, the right one goes onto the wall word by word with the voice.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "wall_write", "params": {"wrong": "How good?", "lines": [["How", "much"], ["better"], ["than we", "thought?"]], "at": {"wrong": 2.32, "strike": 2.56, "words": [3.6, 3.82, 3.98, 4.2, 4.52], "write": 5.46}}}
```

All settings: `{ wrong, lines: [["better"], …words], at: { wrong, strike, words: [..], write } }`

</details>

### house_market

<img src="../../gallery/packs/house_market.webp" width="200" alt="house market" loading="lazy">

The house of the marks becomes the market: its crowd buys, the marks turn into the profit, and what they all expect slides into the price tag.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "house_market", "params": {"marks": "90 MARKS", "profit": "PROFIT", "expects": "all expect this", "price": "PRICE", "at": {"share": 0.16, "house": 1.14, "marks": 2.16, "profit": 2.74, "expects": 4.18, "inside": 5}, "labels": [{"text": "already inside the price", "at": 4.74, "color": "key"}]}}
```

All settings: `{ marks, expects, price, at: { share, house, marks, profit, expects, inside } }`

</details>

### stall_sale

<img src="../../gallery/packs/stall_sale.webp" width="200" alt="stall sale" loading="lazy">

Half off in the morning and the people run in, half back in the evening and they are gone; a pen starts to calculate.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "stall_sale", "params": {"signs": ["SHIRT SALE", "−50%", "+50%"], "sum": "−50 +50 = ?", "say": "Same price as before!", "at": {"sale": 0.48, "morning": 2.72, "evening": 4.18, "same": 5.02, "pen": 7.94}, "labels": []}}
```

All settings: `{ signs: [3], sum, at: { sale, morning, evening, same, pen } }`

</details>

### sale_shut

<img src="../../gallery/packs/sale_shut.webp" width="200" alt="sale shut" loading="lazy">

Too many pens in front of the stall, the shutter comes down; then the phone with the ad and a question mark.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "sale_shut", "params": {"sign": "SHIRT SALE", "app": "FOREX APP", "line": "Trade dollars today!", "button": "TRADE NOW", "at": {"closes": 0.3, "pens": 2.28, "phone": 3.9, "app": 4.56, "legal": 6.62}}}
```

All settings: `{ sign, app, line, button, at: { closes, pens, phone, app, legal } }`

</details>

### jar_leak

<img src="../../gallery/packs/jar_leak.webp" width="200" alt="jar leak" loading="lazy">

The jar breaks and half of the coins run out while he still talks.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "jar_leak", "params": {"from": 10000, "to": 5000, "coins": 20, "say": "I only need 50% back!", "at": {"laughs": 0.38, "stops": 1.08, "fell": 3.36, "half": 4.72, "told": 6.34, "only": 7.3}, "labels": [{"text": "last month", "at": 2.22, "out": 6.34, "color": "muted"}]}}
```

All settings: `{ from, to (numbers), coins: 20, say, at: { laughs, stops, fell, half, told, only } }`

</details>

### gate_rules

<img src="../../gallery/packs/gate_rules.webp" width="200" alt="gate rules" loading="lazy">

The metro gate with its rules: tickets pass, the exchanges light up one after another, the broker's badge lands, the fourth line waits.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "gate_rules", "params": {"exchanges": ["NORTH", "SOUTH", "EAST"], "cards": ["USD–INR", "EUR–USD"], "rows": ["Rupee pairs", "Permitted cross pairs", "Registered broker", "A real need"], "badge": "OFFICE", "at": {"cards": [2.22, 3.4], "exchanges": [4.44, 5.4, 6.16], "broker": 8.66, "need": 9.26}}}
```

All settings: `{ exchanges: [3], cards: [2], rows: [4], badge, at: { cards: [2], exchanges: [3], broker, need } }`

</details>

### reason_gate

<img src="../../gallery/packs/reason_gate.webp" width="200" alt="reason gate" loading="lazy">

The same gate asks for the reason: a bill in dollars passes, a crystal ball is stopped.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "reason_gate", "params": {"sign": "YOUR REASON?", "bill": "$ FEE", "at": {"check": 1.26, "fee": 2.4, "lock": 4.08, "guess": 5.92, "no": 7.28}, "labels": [{"text": "a fee to pay: lock the rate", "at": 4.08, "out": 5.24, "color": "gain"}, {"text": "only a guess: not allowed", "at": 7.28, "color": "loss"}]}}
```

All settings: `{ sign, bill, at: { check, fee, lock, guess, no } }`

</details>

### voice_office

<img src="../../gallery/packs/voice_office.webp" width="200" alt="voice office" loading="lazy">

Where the office should stand is only a phone with a voice; the screenshot wants into the licence frame and falls out.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "voice_office", "params": {"office": "OFFICE?", "licence": "LICENCE?", "at": {"voice": 0.26, "office": 2.16, "shot": 4.2, "licence": 5.32}, "labels": [{"text": "a voice is not an office", "at": 2.16, "out": 3.82, "color": "loss"}, {"text": "a screenshot is not a licence", "at": 5.32, "color": "loss"}]}}
```

All settings: `{ office, licence, at: { voice, office, shot, licence } }`

</details>

### paper_1992

<img src="../../gallery/packs/paper_1992.webp" width="200" alt="paper 1992" loading="lazy">

The app shakes and goes; then a whole crowd carries one huge paper, and the line "checked by" on it is empty.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "paper_1992", "params": {"app": "FOREX APP", "paper": "BANK RECEIPT", "line": "Checked by:", "year": "2020", "at": {"deletes": 0.26, "once": 3.02, "country": 3.82, "paper": 4.86, "nobody": 5.34, "year": 6.94}}}
```

All settings: `{ app, paper, line, year, at: { deletes, once, country, paper, nobody, year } }`

</details>

### slip_quake

<img src="../../gallery/packs/slip_quake.webp" width="200" alt="slip quake" loading="lazy">

One slip, large from the first frame, lands on the market building: it cracks and shakes. Not a bomb, not a war: an empty line on the paper.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "slip_quake", "params": {"paper": "BANK RECEIPT", "sign": "STOCK MARKET", "line": "Checked by:", "at": {"shook": 1.34, "bomb": 3.48, "war": 4.4, "receipt": 5.16, "nobody": 5.66}}}
```

All settings: `{ paper, sign, line, at: { shook, bomb, war, receipt, nobody } }`

</details>

### crash_lane

<img src="../../gallery/packs/crash_lane.webp" width="200" alt="crash lane" loading="lazy">

The index falls on a large board above the lane; then the lane itself: an empty gold box, papers in the wind, a quiet shop.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "crash_lane", "params": {"path": [[0, 4467], [0.12, 4050], [0.22, 4210], [0.36, 3380], [0.46, 3560], [0.62, 2820], [0.72, 2990], [0.86, 2610], [0.93, 2700], [1, 2529]], "from": "April: 4,467", "to": "August: near 2,529", "gap": "−43%", "at": {"near": 1.74, "fall": 4.48, "tailor": 5.36, "gold": 6.84, "easy": 8.26}, "labels": [{"text": "no gold left", "at": 6.84, "out": 7.98, "color": "loss"}, {"text": "the easy money is gone", "at": 8.26, "color": "loss"}, {"text": "Example", "at": 0.1, "out": 5.36, "y": 1500, "size": 32, "color": "muted"}]}}
```

All settings: `{ path: [[0..1, value]], from, to, gap, at: { near, fall, tailor, gold, easy } }`

</details>

### two_heaps

<img src="../../gallery/packs/two_heaps.webp" width="200" alt="two heaps" loading="lazy">

The books on the long table, the receipts sorted into two heaps; the heap with nothing behind it grows with the number.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "two_heaps", "params": {"heaps": ["bonds behind it", "nothing behind it"], "value": 3542, "unit": "million", "at": {"books": 1.66, "number": 3.1, "amount": 3.9, "without": 6.38}}}
```

All settings: `{ heaps: [2], value, unit, at: { books, number, amount, without } }`

</details>

### paper_screen

<img src="../../gallery/packs/paper_screen.webp" width="200" alt="paper screen" loading="lazy">

One paper after another flies into the screen and becomes a line there; the last token stays outside a closed slot.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "paper_screen", "params": {"head": "ELECTRONIC RECORDS", "at": {"paper": 0.74, "electronic": 1.5, "loose": 3.1}, "labels": [{"text": "no loose tokens any more", "at": 3.1, "color": "loss"}]}}
```

All settings: `{ head, at: { paper, electronic, loose } }`

</details>

### case_or_token

<img src="../../gallery/packs/case_or_token.webp" width="200" alt="case or token" loading="lazy">

A price climbs on the wall; she puts the suitcase and then the token on the counter; then the line draws itself across the picture.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "case_or_token", "params": {"bonds": "BONDS", "at": {"climbs": 0.72, "behind": 2.66, "suitcase": 4.02, "token": 5.02, "nods": 6.16, "chart": 9.16}, "labels": [{"text": "what stands behind it?", "at": 2.16, "out": 0.38, "color": "key"}]}}
```

All settings: `{ bonds, at: { climbs, behind, suitcase, token, nods, chart } }`

</details>

### price_lift

<img src="../../gallery/packs/price_lift.webp" width="200" alt="price lift" loading="lazy">

The profit is a tower, the price is a lift: hope takes it above the tower, on results day it drops to the real number. One scale for both.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "price_lift", "params": {"source": "Invented company", "value": 100, "hoped": 110, "real_label": "$100M", "hoped_label": "$110M", "gap_label": "$10M too few", "at": {"earns": 1.02, "best": 2.8, "buyers": 4.14, "down": 7.36, "real": 8.12}, "labels": [{"text": "its best year", "at": 2.8, "out": 3.92, "color": "gain"}, {"text": "hope lifts the price", "at": 4.14, "out": 6.74, "color": "key"}, {"text": "down to the real number", "at": 7.36, "color": "loss"}]}}
```

All settings: `{ value, hoped (numbers), real_label, hoped_label, gap_label, at: { earns, best, buyers, down, real } }`

</details>

### alert_board

<img src="../../gallery/packs/alert_board.webp" width="200" alt="alert board" loading="lazy">

A list of warnings on the wall: one app is found on it and thrown away; the other is not on it, and its permission line is still empty.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "alert_board", "params": {"title": "OFFICIAL ALERT LIST", "apps": ["APP A", "APP B"], "source": "Example list", "at": {"list": 0.18, "on": 1.9, "away": 3.72, "not_on": 4.4, "still": 5.82}, "labels": [{"text": "on the list: stay away", "at": 1.9, "out": 4.4, "color": "loss"}, {"text": "missing is not permission", "at": 5.82, "color": "loss"}]}}
```

All settings: `{ title, apps: [2], at: { list, on, away, not_on, still } }`

</details>

### three_cuts

<img src="../../gallery/packs/three_cuts.webp" width="200" alt="three cuts" loading="lazy">

Three trees, three good reasons, three cuts; then the outlines of what they would have become stand over the stumps. [0] trees sway, Grandma remembers | each reason pops, its owner swings, the tree goes down | outlines grow over the stumps on "early" | evening light, slow pull-out | axe and thud on every cut

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "three_cuts", "params": {"names": ["WEDDING", "NEW PHONE", "BAD YEAR"], "at": {"cuts": [2.78, 3.86, 4.8], "reason": 5.82, "early": 9.3}, "labels": [{"text": "always a good reason", "at": 5.82, "out": 7.46, "color": "cool"}, {"text": "cut a little too early", "at": 8.5, "color": "loss"}]}}
```

All settings: `{ names: [3], at: { cuts: [3], reason, early } }`

</details>

### stall_rush

<img src="../../gallery/packs/stall_rush.webp" width="200" alt="stall rush" loading="lazy">

One buyer empties the cheap stall, the next stall asks more.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "stall_rush", "params": {"price": "$40", "next_price": "$45", "sign": "HOTEL", "sold": "GONE", "boxes": 10, "at": {"price": 2.8, "enter": 3.98, "take": 4.76, "next": 5.9, "ask": 6.56, "both": 7.84}, "labels": [{"text": "10 kilos at $40", "at": 2.16, "out": 4.76, "color": "gain"}, {"text": "no rumour needed", "at": 7.84, "out": 9.44, "color": "cool"}, {"text": "the cheap ones are gone", "at": 9.44, "color": "loss"}]}}
```

All settings: `{ price, next_price, sign, boxes, at: { price, enter, take, next, ask, both } }`

</details>

### pour_sea

<img src="../../gallery/packs/pour_sea.webp" width="200" alt="pour sea" loading="lazy">

Somebody tips a small bucket into a sea: the level at the price mark does not move.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "pour_sea", "params": {"who": "boy", "bucket": "500 shares", "mark": "PRICE", "at": {"show": 1.28, "pour": 2.24, "notice": 4.22}, "labels": [{"text": "a busy share", "at": 0.34, "out": 2.24, "color": "cool"}, {"text": "the price does not move", "at": 4.22, "color": "gain"}]}}
```

All settings: `{ who, bucket: "500 shares", mark: "price", at: { show, pour, notice } }`

</details>

### crowd_run

<img src="../../gallery/packs/crowd_run.webp" width="200" alt="crowd run" loading="lazy">

A man pushes a block uphill, somebody shouts, the crowd runs up, the man leaves on the far side.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "crowd_run", "params": {"block": ["SLEEPY", "SHARE"], "shout": "Look, it is flying!", "who": "uncle", "people": 40, "at": {"push": 2.34, "hear": 4.44, "shout": 5.72, "run": 7.38, "leave": 8.68}, "labels": [{"text": "a trap is set", "at": 0.9, "out": 4.28, "color": "loss"}, {"text": "the crowd runs in", "at": 7.38, "out": 4.88, "color": "key"}, {"text": "the pusher walks out", "at": 8.68, "color": "loss"}]}}
```

All settings: `{ block: ["SLEEPY", "SHARE"], shout, who, people, at: { push, hear, shout, run, leave } }`

</details>

### order_slices

<img src="../../gallery/packs/order_slices.webp" width="200" alt="order slices" loading="lazy">

A huge order on legs leaves footprints and scares the price away, so it is cut into small ones that slip through a door.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "order_slices", "params": {"block": "ONE LARGE ORDER", "tag": "PRICE", "door": "MARKET", "at": {"walk": 0.22, "see": 1.96, "runs": 3, "cut": 4.52, "slip": 6.22, "hours": 7.44}, "labels": [{"text": "everyone sees it", "at": 1.96, "out": 3, "color": "loss"}, {"text": "the price runs away", "at": 3, "out": 4.52, "color": "loss"}, {"text": "hundreds of small orders", "at": 4.86, "out": 6.92, "color": "gain"}, {"text": "quietly, for hours", "at": 6.92, "color": "cool"}]}}
```

All settings: `{ block, tag, door, cols, rows, at: { walk, see, runs, cut, slip, hours } }`

</details>

### root_check

<img src="../../gallery/packs/root_check.webp" width="200" alt="root check" loading="lazy">

Every month the plant is pulled out to look at its roots; behind the wall a tree that nobody touches grows.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "root_check", "params": {"who": "uncle", "tips": ["HOT TIP", "NEW TIP", "BIG TIP"], "at": {"tip": 2.66, "next": 3.16, "month": 4.1, "pull": 4.82, "look": 6.16, "plant": 7.88, "later": 9.18, "end": 11.98}, "labels": [{"text": "one tip to the next", "at": 2.66, "out": 4.1, "color": "loss"}, {"text": "a look at the roots, every month", "at": 6.6, "out": 7.52, "color": "key"}, {"text": "10 years later", "at": 9.18, "out": 11.98, "color": "cool"}, {"text": "many stories, no tree", "at": 11.98, "color": "loss"}]}}
```

All settings: `{ who, tips: [..3], at: { tip, next, month, pull, look, plant, later, end } }`

</details>

### tree_fall

<img src="../../gallery/packs/tree_fall.webp" width="200" alt="tree fall" loading="lazy">

The tree is cut too early: a few fruits go home, the outline of what it would have become stays behind.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "tree_fall", "params": {"who": "uncle", "got": 3, "lost": 27, "at": {"cut": 2.02, "fall": 2.88, "take": 4.58, "ghost": 5.52}, "labels": [{"text": "cut in year 10", "at": 2.02, "out": 3.84, "color": "loss"}, {"text": "3 mangoes home", "at": 4.58, "out": 5.52, "color": "key"}, {"text": "27 never seen", "at": 5.52, "color": "loss", "y": 1010}]}}
```

All settings: `{ who, got: 3, lost: 27, at: { cut, fall, take, ghost } }`

</details>

### loan_pull

<img src="../../gallery/packs/loan_pull.webp" width="200" alt="loan pull" loading="lazy">

The loan is refused; and a loan would pull its money out of the shop even in the rain.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "loan_pull", "params": {"at": {"take": 0.1, "no": 1.58, "refused": 3.22, "back": 4.76, "bad": 5.72}, "labels": [{"text": "a loan wants its money back", "at": 4.76, "out": 5.72, "color": "loss"}, {"text": "even in a bad month", "at": 5.72, "color": "loss"}]}}
```

All settings: `{ at: { take, no, refused, back, bad } }`

</details>

### owner_strings

<img src="../../gallery/packs/owner_strings.webp" width="200" alt="owner strings" loading="lazy">

Half of the shop hangs on the strings of 100 people; she paints it, one asks why, all of them hope.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "owner_strings", "params": {"sign": "GRANDMA'S SHOP", "at": {"change": 0.16, "alone": 3.08, "others": 4.64, "paint": 7.38, "why": 9.4, "hope": 10.78}, "labels": [{"text": "not hers alone any more", "at": 3.08, "out": 4.64, "color": "cool"}, {"text": "100 pieces belong to others", "at": 5.54, "out": 7.08, "color": "key"}, {"text": "all of them hope", "at": 10.78, "color": "gain"}]}}
```

All settings: `{ sign, at: { change, alone, others, paint, why, hope } }`

</details>

### rumour_wave

<img src="../../gallery/packs/rumour_wave.webp" width="200" alt="rumour wave" loading="lazy">

A rumour runs from head to head, the raised hands drop, the callers leave, one low offer stays.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "rumour_wave", "params": {"from": "$12,500", "to": "$9,000", "rumour": "A supermarket is coming!", "at": {"rumour": 0.54, "coming": 2.08, "drop": 3.54, "offer": 5.5, "price": 7}, "labels": [{"text": "almost nobody calls", "at": 4.06, "out": 5.32, "color": "loss"}, {"text": "the best offer now", "at": 5.32, "color": "loss"}]}}
```

All settings: `{ from: "$12,500", to: "$9,000", rumour, sign, at: { rumour, coming, drop, offer, price } }`

</details>

### to_country

<img src="../../gallery/packs/to_country.webp" width="200" alt="to country" loading="lazy">

Pieces of the shop fly to the houses of the lane, then the camera pulls away and they fly over the whole country.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "to_country", "params": {"at": {"pieces": 3.8, "lane": 5.52, "now": 6.66, "whole": 7.9}, "labels": [{"text": "Grandma's shop", "at": 2.48, "out": 3.8, "color": "key"}, {"text": "once: to her own lane", "at": 4.12, "out": 6.66, "color": "gain"}, {"text": "now: to the whole country", "at": 6.66, "out": 8.92, "color": "key"}, {"text": "Initial Public Offering = IPO", "at": 9.16, "color": "key"}]}}
```

All settings: `{ labels, at: { pieces, lane, now, whole } }`

</details>

### doc_desk

<img src="../../gallery/packs/doc_desk.webp" width="200" alt="doc desk" loading="lazy">

A thick document is written, a magnifier ticks what is told, the price stays unticked.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "doc_desk", "params": {"title": "OFFER DOCUMENT", "sections": ["What it earns", "What it owes", "What can go wrong"], "checker": "OFFICE", "price": "$100", "note": "Is it right?", "at": {"write": 2, "first": 3.96, "second": 5.02, "third": 5.9, "check": 7.02, "price": 10.12}, "labels": []}}
```

All settings: `{ title, sections: [3 titles], checker, price, note, at: { write, first, second, third, check, price } }`

</details>

### lucky_pot

<img src="../../gallery/packs/lucky_pot.webp" width="200" alt="lucky pot" loading="lazy">

A full street in front of a few boxes; names come out of a pot, the drawn ones get a box.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "lucky_pot", "params": {"boxes": 100, "people": 300, "sign": "SWEET SHOP", "at": {"boxes": 1.7, "people": 3.08, "fair": 4.96, "draw": 6.5}, "labels": [{"text": "100 boxes", "at": 1.7, "out": 3.08, "color": "gain"}, {"text": "300 people", "at": 3.08, "out": 4.96, "color": "loss"}, {"text": "a lucky draw", "at": 6.5, "color": "key"}]}}
```

All settings: `{ boxes: 100, people: 300, sign, at: { boxes, people, fair, draw } }`

</details>

### scooter_day

<img src="../../gallery/packs/scooter_day.webp" width="200" alt="scooter day" loading="lazy">

The profit is already spent on a scooter; the share opens lower and the scooter rolls back.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "scooter_day", "params": {"who": "uncle", "board": "DAY ONE", "level": "IPO price", "at": {"got": 1.8, "spent": 3.1, "scooter": 4.44, "day": 5.64, "below": 6.94, "back": 8.7}, "labels": [{"text": "profit: already spent", "at": 3.1, "out": 5.18, "color": "key"}, {"text": "it opens below the IPO price", "at": 6.94, "out": 7.66, "color": "loss"}, {"text": "the scooter goes back", "at": 8.7, "color": "loss"}]}}
```

All settings: `{ who, board, level, at: { got, spent, scooter, day, below, back } }`

</details>

### night_shelf

<img src="../../gallery/packs/night_shelf.webp" width="200" alt="night shelf" loading="lazy">

She drops the newspaper and walks along her shelf with a lamp; the shelf breathes: did it grow or shrink?

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "night_shelf", "params": {"shelves": [{"sign": "INDEX 50", "count": 50}, {"sign": "INDEX 30", "count": 30}], "at": {"shelf": 1.98, "swap": 2.56, "count": 3.84}, "labels": [{"text": "same idea, another shelf", "at": 1.98, "out": 3.84, "color": "cool"}, {"text": "30 companies, on the SOUTH", "at": 3.84, "color": "key"}]}}
```

All settings: `{ news: true, shelves: [{ sign, count }], at: { drop, shelf, count, grow, shrink, swap } }  a second shelf slides in at swap`

</details>

### jar_lift

<img src="../../gallery/packs/jar_lift.webp" width="200" alt="jar lift" loading="lazy">

Small jars move and the needle of the total sleeps; the rice jar moves and the needle jumps.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "jar_lift", "params": {"heavy": "RICE", "dial": "THE TOTAL", "at": {"small": 2.38, "nothing": 4.64, "touch": 6.04, "jump": 7.6}, "labels": [{"text": "small jars: almost nothing", "at": 4.64, "out": 5.76, "color": "cool"}, {"text": "the rice: the number jumps", "at": 7.6, "color": "loss"}]}}
```

All settings: `{ heavy, dial, at: { small, nothing, touch, jump } }`

</details>

### swap_line

<img src="../../gallery/packs/swap_line.webp" width="200" alt="swap line" loading="lazy">

The name on the board stays, the ones below it change: the small walk out, the larger walk in.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "swap_line", "params": {"kind": "player", "name": "SAME TEAM", "at": {"name": 1.74, "leave": 3.74, "enter": 4.24, "play": 4.46, "sit": 6.08}, "labels": [{"text": "the name stays", "at": 1.74, "out": 3.32, "color": "key"}, {"text": "new players", "at": 3.32, "out": 4.34, "color": "gain"}, {"text": "who does not play well, sits out", "at": 6.08, "color": "loss"}]}}
```

All settings: `{ kind: "company" | "player", name, stone, at: { stone, compare, leave, enter, name, play, sit } }`

</details>

### lane_party

<img src="../../gallery/packs/lane_party.webp" width="200" alt="lane party" loading="lazy">

Past the silent house to the next door: 40 is struck out, 55 goes up, sweets rain on the lane.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "lane_party", "params": {"quiet": "90", "usual": "40", "now": "55", "at": {"door": 0.48, "usual": 1.76, "now": 4.14, "sweets": 6.32, "lane": 6.92}, "labels": [{"text": "usually 40", "at": 1.76, "out": 3.22, "color": "muted"}, {"text": "this time 55", "at": 4.14, "out": 5.14, "color": "gain"}, {"text": "sweets for the whole lane!", "at": 6.32, "color": "key"}]}}
```

All settings: `{ usual, now, at: { door, usual, now, sweets, lane } }`

</details>

### truck_full

<img src="../../gallery/packs/truck_full.webp" width="200" alt="truck full" loading="lazy">

The best night of the shop, and the truck is still half full: the supplier had loaded twice as much.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "truck_full", "params": {"at": {"sold": 2.3, "sad": 4.84, "truck": 6.86, "twice": 7.24, "nobody": 8.46, "hoped": 10.02}, "labels": [{"text": "her best Diwali ever", "at": 2.54, "out": 4.46, "color": "gain"}, {"text": "he had loaded twice as much", "at": 6.86, "out": 8.46, "color": "key"}, {"text": "he only hoped for more", "at": 10.02, "color": "loss"}]}}
```

All settings: `{ at: { sold, sad, truck, twice, nobody, hoped } }`

</details>

### look_ahead

<img src="../../gallery/packs/look_ahead.webp" width="200" alt="look ahead" loading="lazy">

Behind it a sunny year, before it a grey one; the price takes the telescope, listens, and walks down the hill.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "look_ahead", "params": {"at": {"future": 2.54, "good": 3.92, "boss": 4.68, "slow": 5.66, "listens": 6.88}, "labels": [{"text": "the future", "at": 2.54, "out": 3.2, "color": "cool"}, {"text": "this year: good", "at": 3.92, "out": 4.42, "color": "gain"}, {"text": "the price looks ahead", "at": 6.88, "color": "key"}]}}
```

All settings: `{ back, ahead, shout: the red board, at: { future, good, boss, slow, listens } }`

</details>

### hole_ladder

<img src="../../gallery/packs/hole_ladder.webp" width="200" alt="hole ladder" loading="lazy">

One block is left at the bottom; ten of them reach the flag; the hole gets deeper and the ladder longer.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "hole_ladder", "params": {"left": "$1,000", "goal": "$10,000", "source": "Example amounts", "at": {"left": 2.44, "goal": 4.58, "ten": 6.6, "deeper": 8.46, "longer": 9.36}, "labels": [{"text": "$1,000 left", "at": 2.44, "out": 4.26, "color": "loss"}, {"text": "10 times its size", "at": 6.6, "out": 8.46, "color": "key"}, {"text": "deeper hole, longer ladder", "at": 8.46, "color": "loss"}]}}
```

All settings: `{ left, goal, at: { left, goal, ten, deeper, longer } }`

</details>

### step_roof

<img src="../../gallery/packs/step_roof.webp" width="200" alt="step roof" loading="lazy">

A fall from one step ends in a laugh; a fall from the roof ends in bandages while the year goes by.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "step_roof", "params": {"at": {"step": 2.64, "laugh": 3.72, "roof": 4.98, "year": 6.5}, "labels": [{"text": "one step: up again, laughing", "at": 2.64, "out": 4.56, "color": "gain"}, {"text": "the roof: a year", "at": 4.98, "color": "loss"}]}}
```

All settings: `{ at: { step, laugh, roof, year } }`

</details>

### stamp_desk

<img src="../../gallery/packs/stamp_desk.webp" width="200" alt="stamp desk" loading="lazy">

A thumb goes for the button, a hand stops it; the permission line is empty, and the ad cannot stamp itself.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "stamp_desk", "params": {"app": "FOREX APP", "button": "TRADE NOW", "stamps": ["RESERVE BANK", "OFFICE"], "own": "APPROVED!", "at": {"stop": 0.22, "who": 2.64, "first": 5.56, "second": 6.28, "ad": 7.86}, "labels": [{"text": "who gave it permission?", "at": 2.64, "out": 4.4, "color": "loss"}, {"text": "only they can say it", "at": 5.56, "out": 7.3, "color": "gain"}, {"text": "not the ad itself", "at": 7.3, "color": "loss"}]}}
```

All settings: `{ app, button, stamps: [2], own, at: { stop, who, first, second, ad } }`

</details>

### fee_lock

<img src="../../gallery/packs/fee_lock.webp" width="200" alt="fee lock" loading="lazy">

The fee stays 10,000 dollars, the pile of rupees for it grows when the rupee gets weaker, until a lock holds it.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "fee_lock", "params": {"fee": "$10,000", "at": {"cousin": 0.44, "fee": 2.66, "weaker": 5.56, "more": 6.7, "fix": 8.1, "amount": 9.24}, "labels": [{"text": "a real fee, in dollars", "at": 2.88, "out": 4.74, "color": "key"}, {"text": "weaker rupee = higher fee", "at": 5.56, "out": 7.72, "color": "loss"}, {"text": "he may fix the rate", "at": 8.1, "out": 9.24, "color": "gain"}, {"text": "for that amount, not more", "at": 9.24, "color": "gain"}]}}
```

All settings: `{ fee, at: { cousin, fee, weaker, more, fix, amount } }`

</details>

### gone_office

<img src="../../gallery/packs/gone_office.webp" width="200" alt="gone office" loading="lazy">

The money goes in through the door; on Monday the whole office is a painted board that falls over.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "gone_office", "params": {"sign": "FOREX APP", "law": "LAW", "at": {"sent": 0.32, "monday": 1.88, "gone": 2.98, "office": 4.14, "phone": 5.04, "law": 7.78}, "labels": [{"text": "the app is gone", "at": 2.98, "out": 5.5, "color": "loss"}, {"text": "it can break a law", "at": 7.04, "color": "loss"}]}}
```

All settings: `{ sign, law, at: { sent, monday, gone, office, phone, law } }`

</details>

### cloakroom

<img src="../../gallery/packs/cloakroom.webp" width="200" alt="cloakroom" loading="lazy">

Suitcase in, token out, and whoever shows the token gets the suitcase. empty: true → the shutter goes up and the shelf behind the token is bare.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "cloakroom", "params": {"at": {"leave": 1.94, "token": 3.52, "whoever": 4.6, "takes": 5.38}, "labels": [{"text": "suitcase in", "at": 1.94, "out": 2.96, "color": "key"}, {"text": "token out", "at": 3.52, "out": 4.6, "color": "cool"}, {"text": "the token gets the suitcase", "at": 4.6, "color": "key"}]}}
```

All settings: `{ empty, at: { leave, token, whoever, takes } | { holds, shines, empty, nothing, door } }`

</details>

### broker_flow

<img src="../../gallery/packs/broker_flow.webp" width="200" alt="broker flow" loading="lazy">

Bags go to the man between two banks, a paper comes back; the vault behind the paper is bare. shares: true → the bags run on into shares.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "broker_flow", "params": {"shares": true, "source": "A drawn broker, not a real person", "at": {"flow": 0.98, "broker": 1.84, "shares": 2.4}, "labels": [{"text": "bank money", "at": 0.26, "out": 2.1, "color": "key"}, {"text": "into shares", "at": 2.1, "color": "gain"}]}}
```

All settings: `{ shares, at: { broker, money, receipt, no, empty } | { flow, broker, shares } }`

</details>

### gold_lane

<img src="../../gallery/packs/gold_lane.webp" width="200" alt="gold lane" loading="lazy">

The tailor trades his gold for papers, the barber cuts and gives tips; a clever cap for everybody, for four months.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "gold_lane", "params": {"at": {"gold": 2.22, "shares": 2.82, "barber": 3.8, "tips": 4.22, "genius": 6.52, "months": 7.9}, "labels": [{"text": "gold out, shares in", "at": 2.22, "out": 3.66, "color": "key"}, {"text": "a tip with every haircut", "at": 4.22, "out": 5.86, "color": "cool"}]}}
```

All settings: `{ tips: [3], months: [4], at: { gold, shares, barber, tips, genius, months } }`

</details>

### exit_rush

<img src="../../gallery/packs/exit_rush.webp" width="200" alt="exit rush" loading="lazy">

A newspaper turns and stops on one question; then the whole hall wants through one small door.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "exit_rush", "params": {"paper": "MORNING NEWS", "question": ["WHERE ARE", "THE BONDS?"], "at": {"paper": 1.42, "ask": 3.46, "out": 5.4}, "labels": [{"text": "everybody wants out", "at": 5.4, "color": "loss"}]}}
```

All settings: `{ paper, question: [2 lines], at: { paper, ask, out } }`

</details>
