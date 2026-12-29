# The scene sheet

A video is one file, `scenes.json`: a list of shots. Each shot is a sentence and a picture.

```json
{
  "id": "S001",
  "date": "2026-01-15",
  "title": "Why is Mars red?",
  "orientation": "portrait",
  "main_picture": "a rusty planet inside a toolbox",
  "facts": ["NASA Science, Mars: Facts, https://science.nasa.gov/mars/facts/"],
  "shots": [
    {
      "say": "Mars is not red because it is hot. Mars is rusty.",
      "template": "punch_lines",
      "params": { "lines": [{ "text": "Not hot.", "at": "@hot", "color": "cool" }, { "text": "Rusty.", "at": "@rusty", "color": "loss" }] },
      "sfx": [["impact", "@rusty"]]
    }
  ]
}
```

## The words

- `say` is spoken exactly as written. Write numbers as you would print them (`$1,095`, `40%`, `1969`); in English the voice says them correctly.
- `[pause 1.2]` inside a line makes the voice wait 1.2 seconds.
- `"seconds": 4` instead of `say` makes a silent shot.

## The magic: @words

Wherever a scene wants a time, write the word instead.

| You write | It happens |
|---|---|
| `"at": "@rusty"` | when the voice starts to say "rusty" |
| `"at": "@red planet"` | on these two words in a row |
| `"at": "@Mars#2"` | at the second "Mars" of this shot |
| `"at": "@rusty+0.4"` | 0.4 seconds later (`-0.4`: earlier) |
| `"at": "@start+1"`, `"@end-0.5"` | counted from the start or the end of the shot |
| `"at": 1.5` | 1.5 seconds after the start of the shot |

The word must be part of the same shot and written the same way: `"@$1,095"` for `$1,095`, `"@fifty-six"` for `fifty-six`. `at` starts something; `land` is the moment a counting number arrives; `out` ends something.

## The pictures

`template` is the name of a scene, `params` are its settings. [GALLERY.md](../GALLERY.md) shows every scene with a working example under "Scene sheet": copy it, change the words, replace the times by `@words`. The comment above each scene in `templates/*/kit/*.js` lists every setting.

A path that starts with `media/` means the `media` folder of this video: `"image": "media/mars.jpg"`.

## More lines for a shot

| Line | Meaning |
|---|---|
| `"sfx": [["whoosh", "@start"], ["pop", "@rusty"]]` | sounds: `whoosh`, `pop`, `tick`, `chime`, `impact`, or your own file in `library/sfx` |
| `"hook": "Why is Mars red?"` | a big line on top, for the first shot of a Short |
| `"overlay": { "tags": [{ "text": "NASA, 2023", "x": 50, "y": 90 }] }` | a small label anywhere (percent of the picture) |
| `"post": { "bloom": 0.25 }` | light glow on a 3D scene. Use it rarely, it costs time |
| `"unshown": ["1969"]` | a number that is said and does not need to be shown |

## More lines for the video

| Line | Meaning |
|---|---|
| `"orientation"` | `portrait` (1080 x 1920) or `landscape` (1920 x 1080) |
| `"series": { "name": "SPACE BASICS", "episode": 2 }` | small line on the first shot |
| `"theme"`, `"music"`, `"voice"`, `"travel"` | replaces the channel's setting for this video |
| `"end_card": false` | no end card |
| `"main_picture"` | your one new idea; the check warns when a recent video had the same |
| `"facts"` | your sources. Not shown, but you will be glad to have them |

## The check

`studio check my-channel/S001` looks at one picture per second and writes `renders/match_sheet.jpg`, with the spoken words under each picture. It reports:

- an `@word` that is not said, or a said number that is not shown
- more than 3.3 seconds (Short) or 4.5 seconds (long video) without anything new on screen
- shots that are too short
- text on text, text outside the picture, captions over text, empty screens
- words on your `avoid_words` and `never_say` lists

`studio make` checks again and renders only when the list is empty. `--anyway` renders in spite of points that are a matter of taste.
