# Documentaries: long films planned shot by shot

`studio make` turns a scene sheet into a video of any length, and it is the right way for most films. This second way is for narrated documentaries with many facts: you write a script with notes, the studio makes the **shot plan** as a table, you decide what every shot draws, and each part passes a quality gate before the parts are joined.

A small finished example is in `channels/example-channel/documentaries/D001-three-dollars-a-day`. Try it from top to bottom:

```powershell
.\studio doc-voice  channels/example-channel/documentaries/D001-three-dollars-a-day
.\studio doc-check  channels/example-channel/documentaries/D001-three-dollars-a-day
.\studio doc-parts  channels/example-channel/documentaries/D001-three-dollars-a-day
.\studio doc-render channels/example-channel/documentaries/D001-three-dollars-a-day --part 01
.\studio doc-mix    channels/example-channel/documentaries/D001-three-dollars-a-day mix
.\studio doc-mix    channels/example-channel/documentaries/D001-three-dollars-a-day final
```

The film is `renders/final.mp4`.

`doc-render`, `doc-mix` and `qa-sync` are made for Windows with an NVIDIA card. On another computer use `studio make`.

## The folder

```
channels/<channel>/documentaries/<film>/
  script/script.md               the script with its notes (you write it)
  script/shot_plan.csv           one row per shot (doc-plan writes it, you may change it)
  script/scenes/shot_plan.json   what every shot draws (you or your AI assistant write it)
  script/claims.csv              every fact with its source (optional: id, claim, source_url)
  visuals/clips, photos, plates  your footage, photos of people and background pictures
  voice/                         narration and the time of every word (doc-voice)
  data/parts.json                which part has which beats and which music (doc-parts)
  publish/                       subtitles, chapters and credits (doc-export)
  renders/                       films and reports
```

## 1. Script

Chapters start with `## `. Every beat starts with a number and a tone. Plain lines are spoken; lines with a name in capitals are notes.

```
## The coffee

[1] [TONE: calm-explainer]
Three dollars. Every single day.
VISUAL: KINETIC TEXT, the two sentences land one after the other
ON-SCREEN: Three dollars every single day
DATA: none
SFX: none
```

Tones: `calm-explainer`, `warm`, `tense`, `urgent`, `grave`, `wry`, `awe`, `triumphant`. They choose the music of a part.

`VISUAL` begins with a family: `FOOTAGE`, `3D DATA`, `NUMBER SCENE`, `DOCUMENT`, `FLOW EXPLAINER`, `PHOTO CARD`, `MAP`, `MINIATURE`, `LINE-ART SCENE`, `KINETIC TEXT`.

`studio vocab-lint <film>/script/script.md` finds long sentences, vague words and terms that are used before they are explained.

## 2. Voice

`studio doc-voice <film>` speaks the script with the voice of the channel and times every word. For your own recording, save it as `voice/narration_final.wav` and the word times as `voice/words.json` (`[{"word", "start", "end"}]`).

## 3. Shot plan

`studio doc-plan <film> --long-only` cuts the narration into shots at the ends of sentences and writes `script/shot_plan.csv`. Check it with:

- `studio timing-audit <film>/script/shot_plan.csv`: no shot shorter than people can read
- `studio clip-ledger <film>`: no clip used too often or too soon again

## 4. Scenes

`script/scenes/shot_plan.json` says what each shot draws. All scenes of [GALLERY.md](../GALLERY.md) and [SCENES.md](../SCENES.md) work here.

```json
{
  "S004": {
    "template": "figure_card",
    "params": { "mode": "counter", "value": 1095, "prefix": "$", "display": "$1,095", "label": "a year, one cup at a time" },
    "sync": { "land": "count" },
    "overlay": { "title": "The sum", "sub": "EXAMPLE NUMBERS" }
  }
}
```

- `sync` puts a time on a spoken word of the shot. `["count", -0.8]` lands 0.8 seconds before it.
- Other times are seconds from the start of the shot.
- `overlay` is optional: a title with a line under it.
- Paths of pictures start at the studio folder or at `channels/…`.

`studio doc-check <film>` tells you about a missing scene or a word that is not spoken in its shot.

## 5. Render, mix, export

- `studio doc-parts <film>` splits the film into parts of about 2.5 to 4.5 minutes at chapter breaks.
- `studio doc-render <film> --part 01` builds, checks and renders one part. The report is `renders/audit/part01/summary.txt`. `--rows S010:S014 --name test` renders only some shots, and `--patch S012` replaces one shot in a finished part.
- `studio doc-mix <film> mix`, then `final`, puts voice, music and sounds together and joins the parts. Music comes from `library/music`.
- `studio doc-export <film>` writes subtitles, chapters and credits into `publish`.

## The gate

A part passes when its picture and sound have the same length, no text leaves the frame or lies on other text, nothing stands still or stays dark for long, cuts sit on their words and shots are long enough to read. Single checks: `studio qa-sync`, `studio motion-audit`, `studio caption-diff <film> --items part01`, `studio voice-check <film>`.
