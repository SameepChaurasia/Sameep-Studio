# Taxis on a road

[All packs](../../SCENES.md) · code: `templates/teach-kit/kit/pack_road.js`

### auto_row

<img src="../../gallery/packs/auto_row.webp" width="200" alt="auto row" loading="lazy">

The ten autos at the stand, two by two into the distance.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "auto_row", "params": {"sky": "dawn", "on_at": 0.1, "on_step": 0.13, "clock": {"from": "9:14", "to": "9:15", "at": 0.9}, "tags": [{"label": "how many come home?", "at": 2.5, "x": 0.5, "y": 0.355, "color": "cool", "size": 52}]}}
```

All settings: `{ sky: 'dawn'|'eve'|'night', on_at, on_step, off: [{ n: 1..10, at }], clock: { from: '9:14', to: '9:15', at } } Number 10 is the last one, small and in front.`

</details>

### last_auto

<img src="../../gallery/packs/last_auto.webp" width="200" alt="last auto" loading="lazy">

Number ten, small, at the end of the stand; Max laughs until his chai flies.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "last_auto", "params": {"laugh_at": 4.8, "spill_at": 5.72, "breaks_at": 3.56, "tags": [{"label": "number 10: Maya", "at": 1.18, "x": 0.5, "y": 0.2, "color": "gain", "size": 60, "out": 4.8}, {"label": "small engine", "at": 1.9, "x": 0.25, "y": 0.27, "color": "cool", "size": 42, "out": 4.8}, {"label": "short trips", "at": 2.86, "x": 0.52, "y": 0.27, "color": "cool", "size": 42, "out": 4.8}, {"label": "long breaks", "at": 3.56, "x": 0.78, "y": 0.27, "color": "cool", "size": 42, "out": 4.8}]}}
```

All settings: `{ tags, laugh_at, spill_at, breaks_at }`

</details>

### auto_front

<img src="../../gallery/packs/auto_front.webp" width="200" alt="auto front" loading="lazy">

Autos seen from the front, the camera slides from one to the next.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "auto_front", "params": {"sky": "dawn", "cars": [{"driver": "uncle", "no": "1", "x": 0.5, "lamp_at": 2.16, "mood": "smug", "acts": [{"mood": "laugh", "at": 4.08}, {"pose": "cheer", "at": 4.9}]}], "horn": 1.68, "tags": [{"label": "a tip from his cousin", "at": 2.74, "x": 0.5, "y": 0.2, "color": "key", "size": 52, "out": 4.08}], "says": [{"text": "A whole month today!", "at": 4.74}]}}
```

All settings: `{ sky, cars: [{ driver: 'uncle' | [shirt, skin], no: '1', x: 0.., lamp_off, mood, acts: [{ mood, pose, at }], smoke, box: at }], pan: [[t, x], ...] (x of the car in the middle), horn: at, says: [{ text, at, out }], dial: { at }, nods: at (seven more drivers behind), home: x }`

</details>

### city_above

<img src="../../gallery/packs/city_above.webp" width="200" alt="city above" loading="lazy">

The town from above, by day until dark_at (without it: night); ten lights crawl through the streets and stop one by one.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "city_above", "params": {"off": [1, 2.08, 2.38, 3.1, 3.58, 4.22, 5.14, 5.38], "dark_at": 5.14, "tags": [{"label": "a bump", "at": 3.1, "x": 0.2, "y": 0.28, "color": "loss", "size": 52, "out": 5.14}, {"label": "a wrong turn", "at": 3.58, "x": 0.5, "y": 0.28, "color": "loss", "size": 52, "out": 5.14}, {"label": "empty", "at": 4.22, "x": 0.8, "y": 0.28, "color": "loss", "size": 52, "out": 5.14}], "cam": [[0, 1, 0.5, 0.5], [7.24, 1.12, 0.5, 0.45]], "slide": [[0], [7.24]]}}
```

