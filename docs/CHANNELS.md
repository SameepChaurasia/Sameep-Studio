# Channels, folders and long videos

## One folder per channel

```
.\studio new-channel "My Space Facts"
```

makes `channels/my-space-facts`. Everything about that channel stays inside, and nothing of it is ever uploaded: Git ignores your channels.

```
channels/
├── my-space-facts/
│   ├── channel.json                       name, colours, voice, end card, rules
│   ├── finished.csv                       every finished video: date, length, file, scenes
│   ├── videos/                            the workshop
│   │   ├── S001-why-is-mars-red/          S = Short (vertical)
│   │   │   ├── scenes.json                the script and the pictures
│   │   │   ├── media/                     your photos and clips for this video
│   │   │   ├── voice/                     the narration and the time of every word
│   │   │   └── renders/                   check pictures and working files
│   │   └── L001-the-first-moon-landing/   L = long video (widescreen)
│   └── final/                             the shop window: only finished videos
│       ├── shorts/2026-01-15_S001_why-is-mars-red.mp4  (+ .srt captions)
│       └── long/2026-01-20_L001_the-first-moon-landing.mp4
├── grandmas-kitchen/
└── _template/                             what a new channel starts with
```

You never number or sort anything yourself. `studio new` gives the next free number, and `studio make` puts the finished file into `final/shorts` or `final/long`.

## Names

- **Channel:** write the real name in quotation marks, `studio new-channel "Grandma's Kitchen"`. The folder name is made from it: small letters and hyphens. The real name, with capitals, is kept in `channel.json` and shown on the end card.
- **Video:** `studio new grandmas-kitchen "The secret of good bread"`. Add `--long` for widescreen.
- **Date:** change `"date"` in `scenes.json` to the day you want to publish. The finished file starts with it, so the folder is a calendar.
- **Talking about a video:** `S001` is enough while only one channel has an S001. With several channels write `grandmas-kitchen/S001`.

## Many channels, many videos

```
.\studio list                      every video of every channel: script, voice ready, finished
.\studio list my-space-facts       one channel
```

- Do not rename or move the folders inside a channel; the studio finds videos by them.
- `finished.csv` opens in Excel. The studio reads it too: it warns when a new video has the same main picture as one of the last twelve.
- **Space:** when a video is online, delete its `renders` folder. It is only working material and can be made again.
- **Backup:** copy the `channels` folder to another disk. It holds all your work.
- **Another disk:** move the whole studio folder; it has no fixed paths. Then delete `.venv` and run `python setup.py` once.

## channel.json

| Line | Meaning |
|---|---|
| `theme` | `night` (blue), `slate` (dark grey, gold), `saffron` (warm brown) |
| `colors` | replaces single colours: `{ "key": "#22D3EE", "bg0": "#0B2530", "bg1": "#04121A" }`. `key` is the main accent, `gain` good, `loss` bad |
| `currency`, `locale` | the sign and the way numbers are written: `"$"` and `"en-US"`, `"€"` and `"de-DE"`, `"₹"` and `"en-IN"` |
| `numbers` | how numbers are spoken: `international` (million) or `indian` (lakh, crore) |
| `voice` | see below |
| `say_as` | words the voice says wrong: `{ "NASA": "nassa" }` |
| `music`, `duck` | a file in `library/music` or in the channel folder, and how many decibels it goes down under the voice |
| `travel` | `true`: cuts become camera moves. `false`: plain cuts |
| `end_card` | `name`, `line`, `url`, `foot`, `seconds`, and `logo` (an image file) instead of the name |
| `legal` | a small line on the end card, for example "Not financial advice" |
| `avoid_words`, `never_say` | words the check reports |
| `short_seconds` | for example `[20, 60]`: the check warns about Shorts outside this range |

**Voices**

```json
"voice": { "engine": "kokoro", "name": "af_heart", "speed": 1.0, "language": "en" }
```

Kokoro names start with the accent and the gender: `af_` and `am_` American, `bf_` and `bm_` British. Hear them all: [Kokoro voices](https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md).

*Your own recording:* read the script aloud, then `studio voice my-space-facts/S001 --file my-recording.wav`.

*Your own voice, cloned:* save 10 to 20 seconds of clean speech as `channels/my-space-facts/voice/reference.wav`, the exact words as `reference.txt` beside it, and write

```json
"voice": { "engine": "clone", "where": "kaggle", "reference": "voice/reference.wav", "language": "en" }
```

`"where": "local"` uses your own graphics card ([what is needed](HARDWARE.md)). Clone only a voice that is yours or that you have written permission for.

*Other languages:* set `language` (for example `"hi"`, `"es"`, `"fr"`). Write numbers in words, because only English numbers are turned into words for you. Check that Kokoro has a voice for your language; a recording or a clone works too.

## Any length

A Short and a two hour film are the same thing for the studio: a list of shots.

- `studio make` cuts a film between two shots into pieces of about two minutes, renders them one by one and joins them exactly. Memory stays flat, whatever the length.
- Finished pieces are kept. Changed one shot? Only its piece is rendered again. Power cut? Run the same command again.
- The voice is kept line by line. Changed one sentence? Only that sentence is spoken again.

For long films:

1. Write chapters: 5 to 10 minutes each, one question per chapter ([how stories hold](GOOD_VIDEOS.md)).
2. Check early and often: `studio check my-space-facts/L001 --no-pictures`.
3. Look at a quick version first: `studio make my-space-facts/L001 --fast`.
4. Then the real one, overnight if it is long. About an hour of film needs three to four hours on a middle-class laptop and around 5 GB for the final file. Keep three times that free.