All settings: `{ off: [at, ...] (in order), count_label, icons: [{ text, at, out }] }`

</details>

### fast_lane

<img src="../../gallery/packs/fast_lane.webp" width="200" alt="fast lane" loading="lazy">

The road stands up and becomes a price line; the autos keep running on it.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "fast_lane", "params": {"morph_at": 3.12, "gate": {"text": "F&O", "at": 1.76}, "cover": "media/valley.jpg", "cover_at": 8.38, "tags": [{"label": "contracts on a price", "at": 5.48, "x": 0.5, "y": 0.19, "color": "cool", "size": 52, "out": 8.38}, {"label": "OFFICE counted", "at": 8.38, "x": 0.5, "y": 0.19, "color": "key", "size": 52}], "slide": [[0], [8.38]]}}
```

All settings: `{ morph_at, gate: { text, at }, cover: image, cover_at }`

</details>

### auto_crowd

<img src="../../gallery/packs/auto_crowd.webp" width="200" alt="auto crowd" loading="lazy">

A hundred little autos per block, exactly `dark` of them go out.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "auto_crowd", "params": {"count": {"text": "80K traders", "at": 0.1}, "blocks": [{"dark": 88, "at": 4.52, "len": 1.4, "label": "80% lost money", "label_at": 6.16}], "bar": {"text": "$1.47K", "sub": "average loss of those who lost", "at": 8.52}, "tags": [{"label": "Example", "at": 2.06, "x": 0.5, "y": 0.155, "color": "cool", "size": 42}]}}
```

All settings: `{ blocks: [{ label, dark, at, len, extra: 6 (the last ones go at extra_at and get a red ring from mark_at), extra_at, mark_at }], count: { text, at }, bar: { text, sub, at } }`

</details>

### toll_gate

<img src="../../gallery/packs/toll_gate.webp" width="200" alt="toll gate" loading="lazy">

The road home with eight dark autos behind, a toll, number nine in front and one light at the far yard.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "toll_gate", "params": {"flood": {"value": 25000, "at": 2.54}, "tags": [{"label": "Example", "at": 4.7, "x": 0.5, "y": 0.265, "color": "cool", "size": 52}], "slide": [[0], [2.54]]}}
```

All settings: `{ takers: [{ label, at }], drive: [[t, 0..1], ...], out_at, down_at (the barrier), flood: { value, at } (the box of the toll runs over) }`

</details>

### yard_night

<img src="../../gallery/packs/yard_night.webp" width="200" alt="yard night" loading="lazy">

The last auto rolls home, she switches the light off herself and hangs up the key.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "yard_night", "params": {"off_at": 3.02, "key_at": 4.7, "tags": [{"label": "not the loudest", "at": 1.24, "x": 0.5, "y": 0.2, "color": "muted", "size": 52, "out": 3.02}, {"label": "she stayed small", "at": 3.02, "x": 0.5, "y": 0.2, "color": "gain", "size": 60}]}}
```

All settings: `{ off_at, key_at }`

</details>

### push_home

<img src="../../gallery/packs/push_home.webp" width="200" alt="push home" loading="lazy">

Sam pushes his auto, Maya walks beside; then the camera turns the corner to a queue.

<details><summary>Working settings</summary>

```json
{"say": "…your line…", "template": "push_home", "params": {"say": {"text": "I want a piece of a real company!", "at": 4.4, "out": 7.48}, "turn_at": 7.62, "people": 300, "lots": {"text": "100 lots", "at": 9.62}, "tags": [{"label": "no more fast lane", "at": 2.34, "x": 0.5, "y": 0.2, "color": "cool", "size": 52, "out": 4.36}], "slide": [[0], [10.63]]}}
```

All settings: `{ say: { text, at, out }, turn_at, people: 300, lots: { text, at } } Every small figure is one person; the crowd ends above the caption, so the caption and the legal line stay free.`

</details>
